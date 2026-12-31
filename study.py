"""Prepare portable, disposable Phase II work trees. Never edit the evidence in place."""

from pathlib import Path
import json, os, shutil, sys, tarfile, subprocess

root = Path(__file__).resolve().parent
work = root / "work"


def unpack(file, target):
    with tarfile.open(root / file) as archive:
        archive.extractall(target, filter="data")


def install():
    work.mkdir(exist_ok=True)
    for name in ("results", "geometry", "audit", "tests", "release_audit"):
        shutil.copytree(root / name, work / name, dirs_exist_ok=True)
    shutil.copytree(
        root / "data/experimental", work / "reference_data", dirs_exist_ok=True
    )
    for name in ["reports", "scripts", "cases", "logs", "paraview"]:
        (work / name).mkdir(exist_ok=True)
    for p in (root / "python").glob("*/*"):
        if p.suffix in [".sh", ".py"]:
            shutil.copy2(p, work / "scripts" / p.name)
    shutil.copy2(root / "requirements.txt", work)
    os.environ.update(
        P=str(root / "data/phase1"),
        PYTHONPATH=os.pathsep.join(map(str, [work, work / "scripts"])),
        MPLBACKEND="Agg",
        OPENBLAS_NUM_THREADS="1",
    )
    sys.path[:0] = [str(work), str(work / "scripts")]
    os.chdir(work)


def case(name):
    from generate_mesh import mesh

    dirs = {p.parent.name: p.parent for p in (root / "openfoam").glob("*/*/case.json")}
    d = Path("cases") / name
    shutil.copytree(dirs[name], d)
    c = json.loads((d / "case.json").read_text())
    if name.startswith("T"):
        unpack("openfoam/initial/transient.tar.xz", work)
        if name == "T5":
            for p in Path("cases/T10").iterdir():
                if p.name == "grid.npz":
                    shutil.copy2(p, d)
                elif p.name in ("constant", "0"):
                    shutil.copytree(p, d / p.name, dirs_exist_ok=True)
            shutil.rmtree("cases/T10")
    else:
        mesh(d, *(c[k] for k in ("n", "j", "k", "R", "h")))
        if name.startswith(("B", "D", "K")):
            unpack("openfoam/initial/" + name + ".tar.xz", work)
    return d


def run(*args):
    subprocess.run([sys.executable, *args], check=True)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Choose test, plots, states, prepare ID, or logs")
    mode = sys.argv[1]
    if mode == "states":
        out = work / "paraview"
        out.mkdir(parents=True, exist_ok=True)
        for p in (root / "paraview").glob("*.pvsm"):
            shutil.copy2(p, out)
        for p in (root / "paraview").glob("*.xz"):
            unpack(p, out)
        return
    if mode == "logs":
        for p in (root / "logs").glob("*.xz"):
            unpack(p, work / "records")
        return
    if work.exists():
        raise SystemExit(
            "Rename the existing work directory first. It may contain a previous calculation."
        )
    install()
    if mode == "prepare":
        print(case(sys.argv[2]).resolve())
    elif mode == "test":
        case("pilot")
        unpack("tests/pilot.tar.xz", work)
        unpack("logs/steady.tar.xz", work / "records")
        shutil.copytree("records/cases/pilot", "cases/pilot", dirs_exist_ok=True)
        run("-m", "unittest", "discover", "-v", "tests")
    elif mode == "plots":
        from generate_domain import domain
        import numpy as np
        for f in (root / "openfoam").glob("*/*/case.json"):
            c = json.loads(f.read_text())
            if c["Re"] != 6e6 and c["name"] not in ["extra", "coarse", "A4", "fine"]:
                continue
            d = Path("cases") / c["name"]
            d.mkdir()
            shutil.copy2(f, d)
            x, y, _ = domain(*(c[k] for k in ("n", "j", "k", "R", "h")))
            np.savez(d / "grid", X=x, Y=y)
        for name in ["metrics", "grid_screen", "drag", "draw"]:
            run("scripts/" + name + ".py")
    else:
        raise SystemExit("Unknown operation")


if __name__ == "__main__":
    main()

"""Initialize two PIMPLE starts from Phase I B+16 and record transient fields."""
from mesh_quality_check import check, foamenv
import shutil, subprocess, os, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor


def solve(dt):
    src = Path(os.environ["P"]) / "cases"
    d = Path("cases/T" + str(dt))
    d.mkdir()
    for key, to in [
        ("B+16/4000", "0"),
        ("T100/system", "system"),
        ("B+16/constant", "constant"),
    ]:
        shutil.copytree(src / key, d / to)
    shutil.copy(src / "B+16/grid.npz", d)
    c = json.load(open(src / "B+16/case.json"))
    c.update(name=d.name, end="0.004", dt=dt * 1e-6)
    (d / "case.json").write_text(json.dumps(c, indent=2))
    p = d / "system/controlDict"
    p.write_text(
        p.read_text()
        .replace("0.002;", "0.004;")
        .replace("2e-05;", str(dt * 1e-6) + ";")
        .replace("writeInterval 100;", f"writeInterval {1000//dt};")
        .replace("pitchAxis (0 0 1)", "pitchAxis (0 0 -1)")
    )
    check(d)
    with (d / "solve.log").open("w") as out:
        subprocess.run(
            ["pimpleFoam"], cwd=d, env=foamenv(), stdout=out, stderr=-2, check=True
        )


with ThreadPoolExecutor(2) as pool:
    list(pool.map(solve, [10, 5]))

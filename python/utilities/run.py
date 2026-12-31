"""Generate engineering cases, map warm starts where needed and execute simpleFoam."""
from generate_openfoam_cases import setup
from mesh_quality_check import check, foamenv
from pathlib import Path
import sys, json, subprocess, os, shutil
from concurrent.futures import ThreadPoolExecutor
from extract_turbulence_data import read
import numpy as np
from scipy.spatial import cKDTree


def warm(d, name):
    import io

    src = Path(os.environ["P"]) / "cases" / dict(B0="V0", B10="V10", B15="M15")[name]

    def centers(folder):
        g = np.load(folder / "grid.npz")

        def mid(v):
            return ((v[:-1, :-1] + v[1:, :-1] + v[1:, 1:] + v[:-1, 1:]) / 4).ravel()

        return np.c_[mid(g["X"]), mid(g["Y"])]

    old = centers(src)
    new = centers(d)
    dist, idx = cKDTree(old).query(new, k=4)
    weights = (dist + 1e-14) ** -2
    weights /= weights.sum(1)[:, None]
    for key in ["U", "p", "k", "omega", "nut"]:
        vals = read(src / str(json.load(open(src / "case.json"))["end"]) / key)
        v = np.concatenate(
            [np.einsum("ij,ij...->i...", weights, q[idx]) for q in np.split(vals, 2)]
        )
        out = io.StringIO()
        np.savetxt(out, v, fmt="(%.12g %.12g %.12g)" if key == "U" else "%.12g")
        f = d / "0" / key
        t = f.read_text()
        typ = "vector" if key == "U" else "scalar"
        f.write_text(
            t.split("internalField")[0]
            + f"internalField nonuniform List<{typ}>\n{len(v)}\n(\n"
            + out.getvalue()
            + ")\n;\nboundaryField"
            + t.split("boundaryField")[1]
        )


def jobs():
    return dict(
        pilot=(4, 72, 30),
        extra=(4, 56, 950),
        A0=(0, 96, 950),
        A4=(4, 96, 1200),
        A10=(10, 96, 1800),
        A15=(15, 96, 3000),
        coarse=(4, 72, 1000),
        fine=(4, 128, 1800),
        wide=(4, 96, 1300),
        wall=(4, 96, 1200),
        scheme=(4, 96, 1200),
        bc=(4, 96, 1200),
        SA=(4, 96, 1500),
        SAr=(4, 96, 1700),
        B0=(0, 144, 1500),
        B10=(10, 144, 1900),
        B15=(15, 144, 2400),
    )


def build(name):
    a, n, end = jobs()[name]
    val = name.startswith("B")
    Re = 6e6 if val else 30 * 1.225 / 1.7894e-5
    target = 2 / Re / np.sqrt(0.0592 * Re ** (-0.2) / 2)
    h = target * (1.48 * 144 if val else 0.78 * 96) / n
    if name == "wall":
        h *= 1.5
    d = Path("cases") / name
    if d.exists():
        raise FileExistsError(d)
    d = setup(
        name,
        a,
        n,
        7 * n // 8,
        54 if name == "wide" else n // 2,
        40 if name == "wide" else 20,
        h,
        51 if val else 30,
        Re,
        end,
    )

    def sub(key, a, b):
        p = d / key
        t = p.read_text()
        assert a in t
        p.write_text(t.replace(a, b))

    sub(
        "0/k",
        "kqRWallFunction; value uniform "
        + str(1.5 * (0.001 * (51 if val else 30)) ** 2),
        "fixedValue; value uniform 1e-12",
    )
    if name == "scheme":
        sub("system/fvSchemes", "linearUpwind grad(U)", "upwind")
    if name == "bc":
        sub(
            "0/U",
            "inletOutlet; inletValue uniform",
            "freestream; freestreamValue uniform",
        )
    if name in ("SA", "SAr"):
        sub("constant/turbulenceProperties", "kOmegaSST", "SpalartAllmaras")
        shutil.copy(d / "0/k", d / "0/nuTilda")
        sub("0/nuTilda", "object k;", "object nuTilda;")
        sub("0/nuTilda", "2 -2", "2 -1")
        sub("0/nuTilda", "0.00135", str(3 * 30 / Re))
        sub("0/nuTilda", "1e-12", "0")
        sub("system/fvSchemes", "div(phi,k)", "div(phi,nuTilda)")
        sub("system/fvSolution", "U|k|omega", "U|nuTilda")
        if name == "SAr":
            sub("system/fvSolution", "omega 0.65;", "omega 0.65; nuTilda 0.65;")
    return d


def run(name):
    d = build(name)
    check(d)
    if name.startswith("B"):
        warm(d, name)
    with (d / "solve.log").open("w") as out:
        subprocess.run(
            ["simpleFoam"], cwd=d, env=foamenv(), stdout=out, stderr=-2, check=True
        )
    print(name, "done", flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(int(os.getenv("WORKERS", 5))) as pool:
        list(pool.map(run, sys.argv[1:]))

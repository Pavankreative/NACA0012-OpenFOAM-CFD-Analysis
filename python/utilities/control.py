"""Build expanded and wall-control cases from B inputs with mapped Phase I fields."""
from run import *


def control(key):
    import re

    d = Path("cases") / key
    if d.exists():
        raise FileExistsError(d)
    src = Path("cases") / ("B" + key[1:])
    c = json.load(open(src / "case.json"))
    c.update(name=key, end=1200)
    if key.startswith("D"):
        c["R"] = 40
        c["k"] = 80
    setup(**c)
    if key != "K10":
        shutil.copy(src / "0/k", d / "0/k")
    if key == "H10":
        p = d / "system/fvSchemes"
        p.write_text(
            p.read_text().replace(
                "bounded Gauss upwind", "bounded Gauss limitedLinear 1"
            )
        )
    check(d)
    # Use the same parent, preserve K10 wall data.
    osrc = (
        Path(os.environ["P"])
        / "cases"
        / dict(D0="V0/2800", D15="M15/2450").get(key, "V10/2800")
    )
    import io
    from scipy.spatial import cKDTree

    def coords(folder):
        g = np.load(folder / "grid.npz")

        def mid(v):
            return ((v[:-1, :-1] + v[1:, :-1] + v[1:, 1:] + v[:-1, 1:]) / 4).ravel()

        return np.c_[mid(g["X"]), mid(g["Y"])]

    dist, idx = cKDTree(coords(osrc.parent)).query(coords(d), k=4)
    w = (dist + 1e-14) ** -2
    w /= w.sum(1)[:, None]
    for field in ["U", "p", "k", "omega", "nut"]:
        f = d / "0" / field
        t = f.read_text()
        val = read(osrc / field)
        v = np.concatenate(
            [np.einsum("ij,ij...->i...", w, q[idx]) for q in np.split(val, 2)]
        )
        out = io.StringIO()
        np.savetxt(out, v, fmt="(%.12g %.12g %.12g)" if field == "U" else "%.12g")
        typ = "vector" if field == "U" else "scalar"
        f.write_text(
            t.split("internalField")[0]
            + f"internalField nonuniform List<{typ}>\n{len(v)}\n(\n"
            + out.getvalue()
            + ")\n;\nboundaryField"
            + t.split("boundaryField")[1]
        )
    with (d / "solve.log").open("w") as out:
        subprocess.run(
            ["simpleFoam"], cwd=d, env=foamenv(), stdout=out, stderr=-2, check=True
        )


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(control, sys.argv[1:]))

"""Combine native fields, solver records and mesh metrics into forces.csv and per-case results."""
from audit import *
from extract_turbulence_data import fields
from extract_surface_pressure import surface
from extract_skin_friction import crossings
from extract_boundary_layer import profiles
import hashlib, platform, os
from scipy.interpolate import LinearNDInterpolator


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def meshinfo(d, c, g):
    t = (d / "check.log").read_text()

    def get(s):
        return float(re.search(s + r"\s*([\d.e+-]+)", t)[1].rstrip("."))

    n = c["n"]
    x = g["X"]
    y = g["Y"]
    L = np.hypot(np.diff(x[0]), np.diff(y[0]))
    h = (
        abs(
            np.diff(x[0]) * (y[1, :-1] - y[0, :-1])
            - np.diff(y[0]) * (x[1, :-1] - x[0, :-1])
        )
        / L
    )
    return dict(
        cells=2 * (c["n"] + c["k"]) * c["j"],
        j=c["j"],
        n=n,
        k=c["k"],
        hgrid=1 / np.sqrt(2 * (c["n"] + c["k"]) * c["j"]),
        AR=get("Max aspect ratio ="),
        angleMax=get("non-orthogonality Max:"),
        skew=get("Max skewness ="),
        minV=get("Min volume ="),
        maxV=get("Max volume ="),
        LE=L[0],
        TE=L[n - 1],
        wake=L[n],
        minH=min(h[:n]),
        maxH=max(h[:n]),
        radialGrowth=-1 + x[2, 0] / x[1, 0],
        layers20mm=int(sum(-x[1:, 0] < 0.02)),
        depth20mm=max(-x[:, 0][-x[:, 0] <= 0.02]),
    )


def wake(A, g, c):
    def mid(v):
        return ((v[1:, 1:] + v[1:, :-1] + v[:-1, 1:] + v[:-1, :-1]) / 4).ravel()

    X, Y = mid(g["X"]), mid(g["Y"])
    xy = np.c_[np.tile(X, 2), np.r_[Y, -Y]]
    mask = (xy[:, 0] > 0.98) & (xy[:, 0] < 2.3) & (abs(xy[:, 1]) < 0.85)
    I = LinearNDInterpolator(xy[mask], A["U"][mask, :2] @ axes(c["angle"]) / c["U"])
    Y = np.linspace(-0.25, 0.6, 341)
    return pd.concat(
        [
            pd.DataFrame(dict(x=x, y=Y, u=uv[:, 0], v=uv[:, 1]))
            for x in [1.05, 1.2, 1.5, 2.0]
            for uv in [I(np.c_[Y * 0 + x, Y])]
        ]
    )


def evaluate(d):
    c = json.load(open(d / "case.json"))
    name = d.name
    f = d / str(c["end"])
    dest = Path("results") / name
    dest.mkdir(exist_ok=True)
    assert (d / "solve.log").read_text().strip().endswith("End") and "Mesh OK." in (
        d / "check.log"
    ).read_text()
    g = np.load(d / "grid.npz")
    A = fields(f, c)
    s, integral = surface(g, f, c, A)
    parts = split(d, c)
    s.to_csv(dest / "surface.csv", index=False)
    events = sum([crossings(group) for _, group in s.groupby("side")], [])
    w = wake(A, g, c)
    w.to_csv(dest / "wake.csv", index=False)
    profiles1, layers = profiles(A, g, c)
    profiles1.to_csv(dest / "profiles.csv", index=False)
    if name.startswith("T"):
        passed = False
        q = forces(d)
        assert len(q) == round(0.004 / c["dt"])
        extra = dict(regime="startup")
    else:
        passed, q = gate(d, c)
        tail = q.tail(100)
        flux = np.r_[read(f / "phi", "far"), read(f / "phi", "exit")]
        extra = dict(
            regime="steady",
            flux=abs(sum(flux)) / -sum(flux[flux < 0]),
            res=tail[
                ["p", "Ux", "Uy"]
                + (["nuTilda"] if name in ["SA", "SAr"] else ["k", "omega"])
            ]
            .max()
            .max(),
            continuity=abs(tail["global"]).max(),
            **{"range" + k: np.ptp(tail[k]) for k in ["Cl", "Cd", "Cm"]},
        )
    q.to_csv(dest / "history.csv", index=False)
    fin = q.iloc[-1]
    e = max(abs(parts[k + "p"] + parts[k + "v"] - fin[k]) for k in ["Cl", "Cd", "Cm"])
    assert e < 1e-7 and np.max(abs(integral - fin[["Cd", "Cl", "Cm"]].values)) < 1e-7
    orig = {
        "B0": "V0",
        "B10": "V10",
        "B15": "M15",
        "D0": "V0",
        "D15": "M15",
        "D10": "V10",
        "K10": "V10",
        "H10": "V10",
    }.get(name, f'B{c["angle"]:+03d}')
    row = dict(
        case=name,
        parent=orig,
        alpha=c["angle"],
        Re=c["Re"],
        U=c["U"],
        passed=passed,
        Cl=fin.Cl,
        Cd=fin.Cd,
        Cm=fin.Cm,
        LD=fin.Cl / fin.Cd,
        **parts,
        yMean=s.yPlus.mean(),
        y95=s.yPlus.quantile(0.95),
        yMax=s.yPlus.max(),
        below1=(s.yPlus <= 1).mean(),
        wakeMin=w.query("x==1.2").u.min(),
        error=e,
        **extra,
    )
    meta = dict(case=name, **meshinfo(d, c, g))
    manifest = dict(
        **c,
        phaseI=orig,
        nominalMach=c["U"] / 340,
        mesh=digest(d / "constant/polyMesh/points"),
        model="SpalartAllmaras" if name in ["SA", "SAr"] else "kOmegaSST",
        solver="pimpleFoam" if name.startswith("T") else "simpleFoam",
        version="v1912",
        python=platform.python_version(),
        date=re.search(r"Date\s+: (.*)", (d / "solve.log").read_text())[1],
        boundary=(d / "0/U").read_text().split("boundaryField")[-1],
        status=(
            "startup"
            if name.startswith("T")
            else "passed" if passed else "failed convergence"
        ),
        hashes={str(p.relative_to(d)): digest(p) for p in d.rglob("*") if p.is_file()},
    )
    (dest / "manifest.json").write_text(
        json.dumps(manifest, indent=2, default=lambda v: v.item())
    )
    out = [row, meta, events, layers]
    (dest / "derived.json").write_text(json.dumps(out, default=lambda v: v.item()))
    return out


def process():
    rows = []
    meshes = []
    events = []
    layers = []
    for d in sorted(Path("cases").iterdir()):
        if d.name == "pilot":
            continue
        cache = Path("results") / d.name / "derived.json"
        if (
            not (d / "case.json").exists()
            or not (d / str(json.load(open(d / "case.json"))["end"]) / "yPlus").exists()
        ):
            print(d, "INCOMPLETE")
            continue
        row, m, e, l = (
            json.load(open(cache))
            if os.getenv("CACHE")
            and cache.exists()
            and cache.stat().st_mtime > (d / "solve.log").stat().st_mtime
            else evaluate(d)
        )
        print(d, row["passed"], row["Cd"], flush=True)
        rows.append(row)
        meshes.append(m)
        events.extend(dict(case=d.name, **r) for r in e)
        layers.extend(dict(case=d.name, **r) for r in l)
    for k, table in zip(
        ["forces", "mesh", "crossings", "layers"], [rows, meshes, events, layers]
    ):
        pd.DataFrame(table).to_csv("results/" + k + ".csv", index=False)


if __name__ == "__main__":
    process()

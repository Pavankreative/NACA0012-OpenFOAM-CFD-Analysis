"""Check visual inputs and encoded dimensions. Optional argument is the original Phase II root."""

from fields import *
from scipy.optimize import minimize_scalar
from scipy.interpolate import LinearNDInterpolator
import pandas as pd
from PIL import Image, ImageSequence
import subprocess, re, json, hashlib, base64, io
from xml.etree import ElementTree as ET

for sub in ["postprocessing", "validation", "preprocessing"]:
    sys.path.insert(0, str(ROOT / "python" / sub))
from generate_domain import domain
from extract_turbulence_data import read as native, fields
from audit import split, gate
from process import wake
from monitor_forces import forces


def table(file):
    return pd.read_csv(ROOT / "results" / file)


def check(a, b, eps=2e-9):
    np.testing.assert_allclose(a, b, atol=eps, rtol=eps)


def vtkdata(key):
    reader = vtk.vtkPolyDataReader()
    reader.SetFileName(str(ROOT / "work/paraview" / f"{key}.vtk"))
    reader.ReadAllScalarsOn()
    reader.ReadAllVectorsOn()
    reader.Update()
    return reader.GetOutput()


def audit(source=None):
    q = table("forces.csv").set_index("case")
    mesh = table("mesh.csv").set_index("case")
    check(
        np.loadtxt(
            ROOT / "geometry/naca0012_coordinates.csv", delimiter=",", skiprows=1
        ),
        points(),
        1e-13,
    )
    best = minimize_scalar(
        lambda x: -2 * y(x), bounds=(0, 1), method="bounded", options={"xatol": 1e-12}
    )
    print("Thickness and location", -best.fun, best.x)
    check(-best.fun, 0.11897207659, 1e-10)
    check(y(1), 0, 1e-12)
    errors = []
    for key, row in q.iterrows():
        d = ROOT / "results" / key
        m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        h = table(key + "/history.csv")
        s = table(key + "/surface.csv")
        n, j, k = [m[i] for i in ("n", "j", "k")]
        assert len(s) == 2 * n and mesh.loc[key, "cells"] == 2 * j * (n + k)
        check([m["U"], m["angle"], m["Re"]], [row.U, row.alpha, row.Re])
        if row.regime == "steady":
            X, Y, _ = domain(n, j, k, m["R"], m["h"])
            x, b = X[0, : n + 1], Y[0, : n + 1]
        else:
            assert abs(row.U * h.step.max() - 0.12) < 1e-10
            xy, cells, _, _ = read("T5")
            x, b = xy[np.r_[cells[:n, 0], cells[n - 1, 1]]].T
        check(b, y(x))
        mid = lambda t: (t[1:] + t[:-1]) / 2
        check(s.x, np.tile(mid(x), 2))
        check(s.y, np.r_[mid(b), -mid(b)])
        check(s.tauPa, 0.5 * 1.225 * row.U**2 * s.Cf)
        # Inviscid surface force on the section from pressure on both sets of faces.
        dx, dy = np.diff(x), np.diff(b)
        fx = s.Cp.to_numpy() * np.tile(dy, 2)
        fy = s.Cp.to_numpy() * np.r_[-dx, dx]
        a = np.deg2rad(row.alpha)
        cs, sn = np.cos(a), np.sin(a)
        check(
            [
                fx.sum() * cs + fy.sum() * sn,
                fy.sum() * cs - fx.sum() * sn,
                (s.y * fx - (s.x - 0.25) * fy).sum(),
            ],
            [row.Cdp, row.Clp, row.Cmp],
        )
        for coeff in ("Cd", "Cl", "Cm"):
            check(row[coeff + "p"] + row[coeff + "v"], row[coeff])
            check(h[coeff].iloc[-1], row[coeff])
        if source:
            raw = source / "cases" / key
            f = raw / str(m["end"])
            g = np.load(raw / "grid.npz")
            if row.regime == "steady":
                check(X, g["X"])
                check(Y, g["Y"])
                ok, r = gate(raw, m)
                assert ok == row.passed
                check(r[h.columns].to_numpy(), h.to_numpy())
            else:
                check(forces(raw).to_numpy(), h.to_numpy())
            pts = np.fromstring(
                (raw / "constant/polyMesh/points")
                .read_text(encoding="utf-8")
                .split("(\n", 1)[1]
                .replace("(", " ")
                .replace(")", " "),
                sep=" ",
            ).reshape(-1, 3)
            check(np.unique(pts[:, 2]), [0, 0.01])
            val = split(raw, m)
            errors.extend(
                abs(val[c + "p"] + val[c + "v"] - row[c]) for c in ("Cd", "Cl", "Cm")
            )
            for field, value in val.items():
                check(value, row[field])
            pressure = native(f / "p").reshape(2, j, n + k)[:, 0, :n].ravel()
            check(s.Cp, 2 * pressure / row.U**2)
            w = wake({"U": native(f / "U")}, g, m)
            check(w.to_numpy(), table(key + "/wake.csv").to_numpy())
    print(
        "Cases",
        len(q),
        "maximum independent coefficient residual",
        max(errors, default=None),
        flush=True,
    )
    # Check the registered 80-grit series from its own numerical rows.
    raw = (ROOT / "data/experimental/original/CLCD_Ladson_expdata.dat").read_text(
        encoding="utf-8"
    )
    ref = np.loadtxt(io.StringIO(raw.split('80 grit"')[1].split("zone")[0]))
    old = pd.read_csv(ROOT / "data/phase1/results/coefficients.csv").set_index("name")
    for t in (
        table("experimental_comparison.csv")
        .query("source=='80' and quantity=='Cd'")
        .itertuples()
    ):
        value = np.interp(t.angle, ref[:, 0], ref[:, 2])
        row = q.loc[t.case]
        check(t.target, value)
        check(t.value, row.Cd)
        check(t.relativePct, 100 * (row.Cd / value - 1))
        check(t.priorPct, 100 * (old.loc[row.parent, "Cd"] / value - 1))
    s = table("experimental_comparison.csv").query("source=='80' and quantity=='Cd'")
    assert len(s) == 7
    for key in ["A4", "coarse", "fine", "B15", "T5"]:
        m = json.loads(
            (ROOT / "results" / key / "manifest.json").read_text(encoding="utf-8")
        )
        v = vtkdata(key)
        w = vtkdata(key + "wall")
        a = lambda field: vtk_to_numpy(v.GetCellData().GetArray(field))
        U = a("U")
        p = a("p")
        check(a("Cp"), 2 * p / m["U"] ** 2)
        check(a("Pa"), 1.225 * p)
        check(a("speed"), np.linalg.norm(U, axis=1))
        check(a("MachProxy"), a("speed") / 340)
        alpha = np.radians(m["angle"])
        check(a("streamwise"), U[:, 0] * np.cos(alpha) + U[:, 1] * np.sin(alpha), 1e-8)
        check(a("normal"), -U[:, 0] * np.sin(alpha) + U[:, 1] * np.cos(alpha), 1e-8)
        check(a("nutRatio"), a("nut") * m["Re"] / m["U"])
        surf = table(key + "/surface.csv")
        check(vtk_to_numpy(w.GetPoints().GetData())[:, :2], surf[["x", "y"]].values)
        for field in ["Cf", "tauPa", "Cp", "yPlus"]:
            check(vtk_to_numpy(w.GetPointData().GetArray(field)), surf[field])
        if source:
            d = source / "cases" / key
            for name in ["p", "U", "k", "omega", "nut"]:
                check(a(name), native(d / str(m["end"]) / name))
            g = np.load(d / "grid.npz")
            x, b = g["X"], g["Y"]
            vtx, cells, c, _ = read(key)
            block = lambda v: (
                (v[1:, 1:] + v[1:, :-1] + v[:-1, 1:] + v[:-1, :-1]) / 4
            ).ravel()
            check(c, np.c_[np.tile(block(x), 2), np.r_[block(b), -block(b)]])
            # Independent spanwise curl via the local coordinate Jacobian.
            curl = []
            for sign, vel in zip([1, -1], np.split(native(d / str(m["end"]) / "U"), 2)):
                jac = np.stack(
                    [
                        np.stack(
                            np.gradient(
                                sign**idx
                                * block(coord).reshape(x.shape[0] - 1, x.shape[1] - 1)
                            ),
                            axis=-1,
                        )
                        for idx, coord in enumerate((x, b))
                    ],
                    axis=-2,
                )
                dv = np.stack(
                    [
                        np.stack(
                            np.gradient(u.reshape(x.shape[0] - 1, x.shape[1] - 1)),
                            axis=-1,
                        )
                        for u in vel[:, :2].T
                    ],
                    axis=-2,
                )
                grad = dv @ np.linalg.inv(jac)
                curl.extend((grad[:, :, 1, 0] - grad[:, :, 0, 1]).ravel())
            check(a("vorticity"), curl, 2e-9)
    states = list((ROOT / "paraview").glob("*.pvsm"))
    assert len(states) == 23
    for f in states:
        names = [
            el.get("value")
            for el in ET.parse(f).iter("Element")
            if el.get("value", "").endswith(".vtk")
        ]
        assert names and all(
            (ROOT / "work/paraview" / name).is_file() for name in names
        )
    print("Field pairs 5, states", len(states))
    if source:
        body = (ROOT / "reports/NACA0012_Phase_II.html").read_text(encoding="utf-8")
        pngs = {
            hashlib.sha256(f.read_bytes()).digest()
            for f in (source / "reports").glob("*.png")
        }
        embedded = re.findall('src="data:image/png;base64,([^"]+)"', body)
        assert len(embedded) == 23 and all(
            hashlib.sha256(base64.b64decode(z)).digest() in pngs for z in embedded
        )
        print("Report figures", len(embedded))


if __name__ == "__main__":
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else None)

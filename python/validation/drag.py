"""Integrate reference pressure and write the pressure projection diagnostic to drag_attribution.csv."""
import json
from metrics import *
from geometry.naca0012_geometry import y
from audit import axes


def pressure_parts(a, alpha, nodes=None):
    ile = a[:, 0].argmin()
    out = []
    for sign, branch in [(1, a[ile:]), (-1, a[: ile + 1][::-1])]:
        x, cp = branch.T
        if nodes is None:
            mid = (x[:-1] + x[1:]) / 2
            q = (cp[1:] + cp[:-1]) / 2
        else:
            x = nodes
            mid = (x[:-1] + x[1:]) / 2
            q = np.interp(mid, branch[:, 0], branch[:, 1])
        force = np.c_[np.diff(y(x)), -sign * np.diff(x)] * q[:, None]
        out.append(force.sum(0) @ axes(alpha))
    return np.sum(out, axis=0)


def compare():
    z = pd.read_csv("results/forces.csv").set_index("case")
    refs = np.loadtxt(base / "n0012clcd_cfl3d_sst.dat", skiprows=6)
    values = []
    for key, r in z[z.Re == 6e6].iterrows():
        i = [0, 10, 15].index(r.alpha)
        cp = zones("n0012cp_cfl3d_sst.dat")[i]
        full = pressure_parts(cp, r.alpha)
        n = int(json.load(open(f"cases/{key}/case.json"))["n"])
        nodes = np.load(f"cases/{key}/grid.npz")["X"][0, : n + 1]
        mapped = pressure_parts(cp, r.alpha, nodes)
        values.append(
            dict(
                case=key,
                passed=r.passed,
                Cdp=r.Cdp,
                Cdv=r.Cdv,
                CFL3D_Cdp_integral=full[0],
                CFL3D_remainder=refs[i, 2] - full[0],
                CFL3D_Cdp_on_faces=mapped[0],
                sampling_shift=mapped[0] - full[0],
                pressure_gap=r.Cdp - full[0],
                remainder_gap=r.Cdv - (refs[i, 2] - full[0]),
                total_gap=r.Cd - refs[i, 2],
            )
        )
    pd.DataFrame(values).to_csv("results/drag_attribution.csv", index=False)


if __name__ == "__main__":
    compare()

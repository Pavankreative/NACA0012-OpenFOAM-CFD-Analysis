"""Export field arrays and wall curves to legacy VTK and Matplotlib plots."""
from extract_turbulence_data import fields
from pathlib import Path
import numpy as np, pandas as pd, json
from scipy.interpolate import LinearNDInterpolator
from geometry.naca0012_geometry import y
import matplotlib.pyplot as plt


def export(name):
    d = Path("cases") / name
    c = json.load(open(d / "case.json"))
    g = np.load(d / "grid.npz")
    f = d / str(c["end"])
    A = fields(f, c)
    X, Y = g["X"], g["Y"]

    def center(q):
        return (q[1:, 1:] + q[1:, :-1] + q[:-1, 1:] + q[:-1, :-1]) / 4

    x, b = center(X), center(Y)
    grad = lambda v: np.gradient(v, axis=(0, 1))
    xs, xt = grad(x)
    ys, yt = grad(b)
    vort = []
    for sign, u in zip([1, -1], np.split(A["U"], 2)):
        us, ut = grad(u[:, 0].reshape(x.shape))
        vs, vt = grad(u[:, 1].reshape(x.shape))
        vort.append(
            (
                (vs * yt - vt * ys + sign * (us * xt - ut * xs)) / (xs * yt - xt * ys)
            ).ravel()
        )
    ang = np.radians(c["angle"])
    A.update(
        vorticity=np.concatenate(vort),
        streamwise=A["U"] @ np.array([np.cos(ang), np.sin(ang), 0]),
        normal=A["U"] @ np.array([-np.sin(ang), np.cos(ang), 0]),
        MachProxy=A["speed"] / 340,
    )
    # Planar quads preserve cell ordering and the airfoil cutout.
    nodes = {}
    cells = []
    for sign in [1, -1]:
        ids = np.array(
            [
                [nodes.setdefault((a, sign * b), len(nodes)) for a, b in zip(xs, ys)]
                for xs, ys in zip(X, Y)
            ]
        )
        cells.extend(
            np.stack(
                [ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], axis=-1
            ).reshape(-1, 4)[:, ::sign]
        )

    def start(out, nodes):
        out.write(
            "# vtk DataFile Version 3.0\n"
            + name
            + " OpenFOAM\nASCII\nDATASET POLYDATA\nPOINTS %d double\n" % len(nodes)
        )
        np.savetxt(out, np.c_[list(nodes), np.zeros(len(nodes))], fmt="%.12g")

    def arrays(out, a):
        for key, val in a.items():
            out.write(
                (
                    "VECTORS U double\n"
                    if key == "U"
                    else "SCALARS " + key + " double\nLOOKUP_TABLE default\n"
                )
            )
            np.savetxt(out, val, fmt="%.10g")

    with open("paraview/" + name + ".vtk", "w") as out:
        start(out, nodes)
        out.write("POLYGONS %d %d\n" % (len(cells), 5 * len(cells)))
        np.savetxt(out, cells, fmt="4 %d %d %d %d")
        out.write("CELL_DATA %d\n" % len(cells))
        arrays(out, A)
    s = pd.read_csv("results/" + name + "/surface.csv")
    with open("paraview/" + name + "wall.vtk", "w") as out:
        start(out, s[["x", "y"]].values)
        n = len(s) // 2
        out.write(f"LINES 2 {2*n+2}\n")
        for j in [0, n]:
            out.write(str(n) + " " + " ".join(map(str, range(j, j + n))) + "\n")
        out.write("POINT_DATA %d\n" % len(s))
        arrays(out, {k: s[k] for k in ["Cp", "Cf", "tauPa", "yPlus"]})
    keys = [
        "Pa",
        "Cp",
        "speed",
        "streamwise",
        "normal",
        "MachProxy",
        "vorticity",
        "k",
        "omega",
        "nutRatio",
        "nut",
    ]
    pts = np.c_[np.tile(x.ravel(), 2), np.r_[b.ravel(), -b.ravel()]]
    near = (pts[:, 0] > -0.5) & (pts[:, 0] < 2.3) & (abs(pts[:, 1]) < 0.8)
    vals = np.column_stack([A[k] for k in keys] + [A["U"][:, :2]])
    I = LinearNDInterpolator(pts[near], vals[near])
    Xp, Yp = np.meshgrid(np.linspace(-0.18, 1.65, 720), np.linspace(-0.38, 0.45, 330))
    Z = I(Xp, Yp)
    Z[(Xp >= 0) & (Xp <= 1) & (abs(Yp) <= y(Xp.clip(0, 1)))] = np.nan

    def draw(key, z, style=""):
        fig, ax = plt.subplots(figsize=(10, 4.8), layout="constrained")
        if key in ["omega", "nutRatio"]:
            z = np.log10(z.clip(1e-5))
            key = "log10 " + key
        lo, hi = np.nanpercentile(z, [0.2, 99.8])
        if key == "vorticity":
            lo, hi = -180, 180
        p = ax.pcolormesh(
            Xp,
            Yp,
            z,
            cmap="RdBu_r" if lo < 0 else "viridis",
            vmin=lo,
            vmax=hi,
            shading="auto",
            rasterized=True,
        )
        if style == "streamlines":
            ax.streamplot(
                Xp,
                Yp,
                Z[:, :, -2],
                Z[:, :, -1],
                density=1.4,
                color="white",
                linewidth=0.65,
                arrowsize=0.75,
            )
        if style == "vectors":
            t = np.s_[::15, ::15]
            ax.quiver(
                Xp[t],
                Yp[t],
                Z[:, :, -2][t],
                Z[:, :, -1][t],
                color="white",
                width=0.0016,
            )
        ax.set(
            aspect="equal",
            xlabel="x / c",
            ylabel="y / c",
            title=f'{name}  |  {style or key}   •   endpoint {c["end"]}',
        )
        fig.colorbar(p, ax=ax, shrink=0.78, label=key)
        fig.savefig(f"reports/{name}_{style or key}.png", dpi=155)
        plt.close()

    for i, key in enumerate(keys):
        draw(key, Z[:, :, i])
    for style in ["streamlines", "vectors"]:
        draw("speed", Z[:, :, 2], style)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        export(name)

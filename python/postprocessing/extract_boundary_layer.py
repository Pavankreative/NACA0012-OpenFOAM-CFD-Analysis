"""Interpolate velocity along normals and integrate boundary-layer profiles."""
import numpy as np, pandas as pd
from scipy.interpolate import LinearNDInterpolator
from scipy.integrate import trapezoid
from geometry.naca0012_geometry import y


def profiles(A, g, c):
    frames = []
    summary = []
    for side, sign in enumerate([1, -1]):

        def centres(key):
            z = g[key]
            return ((z[1:, 1:] + z[1:, :-1] + z[:-1, 1:] + z[:-1, :-1]) / 4).ravel()

        x = centres("X")
        b = centres("Y") * sign
        mask = (b * sign < 0.2) & (x < 1.2) & (x > 0)
        F = LinearNDInterpolator(
            np.c_[x[mask], b[mask]],
            np.c_[A["U"][:, :2], A["k"], A["omega"], A["nutRatio"]].reshape(2, -1, 5)[
                side, mask
            ],
        )
        for p in [0.2, 0.5, 0.8, 0.95]:
            slope = sign * (y(p + 1e-5) - y(p - 1e-5)) / 2e-5
            t = np.array([1, slope]) / np.hypot(1, slope)
            z = np.geomspace(c["h"], 0.06, 160)
            data = F(
                np.array([p, sign * y(p)]) + z[:, None] * sign * np.array([-t[1], t[0]])
            )
            u = data[:, :2] @ t
            lab = ["upper", "lower"][side]
            frames.append(
                pd.DataFrame(
                    dict(
                        side=lab,
                        x=p,
                        z=z,
                        ut=u,
                        un=data[:, :2] @ (sign * np.array([-t[1], t[0]])),
                        nut=data[:, 4] * c["U"] / c["Re"],
                        k=data[:, 2],
                        omega=data[:, 3],
                        nutRatio=data[:, 4],
                    )
                )
            )
            if not np.isfinite(u).all() or min(u) < 0 or np.ptp(u[-8:]) > 0.03 * u[-1]:
                continue
            ue = u.max()
            i = np.argmax(u >= 0.99 * ue)
            if i >= len(z) - 5:
                continue
            r = np.r_[0, u[: i + 1] / ue]
            h = np.r_[0, z[: i + 1]]
            ds = trapezoid(1 - r, h)
            th = trapezoid(r * (1 - r), h)
            summary.append(
                dict(
                    side=lab,
                    x=p,
                    Ue=ue,
                    d99=z[i],
                    displacement=ds,
                    momentum=th,
                    H=ds / th,
                )
            )
    return pd.concat(frames), summary

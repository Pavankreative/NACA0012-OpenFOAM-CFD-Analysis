"""Assemble surface coordinates, pressure coefficients and force components."""
import pandas as pd, numpy as np
from extract_skin_friction import friction


def surface(g, f, c, A):
    n = c["n"]
    m = n + c["k"]
    j = c["j"]
    v = np.array([g["X"][0, : n + 1], g["Y"][0, : n + 1]]).T
    e = np.vstack([np.diff(v, axis=0), np.diff(v, axis=0) * [1, -1]])
    mid = (v[1:] + v[:-1]) / 2
    xy = np.vstack([mid, mid * [1, -1]])
    L = np.linalg.norm(e, axis=1)
    stress, cf, yp = friction(f, e / L[:, None], c["U"])
    cp = A["Cp"].reshape(2, j, m)[:, 0, :n].ravel()
    normal = np.c_[-e[:, 1], e[:, 0]] * np.repeat([1, -1], n)[:, None]
    force = -cp[:, None] * normal + 2 * stress * L[:, None] / c["U"] ** 2
    a = np.deg2rad(c["angle"])
    x, y = np.cos(a), np.sin(a)
    cd, cl = force.sum(axis=0) @ np.array([[x, -y], [y, x]])
    cm = np.sum(xy[:, 1] * force[:, 0] - (xy[:, 0] - 0.25) * force[:, 1])
    return pd.DataFrame(
        dict(
            side=np.repeat(["upper", "lower"], n),
            x=xy[:, 0],
            y=xy[:, 1],
            Cp=cp,
            Cf=cf,
            tauPa=0.5 * 1.225 * c["U"] ** 2 * cf,
            yPlus=yp,
        )
    ), np.array([cd, cl, cm])

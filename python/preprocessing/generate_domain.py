"""Map surface, wall-normal and downstream coordinates to the upper C-grid."""
import numpy as np
from geometry.naca0012_geometry import y
from scipy.optimize import brentq


def law(count, first, length):
    # Same continuous exponential mapping for every resolution. first is a derivative estimate.
    a = brentq(lambda a: np.expm1(a) / a - length / (first * count), 0.0001, 30)
    return length * np.expm1(a * np.arange(count + 1) / count) / np.expm1(a)


def domain(n, j, k, R, h):
    u = np.arange(n + 1) / n
    x = 0.95 * np.sin(np.pi * u / 2) ** 2 + 0.05 * u**2
    t = np.pi / 2 * (1 - np.sqrt(x)) ** 3 + 0.32 * np.sqrt(x) * (1 - x)
    w = law(k, 0.10 / n, R)[1:]
    s = law(j, h, R)[:, None]
    scale = 0.22 + 0.78 * np.sin(np.pi * u)
    z = s * (1 - (1 - scale) * np.exp(-s / 0.05))
    X = np.c_[x - z * np.sin(t), 1 + w + 0.32 * s * w / (1 + w)]
    Y = np.c_[y(x) + z * np.cos(t), z[:, [-1]] + 0.32 * w * (1 - np.exp(-s / 0.04))]
    Y[:, 0] = 0
    Y[0, n] = 0
    return X, Y, s[2, 0] / s[1, 0] - 1

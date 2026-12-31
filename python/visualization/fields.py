"""Read the archived planar VTK cell arrays and integrate steady streamline paths."""

from pathlib import Path
import sys
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from scipy.interpolate import LinearNDInterpolator

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from geometry.naca0012_geometry import y, points


def read(case):
    reader = vtk.vtkPolyDataReader()
    reader.SetFileName(str(ROOT / "work/paraview" / f"{case}.vtk"))
    reader.ReadAllScalarsOn()
    reader.ReadAllVectorsOn()
    reader.Update()
    data = reader.GetOutput()
    xy = vtk_to_numpy(data.GetPoints().GetData())[:, :2]
    cells = vtk_to_numpy(data.GetPolys().GetConnectivityArray()).reshape(-1, 4)
    c = xy[cells].mean(axis=1)
    f = {
        k: vtk_to_numpy(data.GetCellData().GetArray(k)).copy()
        for k in ("U", "Pa", "speed", "Cp", "streamwise")
    }
    assert np.allclose(f["speed"], np.linalg.norm(f["U"], axis=1))
    return xy, cells, c, f


def paths():
    cache = ROOT / "work/stream.npy"
    if cache.exists():
        return np.load(cache)
    _, _, c, f = read("A4")
    u = LinearNDInterpolator(c, f["U"][:, :2])
    start = np.linspace(-0.54, 0.42, 42)
    p = np.column_stack([np.full_like(start, -0.85), start])
    h = 0.004

    def unit(v):
        d = u(v)
        return h * d / np.linalg.norm(d, axis=1)[:, None]

    a = [p]
    for i in range(780):
        k = unit(p)
        l = unit(p + k / 2)
        m = unit(p + l / 2)
        n = unit(p + m)
        p = p + (k + 2 * l + 2 * m + n) / 6
        a.append(p)
    a = np.stack(a, axis=1)
    x, b = a.transpose(2, 0, 1)
    keep = np.isfinite(a).all(axis=(1, 2)) & ~(
        (x >= 0) & (x <= 1) & (abs(b) < y(x.clip(0, 1)) + 0.001)
    ).any(axis=1)
    a = a[keep]
    np.save(cache, a)
    return a


if __name__ == "__main__":
    print(paths().shape)
    for name in ["A4", "B15"]:
        *_, f = read(name)
        print(name, [(k, v.min(), v.max()) for k, v in f.items()])

from naca0012_geometry import *
from scipy.optimize import minimize_scalar

a = points()
m = minimize_scalar(lambda x: -2 * y(x), bounds=(0, 1), method="bounded")
assert (
    abs(y(1)) < 1e-11
    and y(0) == 0
    and np.all(a[:, 1] == -a[:, 2])
    and np.all(np.diff(a[:, 0]) > 0)
)
assert abs(-m.fun - 0.11897208) < 1e-7 and abs(m.x - 0.297) < 0.001
print(m.x, -m.fun, a[:, 1].max() * 2, y(1), (0.6 * 0.2969) ** 2 / 2 / 1.008930411365)
ref = np.loadtxt(
    "reference_data/original/n0012points_superbig_clust_fix.dat", skiprows=4
)
err = abs(y(ref[:, 0]) - abs(ref[:, 1]))
print(
    "TMR rows, maximum ordinate error, reference thickness:",
    len(err),
    max(err),
    np.ptp(ref[:, 1]),
)
assert err.max() < 1e-8

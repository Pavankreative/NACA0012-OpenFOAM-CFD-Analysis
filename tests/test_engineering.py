import unittest, tempfile, os, json
from pathlib import Path
import numpy as np
from geometry.naca0012_geometry import y, points
from audit import axes, split, gate
from generate_openfoam_cases import setup
from extract_skin_friction import friction
from extract_turbulence_data import read, fields
from metrics import scores
from process import meshinfo


class Checks(unittest.TestCase):
    def test_order(self):
        a = points(2001, 2)
        self.assertTrue((np.diff(a[:, 0]) > 0).all())
        self.assertEqual(a[-1, 0], 2)

    def test_te(self):
        self.assertLess(abs(y(1)), 1e-12)

    def test_thickness(self):
        a = points(4001)
        self.assertAlmostEqual(2 * max(a[:, 1]), 0.11897208, 6)

    def test_symmetry(self):
        np.testing.assert_array_equal(points()[:, 1], -points()[:, 2])

    def test_axis(self):
        for a in [-4, 0, 4, 15]:
            t = np.radians(a)
            np.testing.assert_allclose(
                np.array([np.cos(t), np.sin(t)]) @ axes(a), [1, 0], atol=1e-13
            )
            np.testing.assert_allclose(
                np.array([-np.sin(t), np.cos(t)]) @ axes(a), [0, 1], atol=1e-13
            )

    def test_q_and_area(self):
        self.assertAlmostEqual(0.5 * 1.225 * 30**2 * 0.01, 5.5125)
        self.assertAlmostEqual(0.5 * 1.225 * 51**2, 1593.1125)

    def test_case(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as loc:
            try:
                os.chdir(loc)
                d = setup("unit", -4, n=24, j=30, k=16, h=1e-4, end=3)
                self.assertIn("noSlip", (d / "0/U").read_text())
                self.assertIn("Aref 0.01", (d / "system/controlDict").read_text())
                self.assertEqual(np.load(d / "grid.npz")["X"].shape, (31, 41))
            finally:
                os.chdir(cwd)

    def test_metrics(self):
        s = scores([-1, 1, 0])
        self.assertAlmostEqual(s["bias"], 0)
        self.assertAlmostEqual(s["RMSE"], np.sqrt(2 / 3))

    def test_missing(self):
        with self.assertRaises(FileNotFoundError):
            read(Path("missing-output"))

    def test_loads(self):
        d = Path("cases/pilot")
        c = json.load(open(d / "case.json"))
        r = split(d, c)
        _, q = gate(d, c)
        for k in ["Cl", "Cd", "Cm"]:
            self.assertAlmostEqual(r[k + "p"] + r[k + "v"], q[k].iloc[-1], 10)

    def test_pressure(self):
        d = Path("cases/pilot")
        c = json.load(open(d / "case.json"))
        a = fields(d / "30", c)
        np.testing.assert_allclose(a["Cp"], a["Pa"] / 551.25)

    def test_shear(self):
        f = Path("cases/pilot/30")
        t = np.tile([1, 0], (144, 1))
        stress, cf, yp = friction(f, t, 30)
        np.testing.assert_allclose(cf, -read(f / "wallShearStress", "foil")[:, 0] / 450)
        self.assertTrue((yp > 0).all())

    def test_metadata(self):
        d = Path("cases/pilot")
        c = json.load(open(d / "case.json"))
        m = meshinfo(d, c, np.load(d / "grid.npz"))
        self.assertEqual(m["cells"], 13608)
        self.assertLess(m["angleMax"], 70)

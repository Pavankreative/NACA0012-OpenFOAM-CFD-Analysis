"""Reconstruct pressure and shear from native mesh owners and fields, then compare coefficients and convergence gates."""
import json, re, sys
import numpy as np, pandas as pd
from pathlib import Path
from monitor_residuals import residuals
from monitor_forces import forces
from extract_turbulence_data import read


def axes(angle):
    x, y = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    return np.array([[x, -y], [y, x]])


def numbers(s):
    return np.fromstring(s.replace("(", " ").replace(")", " "), sep=" ")


def split(d, c):
    m = d / "constant/polyMesh"
    n, start = map(
        int,
        re.search(
            r"foil\s*\{.*?nFaces (\d+); startFace (\d+)", (m / "boundary").read_text()
        ).groups(),
    )

    def lines(key):
        return (m / key).read_text().splitlines()[4:-1]

    pts = numbers(" ".join(lines("points"))).reshape(-1, 3)
    idx = np.array([numbers(a[1:]) for a in lines("faces")[start : start + n]], int)
    own = np.array(lines("owner")[start : start + n], int)
    a = pts[idx]
    mid = a.mean(1)
    sf = np.cross(a[:, 1] - a[:, 0], a[:, 3] - a[:, 0])
    assert abs(sf.sum(0)).max() < 1e-10
    f = d / str(c["end"])
    p = read(f / "p")[own]
    tau = read(f / "wallShearStress", "foil")
    norm = 0.5 * c["U"] ** 2 * 0.01
    result = {}
    for tag, F in [
        ("p", sf * p[:, None]),
        ("v", -tau * np.linalg.norm(sf, axis=1)[:, None]),
    ]:
        F /= norm
        result["Cd" + tag], result["Cl" + tag] = F.sum(0)[:2] @ axes(c["angle"])
        result["Cm" + tag] = -np.cross(mid - [0.25, 0, 0.005], F)[:, 2].sum()
        result["Cd" + tag + "aft"] = (
            F[mid[:, 0] > 0.9, :2].sum(0) @ axes(c["angle"])[:, 0]
        )
    return result


def gate(d, c):
    q = residuals(d).merge(forces(d), on="step")
    assert np.array_equal(q.step, np.arange(1, c["end"] + 1))
    w = q.tail(100)
    f = d / str(c["end"]) / "phi"
    flux = np.r_[read(f, "far"), read(f, "exit")]
    err = abs(flux.sum()) / -flux[flux < 0].sum()
    return (
        bool(
            w[["Ux", "Uy", "p"] + (["nuTilda"] if "nuTilda" in w else ["omega", "k"])]
            .max()
            .max()
            < 1e-4
            and w["global"].abs().max() < 1e-7
            and err < 1e-6
            and all(
                np.ptp(w[["Cd", "Cl", "Cm"]].values, axis=0) < [0.0001, 0.001, 0.0003]
            )
        ),
        q,
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows = []
    for r in pd.read_csv(root / "results/coefficients.csv").itertuples():
        d = root / "cases" / r.name
        c = json.load(open(d / "case.json"))
        passed, q = gate(d, c)
        assert passed == r.passed
        parts = split(d, c)
        t = (d / "system/controlDict").read_text()
        assert (
            "Aref 0.01;" in t
            and "lRef 1;" in t
            and "Mesh OK." in (d / "check.log").read_text()
        )
        assert float(re.search("magUInf (.*?);", t)[1]) == c["U"]
        for i, key in enumerate(["dragDir", "liftDir"]):
            assert np.allclose(
                numbers(re.search(key + " (.*?);", t)[1])[:2], axes(r.angle)[:, i]
            )
        e = max(
            abs(parts[k + "p"] + parts[k + "v"] - getattr(r, k))
            for k in ["Cl", "Cd", "Cm"]
        )
        assert e < 1e-8
        rows.append(dict(name=r.name, angle=r.angle, passed=passed, error=e, **parts))
    pd.DataFrame(rows).to_csv("audit/original_components.csv", index=False)
    print(
        len(rows),
        max(q["error"] for q in rows),
        [q["name"] for q in rows if not q["passed"]],
    )

"""Derive case coefficients and profiles from a steady endpoint using the earlier per-case extractor."""
from monitor_residuals import residuals
from monitor_forces import forces
from extract_surface_pressure import surface
from extract_skin_friction import crossings
from extract_boundary_layer import profiles
from extract_turbulence_data import fields, read
from pathlib import Path
import pandas as pd, numpy as np, json


def compute(d):
    c = json.load(open(d / "case.json"))
    g = np.load(d / "grid.npz")
    f = d / str(c["end"])
    A = fields(f, c)
    s, integral = surface(g, f, c, A)
    dest = Path("results") / d.name
    dest.mkdir(exist_ok=True)
    s.to_csv(dest / "surface.csv", index=False)
    events = sum([crossings(q) for _, q in s.groupby("side")], [])
    prof, layers = profiles(A, g, c)
    prof.to_csv(dest / "profiles.csv", index=False)
    z = residuals(d).merge(forces(d), on="step")
    assert len(z) == c["end"] and z.step.iloc[-1] == c["end"]
    z.to_csv(dest / "history.csv", index=False)
    flux = np.r_[read(f / "phi", "far"), read(f / "phi", "exit")]
    imbalance = abs(flux.sum()) / (-flux[flux < 0].sum())
    w = z.tail(100)
    res = w[["Ux", "Uy", "p", "k", "omega"]].max().max()
    ranges = w[["Cd", "Cl", "Cm"]].max() - w[["Cd", "Cl", "Cm"]].min()
    glob = w["global"].abs().max()
    ok = (
        all(ranges < [1e-4, 0.001, 0.0003])
        and res < 1e-4
        and glob < 1e-7
        and imbalance < 1e-6
    )
    final = z.iloc[-1][["Cd", "Cl", "Cm"]]
    delta = np.abs(final - integral)
    return (
        dict(
            **c,
            passed=ok,
            **final.to_dict(),
            LD=final.Cl / final.Cd,
            res=res,
            globalMax=glob,
            fluxError=imbalance,
            rangeCd=ranges.Cd,
            rangeCl=ranges.Cl,
            rangeCm=ranges.Cm,
            yMean=s.yPlus.mean(),
            yMax=s.yPlus.max(),
            fractionBelow1=(s.yPlus <= 1).mean(),
            auditCd=delta.Cd,
            auditCl=delta.Cl,
            auditCm=delta.Cm,
        ),
        events,
        layers,
    )


if __name__ == "__main__":
    rows = []
    events = []
    layers = []
    for d in sorted(Path("cases").iterdir()):
        if not (d / "case.json").exists() or d.name in ["pilot", "test"]:
            continue
        if not (d / str(json.load(open(d / "case.json"))["end"]) / "yPlus").exists():
            continue
        if not (d / "solve.log").read_text().strip().endswith("End"):
            continue
        cache = Path("results") / d.name / "summary.json"
        if (
            __import__("os").getenv("CACHE")
            and cache.exists()
            and cache.stat().st_mtime > (d / "solve.log").stat().st_mtime
        ):
            r, e, l = json.load(open(cache))
        else:
            r, e, l = compute(d)
            cache.write_text(json.dumps([r, e, l], default=lambda x: x.item()))
        rows.append(r)
        events.extend(dict(case=d.name, **q) for q in e)
        layers.extend(dict(case=d.name, **q) for q in l)
        print(
            d.name,
            r["passed"],
            *[
                f"{r[key]:.3g}"
                for key in [
                    "res",
                    "globalMax",
                    "fluxError",
                    "rangeCl",
                    "auditCd",
                    "auditCl",
                    "auditCm",
                ]
            ],
            flush=True,
        )
    for label, table in zip(
        ["coefficients", "crossings", "layers"], [rows, events, layers]
    ):
        pd.DataFrame(table).to_csv("results/" + label + ".csv", index=False)

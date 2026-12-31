"""Match conditions, interpolate reference series and write errors, uncertainty and grid tables."""
from validation_metrics import zones, base
from pathlib import Path
import pandas as pd, numpy as np, os


def scores(errors):
    v = np.array(errors)
    return dict(
        count=len(v),
        MAE=np.abs(v).mean(),
        RMSE=np.sqrt((v * v).mean()),
        bias=v.mean(),
        maxAbs=np.abs(v).max(),
    )


def data(case, kind="surface"):
    return pd.read_csv(f"results/{case}/{kind}.csv")


def reference():
    z = pd.read_csv("results/forces.csv").set_index("case")
    origin = Path(os.environ["P"])
    old = pd.read_csv(origin / "results/coefficients.csv").set_index("name")
    orig = pd.read_csv("audit/original_components.csv").set_index("name")
    rows = []
    stats = []
    point = []
    unc = []
    diffs = []
    for key, row in z.iterrows():
        parent = row.parent
        if row.regime != "steady":
            continue
        d = dict(case=key, parent=parent, passed=row.passed)
        for k in ["Cd", "Cl", "Cm", "Cdp", "Cdv", "yMax"]:
            d[k] = row[k] - (orig if k in ["Cdp", "Cdv"] else old).loc[parent, k]
        diffs.append(d)
        for k in ["Cd", "Cl", "Cm"]:
            unc.append(
                dict(
                    case=key,
                    source="iteration",
                    measure=k,
                    value=row["range" + k],
                    meaning="last 100 peak to peak",
                )
            )
        if row.Re != 6e6:
            continue
        i = [0, 10, 15].index(row.alpha)
        for label, ref in zip(
            ["80", "120", "180", "SSTm", "SA"],
            zones("CLCD_Ladson_expdata.dat")
            + [
                np.loadtxt(base / "n0012clcd_cfl3d_sst.dat", skiprows=6),
                np.loadtxt(base / "n0012clcd_cfl3d_sa.dat", skiprows=4),
            ],
        ):
            for col, k in enumerate(["Cl", "Cd"], 1):
                assert min(ref[:, 0]) <= row.alpha <= max(ref[:, 0])
                tgt = np.interp(row.alpha, ref[:, 0], ref[:, col])
                e = row[k] - tgt
                rows.append(
                    dict(
                        case=key,
                        passed=row.passed,
                        angle=row.alpha,
                        source=label,
                        kind=(
                            "experimental interpolation"
                            if label.isdigit()
                            else "published computation"
                        ),
                        quantity=k,
                        value=row[k],
                        target=tgt,
                        error=e,
                        relativePct=(
                            100 * e / tgt
                            if not (k == "Cl" and row.alpha == 0)
                            else np.nan
                        ),
                        priorPct=(
                            100 * (old.loc[parent, k] - tgt) / tgt
                            if not (k == "Cl" and row.alpha == 0)
                            else np.nan
                        ),
                    )
                )
        cp = zones("n0012cp_cfl3d_sst.dat")[i]
        idx = cp[:, 0].argmin()
        for side, k, a in [
            ("upper", "Cp", cp[idx:]),
            ("lower", "Cp", cp[: idx + 1]),
            ("upper", "Cf", zones("n0012cf_cfl3d_sst.dat")[i]),
        ]:
            q = data(key)
            q = q[q.side == side]
            x, y = a.T
            m = (x >= min(q.x)) & (x <= max(q.x))
            sim = np.interp(x[m], q.x, q[k])
            e = sim - y[m]
            meta = dict(
                case=key, source="CFL3D SSTm", quantity=k, side=side, passed=row.passed
            )
            stats.append(dict(**meta, **scores(e)))
            point.append(
                pd.DataFrame(dict(**meta, x=x[m], target=y[m], simulation=sim, error=e))
            )
    for i, name in enumerate(["G0", "G10"]):
        q = pd.read_csv(origin / f"results/{name}/surface.csv").query("side=='upper'")
        x, y = zones("CP_Gregory_expdata.dat")[i].T
        m = (x >= min(q.x)) & (x <= max(q.x))
        sim = np.interp(x[m], q.x, q.Cp)
        e = sim - y[m]
        meta = dict(
            case="I_" + name,
            source="Gregory digitized",
            quantity="Cp",
            side="upper",
            passed=True,
        )
        stats.append(dict(**meta, **scores(e)))
        point.append(
            pd.DataFrame(dict(**meta, x=x[m], target=y[m], simulation=sim, error=e))
        )
    r = pd.DataFrame(rows)
    for (label, k), q in r[r.passed & r.case.isin(["D0", "D10", "D15"])].groupby(
        ["source", "quantity"]
    ):
        stats.append(
            dict(
                case="D passing only",
                source=label,
                quantity=k,
                passed=True,
                **scores(q.error),
            )
        )
    for (label, k), q in r[r.passed & r.case.isin(["B0", "B10", "B15"])].groupby(
        ["source", "quantity"]
    ):
        stats.append(
            dict(
                case="B passing only",
                source=label,
                quantity=k,
                passed=True,
                **scores(q.error),
            )
        )
    for (name, k), q in r[r.source.isin(["80", "120", "180"])].groupby(
        ["case", "quantity"]
    ):
        unc.append(
            dict(
                case=name,
                source="experimental condition",
                measure=k,
                value=np.ptp(q.target),
                meaning="range across grit choices, not measurement uncertainty",
            )
        )
    for first, second, why in [
        ("A4", "fine", "discretization"),
        ("A4", "wide", "domain"),
        ("A4", "SAr", "model"),
        ("A4", "scheme", "convection"),
        ("A4", "wall", "wall spacing"),
        ("A4", "bc", "far velocity"),
        ("B10", "K10", "k wall treatment"),
        ("B10", "D10", "domain"),
        ("B0", "D0", "domain"),
        ("B15", "D15", "domain"),
    ]:
        if second not in z.index:
            continue
        for v in ["Cl", "Cd", "Cm", "Cdp", "Cdv"]:
            unc.append(
                dict(
                    case=second,
                    source=why,
                    measure=v,
                    value=z.loc[second, v] - z.loc[first, v],
                    meaning="signed difference from "
                    + first
                    + "; gates "
                    + str(z.loc[[first, second], "passed"].all()),
                )
            )
    for k, v in [("rho", 1), ("U", 1), ("mu", -1)]:
        unc.append(
            dict(
                case="A",
                source="input",
                measure=k,
                value=v,
                meaning="d ln Re / d ln input, no assumed distribution",
            )
        )
    for name, table in [
        ("experimental_comparison", r),
        ("validation_metrics", pd.DataFrame(stats)),
        ("uncertainty_analysis", pd.DataFrame(unc)),
        ("pointwise", pd.concat(point)),
        ("changes", pd.DataFrame(diffs)),
    ]:
        table.to_csv("results/" + name + ".csv", index=False)


def grid():
    z = pd.read_csv("results/forces.csv").set_index("case")
    cases = ["coarse", "A4", "fine"]
    r = 4 / 3
    out = []
    for k in (
        ["Cl", "Cd", "Cm"]
        + ["Cp" + str(x) for x in [0.01, 0.1, 0.5, 0.9, 0.98]]
        + ["separation"]
    ):
        if k == "separation":
            out.append(dict(quantity=k, reason="no common persistent aft crossing"))
            continue
        if k.startswith("Cp"):
            vals = []
            for name in cases:
                q = data(name).query('side=="upper"')
                vals.append(np.interp(float(k[2:]), q.x, q.Cp))
        else:
            vals = z.loc[cases, k].values
        d1, d2 = np.diff(vals)
        p = np.log(abs(d1 / d2)) / np.log(r) if d1 * d2 > 0 else np.nan
        reason = (
            "oscillatory or flat"
            if not np.isfinite(p)
            else (
                "increments fail to shrink"
                if p <= 0
                else "three levels alone do not confirm asymptotic regime"
            )
        )
        if not z.loc[cases, "passed"].all():
            reason = "iteration gate failed"
        if k.startswith("Cp"):
            reason += "; pointwise iterative error not bounded"
        else:
            a, b, c = z.loc[cases, "range" + k]
            if abs(d1) < a + b or abs(d2) < b + c:
                reason += "; changes comparable to iteration window"
        out.append(
            dict(
                quantity=k,
                coarse=vals[0],
                medium=vals[1],
                fine=vals[2],
                r=r,
                change1=d1,
                change2=d2,
                observedOrder=p,
                GCI_pct=np.nan,
                reason=reason,
            )
        )
    pd.DataFrame(out).to_csv("results/gci_results.csv", index=False)


if __name__ == "__main__":
    reference()
    grid()

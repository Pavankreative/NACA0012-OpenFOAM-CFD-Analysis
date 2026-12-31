"""Parse experimental zones and calculate the earlier comparison measures."""
import numpy as np, pandas as pd, re, io
from pathlib import Path

base = Path("reference_data/original")


def zones(file):
    return [
        np.loadtxt(io.StringIO(t))
        for t in re.split(r"zone[^\n]*\n", (base / file).read_text())[1:]
    ]


def compare():
    table = pd.read_csv("results/coefficients.csv").set_index("name")
    lad = zones("CLCD_Ladson_expdata.dat")[0]
    cfl = np.loadtxt(base / "n0012clcd_cfl3d_sst.dat", skiprows=6)
    errors = []
    stats = []
    data = []
    for name, row in table.iterrows():
        if name[0] not in "CVGWM":
            continue
        i = [0, 10, 15].index(row.angle)
        s = pd.read_csv("results/" + name + "/surface.csv")
        if name.startswith("G"):
            sets = [("Gregory", "Cp", "upper", zones("CP_Gregory_expdata.dat")[i])]
        else:
            for label, ref in [("Ladson80", lad), ("CFL3D", cfl)]:
                for k, key in enumerate(["Cl", "Cd"], 1):
                    value = np.interp(row.angle, ref[:, 0], ref[:, k])
                    delta = row[key] - value
                    errors.append(
                        dict(
                            case=name,
                            passed=row.passed,
                            reference=label,
                            quantity=key,
                            CFD=row[key],
                            target=value,
                            error=delta,
                            relative_pct=(
                                100 * delta / value
                                if abs(value) > 0.001
                                and (key != "Cl" or row.angle != 0)
                                else np.nan
                            ),
                        )
                    )
            cp = zones("n0012cp_cfl3d_sst.dat")[i]
            ix = np.argmin(cp[:, 0])
            sets = [
                ("CFL3D", "Cp", "upper", cp[ix:]),
                ("CFL3D", "Cp", "lower", cp[: ix + 1]),
                ("CFL3D", "Cf", "upper", zones("n0012cf_cfl3d_sst.dat")[i]),
            ]
        for label, key, side, ref in sets:
            q = s[s.side == side]
            x, r = ref.T
            valid = (x >= q.x.min()) & (x <= q.x.max())
            x = x[valid]
            r = r[valid]
            sim = np.interp(x, q.x, q[key])
            e = sim - r
            meta = dict(
                case=name, passed=row.passed, source=label, side=side, quantity=key
            )
            stats.append(
                dict(
                    **meta,
                    count=len(x),
                    excluded=len(valid) - len(x),
                    MAE=np.abs(e).mean(),
                    RMSE=np.sqrt(np.mean(e**2)),
                    maximum=np.abs(e).max()
                )
            )
            data.append(pd.DataFrame(dict(**meta, x=x, target=r, CFD=sim, error=e)))
    errs = pd.DataFrame(errors)
    errs.to_csv("results/force_comparison.csv", index=False)
    pd.DataFrame(stats).to_csv("results/surface_metrics.csv", index=False)
    pd.concat(data).to_csv("results/point_comparison.csv", index=False)
    agg = []
    for (ref, key, level), q in errs[errs.passed].groupby(
        ["reference", "quantity", errs.case.str[0]]
    ):
        e = q.error.to_numpy()
        agg.append(
            dict(
                source=ref,
                quantity=key,
                mesh=level,
                n=len(q),
                RMSE=np.sqrt(np.mean(e**2)),
                MAE=np.mean(abs(e)),
                maximum=max(abs(e)),
            )
        )
    pd.DataFrame(agg).to_csv("results/force_metrics.csv", index=False)


if __name__ == "__main__":
    compare()

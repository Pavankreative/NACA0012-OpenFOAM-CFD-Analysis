"""Check orders on adjacent grid triples and write GCI eligibility and reasons."""
from metrics import *
from scipy.optimize import brentq


def prior_order(y):
    a, b, c = y
    if (a - b) * (b - c) <= 0:
        return np.nan

    def fun(p):
        return ((72 / 56) ** p - 1) / (1 - (72 / 96) ** p) - (a - b) / (b - c)

    try:
        return brentq(fun, 0.001, 20)
    except ValueError:
        return np.nan


def screen():
    z = load = pd.read_csv("results/forces.csv").set_index("case")
    t = pd.read_csv("results/gci_results.csv")
    for ix, row in t.iterrows():
        k = row.quantity
        if k == "separation":
            continue
        if k.startswith("Cp"):
            q = data("extra").query('side=="upper"')
            x = np.interp(float(k[2:]), q.x, q.Cp)
        else:
            x = z.loc["extra", k]
        p = prior_order([x, row.coarse, row.medium])
        q = row.observedOrder
        t.loc[ix, "extra"] = x
        t.loc[ix, "previousOrder"] = p
        if not z.loc[["extra", "coarse", "A4", "fine"], "passed"].all():
            t.loc[ix, "reason"] = "iteration gate failed"
            continue
        if not np.isfinite(p) or not np.isfinite(q) or min(p, q) <= 0:
            t.loc[ix, "reason"] = "no positive common order on adjacent triples"
            continue
        if abs(p - q) > 0.5 or max(p, q) > 2.5:
            t.loc[ix, "reason"] = (
                "order varies >0.5 or exceeds 2.5 for nominal second-order scheme"
            )
            continue
        if k.startswith("Cp"):
            t.loc[ix, "reason"] = "iteration error at tap unavailable"
            continue
        values = z.loc[["extra", "coarse", "A4", "fine"], k].values
        drift = z.loc[["extra", "coarse", "A4", "fine"], "range" + k].values
        if any(abs(np.diff(values)) <= drift[1:] + drift[:-1]):
            t.loc[ix, "reason"] = "iteration windows too large"
            continue
        correction = row.change2 / (row.r**q - 1)
        t.loc[ix, "Richardson"] = row.fine + correction
        t.loc[ix, "GCI_pct"] = 125 * abs(correction / row.fine)
        t.loc[ix, "reason"] = "screen passed, conditional fine estimate"
    t.to_csv("results/gci_results.csv", index=False)


if __name__ == "__main__":
    screen()

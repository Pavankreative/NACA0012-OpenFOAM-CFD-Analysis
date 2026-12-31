"""Make presentation plates from the unchanged force, mesh and history tables."""

from create_cfd_animation import *

sys.path.insert(0, str(ROOT / "python/preprocessing"))
from generate_domain import domain

q = pd.read_csv(ROOT / "results/forces.csv").set_index("case")


def grid(k):
    c = json.loads((ROOT / "results" / k / "manifest.json").read_text())
    return domain(*(c[i] for i in ("n", "j", "k", "R", "h")))[:2]


def pair(title, no, note):
    fig = page(no, title, note)
    return fig, [fig.add_axes([x, 0.185, 0.38, 0.51]) for x in [0.095, 0.58]]


def style(a, title, xlabel, ylabel):
    a.grid(color="#668396", alpha=0.23)
    a.set_title(title, fontsize=18, color=ice, pad=15)
    a.set(xlabel=xlabel, ylabel=ylabel)
    a.tick_params(labelsize=12)
    a.set_axisbelow(True)


def footer(f, s):
    f.text(0.055, 0.04, s, fontsize=12, color=grey)


def gridplot(a, x, y, stride):
    for sign in [1, -1]:
        a.plot(x[::stride].T, y[::stride].T * sign, color="#56bacc", lw=0.48)
        a.plot(x[:, ::stride], y[:, ::stride] * sign, color="#56bacc", lw=0.48)
    section(a)


def meshes():
    fig, ax = pair(
        "Domain extent and C-grid topology",
        "GRID   /   01",
        "B10   +   D10     /     10°",
    )
    for k, col in [("D10", amber), ("B10", cyan)]:
        x, y = grid(k)
        for sign in [1, -1]:
            ax[0].plot(x[-1], y[-1] * sign, color=col, label=k if sign == 1 else None)
            ax[0].plot(x[:, -1], y[:, -1] * sign, color=col)
    ax[0].set_aspect("equal")
    ax[0].scatter([0], [0], s=18, color=ice)
    ax[0].legend(fontsize=10, loc="upper left")
    gridplot(ax[1], x, y, 3)
    ax[1].set(xlim=(-0.25, 1.55), ylim=(-0.68, 0.68), aspect="equal")
    for a, label in zip(ax, ["Outer boundaries", "B10   /   near field"]):
        style(a, label, "x / c", "y / c")
    footer(
        fig,
        "Nominal and expanded domains     /     Near-field view shows every third grid line",
    )
    save(fig, "domain")
    fig, ax = pair(
        "Clustering at the nose and tail", "GRID   /   02", "A4     /     24,192 CELLS"
    )
    for i, a in enumerate(ax):
        x, y = grid("A4")
        gridplot(a, x, y, 1)
        a.set(xlim=(i - 0.05, i + 0.05), ylim=(-0.0375, 0.0375), aspect="equal")
        style(a, ["Leading edge", "Trailing edge"][i], "x / c", "y / c")
    footer(
        fig,
        "Engineering Reynolds number     /     One cell across the span     /     Equal scales on both axes",
    )
    save(fig, "detail")


def results():
    f = page(
        "COEFFICIENTS   /   01",
        "Aerodynamic response to incidence",
        "A SERIES     /     Re 2.054M",
    )
    a = q.loc[["A0", "A4", "A10", "A15"]]
    for i, (key, label, col) in enumerate(
        [
            ("Cl", "Lift   /   $C_L$", cyan),
            ("Cd", "Drag   /   $C_D$", amber),
            ("Cm", "Moment   /   $C_M$", blue),
        ]
    ):
        ax = f.add_axes([0.083 + 0.324 * i, 0.19, 0.235, 0.50])
        ax.plot(a.alpha, a[key], "-o", color=col, ms=8)
        ax.set_xticks(a.alpha)
        style(ax, label, "Incidence  [°]", "")
        ax.set_ylim(min(0, min(a[key])) - 0.08 * max(a[key]), max(a[key]) * 1.1)
    footer(
        f,
        "Four steady SST cases     /     Lines join calculated points     /     Moment about quarter chord",
    )
    save(f, "response")
    f, ax = pair(
        "Drag relative to the tripped tunnel series",
        "VALIDATION   /   02",
        "Re 6.0M     /     80 GRIT",
    )
    s = (
        pd.read_csv(ROOT / "results/experimental_comparison.csv", dtype={"source": str})
        .query("source=='80' and quantity=='Cd'")
        .set_index("case")
    )
    b = s.loc[["B0", "B10", "B15"]]
    d = s.loc[["D0", "D10", "D15"]]
    for label, t, v, col, mark in [
        ("Tunnel", b, "target", ice, "X"),
        ("Revised", b, "value", blue, "s"),
        ("Expanded", d, "value", cyan, "o"),
    ]:
        ax[0].plot(t.angle, t[v], "-" + mark, color=col, label=label, ms=7)
    ax[0].set_xticks([0, 10, 15])
    ax[0].legend(fontsize=11)
    style(ax[0], "Total drag", "Incidence  [°]", "$C_D$")
    for j, (lab, val, col) in enumerate(
        [
            ("Original", b.priorPct, amber),
            ("Revised", b.relativePct, blue),
            ("Expanded", d.relativePct, cyan),
        ]
    ):
        ax[1].bar(
            np.arange(3) + (j - 1) * 0.245, val, width=0.225, color=col, label=lab
        )
    ax[1].set_xticks(range(3), ["0", "10", "15"])
    ax[1].axhline(0, color=grey, lw=0.7)
    ax[1].legend(fontsize=11, loc="upper left")
    style(ax[1], "Signed drag error", "Incidence  [°]", "Difference  [%]")
    footer(
        f,
        "Ladson, NASA TM 4074     /     Linear interpolation in incidence     /     Smooth-wall CFD",
    )
    save(f, "experiment")
    f, ax = pair(
        "What changed with the larger domain?",
        "FORCES   /   03",
        "15°     /     Re 6.0M",
    )
    u = q.loc[["B15", "D15"]]
    for j, (key, label, col) in enumerate(
        [("Cdp", "Pressure", cyan), ("Cdv", "Viscous", amber)]
    ):
        ax[0].bar(
            u.index,
            u[key],
            bottom=0 if j == 0 else u.Cdp,
            width=0.51,
            color=col,
            label=label,
        )
    ax[0].set_ylim(0, 0.031)
    ax[0].legend(ncol=2, fontsize=12, loc="upper center")
    style(ax[0], "Drag contributions", "Case", "$C_D$")
    dif = (
        u.iloc[1][["Cdp", "Cdv"]].astype(float)
        - u.iloc[0][["Cdp", "Cdv"]].astype(float)
    ) * 1e4
    ax[1].barh([0, 1], dif, height=0.36, color=[cyan, amber])
    ax[1].set(yticks=[], ylim=(-0.6, 1.6), xlim=(-15, 0))
    for j, n in enumerate(["Pressure", "Viscous"]):
        ax[1].text(
            -14.5, j + 0.28, f"{n}     {dif.iloc[j]:+.2f}", fontsize=14, color=ice
        )
    style(ax[1], "D15 minus B15", "Change in drag counts  (10⁻⁴)", "")
    footer(
        f,
        "The outer scale, wake count and stretching changed together. The bars describe computed forces.",
    )
    save(f, "decomposition")
    f, ax = pair(
        "Iteration history and grid response",
        "VERIFICATION   /   04",
        "04°     /     SST",
    )
    h = pd.read_csv(ROOT / "results/A4/history.csv")
    for name, col in [("Ux", cyan), ("Uy", blue), ("p", amber)]:
        ax[0].semilogy(h.step, h[name], color=col, label=name, lw=1.5)
    ax[0].legend(ncol=3, fontsize=12)
    style(ax[0], "A4 residuals", "Iteration", "Initial residual")
    keys = ["extra", "coarse", "A4", "fine"]
    m = pd.read_csv(ROOT / "results/mesh.csv").set_index("case").loc[keys]
    ax[1].plot(m.cells / 1000, q.loc[keys].Cd * 10000, "o-", color=amber)
    style(
        ax[1],
        "Four-grid drag sequence",
        "Cell count  [thousands]",
        "Drag counts  (10⁻⁴)",
    )
    footer(
        f,
        "The two finest increments fail to shrink. No reliable grid convergence index follows from this sequence.",
    )
    save(f, "verification")
    f, ax = pair(
        "Upper-surface model sensitivity",
        "CLOSURES   /   05",
        "04°     /     Re 2.054M",
    )
    for k, col, label in [("A4", cyan, "SST"), ("SAr", amber, "SA relaxed")]:
        s = pd.read_csv(ROOT / f"results/{k}/surface.csv").query("side=='upper'")
        for a, key in zip(ax, ["Cp", "Cf"]):
            a.plot(s.x, s[key], color=col, label=label)
    ax[0].invert_yaxis()
    for a, title, y in zip(
        ax, ["Pressure coefficient", "Skin friction"], ["$C_p$", "$C_f$"]
    ):
        style(a, title, "x / c", y)
        a.legend(fontsize=12)
    footer(
        f,
        "A4 and SAr passed the steady checks. The comparison also includes changes in wall treatment.",
    )
    save(f, "closures")


if __name__ == "__main__":
    meshes()
    results()

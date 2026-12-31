"""Plot coefficients, surface profiles, grid detail, validation and histories from results and Phase I tables."""
from metrics import *
import matplotlib.pyplot as plt
from pathlib import Path

plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "font.size": 10,
        "axes.grid": True,
        "grid.alpha": 0.2,
        "axes.titleweight": "bold",
        "axes.titlecolor": "#133551",
        "axes.prop_cycle": plt.cycler(
            color=["#0a757b", "#c14e21", "#4157a0", "#855884", "#777128", "#222222"]
        ),
    }
)


def panel(n=2, m=2):
    return plt.subplots(n, m, figsize=(11, 3.45 * n), layout="constrained")


def save(fig, label):
    fig.savefig("reports/" + label + ".png", dpi=155)
    plt.close(fig)


z = pd.read_csv("results/forces.csv").set_index("case")
P = Path(os.environ["P"])
o = pd.read_csv(P / "results/coefficients.csv").set_index("name")
part = pd.read_csv("audit/original_components.csv").set_index("name")
f, ax = panel(2, 3)
for a, k in zip(ax.flat, ["Cl", "Cd", "Cm", "LD", "Cdp", "Cdv"]):
    b = o[o.index.str.startswith("B")].sort_values("angle")
    a.plot(
        b.angle,
        b[k] if k in b else part.loc[b.index, k],
        "-o",
        ms=3,
        label="I • original",
    )
    for keys, marker in [(["A0", "A4", "A10", "A15"], "D")]:
        t = z.loc[keys]
        a.scatter(t.alpha, t[k], marker=marker, label="II • rerun", s=24, c="#c14e21")
    a.set(title=k, xlabel="Incidence (°)")
ax.flat[0].legend(frameon=False)
save(f, "polar")
f, ax = panel(1, 2)
for a, k in zip(ax, ["Cl", "Cd"]):
    for label, style, names in [
        ("I • previous", "s--", ["V0", "V10", "M15"]),
        ("II • revised", "D-", ["B0", "B10", "B15"]),
        ("II • expanded", "^-", ["D0", "D10", "D15"]),
    ]:
        q = (o if label.startswith("I ") else z).loc[names]
        a.plot([0, 10, 15], q[k], style, label=label)
    r = zones("CLCD_Ladson_expdata.dat")[0]
    a.scatter(r[:14, 0], r[:14, 1 if k == "Cl" else 2], s=15, label="Ladson • 80 grit")
    a.set(title=k + "   /   Re = 6 million", xlabel="Incidence (°)")
    a.legend(frameon=False)
save(f, "experiment")
f, ax = panel()
for a, k in zip(ax.flat, ["Cdp", "Cdv", "Cd", "Cl"]):
    q = z.loc[["A4", "wall", "scheme", "SAr", "bc", "wide", "fine"]]
    a.bar(q.index, q[k], color=["#0b686e" if v else "#a4471b" for v in q.passed])
    a.set_title(k + "   /   4°")
save(f, "controls")
for label, keys in [
    ("wall", ["A0", "A4", "A10", "A15"]),
    ("tunnel", ["B0", "B10", "B15"]),
    ("models", ["A4", "SAr", "wall", "scheme"]),
    ("domain", ["B10", "K10", "D10"]),
]:
    f, ax = panel(3, 2)
    for key in keys:
        q = data(key)
        for j, side in enumerate(["upper", "lower"]):
            r = q[q.side == side]
            for i, field in enumerate(["Cp", "Cf", "yPlus"]):
                a = ax[i, j]
                a.plot(r.x, r[field], label=key, lw=1.2)
                a.set(title=side + "   /   " + field, xlabel="x / c")
    for a in ax[0]:
        a.invert_yaxis()
    for a in ax[2]:
        a.axhline(1, color="gray", ls=":")
    ax[0, 0].legend(frameon=False)
    save(f, label)
f, ax = panel()
for key in ["A4", "SAr", "A15", "B15"]:
    w = data(key, "wake")
    for a, (x, t) in zip(ax.flat, w.groupby("x")):
        a.plot(t.u, t.y, label=key)
        a.set(title=f"x/c = {x:g}", xlabel="Streamwise velocity / U∞", ylabel="y/c")
ax.flat[0].legend(frameon=False)
save(f, "wake")
f, ax = panel(2, 3)
for a, k in zip(ax.flat, ["ut", "un", "k", "omega", "nutRatio", "nut"]):
    for x, t in data("A4", "profiles").query("side=='upper'").groupby("x"):
        a.plot(t[k], t.z * 1000, label=f"{x:g}")
    a.set(title=k, ylabel="Wall distance (mm)", ylim=(0, 30))
    if k == "omega":
        a.set_xscale("log")
ax.flat[0].legend(frameon=False, title="x / c")
save(f, "profiles")
f, ax = panel(2, 3)
plt.close(f)
f, ax = panel(2, 4)
for j, name in enumerate(["extra", "coarse", "A4", "fine"]):
    q = np.load("cases/" + name + "/grid.npz")
    for a, loc in zip(ax[:, j], [0, 1]):
        x = q["X"]
        y = q["Y"]
        for sign in [-1, 1]:
            a.plot(x, y * sign, color="#134a61", lw=0.32)
            a.plot(x.T, y.T * sign, color="#134a61", lw=0.32)
        a.set(
            xlim=(loc - 0.025, loc + 0.025),
            ylim=(-0.024, 0.024),
            aspect="equal",
            title=name + "   /   " + ("nose" if not loc else "tail"),
        )
save(f, "grids")
f, ax = panel()
q = (
    pd.read_csv("results/mesh.csv")
    .set_index("case")
    .loc[["extra", "coarse", "A4", "fine"]]
)
for a, k in zip(ax.flat, ["AR", "angleMax", "skew", "minH"]):
    a.bar(q.index, q[k])
    a.set_title(k)
save(f, "quality")
f, ax = panel()
for key in ["A4", "A15", "B10", "B15"]:
    q = data(key, "history")
    for a, k in zip(ax.flat, ["Cl", "Cd", "p", "global"]):
        if k in ["p", "global"]:
            a.semilogy(q.step, abs(q[k]), lw=0.75, label=key)
        else:
            a.plot(q.step.iloc[100:], q[k].iloc[100:], label=key)
        a.set(title=k, xlabel="SIMPLE iteration")
ax.flat[0].legend(frameon=False)
save(f, "history")
f, ax = panel()
for key in ["T10", "T5"]:
    q = data(key, "startup")
    for a, k in zip(ax.flat, ["Cl", "Cd", "Cm", "Co"]):
        a.plot(1000 * q.step, q[k], label=key, lw=0.8)
        a.set(title=k, xlabel="Startup time (ms)")
ax.flat[0].legend(frameon=False)
save(f, "startup")
f, ax = panel(1, 2)
for a, key in zip(ax, ["I_G0", "I_G10"]):
    q = pd.read_csv("results/pointwise.csv")
    q = q[q.case == key]
    a.scatter(
        q.x,
        q.target,
        facecolors="none",
        edgecolors="#a04e21",
        label="Gregory digitized",
    )
    a.plot(q.x, q.simulation, label="I • interpolated")
    a.invert_yaxis()
    a.legend(frameon=False)
    a.set(title=key + " upper Cp", xlabel="x / c")
save(f, "gregory")

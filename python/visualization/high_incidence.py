"""Full-range B15 plots. Color individual cells and integrate normalized velocity paths."""

from create_cfd_animation import *
from scipy.interpolate import LinearNDInterpolator

xy, cells, center, data = read("B15")
n = json.loads((ROOT / "results/B15/manifest.json").read_text())["n"]
wall = xy[np.r_[cells[:n, 0], cells[n - 1, 1]]]


def lines():
    # Exclude trajectories near the wall and stop before the local speed vanishes.
    u = LinearNDInterpolator(center, data["U"][:, :2])

    def step(p):
        v = u(p)
        return 0.002 * v / np.maximum(0.01, np.linalg.norm(v, axis=1)[:, None])

    start = np.linspace(-0.65, 0.33, 64)
    p = np.c_[start * 0 - 0.42, start]
    seq = [p]
    for i in range(1300):
        k = step(p)
        l = step(p + k / 2)
        m = step(p + l / 2)
        q = step(p + m)
        p = p + (k + 2 * l + 2 * m + q) / 6
        seq.append(p)
    for line in np.stack(seq, axis=1):
        x, z = line.T
        near = (x >= 0) & (x <= 1) & (abs(z) <= np.interp(x, *wall.T) + 0.001)
        bad = (
            near
            | ~np.isfinite(line).all(axis=1)
            | (np.linalg.norm(u(line), axis=1) < 0.05)
        )
        i = np.flatnonzero(bad)
        yield line[: i[0] if len(i) else None]


def plot(name, title, kind):
    pressure = kind == "Pa"
    f = page("STEADY   •   RANS", title, "B15     /     15°     /     51 m/s")
    a = f.add_axes([0.079, 0.204, 0.86, 0.568])
    a.set(
        xlim=(-0.17, 1.62),
        ylim=(-0.32, 0.43),
        xlabel="x / c",
        ylabel="y / c",
        aspect="equal",
    )
    cmap = mc.LinearSegmentedColormap.from_list(
        "field",
        ["#14243c", "#225990", "#1aa0ba", "#96e6e9", "#f6fbef", "#f1b061", "#c55927"],
    )
    if pressure:
        norm = mc.TwoSlopeNorm(vmin=-17000, vcenter=0, vmax=1800)
        ticks = [-17000, -10000, -5000, 0, 600, 1200, 1800]
    else:
        norm = mc.Normalize(0, 175)
        ticks = np.arange(0, 176, 25)
    v = data[kind]
    assert min(v) >= norm.vmin and max(v) <= norm.vmax
    coll = PolyCollection(
        xy[cells], array=v, cmap=cmap, norm=norm, antialiased=False, edgecolors="none"
    )
    a.add_collection(coll)
    if name == "streamlines":
        for line in lines():
            a.plot(*line.T, color="white", lw=0.7, alpha=0.82)
    a.fill_between(
        wall[:, 0],
        -wall[:, 1],
        wall[:, 1],
        facecolor=navy,
        edgecolor=ice,
        lw=0.6,
        zorder=5,
    )
    bar = f.colorbar(
        coll,
        cax=f.add_axes([0.08, 0.067, 0.51, 0.022]),
        orientation="horizontal",
        ticks=ticks,
    )
    bar.ax.tick_params(labelsize=11)
    unit = "Pa" if pressure else "m/s"
    f.text(
        0.65,
        0.078,
        ("Gauge pressure" if pressure else "Velocity magnitude") + "   [" + unit + "]",
        fontsize=14,
    )
    f.text(
        0.65,
        0.038,
        f"Cell range    {v.min():.6g}   to   {v.max():.3f}",
        fontsize=12,
        color=grey,
    )
    f.savefig(assets / "figures" / (name + ".png"), dpi=240)
    plt.close(f)


if __name__ == "__main__":
    plot("velocity_magnitude", "Velocity magnitude", "speed")
    plot("pressure_distribution", "Gauge pressure   /   split scale at zero", "Pa")
    plot("streamlines", "Steady streamlines over local speed", "speed")

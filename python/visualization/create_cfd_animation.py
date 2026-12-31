"""Render static cell fields and steady-state visual reveals. No temporal interpolation."""

from fields import *
from PIL import Image, ImageDraw
from matplotlib import pyplot as plt, colors as mc, font_manager as fm
from matplotlib.collections import PolyCollection
import pandas as pd
import json
from functools import lru_cache

assets = ROOT / "assets"
dest = assets / "showcase"
anim = assets / "animations"
navy = "#071423"
panel = "#0b1f32"
ice = "#eef6fd"
grey = "#abc3d6"
cyan = "#45def2"
amber = "#ffb45c"
blue = "#89aafa"
font = Path(
    "/usr/share/fonts/truetype/artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf"
)
head = (
    fm.FontProperties(fname=font) if font.exists() else fm.FontProperties(weight="bold")
)
plt.rcParams.update(
    {
        "font.size": 14,
        "axes.facecolor": panel,
        "figure.facecolor": navy,
        "text.color": ice,
        "axes.labelcolor": grey,
        "xtick.color": grey,
        "ytick.color": grey,
        "axes.edgecolor": "#355069",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 12,
        "lines.linewidth": 2.4,
        "axes.formatter.useoffset": False,
    }
)


def page(no, title, note):
    f = plt.figure(figsize=(16, 9), dpi=100)
    f.text(
        0.054,
        0.923,
        f"NACA 0012    /    {no}     +     OPENFOAM   v1912",
        color=cyan,
        family="monospace",
        fontsize=12,
    )
    f.text(0.054, 0.837, title, fontproperties=head, fontsize=32)
    f.text(0.95, 0.922, note, ha="right", family="monospace", color=grey, fontsize=12)
    return f


def save(f, key):
    f.savefig(dest / (key + ".png"), dpi=240)
    plt.close(f)


def preview(key):
    with Image.open(dest / (key + ".png")) as im:
        return im.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)


def gif(key, frames, delay):
    frames = [
        i.quantize(
            colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        )
        for i in frames
    ]
    frames[0].save(
        anim / (key + ".gif"),
        save_all=True,
        append_images=frames[1:],
        duration=delay,
        loop=0,
        optimize=True,
        disposal=1,
    )


def reveal(key, rect):
    full = preview(key)
    box = (
        int(rect[0] * 960) + 2,
        int((1 - rect[1] - rect[3]) * 540) + 2,
        int((rect[0] + rect[2]) * 960) - 1,
        int((1 - rect[1]) * 540) - 1,
    )
    fade = full.copy()
    fade.paste(Image.new("RGB", (box[2] - box[0], box[3] - box[1]), navy), box)
    # A shared palette keeps stationary pixels identical between frames.
    pal = full.quantize(215)
    pal.putpalette(pal.getpalette()[:645] + [250, 250, 250])
    base = full.quantize(palette=pal, dither=0)
    dark = fade.quantize(palette=pal, dither=0)
    seq = []
    for i in range(33):
        x = int(box[0] + (box[2] - box[0]) * (0.58 + 0.42 * np.cos(i * np.pi / 32)))
        im = base.copy()
        if x < box[2]:
            im.paste(dark.crop((x, box[1], box[2], box[3])), (x, box[1]))
        if i != 0:
            ImageDraw.Draw(im).line((x, box[1], x, box[3]), fill=215, width=2)
        seq.append(im)
    frames = seq + seq[-2:0:-1]
    frames[0].save(
        anim / (key + ".gif"),
        save_all=True,
        append_images=frames[1:],
        duration=[1500] + [50] * 31 + [130] + [60] * 31,
        loop=0,
        disposal=1,
        optimize=False,
    )


def section(ax):
    x, y, z = points().T
    ax.fill_between(x, z, y, facecolor=navy, edgecolor=ice, linewidth=0.8, zorder=4)


@lru_cache(None)
def field_data(case):
    return read(case)


def field(key, title, var, case, lo, hi, label, xx, yy):
    xy, cells, c, f = field_data(case)
    meta = (
        "A4     /     04°     /     30 m/s"
        if case == "A4"
        else "B15     /     15°     /     51 m/s"
    )
    fig = page("STEADY   •   RANS", title, meta)
    ax = fig.add_axes([0.075, 0.207, 0.875, 0.585])
    ax.set(xlim=xx, ylim=yy, aspect="equal", xlabel="x / c", ylabel="y / c")
    cmap = mc.LinearSegmentedColormap.from_list(
        "wind",
        ["#10213f", "#21497a", "#17789d", "#31c4d8", "#d5f4ee", "#ffb15b", "#b95134"],
    )
    polys = xy[cells]
    if var == "streamwise":
        valid = (
            (polys[:, :, 0].max(1) > xx[0])
            & (polys[:, :, 0].min(1) < xx[1])
            & (polys[:, :, 1].max(1) > yy[0])
            & (polys[:, :, 1].min(1) < yy[1])
        )
        assert f[var][valid].min() >= lo and f[var][valid].max() <= hi, (
            f[var][valid].min(),
            f[var][valid].max(),
        )
    assert var == "streamwise" or (lo <= min(f[var]) and hi >= max(f[var]))
    mesh = PolyCollection(
        polys,
        array=f[var],
        cmap=cmap,
        norm=mc.Normalize(lo, hi),
        antialiased=False,
        edgecolors="none",
    )
    ax.add_collection(mesh)
    section(ax)
    fig.canvas.draw()
    rect = ax.get_position().bounds
    bar = fig.colorbar(
        mesh,
        cax=fig.add_axes([0.075, 0.064, 0.51, 0.022]),
        orientation="horizontal",
        ticks=np.linspace(lo, hi, 6),
    )
    bar.ax.tick_params(labelsize=12)
    fig.text(0.62, 0.066, label, fontsize=14, color=ice)
    save(fig, key)
    reveal(key, rect)


def trace():
    f = page(
        "STEADY   •   RANS",
        "Streamlines from the velocity field",
        "A4     /     04°     /     30 m/s",
    )
    a = f.add_axes([0.073, 0.16, 0.88, 0.62])
    a.set(
        xlim=(-0.28, 1.32),
        ylim=(-0.31, 0.31),
        aspect="equal",
        xlabel="x / c",
        ylabel="y / c",
    )
    curves = paths()
    for xy in curves:
        a.plot(*xy.T, color="#368fa8", lw=1.2)
    section(a)
    f.text(
        0.073,
        0.035,
        "Steady field     /     Highlight motion indicates direction only",
        color=grey,
        fontsize=13,
    )
    f.canvas.draw()
    pts = a.transData.transform(curves.reshape(-1, 2)).reshape(curves.shape) * 0.60
    pts[:, :, 1] = 540 - pts[:, :, 1]
    rect = a.get_position().bounds
    save(f, "streamlines")
    img = preview("streamlines")
    frames = []
    for i in range(48):
        pic = img.copy()
        d = ImageDraw.Draw(pic)
        for j, p in enumerate(pts):
            for pos in range((j * 67 + 4 * i) % 192, len(p), 192):
                for e, col in enumerate(["#4aa1ae", cyan, ice]):
                    l = pos - 23 + e * 8
                    if l < 0:
                        continue
                    part = p[l : l + 9]
                    if (
                        len(part) > 1
                        and (part[:, 0] > rect[0] * 960 + 1).all()
                        and (part[:, 0] < (rect[0] + rect[2]) * 960 - 1).all()
                        and (part[:, 1] > (1 - rect[1] - rect[3]) * 540 + 1).all()
                        and (part[:, 1] < (1 - rect[1]) * 540 - 1).all()
                    ):
                        d.line(list(map(tuple, part)), fill=col, width=1)
        frames.append(pic)
    gif("streamlines", frames, 60)


def cp():
    panels = []
    for j, k in enumerate(["B0", "B10", "B15"]):
        t = pd.read_csv(ROOT / "results" / k / "surface.csv")
        f = page(
            "SURFACE   •   SST",
            "Surface pressure coefficient",
            f"{k}     /     {k[1:]}°     /     Re 6.0M",
        )
        a = f.add_axes([0.105, 0.17, 0.835, 0.58])
        a.set(xlim=(0, 1), ylim=(1.5, -11), xlabel="x / c", ylabel="$C_p$")
        a.grid(color="#395064", alpha=0.45)
        for side, col, ls in zip(["upper", "lower"], [cyan, amber], ["-", "--"]):
            u = t[t.side == side]
            a.plot(u.x, u.Cp, ls, color=col, label=side.capitalize() + " surface")
        a.legend(loc="upper right")
        f.text(
            0.108,
            0.805,
            "Nominal domain    /    51 m/s    /    Inverted pressure axis",
            color=grey,
            fontsize=12,
        )
        f.text(
            0.11,
            0.035,
            "Separate steady solutions     •     Common scale",
            color=grey,
            fontsize=13,
        )
        save(f, "cp_" + k)
        panels.append(preview("cp_" + k))
    gif("angle_of_attack_comparison", panels, 1900)
    reveal("cp_B15", (0.105, 0.17, 0.835, 0.58))


if __name__ == "__main__":
    field(
        "velocity",
        "Velocity magnitude",
        "speed",
        "A4",
        0,
        50,
        "Speed   [m/s]",
        (-0.24, 1.26),
        (-0.29, 0.29),
    )
    field(
        "pressure",
        "Static pressure relative to the outlet",
        "Pa",
        "A4",
        -800,
        600,
        "Gauge pressure   [Pa]",
        (-0.24, 1.26),
        (-0.29, 0.29),
    )
    field(
        "wake",
        "Streamwise velocity in the wake",
        "streamwise",
        "B15",
        -10,
        90,
        "Wind-axis velocity   [m/s]",
        (0.72, 2.92),
        (-0.24, 0.595),
    )
    trace()
    cp()

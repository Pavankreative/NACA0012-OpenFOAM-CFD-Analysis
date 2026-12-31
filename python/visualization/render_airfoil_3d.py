"""Rotate the one-cell A4 section and show its steady Cp field in the midplane."""

from fields import *
from ctypes import CDLL, c_void_p, c_int
from PIL import Image, ImageDraw, ImageFont
import subprocess
from functools import lru_cache
import json

build = ROOT / "work"
out = ROOT / "assets/animations"
subprocess.run(
    [
        "g++",
        "-std=c++17",
        "-O3",
        "-shared",
        "-fPIC",
        str(Path(__file__).with_name("section.cpp")),
        "-o",
        str(build / "section.so"),
    ],
    check=True,
)
fn = CDLL(str(build / "section.so")).paint
fn.argtypes = [c_int, c_int, c_void_p, c_void_p, c_void_p, c_int]
fn.restype = None
xy, cell, center, field = read("A4")
meta = json.loads((ROOT / "results/A4/manifest.json").read_text())
n = meta["n"]
# VTK projects the one-cell extrusion onto z=0. Recover span from the case.
ctl = (ROOT / "openfoam/baseline/A4/system/controlDict").read_text()
span = float(ctl.split("Aref ")[1].split(";")[0]) / float(
    ctl.split("lRef ")[1].split(";")[0]
)
assert span == 0.01
wall = xy[np.r_[cell[:n, 0], cell[n - 1, 1]]]
np.testing.assert_allclose(wall[:, 1], y(wall[:, 0]), atol=1e-10)
curves = paths()
stops = [-1.5, -1, -0.5, 0, 0.5, 1.1]
rgb = np.array(
    [
        [128, 243, 248],
        [17, 178, 207],
        [14, 91, 138],
        [6, 20, 39],
        [137, 82, 49],
        [255, 190, 82],
    ]
)


def color(q):
    return (
        np.stack([np.interp(q, stops, k) for k in rgb.T], axis=-1)
        .round()
        .astype("uint8")
    )


assert min(field["Cp"]) >= stops[0] and max(field["Cp"]) <= stops[-1]
colors = color(field["Cp"])


@lru_cache(None)
def font(s, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", s)


def frame(w, t):
    h = w * 9 // 16
    r = w / 1600
    # Two orthonormal screen basis vectors. Positive z recedes away from viewer.
    m = 0.5 + 0.5 * np.cos(2 * np.pi * t)
    a = 0.65 * m
    b = 0.42 * m
    sa, ca, sb, cb = np.sin(a), np.cos(a), np.sin(b), np.cos(b)
    scale = w * (0.676 + 0.106 * m)

    def project(p, z=0):
        x, y0 = p.T
        return np.column_stack(
            (
                w * 0.502 + scale * (ca * (x - 0.5) + sa * z),
                h * 0.503 - scale * (cb * y0 - sa * sb * (x - 0.5) + ca * sb * z),
            )
        )

    pix = np.zeros((h, w, 3), dtype=np.uint8)
    quads = np.ascontiguousarray(project(xy)[cell])
    fn(w, h, pix.ctypes.data, quads.ctypes.data, colors.ctypes.data, len(cell))
    im = Image.fromarray(pix)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(curves):
        pts = list(map(tuple, project(line)))
        d.line(pts, fill=(81, 150, 173), width=max(1, round(r * 0.9)))
        for k in range(-1, 5):
            end = int((i * 61 + 208 * t) % 208) + k * 208
            for j, c in enumerate(["#6cb1c8", "#a3e1ef", "#f3ffff"]):
                idx = end + j * 8
                if idx >= 0:
                    d.line(pts[idx : idx + 9], fill=c, width=max(1, round(r * 1.7)))
    # Front cap at -span/2 relative to the midplane. Same span for each wall face.
    upper = wall
    lower = wall * [1, -1]
    ring = np.vstack([upper, lower[-2::-1]])
    far = project(ring, span / 2)
    near = project(ring, -span / 2)
    for i in range(len(ring) - 1):
        quad = [near[i], near[i + 1], far[i + 1], far[i]]
        d.polygon(list(map(tuple, quad)), fill="#8facbe")
    d.polygon(list(map(tuple, near)), fill="#dae7ed")
    d.line(list(map(tuple, near)), fill="#ffffff", width=max(1, round(r * 1.35)))
    # Chord and quarter-chord reference point belong to the solid cut face.
    p = project(np.array([[0.0, 0.0], [1.0, 0.0], [0.25, 0.0]]), -span / 2)
    d.line(list(map(tuple, p[:2])), fill="#718da2", width=max(1, round(r)))
    x0, y0 = p[2]
    d.ellipse((x0 - 5 * r, y0 - 5 * r, x0 + 5 * r, y0 + 5 * r), fill="#102940")

    def text(x, y0, s, size=23, bold=False, col="#e4f0f7", anchor="lm"):
        d.text(
            (x * r, y0 * r),
            s,
            fill=col,
            font=font(round(size * r), bold),
            anchor=anchor,
        )

    d.rectangle((0, 0, w, round(r * 101)), fill="#071423")
    d.rectangle((0, round(790 * r), w, h), fill="#071423")
    text(52, 51, "NACA 0012", 39, True)
    text(362, 52, "A4    /    STEADY SST", 24, True, "#5bd8ed")
    text(
        1545,
        52,
        "α = 4°      •      30 m/s      •      Re = 2.054 × 10⁶",
        25,
        anchor="rm",
    )
    text(52, 845, "Cₚ", 34, True)
    l = int(150 * r)
    width = int(672 * r)
    im.paste(
        Image.fromarray(color(np.linspace(-1.5, 1.1, width))[None, :, :]).resize(
            (width, round(16 * r))
        ),
        (l, int(820 * r)),
    )
    for value in stops:
        text(150 + 672 * (value + 1.5) / 2.6, 862, f"{value:g}", 21, anchor="mm")
    text(1545, 844, "c = 1 m     /     span = 0.01 m     /     ●  c/4", 24, anchor="rm")
    return im


if __name__ == "__main__":
    if "test" in sys.argv:
        for i in [0, 25, 50]:
            frame(1920, i / 100).resize((800, 450), Image.Resampling.LANCZOS).save(
                build / f"check{i}.png"
            )
    else:
        frame(7680, 0).save(out / "naca0012_hero_3d_8k_master.png")
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "5120x2880",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "scale=3840:2160:flags=lanczos,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            str(build / "intermediate.mp4"),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for i in range(192):
                enc.stdin.write(frame(5120, i / 192).tobytes())
                if i % 24 == 0:
                    print(i, flush=True)
        assert enc.returncode == 0

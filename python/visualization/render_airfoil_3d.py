"""Project the sharp profile and shade an illustrative extrusion. Run from project root."""

from fields import *
from PIL import Image, ImageDraw
from ctypes import CDLL, c_void_p, c_double, c_int
import subprocess
import pandas as pd

build = ROOT / "work"
out = ROOT / "assets/animations"
subprocess.run(
    [
        "g++",
        "-std=c++17",
        "-O3",
        "-fopenmp",
        "-shared",
        "-fPIC",
        str(Path(__file__).with_name("section.cpp")),
        "-o",
        str(build / "section.so"),
    ],
    check=True,
)
fn = CDLL(str(build / "section.so")).paint
fn.argtypes = [c_int, c_int, c_void_p, c_void_p, c_void_p, c_int] + [c_double] * 8
fn.restype = None
x, top, bot = points(4097).T
cp = pd.read_csv(ROOT / "results/A4/surface.csv")
profile = []
for side, v in [("upper", top), ("lower", bot)]:
    s = cp[cp.side == side]
    profile.append(
        np.c_[
            x - 0.5,
            v,
            np.arctan2(np.gradient(v), np.gradient(x)),
            np.interp(x, s.x, s.Cp),
            x,
        ]
    )
data = np.ascontiguousarray(profile)
curves = paths()


def smooth(a):
    z = np.clip(a, 0, 1)
    return z * z * (3 - 2 * z)


def frame(w, t):
    h = w * 9 // 16
    move = np.sin(np.pi * t) ** 2
    a = 0.004 + 0.65 * move
    b = 0.003 + 0.49 * np.sin(np.pi * t) ** 2 + 0.135 * np.sin(2 * np.pi * t) * move
    sa, ca, sb, cb = np.sin(a), np.cos(a), np.sin(b), np.cos(b)
    scale = w * (0.78 - 0.075 * move)
    strength = smooth((t - 0.16) / 0.22) * smooth((0.88 - t) / 0.18)
    heat = smooth((t - 0.44) / 0.18) * smooth((0.86 - t) / 0.14)
    flow = Image.new("L", (w, h))
    draw = ImageDraw.Draw(flow)
    if strength > 0:
        for i, line in enumerate(curves):
            z = 0.25 * np.sin(i * 3.71)
            u, v = line.T
            X = w * 0.5 + scale * (ca * (u - 0.5) + sa * z)
            Y = h * 0.5 - scale * (cb * v - sa * sb * (u - 0.5) + ca * sb * z)
            pts = list(zip(X, Y))
            weight = 0.46 + 0.54 * np.cos(i * 15) ** 2
            draw.line(pts, int(186 * strength * weight), width=max(1, round(w / 1540)))
            for k in range(-1, 5):
                end = int((i * 87 + 1060 * t) % 245) + k * 245
                if end > 0:
                    draw.line(
                        pts[max(0, end - 34) : end],
                        int(249 * strength),
                        width=max(1, round(w / 1050)),
                    )
    buf = np.empty((h, w, 3), np.uint8)
    mask = np.asarray(flow)
    fn(
        w,
        h,
        buf.ctypes.data,
        mask.ctypes.data,
        data.ctypes.data,
        len(x),
        sa,
        ca,
        sb,
        cb,
        scale,
        move,
        heat,
        0.56 + 0.44 * smooth(move * 9),
    )
    return Image.fromarray(buf)


if __name__ == "__main__":
    if "test" in sys.argv:
        for i in [0, 28, 47, 64, 83]:
            frame(1280, i / 100).save(build / f"check{i}.png")
    else:
        frame(7680, 0.47).save(out / "naca0012_hero_3d_8k_master.png", compress_level=5)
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
            "scale=3840:2160:flags=bicubic,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-movflags",
            "+faststart",
            str(build / "intermediate.mp4"),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for i in range(216):
                enc.stdin.write(frame(5120, ((i + 92) % 216) / 216).tobytes())
                if not i % 24:
                    print(i, flush=True)
        assert enc.returncode == 0

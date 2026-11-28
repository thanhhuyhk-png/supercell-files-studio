"""Comic overlay for the lightning beat of the #129 moving shot: a starburst with "ẦM!" that pops in, and radial speed
lines for the first frames, drawn onto copies of the rendered frames (the raw renders are left untouched).

    python -I phu_chu.py <frames_in> <frames_out> [f_start=221] [n=26]
Frames outside the beat are copied as they are.
"""
import math
import random
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[3] / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'
POP = [0.35, 0.85, 1.18, 1.06, 1.0]


def no_sao(W, H, k, n):
    """The starburst + text as an RGBA layer for beat frame k of n."""
    s = POP[k] if k < len(POP) else 1.0
    a = 1.0 if k < n - 4 else max(0.0, (n - k) / 4)
    lop = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lop)
    cx, cy, R = W * 0.27, H * 0.27, W * 0.13 * s
    rng = random.Random(7)
    pts = []
    for i in range(28):
        r = R * (1.0 if i % 2 == 0 else 0.62) * rng.uniform(0.92, 1.08)
        g = 2 * math.pi * i / 28 + math.radians(4 * math.sin(k * 1.3))
        pts.append((cx + r * math.cos(g), cy + r * 0.72 * math.sin(g)))
    d.polygon(pts, fill=(255, 210, 58, int(255 * a)), outline=(120, 22, 26, int(255 * a)), width=max(3, int(W * 0.004)))
    f = ImageFont.truetype(str(FONT), max(10, int(W * 0.075 * s)))
    txt = 'ẦM!'
    bb = d.textbbox((0, 0), txt, font=f)
    x, y = cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]
    d.text((x, y), txt, font=f, fill=(226, 40, 36, int(255 * a)), stroke_width=max(2, int(W * 0.004)),
           stroke_fill=(255, 255, 255, int(255 * a)))
    return lop.rotate(-6 + 3 * math.sin(k), center=(cx, cy))


def duong_toc_do(W, H, k):
    """Radial speed lines around the frame edge (redrawn each frame, comic style), fading after 10 frames."""
    lop = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if k > 11:
        return lop
    d = ImageDraw.Draw(lop)
    rng = random.Random(100 + k)
    cx, cy = W * 0.52, H * 0.45
    R = math.hypot(W, H) * 0.6
    a = int(190 * (1 - k / 12))
    for _ in range(46):
        g = rng.uniform(0, 2 * math.pi)
        r0 = R * rng.uniform(0.62, 0.8)
        w = rng.uniform(0.004, 0.012)
        p0 = (cx + r0 * math.cos(g), cy + r0 * math.sin(g))
        p1 = (cx + R * 1.3 * math.cos(g - w), cy + R * 1.3 * math.sin(g - w))
        p2 = (cx + R * 1.3 * math.cos(g + w), cy + R * 1.3 * math.sin(g + w))
        d.polygon([p0, p1, p2], fill=(255, 255, 255, a))
    return lop


def main():
    vao, ra = Path(sys.argv[1]), Path(sys.argv[2])
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 221
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 26
    ra.mkdir(parents=True, exist_ok=True)
    for p in sorted(vao.glob('f*.png')):
        f = int(p.stem[1:])
        q = ra / p.name
        if not f0 <= f < f0 + n:
            shutil.copyfile(p, q)
            continue
        im = Image.open(p).convert('RGBA')
        k = f - f0
        im.alpha_composite(duong_toc_do(im.width, im.height, k))
        im.alpha_composite(no_sao(im.width, im.height, k, n))
        im.convert('RGB').save(q)


if __name__ == '__main__':
    main()

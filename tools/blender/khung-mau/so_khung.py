"""Review helpers for the sample frames (plain Python + Pillow, outside Blender).

    python -I so_khung.py jpg <in.png> <out.jpg> [width]          # a light JPEG to look at
    python -I so_khung.py so <mau.jpg> <goha.png> <out.jpg>        # benchmark left, Goha right (+ a 480 px copy)
    python -I so_khung.py sang <goha.png> x0 y0 x1 y1              # mean luma in a box vs. the rest of the frame
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat


def luma(im):
    return ImageStat.Stat(im.convert('L')).mean[0]


def jpg(src, dst, w=1280):
    im = Image.open(src).convert('RGB')
    w = int(w)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(dst, quality=86)


def so(mau, goha, dst):
    a = Image.open(mau).convert('RGB').resize((1920, 1080), Image.LANCZOS)
    b = Image.open(goha).convert('RGB').resize((1920, 1080), Image.LANCZOS)
    s = Image.new('RGB', (3840 + 20, 1080 + 60), (16, 12, 24))
    s.paste(a, (0, 60))
    s.paste(b, (1940, 60))
    d = ImageDraw.Draw(s)
    try:
        f = ImageFont.truetype('arial.ttf', 40)
    except OSError:
        f = ImageFont.load_default()
    d.text((20, 8), 'MẪU (awaken)', fill=(230, 220, 240), font=f)
    d.text((1960, 8), 'GOHA', fill=(255, 210, 120), font=f)
    s.resize((1920, 570), Image.LANCZOS).save(dst, quality=88)
    nho = Path(dst).with_name(Path(dst).stem + '-480.jpg')
    s.resize((960, 285), Image.LANCZOS).save(nho, quality=88)  # two 480 px frames side by side: phone size
    return nho


def sang(src, x0, y0, x1, y1):
    im = Image.open(src).convert('L')
    box = tuple(int(v) for v in (x0, y0, x1, y1))
    trong = luma(im.crop(box))
    tong = sum(im.getdata())
    n = im.width * im.height
    k = im.crop(box)
    nk = k.width * k.height
    ngoai = (tong - sum(k.getdata())) / (n - nk)
    print(f'vung={trong:.1f} ngoai={ngoai:.1f} chenh={trong - ngoai:+.1f} ti_le={trong / max(ngoai, 1):.2f}')


def sang_vai(png):
    """Per named character: mean luma of the head and of the torso (inner 60 % of their screen boxes, so it is
    mostly the character's own pixels) against the ring of background just around the whole figure."""
    import json
    hop = json.load(open(str(png) + '.json', encoding='utf-8'))
    im = Image.open(png).convert('L')

    def tb(b, co=0.6):
        x0, y0, x1, y1 = b
        dx, dy = (x1 - x0) * (1 - co) / 2, (y1 - y0) * (1 - co) / 2
        k = im.crop((round(x0 + dx), round(y0 + dy), round(x1 - dx), round(y1 - dy)))
        return sum(k.getdata()) / max(1, k.width * k.height)

    for ten, b in hop.items():
        if '/' in ten or b[2] - b[0] < 6 or b[3] - b[1] < 6:
            continue
        x0, y0, x1, y1 = b
        pad = max(16, (x1 - x0) // 2)
        v = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
        k = im.crop((x0, y0, x1, y1))
        quanh = (sum(v.getdata()) - sum(k.getdata())) / max(1, v.width * v.height - k.width * k.height)
        dau = tb(hop[ten + '/dau']) if ten + '/dau' in hop else float('nan')
        than = tb(hop[ten + '/than']) if ten + '/than' in hop else float('nan')
        print(f'{ten:11s} dau={dau:5.1f} than={than:5.1f} nen_quanh={quanh:5.1f} '
              f'chenh_dau={dau - quanh:+5.1f} chenh_than={than - quanh:+5.1f}')


if __name__ == '__main__':
    lenh, *a = sys.argv[1:]
    if lenh == 'jpg':
        jpg(*a)
    elif lenh == 'so':
        print(so(*a))
    elif lenh == 'sang':
        sang(*a)
    elif lenh == 'sang-vai':
        sang_vai(*a)

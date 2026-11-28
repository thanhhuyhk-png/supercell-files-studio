"""Put review sheets together (plain Python + Pillow, outside Blender).

    python -I ghep_to_soi.py to-soi <dir of to_soi.py renders> <dir of wide set renders> <out.jpg>
        the asset sheet: six roles front / side / back, props and kit pieces, the eight wide sets, the acting library;
        also <out>-480.jpg (480 px wide, phone size)
    python -I ghep_to_soi.py ab <benchmark.jpg> <old look.png> <toon.png> <out.jpg> <label>
        benchmark | old look | toon side by side at the same height, with a 480 px copy
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BO_CANH = [('bai-nam', 'c043'), ('bai-nu', 'c124'), ('trai', 'c053'), ('doi-cat', 'c119'), ('can-vat', 'c099'),
           ('eo-bien', 'c015'), ('troi', 'c144'), ('rung-dua', 'c024')]


def _font(n):
    for f in ('arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            continue
    return ImageFont.load_default()


def _o(im, w):
    return im.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def _nho(dst):
    s = Image.open(dst)
    p = Path(dst).with_name(Path(dst).stem + '-480.jpg')
    _o(s, 480).save(p, quality=90)
    return p


def to_soi(goc, rong, dst):
    goc, rong = Path(goc), Path(rong)
    W = 2400
    f, fb = _font(30), _font(42)
    phan = []

    def tieu_de(txt):
        im = Image.new('RGB', (W, 64), (24, 18, 34))
        ImageDraw.Draw(im).text((20, 10), txt, fill=(255, 220, 150), font=fb)
        phan.append(im)

    tieu_de('SÁU VAI — trước / nghiêng / sau')
    hang = Image.new('RGB', (W, 0))
    ims = [_o(Image.open(goc / n), W // 3) for n in ('vai-truoc.png', 'vai-nghieng.png', 'vai-sau.png')]
    hang = Image.new('RGB', (W, ims[0].height), (0, 0, 0))
    for i, im in enumerate(ims):
        hang.paste(im, (i * (W // 3), 0))
    phan.append(hang)
    tieu_de('ĐẠO CỤ VÀ BỘ DỰNG CẢNH (chữ lấy từ chu_canh)          THƯ VIỆN TƯ THẾ (13 tư thế có tên)')
    a = _o(Image.open(goc / 'dao-cu.png'), W // 2)
    b1, b2 = (_o(Image.open(goc / f'tu-the-{k}.png'), W // 2) for k in (1, 2))
    b1, b2 = (im.crop((0, round(im.height * 0.29), im.width, round(im.height * 0.29) + a.height // 2)) for im in (b1, b2))
    hang = Image.new('RGB', (W, a.height), (0, 0, 0))
    hang.paste(a, (0, 0))
    hang.paste(b1, (W // 2, 0))
    hang.paste(b2, (W // 2, a.height // 2))
    phan.append(hang)
    tieu_de('TÁM BỐI CẢNH RỘNG (animatic.py, GOHA_LOOK=toon)')
    ims = []
    for ten, c in BO_CANH:
        p = rong / f'{c}.png'
        im = _o(Image.open(p), W // 4) if p.exists() else Image.new('RGB', (W // 4, W // 4 * 9 // 16), (40, 0, 0))
        ImageDraw.Draw(im).text((10, 8), f'{ten} ({c})', fill=(255, 240, 200), font=f)
        ims.append(im)
    for r in range(2):
        hang = Image.new('RGB', (W, ims[0].height), (0, 0, 0))
        for i in range(4):
            hang.paste(ims[r * 4 + i], (i * (W // 4), 0))
        phan.append(hang)
    H = sum(p.height for p in phan)
    s = Image.new('RGB', (W, H), (16, 12, 24))
    y = 0
    for p in phan:
        s.paste(p, (0, y))
        y += p.height
    s.save(dst, quality=88)
    print(dst, _nho(dst))


def ab(mau, cu, moi, dst, nhan):
    h = 540
    ims = [Image.open(p).convert('RGB') for p in (mau, cu, moi)]
    ims = [im.resize((round(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
    W = sum(im.width for im in ims) + 20
    s = Image.new('RGB', (W, h + 50), (16, 12, 24))
    d = ImageDraw.Draw(s)
    f = _font(30)
    x = 0
    for im, t in zip(ims, ('MẪU (awaken)', 'GOHA look cũ', 'GOHA toon ' + nhan)):
        s.paste(im, (x, 50))
        d.text((x + 10, 8), t, fill=(255, 220, 150), font=f)
        x += im.width + 10
    s.save(dst, quality=88)
    print(dst, _nho(dst))


if __name__ == '__main__':
    lenh, *a = sys.argv[1:]
    {'to-soi': to_soi, 'ab': ab}[lenh](*a)

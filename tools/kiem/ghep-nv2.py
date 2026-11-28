"""Ghép ảnh soi nhân vật 2D mới (goha-nv2.tsx, hướng A·B).

Đầu vào: khung của composition XemNv2 (8 trang), một dãy khung liền nhau của XemNv2Dong, và một khung gốc awaken.
Đầu ra trong <thu-muc-ra>:
  bang-nv2.jpg          8 trang thu nhỏ (4 x 2) để xem nhanh
  nv2-dien-thoai.jpg    dàn chính, biểu cảm, hành lang thu về bề rộng 400 px (cỡ điện thoại) và phóng 2 lần để soi
  nv2-so-awaken.jpg     hành lang cạnh khung awaken, cùng tỉ lệ
  nv2-dong.jpg          các khung chuyển động liền nhau (nói, chớp mắt, bước, dồn trọng tâm)

  python -I tools/kiem/ghep-nv2.py <khung-XemNv2> <khung-XemNv2Dong> <anh-awaken.png> <thu-muc-ra>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NEN = (246, 239, 226)
MUC = (42, 30, 46)


def font(co: int) -> ImageFont.FreeTypeFont:
    for p in ['C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf']:
        if Path(p).exists():
            return ImageFont.truetype(p, co)
    return ImageFont.load_default()


def trang(thu_muc: Path, i: int) -> Image.Image:
    p = thu_muc / f'element-{i}.jpeg'
    if not p.exists():
        raise SystemExit(f'thiếu khung {p}')
    return Image.open(p).convert('RGB')


def bang(khung: Path, ra: Path) -> None:
    w, h, pad = 600, 338, 16
    o = Image.new('RGB', (4 * (w + pad) + pad, 2 * (h + pad) + pad), NEN)
    for i in range(8):
        o.paste(trang(khung, i).resize((w, h), Image.LANCZOS), (pad + (i % 4) * (w + pad), pad + (i // 4) * (h + pad)))
    o.save(ra / 'bang-nv2.jpg', quality=92)


def dien_thoai(khung: Path, ra: Path) -> None:
    anh = [trang(khung, i).resize((400, 225), Image.LANCZOS) for i in (0, 2, 7)]
    pad = 40
    o = Image.new('RGB', (400 * 3 + 40 * 4, 90 + 225 + 60 + 450 + 40), NEN)
    d = ImageDraw.Draw(o)
    d.text((pad, 24), 'Nhân vật mới A·B · cỡ điện thoại (bề rộng 400 px, đúng điểm ảnh)', fill=MUC, font=font(30))
    for i, a in enumerate(anh):
        o.paste(a, (pad + i * 440, 90))
    d.text((pad, 90 + 225 + 14), 'Dưới: cùng ảnh 400 px phóng 2 lần để soi (không thêm chi tiết)', fill=MUC, font=font(24))
    for i, a in enumerate([anh[0], anh[2]]):
        o.paste(a.resize((800, 450), Image.NEAREST), (pad + i * 840, 90 + 225 + 60))
    o.save(ra / 'nv2-dien-thoai.jpg', quality=92)


def so_awaken(khung: Path, ra: Path, awaken: Image.Image) -> None:
    w, h = 1200, 675
    o = Image.new('RGB', (w * 2 + 60, h + 110), NEN)
    d = ImageDraw.Draw(o)
    d.text((20, 22), 'Nhân vật mới A·B trong hành lang', fill=MUC, font=font(32))
    d.text((w + 40, 22), 'awaken 6oZ 06:27 (cùng tỉ lệ thu nhỏ)', fill=MUC, font=font(32))
    o.paste(trang(khung, 7).resize((w, h), Image.LANCZOS), (20, 80))
    o.paste(awaken.resize((w, h), Image.LANCZOS), (w + 40, 80))
    o.save(ra / 'nv2-so-awaken.jpg', quality=92)


def dong(thu_muc: Path, ra: Path) -> None:
    files = sorted(thu_muc.glob('element-*.jpeg'))
    if not files:
        raise SystemExit(f'không có khung trong {thu_muc}')
    w, h, pad, cot = 640, 360, 10, 4
    hang = (len(files) + cot - 1) // cot
    o = Image.new('RGB', (cot * (w + pad) + pad, hang * (h + pad) + pad), NEN)
    d = ImageDraw.Draw(o)
    for i, p in enumerate(files):
        x, y = pad + (i % cot) * (w + pad), pad + (i // cot) * (h + pad)
        o.paste(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 10, y + h - 40), p.stem.split('-')[-1], fill=MUC, font=font(26))
    o.save(ra / 'nv2-dong.jpg', quality=90)


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    khung, khung_dong, awaken_p, ra = (Path(a) for a in sys.argv[1:])
    ra.mkdir(parents=True, exist_ok=True)
    bang(khung, ra)
    dien_thoai(khung, ra)
    so_awaken(khung, ra, Image.open(awaken_p).convert('RGB'))
    dong(khung_dong, ra)
    print('xong:', ra)


if __name__ == '__main__':
    main()

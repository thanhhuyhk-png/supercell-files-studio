"""Ghép nhiều ảnh thành một lưới để soi nhanh: python -X utf8 -I tools/kiem/ghep-luoi.py <ra.jpg> <so-cot> <anh...>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 640, 360


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    ra, cot, files = Path(sys.argv[1]), int(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    hang = (len(files) + cot - 1) // cot
    o = Image.new('RGB', (cot * W, hang * H), (20, 16, 18))
    d = ImageDraw.Draw(o)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 22)
    for i, f in enumerate(files):
        x, y = (i % cot) * W, (i // cot) * H
        o.paste(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), (x, y))
        d.text((x + 8, y + 4), f.stem, fill=(255, 230, 180), font=font)
    o.save(ra, quality=85)
    print('xong:', ra)


if __name__ == '__main__':
    main()

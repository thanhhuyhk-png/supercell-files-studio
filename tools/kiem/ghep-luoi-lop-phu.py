"""Ghép các khung c###.png thành lưới soi 5×5 (25 cảnh một tấm), tên lop-phu-soi-<cảnh đầu>.jpg.

  python -X utf8 -I tools/kiem/ghep-luoi-lop-phu.py <thư mục khung> <thư mục ra>
"""
import sys
from pathlib import Path

from PIL import Image

O_W, O_H, COT = 384, 216, 5


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, ra = Path(sys.argv[1]), Path(sys.argv[2])
    khung = sorted(src.glob('c[0-9][0-9][0-9].png'))
    if not khung:
        raise SystemExit(f'không có khung c###.png trong {src}')
    for a in range(0, len(khung), COT * COT):
        lo = khung[a:a + COT * COT]
        tam = Image.new('RGB', (O_W * COT, O_H * ((len(lo) + COT - 1) // COT)), 'black')
        for i, p in enumerate(lo):
            tam.paste(Image.open(p).convert('RGB').resize((O_W, O_H)), ((i % COT) * O_W, (i // COT) * O_H))
        tam.save(ra / f'lop-phu-soi-{int(lo[0].stem[1:])}.jpg', quality=82)
    print(f'{len(khung)} khung, {(len(khung) + 24) // 25} tấm')


main()

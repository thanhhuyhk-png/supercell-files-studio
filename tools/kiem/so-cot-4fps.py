"""So cột cùng giây với kênh mẫu, 4 khung/giây: mỗi hàng một giây, 4 khung mẫu rồi 4 khung Goha; mỗi tấm 10 giây.

  python -X utf8 -I tools/kiem/so-cot-4fps.py <mau.mp4> <goha.mp4> <thư mục ra> [--tu 0] [--den 9999]
Ghi <ra>/so-<giây đầu>-<giây cuối>.jpg (cách của bảng so-cot-4fps cũ, nay cho cả phim hoặc một đoạn).
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

w, h = 240, 135


def bam(video: str, tmp: Path, tu: float, den: float) -> list[Path]:
    tmp.mkdir()
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tu), '-to', str(den), '-i', video, '-vf', f'fps=4,scale={w}:{h}',
                    '-q:v', '4', str(tmp / '%05d.jpg')], check=True)
    return sorted(tmp.glob('*.jpg'))


def main() -> None:
    a = sys.argv[1:]
    if len(a) < 3:
        raise SystemExit(__doc__)
    tu = float(a[a.index('--tu') + 1]) if '--tu' in a else 0.0
    den = float(a[a.index('--den') + 1]) if '--den' in a else 99999.0
    ra = Path(a[2])
    ra.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 18)
    with tempfile.TemporaryDirectory() as t:
        xf, gf = bam(a[0], Path(t) / 'm', tu, den), bam(a[1], Path(t) / 'g', tu, den)
        n = min(len(xf), len(gf)) // 4
        for tam in range(0, n, 10):
            im = Image.new('RGB', (8 * w + 70, 10 * h), (20, 14, 18))
            d = ImageDraw.Draw(im)
            for r in range(10):
                s = tam + r
                if s >= n:
                    break
                d.text((6, r * h + 6), f'{int(tu) + s}s', fill=(240, 220, 200), font=font)
                for k in range(4):
                    i = s * 4 + k
                    im.paste(Image.open(xf[i]).convert('RGB'), (60 + k * w, r * h))
                    im.paste(Image.open(gf[i]).convert('RGB'), (70 + (4 + k) * w, r * h))
            im.save(ra / f'so-{int(tu) + tam:03d}-{int(tu) + tam + 9:03d}.jpg', quality=82)
    print(ra, n, 'giây')


main()

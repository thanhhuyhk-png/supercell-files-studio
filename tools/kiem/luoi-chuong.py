"""Lưới soi theo chương: mỗi cảnh một hàng, hai khung của mẫu và hai khung của Goha ở cùng giây (30 % và 75 % độ dài
cảnh), để soi bố cục, hậu cảnh, đám đông cạnh kênh mẫu.

  python -X utf8 -I tools/kiem/luoi-chuong.py <goha.mp4> <mau.mp4> <animatic-canh.json> <thư mục ra> [a-b ...]
Mặc định 6 chương 1-25, 26-50, 51-75, 76-100, 101-125, 126-151. Ghi <ra>/chuong-<a>-<b>.jpg và bản 50 %.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, NHAN = 384, 216, 150


def lay(video: str, t: float, out: Path) -> Image.Image:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={W}:{H}',
                    str(out)], check=True)
    return Image.open(out).convert('RGB')


def main() -> None:
    a = sys.argv[1:]
    if len(a) < 4:
        raise SystemExit(__doc__)
    goha, mau, bang_p, ra = a[0], a[1], json.loads(Path(a[2]).read_text(encoding='utf-8')), Path(a[3])
    chuong = a[4:] or ['1-25', '26-50', '51-75', '76-100', '101-125', '126-151']
    ra.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 20)
    with tempfile.TemporaryDirectory() as tmp:
        tam = Path(tmp) / 'k.png'
        for ch in chuong:
            lo, hi = (int(x) for x in ch.split('-'))
            ds = [c for c in bang_p if lo <= c['canh'] <= hi]
            im = Image.new('RGB', (NHAN + 4 * W + 30, 40 + len(ds) * (H + 6)), (18, 14, 20))
            d = ImageDraw.Draw(im)
            d.text((NHAN + 10, 8), 'MẪU (cùng giây)', fill=(240, 220, 160), font=font)
            d.text((NHAN + 2 * W + 30, 8), 'GOHA nháp toon', fill=(160, 220, 240), font=font)
            for r, c in enumerate(ds):
                y = 40 + r * (H + 6)
                d.text((6, y + 6), f"#{c['canh']} {c['bo_canh']}", fill=(235, 235, 235), font=font)
                d.text((6, y + 34), f"{c['bat_dau']:.1f}s {c['dai']:.1f}s {c['co']}", fill=(180, 180, 180), font=font)
                for k, u in enumerate((0.3, 0.75)):
                    t = c['bat_dau'] + u * c['dai']
                    im.paste(lay(mau, t, tam), (NHAN + k * W, y))
                    im.paste(lay(goha, t, tam), (NHAN + 2 * W + 20 + k * W, y))
            p = ra / f'chuong-{lo:03d}-{hi:03d}.jpg'
            im.save(p, quality=84)
            im.resize((im.width // 2, im.height // 2)).save(p.with_name(p.stem + '-50.jpg'), quality=84)
            print(p)


main()

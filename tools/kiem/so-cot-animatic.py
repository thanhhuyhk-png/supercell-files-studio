"""Chuẩn bị ba dãy khung để so cột animatic với video mẫu, mỗi hàng một cảnh, rồi gọi so-cot.py:
  cột 1 "XbX cùng giây": khung mẫu ở giữa cảnh của mình (cùng thời điểm trên trục thời gian);
  cột 2 "XbX cảnh mẫu": khung giữa cảnh mẫu mà kịch bản ánh xạ (cột "cảnh mẫu");
  cột 3 "Goha": khung animatic của cảnh.

python -X utf8 -I tools/kiem/so-cot-animatic.py <animatic-canh.json> <thu-muc-png-animatic> <thu-muc-f-XbX-1s> <thu-muc-ra> [so-hang]
Khung mẫu băm 1 khung/giây: f/00001.jpg là giây 0.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

W, H = 480, 270


def khung_mau(f_dir: Path, giay: float) -> Path:
    files = sorted(f_dir.glob('*.jpg'))
    return files[max(0, min(len(files) - 1, int(giay)))]


def main() -> None:
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    bang = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    png, fmau, ra = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    hang = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    cot = {k: ra / 'f' / k for k in ('1-cung-giay', '2-canh-mau', '3-goha')}
    for d in cot.values():
        d.mkdir(parents=True, exist_ok=True)
    thieu = []
    for s in bang:
        n = s['canh']
        g = png / f'c{n:03d}.png'
        if not g.exists():
            thieu.append(n)
            continue
        giua = s['bat_dau'] + s['dai'] / 2
        anh = {
            '1-cung-giay': Image.open(khung_mau(fmau, giua)),
            '2-canh-mau': Image.open(khung_mau(fmau, (s['mau_bat_dau'] or giua) + min(1.0, s['dai'] / 2))),
            '3-goha': Image.open(g),
        }
        for k, im in anh.items():
            im.convert('RGB').resize((W, H), Image.LANCZOS).save(cot[k] / f'{n:03d}.jpg', quality=90)
    so_cot = Path(__file__).with_name('so-cot.py')
    subprocess.run([sys.executable, '-X', 'utf8', '-I', str(so_cot), str(ra), 'so-animatic', str(hang),
                    f'XbX cùng giây={cot["1-cung-giay"]}', f'XbX cảnh mẫu={cot["2-canh-mau"]}', f'Goha={cot["3-goha"]}'],
                   check=True)
    print('thiếu khung Goha:', thieu or 'không')


if __name__ == '__main__':
    main()

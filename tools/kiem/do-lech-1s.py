"""Đo nhịp chuyển động bằng độ lệch điểm ảnh giữa hai giây liền nhau (thước dùng để so Goha với kênh mẫu).

  python -X utf8 -I tools/kiem/do-lech-1s.py <thư mục khung 1 giây (*.jpg|*.png) | video> [--tu 0] [--den 9999] [--nguong 5]

Mỗi khung thu về 320×180 xám; độ lệch = trung bình |điểm ảnh giây i − giây i−1| (0..255). In trung vị, tỉ lệ giây
"ít đổi" (độ lệch < --nguong) và các đoạn ít đổi dài nhất. Video thì trích 1 khung/giây bằng ffmpeg vào thư mục tạm.
Ngưỡng 5 hiệu chỉnh trên XbX (6,7 % giây ít đổi, trung vị 30,7). Số này chịu ảnh hưởng của cắt cảnh và màu: chỉ dùng để so tương đối giữa hai bản cùng cách đo.
"""
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def khung_1s(nguon: Path, tmp: Path) -> list[Path]:
    if nguon.is_dir():
        return sorted([*nguon.glob('*.jpg'), *nguon.glob('*.png')])
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(nguon), '-vf', 'fps=1', str(tmp / '%05d.jpg')], check=True)
    return sorted(tmp.glob('*.jpg'))


def xam(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert('L').resize((320, 180)), dtype=np.float32)


def main() -> None:
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d  # noqa: E731
    tu, den, nguong = int(opt('--tu', 0)), int(opt('--den', 99999)), opt('--nguong', 5)
    with tempfile.TemporaryDirectory() as t:
        ds = khung_1s(Path(a[0]), Path(t))[tu:den + 1]
        if len(ds) < 2:
            raise SystemExit('cần ít nhất 2 khung')
        truoc, lech = xam(ds[0]), []
        for p in ds[1:]:
            nay = xam(p)
            lech.append(float(np.abs(nay - truoc).mean()))
            truoc = nay
    it = [i + tu + 1 for i, v in enumerate(lech) if v < nguong]
    doan, bd = [], None
    for i in range(len(lech) + 1):
        dung = i < len(lech) and lech[i] < nguong
        if dung and bd is None:
            bd = i
        elif not dung and bd is not None:
            doan.append((i - bd, bd + tu + 1, i + tu))
            bd = None
    print(json.dumps({'so_giay': len(lech), 'trung_vi': round(statistics.median(lech), 1),
                      'ti_le_it_doi': round(len(it) / len(lech), 3), 'nguong': nguong,
                      'doan_it_doi_dai_nhat': sorted(doan, reverse=True)[:5]}, ensure_ascii=False))


main()

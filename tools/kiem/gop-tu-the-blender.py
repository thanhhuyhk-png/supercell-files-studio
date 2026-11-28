"""Gộp bản trích diễn từng cảnh của Blender (animatic.py --chay ghi c###-tu-the.json) thành tu-the.json mà cổng diễn
xuất kiem-dien-xuat.py đọc, để chấm cảnh máy chạy bằng cùng thước với quy trình 2D.

  python -X utf8 -I tools/kiem/gop-tu-the-blender.py <thư mục c###-tu-the.json> studio/out/<slug>/tu-the.json
  cd studio && python -X utf8 -I ../tools/kiem/kiem-dien-xuat.py <slug> --allow 5,18
"""
import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    nguon, ra = Path(sys.argv[1]), Path(sys.argv[2])
    files = sorted(nguon.glob('c[0-9][0-9][0-9]-tu-the.json'))
    if not files:
        raise SystemExit(f'không có c###-tu-the.json trong {nguon}: chạy animatic.py --chay trước')
    shots = {str(int(p.name[1:4])): json.loads(p.read_text(encoding='utf-8')) for p in files}
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_text(json.dumps({'fps': 30, 'shots': shots}), encoding='utf-8')
    print(f'{len(shots)} cảnh -> {ra}')


if __name__ == '__main__':
    main()

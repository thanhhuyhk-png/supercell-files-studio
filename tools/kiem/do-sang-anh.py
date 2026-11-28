"""Đo độ sáng ảnh key theo chuẩn plan 261106 §8: trung bình L (0..100) >= 35, điểm gần đen (L < 15) <= 15%, tỉ lệ điểm rực.

python -X utf8 tools/kiem/do-sang-anh.py <ảnh hoặc thư mục> [...]
In một dòng mỗi ảnh và thoát mã 1 nếu có ảnh trượt.
"""
import pathlib, sys

from PIL import Image, ImageCms


def measure(p):
    im = Image.open(p).convert('RGB')
    im.thumbnail((480, 270))
    lab = ImageCms.applyTransform(im, ImageCms.buildTransformFromOpenProfiles(ImageCms.createProfile('sRGB'), ImageCms.createProfile('LAB'), 'RGB', 'LAB'))
    L = [v * 100 / 255 for v in lab.getchannel('L').getdata()]
    hsv = im.convert('HSV')
    sv = list(zip(hsv.getchannel('S').getdata(), hsv.getchannel('V').getdata()))
    n = len(L)
    mean = sum(L) / n
    dark = sum(1 for v in L if v < 15) / n
    vivid = sum(1 for s, v in sv if s > 150 and v > 150) / n
    return mean, dark, vivid


files = []
for a in sys.argv[1:]:
    q = pathlib.Path(a)
    files += sorted(q.glob('*.png')) + sorted(q.glob('*.jpg')) if q.is_dir() else [q]
bad = 0
for f in files:
    mean, dark, vivid = measure(f)
    ok = mean >= 35 and dark <= 0.15
    bad += not ok
    print(f'{"ok  " if ok else "TRUOT"} {f.name:28s} L={mean:5.1f}  den={dark * 100:4.1f}%  ruc={vivid * 100:4.1f}%')
print(f'{len(files) - bad}/{len(files)} dat')
sys.exit(1 if bad else 0)

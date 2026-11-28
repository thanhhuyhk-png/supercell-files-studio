"""Ghép still storyboard thành lưới có nhãn để xem nhanh.
python -I luoi-xem.py <thư mục board> <ảnh ra.jpg> S1 S2 ... [--cot 5] [--rong 384]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

args = sys.argv[1:]
cot = int(args[args.index('--cot') + 1]) if '--cot' in args else 5
rong = int(args[args.index('--rong') + 1]) if '--rong' in args else 384
ids = [a for i, a in enumerate(args[2:], 2) if not a.startswith('--') and args[i - 1] not in ('--cot', '--rong')]
cao = rong * 9 // 16
hang = (len(ids) + cot - 1) // cot
out = Image.new('RGB', (cot * rong, hang * cao), (20, 20, 20))
d = ImageDraw.Draw(out)
for k, sid in enumerate(ids):
    p = Path(args[0]) / f'{sid}.png'
    x, y = (k % cot) * rong, (k // cot) * cao
    if p.exists():
        out.paste(Image.open(p).convert('RGB').resize((rong, cao)), (x, y))
    d.rectangle([x, y, x + 46, y + 20], fill=(0, 0, 0))
    d.text((x + 4, y + 4), sid, fill=(255, 220, 80))
out.save(args[1], quality=82)

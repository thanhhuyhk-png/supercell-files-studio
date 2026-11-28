"""Ghép nhanh các ảnh render của một vòng thành một tờ (kiểm mắt): python tam_xem.py <gioi> <tag> [may,...]"""
import sys
from pathlib import Path

from PIL import Image

GOC = Path(__file__).resolve().parents[4]
gioi, tag = sys.argv[1], sys.argv[2]
may = sys.argv[3].split(',') if len(sys.argv) > 3 else ['toan', 'trung', 'can']
d = GOC / 'studio' / 'out' / 'goha-moi' / 'the-gioi' / gioi
ims = [Image.open(d / f'{tag}-{k}.png').convert('RGB') for k in may]
w, h = ims[0].size
sheet = Image.new('RGB', (w * 2, h * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    sheet.paste(im.resize((w, h)), ((i % 2) * w, (i // 2) * h))
out = d / f'tam-{tag}.jpg'
sheet.save(out, quality=88)
print(out)

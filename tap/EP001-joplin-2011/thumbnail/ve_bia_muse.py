"""B8 EP001 — ảnh bìa bản 3D: ghép chữ lên bia-muse-goc.png (Blender, 3d/bia_3d.py). 0 credit.
python -I tap/EP001-joplin-2011/thumbnail/ve_bia_3d.py   (từ gốc dự án)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
G = Path(__file__).resolve().parents[3]
F, OUT = G / 'studio/public/fonts', Path(__file__).resolve().parent
W, H = 1280, 720
M = Image.open(OUT / 'bia-muse-goc.png').convert('RGB').resize((W, H), Image.LANCZOS)
M = ImageEnhance.Contrast(M).enhance(1.08)
M = ImageEnhance.Color(M).enhance(1.0)
d = ImageDraw.Draw(M)
def chu(xy, t, f, fill):
    for dx, dy in ((5, 6), (3, 3)):
        d.text((xy[0] + dx, xy[1] + dy), t, font=f, fill='#05141A')
    d.text(xy, t, font=f, fill=fill)
f1 = ImageFont.truetype(str(F / 'Montserrat-Black.ttf'), 132)
f2 = ImageFont.truetype(str(F / 'Montserrat-Black.ttf'), 74)
f3 = ImageFont.truetype(str(F / 'IBMPlexMono-Medium.ttf'), 40)
chu((34, 470), '17 MIN', f1, '#F2A93B')
chu((40, 600), 'WARNING', f2, '#F2F5F4')
d.rounded_rectangle((1010, 24, 1250, 84), 8, fill='#0D1F26', outline='#3FD1C7', width=3)
d.text((1028, 32), '5:34 PM', font=f3, fill='#3FD1C7')
M.save(OUT / 'bia-muse-1280.jpg', quality=92)
M.resize((320, 180), Image.LANCZOS).save(OUT / 'bia-muse-320.png')
print((OUT / 'bia-muse-1280.jpg').stat().st_size // 1024, 'KB')

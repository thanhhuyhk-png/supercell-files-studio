"""Ghép storyboard K1..K6 thành lưới 2 cột x 3 hàng (có nhãn STT, giờ, cỡ cảnh). Chạy: python -I ghep-luoi.py
Ra: studio/out/goha-moi/tap-dem/storyboard/luoi-storyboard.jpg (3840x3240 thu nửa = 1920x1620)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
D = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'storyboard'
FONT = GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf'
NHAN = {'K1': 'K1 · STT 2 · 11 PM · OTS', 'K2': 'K2 · STT 10 · 2:47 AM · OTS', 'K3': 'K3 · STT 13 · 4 AM · WIDE',
        'K4': 'K4 · STT 16 · 4:01 AM · INSERT', 'K5': 'K5 · STT 21 · 6 AM · CU', 'K6': 'K6 · STT 26 · 8 AM · OTS'}
W, H = 960, 540
o = Image.new('RGB', (W * 2, H * 3), (0, 0, 0))
d = ImageDraw.Draw(o)
f = ImageFont.truetype(str(FONT), 22)
for i, k in enumerate(NHAN):
    p = D / f'{k}.png'
    if not p.exists():
        continue
    x, y = (i % 2) * W, (i // 2) * H
    o.paste(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (x, y))
    d.rectangle((x, y, x + 10 + d.textlength(NHAN[k], font=f) + 10, y + 34), fill=(0, 0, 0))
    d.text((x + 10, y + 6), NHAN[k], font=f, fill=(235, 235, 240))
o.save(D / 'luoi-storyboard.jpg', quality=90)
print('ok luoi-storyboard.jpg')

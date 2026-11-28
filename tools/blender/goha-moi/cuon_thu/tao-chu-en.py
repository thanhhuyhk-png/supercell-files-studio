"""Ảnh chữ tiếng Anh cho cuộn v8 (một lần): màn hình khoá điện thoại dọc và dải LED bến xe. Chạy: python -I tao-chu-en.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex'
xb, sb = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-SemiBold.ttf'


def f(ten, c):
    return ImageFont.truetype(str(FONT / ten), c)


# --- màn hình khoá điện thoại 540x1170
W, H = 540, 1170
im = Image.new('RGB', (W, H), (10, 16, 34))
d = ImageDraw.Draw(im)
d.text((W // 2, 70), '2:47 AM', font=f(xb, 84), fill=(232, 240, 255), anchor='mm')
d.text((W // 2, 140), 'Sunday, November 8', font=f(sb, 30), fill=(130, 160, 210), anchor='mm')
for y, a, b, col in ((240, 'MESSAGES', '12 unread', (60, 120, 220)), (840, 'BATTERY', '3%', (230, 90, 70))):
    d.rounded_rectangle((30, y, W - 30, y + 150), 26, fill=(24, 36, 70))
    d.rounded_rectangle((30, y, 46, y + 150), 8, fill=col)
    d.text((70, y + 40), a, font=f(sb, 28), fill=col, anchor='lm')
    d.text((70, y + 100), b, font=f(xb, 40), fill=(240, 244, 255), anchor='lm')
d.rounded_rectangle((20, 440, W - 20, 730), 34, fill=(70, 22, 30))
d.rounded_rectangle((20, 440, 40, 730), 10, fill=(255, 90, 80))
d.text((W // 2 + 10, 510), 'MISSED CALL', font=f(xb, 46), fill=(255, 150, 140), anchor='mm')
d.text((W // 2 + 10, 605), 'MOM', font=f(xb, 112), fill=(255, 248, 244), anchor='mm')
d.text((W // 2 + 10, 692), '3 times', font=f(sb, 40), fill=(255, 200, 190), anchor='mm')
RA.mkdir(parents=True, exist_ok=True)
im.save(RA / 'man-hinh-nho-en.png')

# --- dải LED đỏ chạy chữ 3200x200, lặp được theo chiều ngang
w, h = 3200, 200
im = Image.new('RGB', (w, h), (10, 3, 3))
d = ImageDraw.Draw(im)
d.text((w / 2, h / 2), 'BOSTON 8:00  •  CHICAGO 8:15  •  DENVER 8:30  •  PHOENIX 8:45  •  SEATTLE 9:00  •  ', font=f(xb, 92), fill=(255, 58, 42), anchor='mm')
px = im.load()
for y in range(0, h, 6):
    for x in range(w):
        px[x, y] = tuple(int(c * 0.3) for c in px[x, y])
im.save(RA / 'led-tuyen-en.png')
print('ok')

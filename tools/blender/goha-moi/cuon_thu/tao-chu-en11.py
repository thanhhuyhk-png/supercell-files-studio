"""Ảnh màn hình khoá điện thoại tiếng Anh cho cuộn v11 (một lần): như tao-chu-en.py nhưng bỏ thẻ BATTERY (QC 14 #126:
dòng này luôn bị cẳng tay che, chỉ đọc được mẩu "TTERY"). Chạy: python -I tao-chu-en11.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex'
xb, sb = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-SemiBold.ttf'


def f(ten, c):
    return ImageFont.truetype(str(FONT / ten), c)


W, H = 540, 1170
im = Image.new('RGB', (W, H), (10, 16, 34))
d = ImageDraw.Draw(im)
d.text((W // 2, 70), '2:47 AM', font=f(xb, 84), fill=(232, 240, 255), anchor='mm')
d.text((W // 2, 140), 'Sunday, November 8', font=f(sb, 30), fill=(130, 160, 210), anchor='mm')
y, col = 240, (60, 120, 220)
d.rounded_rectangle((30, y, W - 30, y + 150), 26, fill=(24, 36, 70))
d.rounded_rectangle((30, y, 46, y + 150), 8, fill=col)
d.text((70, y + 40), 'MESSAGES', font=f(sb, 28), fill=col, anchor='lm')
d.text((70, y + 100), '12 unread', font=f(xb, 40), fill=(240, 244, 255), anchor='lm')
d.rounded_rectangle((20, 440, W - 20, 730), 34, fill=(70, 22, 30))
d.rounded_rectangle((20, 440, 40, 730), 10, fill=(255, 90, 80))
d.text((W // 2 + 10, 510), 'MISSED CALL', font=f(xb, 46), fill=(255, 150, 140), anchor='mm')
d.text((W // 2 + 10, 605), 'MOM', font=f(xb, 112), fill=(255, 248, 244), anchor='mm')
d.text((W // 2 + 10, 692), '3 times', font=f(sb, 40), fill=(255, 200, 190), anchor='mm')
RA.mkdir(parents=True, exist_ok=True)
im.save(RA / 'man-hinh-nho-en11.png')
print('ok')

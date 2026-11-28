"""Tạo ảnh màn hình điện thoại dọc 540x1170 (tiếng Việt, nền tối, không cháy) cho cuộn v5. Chạy: python -I tao-man-hinh.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex' / 'man-hinh-nho.png'
W, H = 540, 1170
im = Image.new('RGB', (W, H), (10, 16, 34))
d = ImageDraw.Draw(im)
f = lambda ten, c: ImageFont.truetype(str(FONT / ten), c)  # noqa: E731
xb, sb = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-SemiBold.ttf'
d.text((W // 2, 70), '02:47', font=f(xb, 92), fill=(232, 240, 255), anchor='mm')
d.text((W // 2, 140), 'Chủ Nhật, 8 tháng 11', font=f(sb, 30), fill=(130, 160, 210), anchor='mm')
the = [(240, 'TIN NHẮN', '12 tin chưa đọc', (60, 120, 220)), (840, 'PIN', 'Còn 3 %', (230, 90, 70))]
for y, a, b, col in the:
    d.rounded_rectangle((30, y, W - 30, y + 150), 26, fill=(24, 36, 70))
    d.rounded_rectangle((30, y, 46, y + 150), 8, fill=col)
    d.text((70, y + 40), a, font=f(sb, 28), fill=col, anchor='lm')
    d.text((70, y + 100), b, font=f(xb, 40), fill=(240, 244, 255), anchor='lm')
# thẻ giữa: cuộc gọi nhỡ, chữ lớn ở đúng giữa màn hình để khung cận cuối vẫn đọc được
d.rounded_rectangle((20, 440, W - 20, 730), 34, fill=(70, 22, 30))
d.rounded_rectangle((20, 440, 40, 730), 10, fill=(255, 90, 80))
d.text((W // 2 + 10, 520), 'CUỘC GỌI NHỠ', font=f(xb, 46), fill=(255, 150, 140), anchor='mm')
d.text((W // 2 + 10, 610), 'Mẹ', font=f(xb, 104), fill=(255, 248, 244), anchor='mm')
d.text((W // 2 + 10, 690), '3 lần', font=f(sb, 40), fill=(255, 200, 190), anchor='mm')
RA.parent.mkdir(parents=True, exist_ok=True)
im.save(RA)
print(RA)

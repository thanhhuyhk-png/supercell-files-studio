"""B8 EP001 — ảnh bìa 1280x720 vẽ từ hình của chính phim (0 credit).
Khung lấy từ bản render 1080p (khung-O4.png = khung 510). Trái: khung 3D O1i (lốc ập vào khu dân cư). Phải: mặt cắt O4 (nhà gỗ, tầng hầm giữ người). Chữ: 17 MIN / WARNING.
python -I tap/EP001-joplin-2011/thumbnail/ve_bia.py   (từ gốc dự án)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
G = Path(__file__).resolve().parents[3]
F = G / 'studio/public/fonts'
W, H, X = 1280, 720, 780  # X = mép chia
a = Image.open(G / 'studio/public/EP001-joplin-2011/3d/o1i/0100.jpg').convert('RGB')
a = a.crop((330, 0, 330 + int(1080 * X / H), 1080)).resize((X, H), Image.LANCZOS)
a = ImageEnhance.Contrast(a).enhance(1.35); a = ImageEnhance.Brightness(a).enhance(1.12)
b = Image.open(G / 'tap/EP001-joplin-2011/thumbnail/khung-O4.png').convert('RGB')
bw = int(1080 * (W - X) / H); cx = 935
b = b.crop((cx - bw // 2, 0, cx + bw // 2, 1080)).resize((W - X, H), Image.LANCZOS)
b = ImageEnhance.Contrast(b).enhance(1.25)
M = Image.new('RGB', (W, H)); M.paste(a, (0, 0)); M.paste(b, (X, 0))
# quầng sáng teal quanh tầng hầm (chỗ duy nhất còn sáng)
k = (W - X) / bw  # hộp tầng hầm trong khung O4 1080p: x 590–1280, y 530–810
bx0, bx1 = X + int((590 - (cx - bw // 2)) * k), X + int((1280 - (cx - bw // 2)) * k)
by0, by1 = int(530 * H / 1080), int(810 * H / 1080)
glow = Image.new('L', (W, H)); gd = ImageDraw.Draw(glow); gd.rectangle((bx0, by0, bx1, by1), outline=255, width=16)
glow = glow.filter(ImageFilter.GaussianBlur(28))
M = Image.composite(Image.new('RGB', (W, H), '#3FD1C7'), M, glow.point(lambda v: v * 0.8))
d = ImageDraw.Draw(M)
d.rectangle((bx0, by0, bx1, by1), outline='#3FD1C7', width=5)
d.rectangle((X - 3, 0, X + 3, H), fill='#F2A93B')
# chữ
def chu(xy, t, f, fill):
    d.text((xy[0] + 5, xy[1] + 6), t, font=f, fill='#05141A')
    d.text(xy, t, font=f, fill=fill)
f1 = ImageFont.truetype(str(F / 'Montserrat-Black.ttf'), 150)
f2 = ImageFont.truetype(str(F / 'Montserrat-Black.ttf'), 86)
f3 = ImageFont.truetype(str(F / 'IBMPlexMono-Medium.ttf'), 40)
chu((40, 470), '17 MIN', f1, '#F2A93B')
chu((46, 615), 'WARNING', f2, '#F2F5F4')
d.rounded_rectangle((X - 250, 30, X - 30, 90), 8, fill='#0D1F26', outline='#3FD1C7', width=3)
d.text((X - 232, 38), '5:34 PM', font=f3, fill='#3FD1C7')
out = G / 'tap/EP001-joplin-2011/thumbnail'
M.save(out / 'bia-1280.jpg', quality=92)
M.resize((320, 180), Image.LANCZOS).save(out / 'bia-320.png')
print(bx0, by0, bx1, by1, (out / 'bia-1280.jpg').stat().st_size // 1024, 'KB')

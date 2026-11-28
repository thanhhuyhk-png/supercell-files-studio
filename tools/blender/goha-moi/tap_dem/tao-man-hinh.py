"""Ảnh màn hình điện thoại (tiếng Anh) cho storyboard tập "Thức trắng đêm trước ngày lớn". Chạy: python -I tao-man-hinh.py

Mỗi ảnh 540x1170 (đúng tỉ lệ mặt kính của điện thoại trong rig). Chữ chỉ lấy đúng chữ trong kich-ban-v2.md; chữ chính to để còn
đọc được khi khung thu về 360 px. Ra: studio/out/goha-moi/tap-dem/tex/man-<ten>.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'tex'
XB, SB = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-SemiBold.ttf'
W, H = 540, 1170
TIM = (168, 110, 255)
TIM_SANG = (214, 178, 255)
TRANG = (246, 242, 255)


def f(ten, c):
    return ImageFont.truetype(str(FONT / ten), c)


def nen(tren, duoi):
    """Nền dọc chuyển màu (trên → dưới)."""
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(tren[i] * (1 - t) + duoi[i] * t) for i in range(3)))
    return im


def quang(im, tam, r, mau, manh=0.55):
    """Quầng mờ tròn (vầng sáng sau avatar)."""
    lop = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(lop).ellipse((tam[0] - r, tam[1] - r, tam[0] + r, tam[1] + r), fill=mau)
    lop = lop.filter(ImageFilter.GaussianBlur(r * 0.45))
    return Image.blend(im, Image.composite(lop, im, lop.convert('L')), manh)


def vua(d, chu, co, rong_max, ten=XB):
    """Cỡ chữ lớn nhất (≤ co) để `chu` nằm gọn trong rong_max px."""
    while co > 20 and d.textlength(chu, font=f(ten, co)) > rong_max:
        co -= 2
    return f(ten, co)


def avatar(d, tam, r, chu='M'):
    d.ellipse((tam[0] - r, tam[1] - r, tam[0] + r, tam[1] + r), fill=(120, 72, 210), outline=TIM_SANG, width=6)
    d.text(tam, chu, font=f(XB, int(r * 1.15)), fill=TRANG, anchor='mm')


def luu(im, ten):
    RA.mkdir(parents=True, exist_ok=True)
    im.save(RA / f'man-{ten}.png')
    print('ok', ten)


def k1_cuoc_goi():
    """STT 2: MOM gọi đến (tím), nút tắt đỏ / nghe xanh, không chữ thừa."""
    im = quang(nen((52, 22, 92), (14, 8, 30)), (W // 2, 330), 210, (190, 120, 255), 0.7)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 110), 'INCOMING CALL', font=f(XB, 50), fill=TIM_SANG, anchor='mm')
    avatar(d, (W // 2, 290), 105)
    d.text((W // 2, 500), 'MOM', font=f(XB, 170), fill=TRANG, anchor='mm')
    # nút tắt (đỏ) / nghe (xanh) đặt cao, ngay dưới chữ MOM: ngón cái chạm được, cẳng tay không che
    yb = 730
    for x, mau in ((140, (236, 70, 78)), (W - 140, (70, 200, 120))):
        d.ellipse((x - 78, yb - 78, x + 78, yb + 78), fill=mau)
    for x, quay in ((140, 135), (W - 140, -45)):  # biểu tượng ống nghe đơn giản (vòng cung), không chữ
        d.arc((x - 40, yb - 40, x + 40, yb + 40), quay - 60, quay + 60, fill=TRANG, width=14)
    luu(im, 'k1-cuoc-goi')


def k2_tin_thoai():
    """STT 10: 2:47 AM, tin thoại MOM lúc 11:02 PM, VOICEMAIL 0:09, chữ chép lời; nút phát (tam giác) chưa bấm."""
    im = nen((40, 16, 58), (16, 8, 26))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 92), '2:47 AM', font=f(XB, 92), fill=(236, 226, 255), anchor='mm')
    d.rounded_rectangle((18, 200, W - 18, 1060), 38, fill=(72, 30, 92))
    d.rounded_rectangle((18, 200, W - 18, 1060), 38, outline=(232, 120, 200), width=4)
    avatar(d, (110, 300), 58)
    d.text((196, 278), 'MOM', font=f(XB, 84), fill=TRANG, anchor='lm')
    d.text((198, 342), '11:02 PM', font=f(SB, 36), fill=(255, 170, 220), anchor='lm')
    d.text((W // 2, 450), 'VOICEMAIL 0:09', font=f(XB, 50), fill=(255, 150, 214), anchor='mm')
    # sóng âm tĩnh (vạch) + nút phát
    import math
    for i in range(22):
        x = 150 + i * 15
        h = 14 + 34 * abs(math.sin(i * 0.9)) * (1 - abs(i - 11) / 14)
        d.rounded_rectangle((x, 545 - h, x + 8, 545 + h), 4, fill=(232, 150, 214))
    d.ellipse((50, 500, 130, 590), fill=(232, 120, 200))
    d.polygon([(78, 522), (78, 568), (114, 545)], fill=(40, 14, 52))
    dong = ['"Nothing urgent.', 'Just wanted to', 'hear your voice."']
    ft = min((vua(d, s_, 72, W - 2 * 44) for s_ in dong), key=lambda x: x.size)
    for i, s_ in enumerate(dong):
        d.text((44, 690 + i * 108), s_, font=ft, fill=(255, 238, 250), anchor='lm')
    luu(im, 'k2-tin-thoai')


def k4_nhan_tin():
    """STT 16: khung nhắn tin tới MOM, ô gõ dở 'Hi Mom' có con trỏ, giờ 4:01 AM."""
    im = nen((30, 14, 52), (12, 6, 22))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 70), '4:01 AM', font=f(XB, 84), fill=(226, 216, 250), anchor='mm')
    d.rectangle((0, 130, W, 280), fill=(56, 26, 96))
    avatar(d, (100, 205), 58)
    d.text((184, 205), 'MOM', font=f(XB, 120), fill=TRANG, anchor='lm')
    # ô gõ ở giữa màn hình (hai ngón cái ôm hai bên, cẳng tay không che), nút gửi ngay dưới
    yo = 420
    d.rounded_rectangle((20, yo - 85, W - 20, yo + 85), 70, fill=(250, 246, 255))
    d.text((60, yo), 'Hi Mom', font=f(XB, 104), fill=(40, 20, 70), anchor='lm')
    w = d.textlength('Hi Mom', font=f(XB, 104))
    d.rectangle((68 + w, yo - 52, 76 + w, yo + 52), fill=(150, 90, 255))
    d.ellipse((W // 2 - 70, yo + 120, W // 2 + 70, yo + 260), fill=TIM)
    d.polygon([(W // 2 - 22, yo + 160), (W // 2 - 22, yo + 220), (W // 2 + 34, yo + 190)], fill=TRANG)
    luu(im, 'k4-nhan-tin')


def k5_man_khoa(chu_dau):
    """STT 21: màn hình khoá bình minh, ô lịch '<TOMORROW|TODAY> · MEETING 8:00 AM' (chữ đầu to)."""
    im = nen((54, 66, 92), (22, 26, 40))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 300, W - 24, 760), 44, fill=(28, 32, 52))
    d.rounded_rectangle((24, 300, W - 24, 760), 44, outline=(150, 166, 210), width=4)
    d.rounded_rectangle((24, 300, 52, 760), 14, fill=TIM)
    d.text((W // 2, 160), '6:00 AM', font=f(XB, 100), fill=(226, 232, 250), anchor='mm')
    d.text((W // 2 + 14, 440), f'{chu_dau} ·', font=vua(d, f'{chu_dau} ·', 120, W - 110), fill=TRANG, anchor='mm')
    d.text((W // 2 + 14, 620), 'MEETING', font=f(XB, 84), fill=(214, 222, 255), anchor='mm')
    d.text((W // 2 + 14, 706), '8:00 AM', font=f(XB, 64), fill=(176, 190, 236), anchor='mm')
    luu(phan_chieu(im), f'k5-{chu_dau.lower()}')


def phan_chieu(im):
    """Phản chiếu mờ trên mặt kính lúc bình minh: một vệt sáng xám xanh chéo (cửa sổ bên trái) bị khối đầu đèn lồng che thành
    bóng tối hình đèn lồng, đáy bóng có đốm lửa ấm nhỏ (đèn đầu chỉ còn đốm ở cổ). Vẽ thẳng vào ảnh màn hình."""
    lop = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(lop)
    d.polygon([(0, 80), (W, -120), (W, 520), (0, 760)], fill=60)  # vệt sáng cửa sổ
    lop = lop.filter(ImageFilter.GaussianBlur(60))
    bong = Image.new('L', (W, H), 0)
    db = ImageDraw.Draw(bong)
    cx, cy = 330, 300
    db.ellipse((cx - 150, cy - 190, cx + 150, cy + 190), fill=255)  # khối đầu đèn lồng
    db.rounded_rectangle((cx - 60, cy - 235, cx + 60, cy - 185), 14, fill=255)  # nắp
    bong = bong.filter(ImageFilter.GaussianBlur(18))
    lop = Image.composite(Image.new('L', (W, H), 0), lop, bong)
    sang = Image.new('RGB', (W, H), (190, 205, 230))
    im = Image.composite(sang, im, lop.point(lambda v: int(v * 0.85)))
    # nét múi lụa rất mờ trong bóng + đốm lửa ở đáy
    d2 = ImageDraw.Draw(im, 'RGBA')
    for k in (-90, -30, 30, 90):
        d2.arc((cx - abs(k) - 20, cy - 190, cx + abs(k) + 20, cy + 190), 90 if k < 0 else 270, 270 if k < 0 else 90,
               fill=(120, 140, 170, 40), width=3)
    ember = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(ember).ellipse((cx - 22, cy + 160, cx + 22, cy + 196), fill=(255, 168, 80))
    ember = ember.filter(ImageFilter.GaussianBlur(9))
    from PIL import ImageChops
    return ImageChops.add(im, ember)


def k6_mom():
    """STT 25–26: điện thoại ngửa trên bàn họp, MOM gọi (tím, chỉ một chữ)."""
    im = quang(nen((60, 24, 104), (18, 8, 34)), (W // 2, 420), 230, (200, 130, 255), 0.8)
    d = ImageDraw.Draw(im)
    avatar(d, (W // 2, 330), 120)
    d.text((W // 2, 640), 'MOM', font=vua(d, 'MOM', 230, W - 24), fill=TRANG, anchor='mm')
    for x, mau in ((140, (236, 70, 78)), (W - 140, (70, 200, 120))):
        d.ellipse((x - 70, 960 - 70, x + 70, 960 + 70), fill=mau)
    luu(im, 'k6-mom')


if __name__ == '__main__':
    k1_cuoc_goi()
    k2_tin_thoai()
    k4_nhan_tin()
    k5_man_khoa('TODAY')
    k5_man_khoa('TOMORROW')
    k6_mom()

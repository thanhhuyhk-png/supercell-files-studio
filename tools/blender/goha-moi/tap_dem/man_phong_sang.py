"""Ảnh màn hình điện thoại của nhóm phong-sang (S10, S21) cho tập "Thức trắng đêm trước ngày lớn". Chạy: python -I man_phong_sang.py

Cùng khuôn với tao-man-hinh.py (540x1170, BeVietnamPro), chỉ chữ tiếng Anh có trong kich-ban-v2.md. Ra studio/out/goha-moi/tap-dem/tex/:
- man-phong-sang-tin-thoai.png  (S10) tin thoại MOM 11:02 PM lúc 2:47 AM; chữ chép lời to hơn K2 (5 dòng ngắn, chữ trắng trên nền tối),
                                 nút phát dời sang phải (ngón cái phải đặt cạnh, không bấm).
- man-phong-sang-lich-NNNN.png  (S21) chuỗi ảnh mỗi khung 1..N: màn hình khoá bình minh, ô lịch TOMORROW lật kiểu bảng lật thành
                                 TODAY (không còn dấu chấm sau chữ), MEETING 8:00 AM giữ nguyên; phản chiếu mờ đầu đèn lồng (đốm ở cổ
                                 yếu, chập chờn) nằm dưới ô lịch, trôi nhẹ theo khung (không đè chữ).
Mốc lật S21 đọc từ nhip.json: bắt đầu ở chữ "Now", lật xong đúng đầu chữ "today.".
"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
TAP = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
RA = TAP / 'tex'
XB, SB = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-SemiBold.ttf'
W, H = 540, 1170
TIM = (168, 110, 255)
TIM_SANG = (214, 178, 255)
TRANG = (246, 242, 255)
# nút phát S10 (px): canh_phong_sang.py đặt ngón cái phải cạnh nút này (đổi px -> mét trên mặt kính)
NUT_PHAT = (452, 452, 50)
# ô chữ đầu ô lịch S21 (px): vùng lật
O_CHU = (60, 345, W - 36, 505)


def f(ten, c):
    return ImageFont.truetype(str(FONT / ten), c)


def nen(tren, duoi):
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(tren[i] * (1 - t) + duoi[i] * t) for i in range(3)))
    return im


def vua(d, chu, co, rong_max, ten=XB):
    while co > 20 and d.textlength(chu, font=f(ten, co)) > rong_max:
        co -= 2
    return f(ten, co)


def avatar(d, tam, r, chu='M'):
    d.ellipse((tam[0] - r, tam[1] - r, tam[0] + r, tam[1] + r), fill=(120, 72, 210), outline=TIM_SANG, width=6)
    d.text(tam, chu, font=f(XB, int(r * 1.15)), fill=TRANG, anchor='mm')


def luu(im, ten):
    RA.mkdir(parents=True, exist_ok=True)
    im.save(RA / f'man-{ten}.png')


# ----------------------------------------------------------------------------- S10
def tin_thoai():
    """2:47 AM; thẻ tin thoại: MOM · 11:02 PM · VOICEMAIL 0:09 + sóng âm + nút phát (phải); chép lời 5 dòng ngắn chữ to."""
    im = nen((40, 16, 58), (14, 6, 22))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 78), '2:47 AM', font=f(XB, 96), fill=(236, 226, 255), anchor='mm')
    d.rounded_rectangle((16, 160, W - 16, 1150), 38, fill=(66, 28, 86))
    d.rounded_rectangle((16, 160, W - 16, 1150), 38, outline=(232, 120, 200), width=4)
    avatar(d, (96, 252), 54)
    d.text((172, 232), 'MOM', font=f(XB, 88), fill=TRANG, anchor='lm')
    d.text((174, 300), '11:02 PM', font=f(SB, 38), fill=(255, 170, 220), anchor='lm')
    d.text((44, 392), 'VOICEMAIL 0:09', font=f(XB, 40), fill=(255, 150, 214), anchor='lm')
    for i in range(20):  # sóng âm tĩnh (chưa phát)
        x = 46 + i * 17
        h = 10 + 30 * abs(math.sin(i * 0.9)) * (1 - abs(i - 10) / 13)
        d.rounded_rectangle((x, 470 - h, x + 9, 470 + h), 4, fill=(232, 150, 214))
    x, y, r = NUT_PHAT
    d.ellipse((x - r, y - r, x + r, y + r), fill=(232, 120, 200))
    d.polygon([(x - 16, y - 24), (x - 16, y + 24), (x + 24, y)], fill=(40, 14, 52))
    # chép lời: nền tối riêng để chữ trắng tương phản cao
    d.rounded_rectangle((30, 560, W - 30, 1126), 28, fill=(30, 10, 42))
    dong = ['"Nothing', 'urgent.', 'Just wanted', 'to hear', 'your voice."']  # 5 dòng ngắn: chữ to gấp ~1,5 lần K2
    ft = min((vua(d, s_, 96, W - 2 * 46) for s_ in dong), key=lambda x: x.size)
    for i, s_ in enumerate(dong):
        d.text((46, 622 + i * 106), s_, font=ft, fill=(255, 244, 252), anchor='lm')
    luu(im, 'phong-sang-tin-thoai')
    return ft.size


# ----------------------------------------------------------------------------- S21
def o_chu(chu, nen_o=(28, 32, 52)):
    """Ảnh ô chữ đầu ô lịch (vùng O_CHU), chữ lớn nhất vừa ô, không dấu chấm."""
    w, h = O_CHU[2] - O_CHU[0], O_CHU[3] - O_CHU[1]
    im = Image.new('RGB', (w, h), nen_o)
    d = ImageDraw.Draw(im)
    d.text((w // 2, h // 2), chu, font=vua(d, chu, 124, w - 30), fill=TRANG, anchor='mm')
    return im


def man_khoa_nen():
    im = nen((54, 66, 92), (22, 26, 40))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 150), '6:00 AM', font=f(XB, 100), fill=(226, 232, 250), anchor='mm')
    d.rounded_rectangle((24, 300, W - 24, 760), 44, fill=(28, 32, 52))
    d.rounded_rectangle((24, 300, W - 24, 760), 44, outline=(150, 166, 210), width=4)
    d.rounded_rectangle((24, 300, 52, 760), 14, fill=TIM)
    d.text((W // 2 + 14, 610), 'MEETING', font=f(XB, 84), fill=(214, 222, 255), anchor='mm')
    d.text((W // 2 + 14, 698), '8:00 AM', font=f(XB, 64), fill=(176, 190, 236), anchor='mm')
    return im


def lat(cu, moi, p):
    """Bảng lật: p 0..1. Nửa trên chữ cũ gập xuống lộ nửa trên chữ mới; qua giữa, nửa dưới chữ mới mở xuống che nửa dưới cũ."""
    w, h = cu.size
    hh = h // 2
    out = Image.new('RGB', (w, h))
    out.paste(moi.crop((0, 0, w, hh)), (0, 0))
    out.paste(cu.crop((0, hh, w, h)), (0, hh))
    d = ImageDraw.Draw(out)
    if p < 0.5:
        k = math.cos(math.pi * p)
        sh = max(1, int(hh * k))
        tam = cu.crop((0, 0, w, hh)).resize((w, sh))
        toi = Image.new('RGB', tam.size, (0, 0, 0))
        tam = Image.blend(tam, toi, 0.45 * (1 - k))
        out.paste(tam, (0, hh - sh))
    else:
        k = -math.cos(math.pi * p)
        sh = max(1, int(hh * k))
        tam = moi.crop((0, hh, w, h)).resize((w, sh))
        toi = Image.new('RGB', tam.size, (0, 0, 0))
        tam = Image.blend(tam, toi, 0.45 * (1 - k))
        out.paste(tam, (0, hh))
    d.line([(0, hh), (w, hh)], fill=(12, 14, 24), width=3)  # khe giữa bảng lật
    return out


def phan_chieu(im, dx, dy, ember):
    """Phản chiếu mờ trên kính: vệt sáng cửa sổ chéo, khối tối hình đèn lồng ở nửa dưới màn hình (dưới ô lịch), đốm lửa ấm
    nhỏ ở đáy khối (đèn đầu chỉ còn đốm ở cổ). ember 0..1 = độ sáng đốm (chập chờn)."""
    lop = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(lop)
    d.polygon([(0, 260 + dy), (W, 60 + dy), (W, 700 + dy), (0, 940 + dy)], fill=58)
    lop = lop.filter(ImageFilter.GaussianBlur(60))
    bong = Image.new('L', (W, H), 0)
    db = ImageDraw.Draw(bong)
    cx, cy = 300 + dx, 900 + dy
    db.ellipse((cx - 140, cy - 175, cx + 140, cy + 175), fill=255)
    db.rounded_rectangle((cx - 56, cy - 218, cx + 56, cy - 170), 14, fill=255)
    bong = bong.filter(ImageFilter.GaussianBlur(18))
    lop = Image.composite(Image.new('L', (W, H), 0), lop, bong)
    im = Image.composite(Image.new('RGB', (W, H), (190, 205, 230)), im, lop.point(lambda v: int(v * 0.85)))
    d2 = ImageDraw.Draw(im, 'RGBA')
    for k in (-84, -28, 28, 84):
        d2.arc((cx - abs(k) - 18, cy - 175, cx + abs(k) + 18, cy + 175), 90 if k < 0 else 270, 270 if k < 0 else 90,
               fill=(120, 140, 170, 36), width=3)
    e = Image.new('RGB', (W, H), (0, 0, 0))
    a = 0.35 + 0.65 * ember
    ImageDraw.Draw(e).ellipse((cx - 20, cy + 140, cx + 20, cy + 172), fill=(int(255 * a), int(160 * a), int(76 * a)))
    return ImageChops.add(im, e.filter(ImageFilter.GaussianBlur(9)))


def lich(n, f_lat0, f_lat1):
    """Chuỗi ảnh S21: khung 1..n (Blender), lật trong [f_lat0, f_lat1] khung cục bộ."""
    nen_ = man_khoa_nen()
    cu, moi = o_chu('TOMORROW'), o_chu('TODAY')
    R = random.Random(21)
    ember = 0.5
    for i in range(n):
        p = min(1.0, max(0.0, (i - f_lat0) / max(1, f_lat1 - f_lat0)))
        im = nen_.copy()
        im.paste(cu if p <= 0 else (moi if p >= 1 else lat(cu, moi, p)), O_CHU[:2])
        ember = 0.75 * ember + 0.25 * R.random()  # đốm yếu chập chờn
        t = i / max(1, n - 1)
        im = phan_chieu(im, int(-10 + 22 * t), int(6 - 14 * t), ember * 0.7)
        luu(im, f'phong-sang-lich-{i + 1:04d}')


def main():
    nhip = json.loads((TAP / 'nhip.json').read_text(encoding='utf-8'))
    c = next(x for x in nhip['canh'] if x['id'] == 'S21')
    tu = {w.lower().strip('.,'): (a, b) for w, a, b in c['tu']}
    co = tin_thoai()
    f0, f1 = tu['now'][0] + 2, tu['today'][0]
    lich(c['n'], f0, f1)
    print(f'ok tin-thoai ({co}px), lich {c["n"]} khung, lat {f0}->{f1}')


if __name__ == '__main__':
    main()

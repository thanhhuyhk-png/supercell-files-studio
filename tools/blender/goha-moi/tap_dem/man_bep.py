"""Ảnh màn hình điện thoại cho các cảnh bếp 4 AM (S15, S16) của tập "Thức trắng đêm trước ngày lớn". Chạy: python -I man_bep.py

S15: danh bạ cuộn (hàng không chữ, chỉ vạch mờ) chậm dần tới hàng MOM, hàng MOM sáng lên, ngón cái chạm, mở khung nhắn tin.
S16: khung nhắn tin tới MOM, ô gõ: con trỏ nhấp nháy, gõ `Hi Mom` từng chữ, giữ, xoá từng chữ, ô trống; giờ 4:00 AM -> 4:01 AM.
Chữ trên màn hình chỉ có chữ của kịch bản (`MOM`, `Hi Mom`, `4:01 AM`; `4:00` là giờ trước khi nhảy số). Không nút gửi.

Ra: studio/out/goha-moi/tap-dem/tex/man-bep-<trạng thái>.png (540x1170, cỡ mặt kính của rig) và tex/man-bep-lich.json
{ "S15": [tên trạng thái theo từng khung cục bộ], "S16": [...] } để canh_bep.py đổi ảnh theo khung.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'tex'
XB = 'BeVietnamPro-ExtraBold.ttf'
W, H = 540, 1170
TIM = (168, 110, 255)
TIM_SANG = (214, 178, 255)
TRANG = (246, 242, 255)
CHU_O = (40, 20, 70)
CON_TRO = (150, 90, 255)

# S16: khung gõ / xoá (khung cục bộ). Gõ ~5 khung một chữ (ngập ngừng trước "M"), giữ ~1 s, xoá chậm dần.
GO = [(10, 'H'), (16, 'Hi'), (21, 'Hi '), (28, 'Hi M'), (33, 'Hi Mo'), (38, 'Hi Mom')]
XOA = [(66, 'Hi Mo'), (73, 'Hi M'), (80, 'Hi '), (86, 'Hi'), (93, 'H'), (100, '')]
DOI_GIO = 52  # 4:00 AM -> 4:01 AM khi đang giữ chữ (thời gian trôi trong lúc ngập ngừng)
N16 = 118
# S15: cuộn tới MOM (lời: "Your thumb finds Mom's name."): cuộn 0..30, MOM sáng 31, chạm 44, mở khung nhắn 47
N15, CUON_HET, MOM_SANG, CHAM, MO_KHUNG = 62, 30, 31, 44, 47
HANG, MOM_I = 150, 11  # chiều cao hàng danh bạ (px), chỉ số hàng MOM


def f(c):
    return ImageFont.truetype(str(FONT / XB), c)


def nen(tren, duoi):
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(tren[i] * (1 - t) + duoi[i] * t) for i in range(3)))
    return im


def avatar(d, tam, r, chu='M'):
    d.ellipse((tam[0] - r, tam[1] - r, tam[0] + r, tam[1] + r), fill=(120, 72, 210), outline=TIM_SANG, width=6)
    d.text(tam, chu, font=f(int(r * 1.15)), fill=TRANG, anchor='mm')


def luu(im, ten, da_co):
    if ten not in da_co:
        im.save(RA / f'man-bep-{ten}.png')
        da_co.add(ten)
    return ten


# ----------------------------------------------------------------------------- S16 khung nhắn tin
def khung_nhan(gio, chu, con_tro):
    """Khung nhắn tới MOM: giờ ở đầu, dải MOM, ô gõ giữa màn hình (ngay trên hai ngón cái), không nút gửi."""
    im = nen((30, 14, 52), (12, 6, 22))
    d = ImageDraw.Draw(im)
    if gio:
        d.text((W // 2, 70), gio, font=f(84), fill=(226, 216, 250), anchor='mm')
    d.rectangle((0, 130, W, 280), fill=(56, 26, 96))
    avatar(d, (100, 205), 58)
    d.text((184, 205), 'MOM', font=f(120), fill=TRANG, anchor='lm')
    yo = 420
    d.rounded_rectangle((20, yo - 85, W - 20, yo + 85), 70, fill=(250, 246, 255))
    w = d.textlength(chu, font=f(104)) if chu else 0
    if chu:
        d.text((60, yo), chu, font=f(104), fill=CHU_O, anchor='lm')
    if con_tro:
        x = 60 + w + (8 if chu else 0)
        d.rectangle((x, yo - 52, x + 8, yo + 52), fill=CON_TRO)
    return im


def chu_tai(i):
    chu = ''
    for k, c in GO + XOA:
        if i >= k:
            chu = c
    return chu


def lich_s16(da_co):
    lich = []
    for i in range(N16):
        chu = chu_tai(i)
        moi_go = any(0 <= i - k < 6 for k, _ in GO + XOA)  # vừa gõ/xoá: con trỏ sáng liền như máy thật
        con_tro = moi_go or (i // 9) % 2 == 0  # nhấp nháy ~1,7 lần/giây
        gio = '4:01 AM' if i >= DOI_GIO else '4:00 AM'
        ten = f"s16-{gio[:4].replace(':', '')}-{chu.replace(' ', '_') or 'trong'}-{int(con_tro)}"
        if ten not in da_co:
            luu(khung_nhan(gio, chu, con_tro), ten, da_co)
        lich.append(ten)
    return lich


# ----------------------------------------------------------------------------- S15 danh bạ cuộn tới MOM
def _em_ra(t):
    return 1 - (1 - t) ** 3


def danh_ba(lech, mom_sang, cham):
    """Danh bạ: hàng không chữ (avatar tròn màu + vạch mờ), riêng hàng MOM có chữ. lech = px đã cuộn."""
    im = nen((24, 12, 42), (10, 6, 20))
    d = ImageDraw.Draw(im)
    mau_av = [(70, 96, 150), (130, 80, 120), (80, 120, 110), (150, 110, 70), (96, 80, 150)]
    y0 = 150 - lech
    for i in range(MOM_I + 6):
        y = y0 + i * HANG
        if y < -HANG or y > H + HANG:
            continue
        tam = (90, y + HANG // 2)
        if i == MOM_I:
            if mom_sang:
                d.rounded_rectangle((10, y + 8, W - 10, y + HANG - 8), 30, fill=(66, 32, 112) if not cham else (96, 52, 160))
            avatar(d, tam, 50)
            d.text((170, tam[1]), 'MOM', font=f(96), fill=TRANG, anchor='lm')
        else:
            c = mau_av[i % len(mau_av)]
            d.ellipse((tam[0] - 46, tam[1] - 46, tam[0] + 46, tam[1] + 46), fill=c)
            dai = 170 + (i * 67) % 150
            d.rounded_rectangle((170, tam[1] - 18, 170 + dai, tam[1] + 18), 18, fill=(70, 60, 96))
        d.line([(170, y + HANG - 1), (W - 30, y + HANG - 1)], fill=(44, 34, 64), width=2)
    d.rectangle((0, 0, W, 110), fill=(20, 10, 36))  # đầu danh bạ: thanh tìm kiếm không chữ
    d.rounded_rectangle((30, 28, W - 30, 86), 29, fill=(48, 36, 72))
    d.ellipse((52, 42, 80, 70), outline=(150, 130, 190), width=5)
    d.line([(77, 67), (90, 80)], fill=(150, 130, 190), width=5)
    return im


def lich_s15(da_co):
    cuoi = 150 + MOM_I * HANG + HANG // 2 - 585  # px để hàng MOM nằm giữa màn hình
    lich = []
    for i in range(N15):
        if i >= MO_KHUNG:
            con_tro = ((i - MO_KHUNG) // 9) % 2 == 0
            ten = luu(khung_nhan('', '', con_tro), f's15-mo-{int(con_tro)}', da_co)
        else:
            t = min(1.0, i / CUON_HET)
            lech = round(cuoi * _em_ra(t))
            ten = f's15-cuon-{lech:04d}-{int(i >= MOM_SANG)}{int(i >= CHAM)}'
            if ten not in da_co:
                luu(danh_ba(lech, i >= MOM_SANG, i >= CHAM), ten, da_co)
        lich.append(ten)
    return lich


def main():
    RA.mkdir(parents=True, exist_ok=True)
    da_co = set()
    lich = {'S15': lich_s15(da_co), 'S16': lich_s16(da_co)}
    (RA / 'man-bep-lich.json').write_text(json.dumps(lich, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'ok {len(da_co)} anh, S15 {len(lich["S15"])} khung, S16 {len(lich["S16"])} khung')


if __name__ == '__main__':
    main()

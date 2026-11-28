"""Ảnh sơ đồ khoa học + ô đèn tổng đài cho tập "Thức trắng đêm trước ngày lớn" (EN). Chạy: python -I man_so_do.py

Chỉ chữ tiếng Anh có trong cột "Chữ trên hình" của kich-ban-v2.md: `REACTION TEST`, `SOME TESTS`, `0.05% BAC`, `HAND-EYE TEST`,
`0.10% BAC`, `INCOMING`. Phần chuyển động (thanh tụt, bóng trượt, chấm bám đường cong, đèn gọi) dựng 3D trong Blender theo đúng các
hằng số bố cục ở đầu file này (canh_so_do.py, canh_tong_dai.py import file này để lấy hằng số; PIL chỉ nạp khi chạy thẳng).
Ra: studio/out/goha-moi/tap-dem/tex/man-so-do-<tên>.png
"""
import math
from pathlib import Path

GOC = Path(__file__).resolve().parents[4]
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'tex'
FONT = GOC / 'studio' / 'public' / 'fonts'

# ----------------------------------------------------------------------------- bố cục (toạ độ chuẩn hoá u trái→phải, v dưới→trên)
# bảng REACTION TEST (16:9)
PX_W, PX_H = 1600, 900
RX_TRACK = (0.07, 0.60, 0.47, 0.12)      # rãnh bóng: u0, u1, v giữa, cao
RX_DICH = (0.43, 0.50)                   # ô đích trên rãnh (u)
RX_GAUGE = (0.665, 0.755, 0.10, 0.80)    # khung thanh phản ứng: u0, u1, v0, v1
RX_BAC = 0.30                            # vạch 0.05% BAC (v)
# màn HAND-EYE TEST (16:9)
HE_VUNG = (0.06, 0.94, 0.08, 0.80)       # vùng đồ thị
HE_BAC = 0.17                            # vạch 0.10% BAC (v)


def he_cong(u):
    """Đường cong mục tiêu của bài tay–mắt: v theo u (chung cho ảnh và cho chấm 3D)."""
    return 0.47 + 0.2 * math.sin(2 * math.pi * 1.35 * (u - HE_VUNG[0]) / (HE_VUNG[1] - HE_VUNG[0]) + 0.5)


# ----------------------------------------------------------------------------- vẽ (chỉ khi chạy thẳng)
NEN = (16, 12, 34)
TIM = (168, 110, 255)
TIM_SANG = (214, 178, 255)
TRANG = (240, 236, 255)
HO_PHACH = (255, 176, 84)


def _f(c, ten='BeVietnamPro-ExtraBold.ttf'):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT / ten), c)


def _xy(u, v, w=PX_W, h=PX_H):
    return (u * w, (1 - v) * h)


def _nen(w, h):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(round(NEN[i] * (1.15 - 0.4 * t)) for i in range(3)))
    return im


def _net_dut(d, a, b, mau, rong, dai=26, ho=16):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0)
    k = 0.0
    while k < L:
        e = min(L, k + dai)
        d.line([(x0 + (x1 - x0) * k / L, y0 + (y1 - y0) * k / L), (x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)], fill=mau, width=rong)
        k = e + ho


def bang_phan_xa():
    from PIL import ImageDraw, ImageFilter
    im = _nen(PX_W, PX_H)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 18, PX_W - 18, PX_H - 18), 34, outline=(70, 50, 120), width=6)
    d.text(_xy(0.06, 0.93), 'REACTION TEST', font=_f(104), fill=TRANG, anchor='la')
    # nhãn SOME TESTS: viên thuốc tím góc phải
    x0, y0 = _xy(0.70, 0.935)
    d.rounded_rectangle((x0, y0, x0 + 400, y0 + 92), 46, fill=(60, 36, 110), outline=TIM, width=4)
    d.text((x0 + 200, y0 + 47), 'SOME TESTS', font=_f(52, 'BeVietnamPro-SemiBold.ttf'), fill=TIM_SANG, anchor='mm')
    # rãnh bóng + vạch chia + ô đích
    u0, u1, vm, cao = RX_TRACK
    a, b = _xy(u0, vm + cao / 2), _xy(u1, vm - cao / 2)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), 54, fill=(30, 22, 58), outline=(110, 84, 190), width=5)
    for i in range(1, 12):
        x = _xy(u0 + (u1 - u0) * i / 12, 0)[0]
        d.line([(x, b[1] + 14), (x, b[1] + 34 + (12 if i % 3 == 0 else 0))], fill=(110, 84, 190), width=4)
    da, db = _xy(RX_DICH[0], vm + cao / 2 + 0.03), _xy(RX_DICH[1], vm - cao / 2 - 0.03)
    d.rounded_rectangle((da[0], da[1], db[0], db[1]), 16, outline=HO_PHACH, width=7)
    # khung thanh phản ứng + vạch chia
    g0, g1, gv0, gv1 = RX_GAUGE
    a, b = _xy(g0 - 0.008, gv1 + 0.012), _xy(g1 + 0.008, gv0 - 0.012)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), 20, fill=(26, 20, 50), outline=(110, 84, 190), width=6)
    for i in range(1, 10):
        y = _xy(0, gv0 + (gv1 - gv0) * i / 10)[1]
        d.line([(b[0] + 6, y), (b[0] + 26, y)], fill=(110, 84, 190), width=4)
    # vạch 0.05% BAC: nét đứt hổ phách cắt ngang khung + nhãn
    y = _xy(0, RX_BAC)[1]
    from PIL import Image
    lop = Image.new('L', im.size, 0)
    _net_dut(ImageDraw.Draw(lop), (a[0] - 40, y), (_xy(0.97, 0)[0], y), 255, 14)
    lop = lop.filter(ImageFilter.GaussianBlur(7)).point(lambda p: p * 0.6)
    im.paste(Image.new('RGB', im.size, HO_PHACH), (0, 0), lop)
    d = ImageDraw.Draw(im)
    _net_dut(d, (a[0] - 40, y), (_xy(0.97, 0)[0], y), HO_PHACH, 8)
    d.text((_xy(0.775, 0)[0], y - 22), '0.05% BAC', font=_f(58), fill=HO_PHACH, anchor='ls')
    im.save(RA / 'man-so-do-phan-xa.png')


def nhan_nut():
    """Mặt trước hộp nút thử phản xạ (đặt trên giường): chữ REACTION TEST."""
    from PIL import Image, ImageDraw
    w, h = 800, 220
    im = Image.new('RGB', (w, h), (34, 26, 58))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w - 10, h - 10), 30, outline=TIM, width=6)
    d.text((w / 2, h / 2 + 4), 'REACTION TEST', font=_f(78), fill=TRANG, anchor='mm')
    im.save(RA / 'man-so-do-nut.png')


def man_tay_mat():
    from PIL import ImageDraw
    im = _nen(PX_W, PX_H)
    d = ImageDraw.Draw(im)
    d.text(_xy(0.06, 0.935), 'HAND-EYE TEST', font=_f(100), fill=TRANG, anchor='la')
    u0, u1, v0, v1 = HE_VUNG
    a, b = _xy(u0, v1), _xy(u1, v0)
    d.rounded_rectangle((a[0] - 10, a[1] - 10, b[0] + 10, b[1] + 10), 22, fill=(24, 18, 46), outline=(80, 60, 140), width=4)
    for i in range(1, 8):
        x = _xy(u0 + (u1 - u0) * i / 8, 0)[0]
        d.line([(x, a[1]), (x, b[1])], fill=(44, 34, 80), width=2)
    for i in range(1, 6):
        y = _xy(0, v0 + (v1 - v0) * i / 6)[1]
        d.line([(a[0], y), (b[0], y)], fill=(44, 34, 80), width=2)
    pts = [_xy(u0 + (u1 - u0) * i / 400, he_cong(u0 + (u1 - u0) * i / 400)) for i in range(401)]
    for mau, r in (((120, 86, 210), 13), (TIM_SANG, 6)):
        for x, y in pts:
            d.ellipse((x - r, y - r, x + r, y + r), fill=mau)
    im.save(RA / 'man-so-do-tay-mat.png')


def vach_010():
    """Lớp phủ trong suốt: vạch 0.10% BAC (nét đứt hổ phách + nhãn), hiện dần ở cuối đoạn trôi."""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (PX_W, PX_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u0, u1, _, _ = HE_VUNG
    y = _xy(0, HE_BAC)[1]
    _net_dut(d, _xy(u0, HE_BAC), _xy(u1, HE_BAC), HO_PHACH + (255,), 9)
    x0 = _xy(0.09, 0)[0]
    d.rounded_rectangle((x0 - 14, y - 96, x0 + 380, y - 18), 18, fill=(16, 12, 34, 230))
    d.text((x0, y - 28), '0.10% BAC', font=_f(66), fill=HO_PHACH + (255,), anchor='ls')
    im.save(RA / 'man-so-do-bac-010.png')


def o_incoming():
    """Ô đèn gọi đến của bảng tổng đài: nền kem sáng (khi đèn sáng, ảnh nhân phát xạ), chữ INCOMING mực tối."""
    from PIL import Image, ImageDraw
    w, h = 480, 200
    im = Image.new('RGB', (w, h), (255, 214, 150))
    d = ImageDraw.Draw(im)
    for y in range(h):  # sáng giữa, mép tối như bóng đèn sau kính mờ
        t = abs(y - h / 2) / (h / 2)
        d.line([(0, y), (w, y)], fill=(255, round(214 - 60 * t * t), round(150 - 70 * t * t)))
    d.rounded_rectangle((6, 6, w - 6, h - 6), 22, outline=(120, 60, 20), width=8)
    d.text((w / 2, h / 2 + 4), 'INCOMING', font=_f(74), fill=(52, 20, 8), anchor='mm')
    im.save(RA / 'man-so-do-incoming.png')


def man_ngu_7_ngay():
    """Thay ảnh màn hình bàn của phòng ngủ (ảnh gốc của thế giới có chữ tiếng Việt): biểu đồ giấc ngủ 7 ngày tụt dần, KHÔNG chữ."""
    from PIL import Image, ImageDraw
    w, h = 1280, 720
    im = Image.new('RGB', (w, h), (14, 12, 32))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 70), fill=(24, 20, 52))
    for i, c in enumerate(((122, 90, 220), (255, 162, 74), (70, 56, 130))):
        d.rounded_rectangle((30 + i * 70, 22, 80 + i * 70, 48), 12, fill=c)
    for i in range(1, 8):
        d.line((70, 90 + i * 70, w - 40, 90 + i * 70), fill=(36, 30, 70), width=2)
    gia = [6.5, 5.9, 5.2, 4.8, 4.1, 3.6, 3.0]
    pts = [(120 + i * 170, 640 - g * 75) for i, g in enumerate(gia)]
    d.line(pts, fill=(122, 90, 220), width=10, joint='curve')
    for i, (x, y) in enumerate(pts):
        d.rectangle((x - 22, 640, x + 22, 690 - i * 3), fill=(70, 56, 130))
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 162, 74))
    im.save(RA / 'man-so-do-ngu-7-ngay.png')


def tivi_song():
    """Thay ảnh tivi của tổng đài `tram_nao` (ảnh gốc có chữ tiếng Việt): ba sóng điện não + thanh mức, KHÔNG chữ."""
    from PIL import Image, ImageDraw
    w, h = 1920, 800
    im = Image.new('RGB', (w, h), (18, 12, 34))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 90), fill=(30, 22, 58))
    d.ellipse((w - 110, 28, w - 70, 68), fill=(224, 80, 60))
    for k, mau in enumerate(((79, 216, 208), (255, 162, 74), (160, 120, 255))):
        pts = [(x, 250 + k * 150 + 45 * math.sin(x / (50 + k * 25)) * math.sin(x / 330 + k) + 15 * math.sin(x / 9))
               for x in range(40, w - 40, 6)]
        d.line(pts, fill=mau, width=6)
    d.rounded_rectangle((60, 660, 760, 740), radius=40, fill=(40, 30, 76))
    d.rounded_rectangle((60, 660, 60 + 700 * 0.62, 740), radius=40, fill=(122, 90, 200))
    im.save(RA / 'man-so-do-tivi.png')


if __name__ == '__main__':
    RA.mkdir(parents=True, exist_ok=True)
    bang_phan_xa()
    nhan_nut()
    man_tay_mat()
    vach_010()
    o_incoming()
    man_ngu_7_ngay()
    tivi_song()
    print('xong', sorted(p.name for p in RA.glob('man-so-do-*.png')))

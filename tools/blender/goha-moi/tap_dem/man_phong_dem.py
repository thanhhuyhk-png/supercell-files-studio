"""Ảnh màn hình điện thoại cho nhóm phòng đêm (S01–S07) của tập "Thức trắng đêm trước ngày lớn". Chạy: python -I man_phong_dem.py

Cùng khổ, font, bảng màu với tao-man-hinh.py (540x1170, BeVietnamPro). Chữ chỉ lấy đúng chữ trong kich-ban-v2.md.
Ra: studio/out/goha-moi/tap-dem/tex/man-phong-dem-<tên>.png (nạp bằng doi_man_hinh('phong-dem-<tên>', …)).
    lich : S01, màn hình khoá 11:00 PM, ô lịch TOMORROW · MEETING 8:00 AM ở nửa trên (găng ôm nửa dưới)
    tat  : S02 sau khi tắt cuộc gọi, thông báo tin thoại mới của MOM (biểu tượng tin thoại, VOICEMAIL)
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
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(tren[i] * (1 - t) + duoi[i] * t) for i in range(3)))
    return im


def quang(im, tam, r, mau, manh=0.55):
    lop = Image.new('RGB', (W, H), (0, 0, 0))
    ImageDraw.Draw(lop).ellipse((tam[0] - r, tam[1] - r, tam[0] + r, tam[1] + r), fill=mau)
    lop = lop.filter(ImageFilter.GaussianBlur(r * 0.45))
    return Image.blend(im, Image.composite(lop, im, lop.convert('L')), manh)


def vua(d, chu, co, rong_max, ten=XB):
    while co > 20 and d.textlength(chu, font=f(ten, co)) > rong_max:
        co -= 2
    return f(ten, co)


def luu(im, ten):
    RA.mkdir(parents=True, exist_ok=True)
    im.save(RA / f'man-phong-dem-{ten}.png')
    print('ok', ten)


def lich():
    """S01: màn hình khoá đêm 11:00 PM, ô lịch 'TOMORROW ·' to, MEETING, 8:00 AM (giống bố cục K5 để S21 lật thành TODAY)."""
    # cả ô lịch nằm ở nửa trên màn hình: hai ngón cái và găng ôm nửa dưới không che chữ (S01 đẩy máy sát màn hình)
    im = quang(nen((40, 22, 70), (12, 8, 26)), (W // 2, 330), 240, (120, 80, 220), 0.45)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 56), '11:00 PM', font=f(XB, 60), fill=(232, 226, 255), anchor='mm')
    d.rounded_rectangle((18, 104, W - 18, 492), 40, fill=(30, 22, 54))
    d.rounded_rectangle((18, 104, W - 18, 492), 40, outline=(170, 140, 240), width=4)
    d.rounded_rectangle((18, 104, 44, 492), 13, fill=TIM)
    d.text((W // 2 + 6, 190), 'TOMORROW ·', font=vua(d, 'TOMORROW ·', 120, W - 84), fill=TRANG, anchor='mm')
    d.text((W // 2 + 2, 315), 'MEETING', font=vua(d, 'MEETING', 104, W - 96), fill=(222, 210, 255), anchor='mm')
    d.text((W // 2 - 46, 418), '8:00 AM', font=vua(d, '8:00 AM', 92, W - 210), fill=(200, 184, 248), anchor='mm')
    luu(im, 'lich')


def bieu_tuong_tin_thoai(d, tam, r, mau, day):
    """Biểu tượng tin thoại: hai vòng tròn nối bằng một vạch ngang ở đáy."""
    x, y = tam
    for dx in (-r, r):
        d.ellipse((x + dx - r * 0.62, y - r * 0.62, x + dx + r * 0.62, y + r * 0.62), outline=mau, width=day)
    d.line((x - r, y + r * 0.62 - day / 2, x + r, y + r * 0.62 - day / 2), fill=mau, width=day)


def tat():
    """S02: cuộc gọi đã tắt; màn hình khoá tối, thẻ thông báo tin thoại mới của MOM (biểu tượng to, chữ VOICEMAIL)."""
    im = nen((26, 14, 44), (10, 6, 20))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 120), '11:02 PM', font=f(XB, 84), fill=(214, 204, 244), anchor='mm')
    d.rounded_rectangle((22, 260, W - 22, 820), 44, fill=(58, 26, 92))
    d.rounded_rectangle((22, 260, W - 22, 820), 44, outline=TIM_SANG, width=4)
    im = quang(im, (W // 2, 420), 150, (200, 130, 255), 0.5)
    d = ImageDraw.Draw(im)
    bieu_tuong_tin_thoai(d, (W // 2, 410), 92, TRANG, 18)
    d.text((W // 2, 600), 'MOM', font=f(XB, 150), fill=TRANG, anchor='mm')
    d.text((W // 2, 735), 'VOICEMAIL', font=vua(d, 'VOICEMAIL', 80, W - 90), fill=(255, 170, 230), anchor='mm')
    # chấm báo mới
    d.ellipse((W - 120, 290, W - 64, 346), fill=(255, 90, 140))
    luu(im, 'tat')


if __name__ == '__main__':
    lich()
    tat()

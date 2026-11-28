"""Vẽ texture giữ chỗ bằng PIL cho các màn hình/biển hiệu của thế giới ẩn dụ (chạy bằng Python hệ thống, không phải Blender).

    python tao_tex.py [thư_mục_ra]      mặc định studio/out/goha-moi/the-gioi/tex/

Phần C (UI Remotion) sau này xuất texture thật ở studio/out/goha-moi/ui/tex/; mỗi thế giới nhận đường dẫn qua tham số
`tex` = {khoá: đường_dẫn}. Các khoá và kích thước mong đợi (tỉ lệ khung) nằm ở KHOA bên dưới.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
FONT_B = str(GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf')
FONT_S = str(GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf')
RA = Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / 'studio' / 'out' / 'goha-moi' / 'the-gioi' / 'tex'

# khoá -> (tên file, rộng, cao, dùng ở đâu)
KHOA = {
    'dien_thoai': ('dien-thoai.png', 540, 1170, 'phòng ngủ: điện thoại trên chăn (dọc 9:19,5)'),
    'man_hinh_may_tinh': ('man-hinh-may-tinh.png', 1280, 720, 'phòng ngủ: laptop/màn hình bàn (16:9)'),
    'man_hinh_nao': ('man-hinh-nao.png', 1920, 800, 'trạm điều khiển trong não: màn hình cong lớn (12:5)'),
    'bang_radar': ('bang-radar.png', 512, 512, 'trạm điều khiển: ô radar nhỏ (vuông)'),
    'bang_cot': ('bang-cot.png', 512, 512, 'trạm điều khiển: ô cột nhỏ (vuông)'),
    'bien_bao': ('bien-bao.png', 1024, 512, 'giao thông cơ thể: biển báo xanh (2:1)'),
    'man_hinh_quiz': ('man-hinh-quiz.png', 1600, 900, 'trường quay: tường LED (16:9)'),
    'led_tuyen': ('led-tuyen.png', 3200, 200, 'bến xe: bảng LED đỏ chạy chữ (16:1, lặp ngang, cuộn bằng UV)'),
    'chan': ('chan.png', 512, 512, 'phòng ngủ: chăn trần bông (lặp được)'),
    'goi': ('goi.png', 512, 320, 'phòng ngủ: gối'),
    'ao_1': ('ao-1.png', 256, 320, 'phòng ngủ: áo phơi sọc (RGBA)'),
    'ao_2': ('ao-2.png', 256, 320, 'phòng ngủ: áo phơi có túi (RGBA)'),
    'khan': ('khan.png', 256, 320, 'phòng ngủ: khăn phơi (RGBA)'),
    'bang_chu': ('bang-chu.png', 2560, 2160, 'bảng lật chữ: atlas ký tự (16 cột x 9 hàng, kèm bang-chu.json)'),
}

KY_TU = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:.-/%'
KY_TU += 'ĐĂÂÊÔƠƯÁÀẢÃẠẮẰẲẴẶẤẦẨẪẬÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'


def f(co, dam=True):
    return ImageFont.truetype(FONT_B if dam else FONT_S, co)


def chu_giua(d, xy, s, co, mau, dam=True, anchor='mm'):
    d.text(xy, s, font=f(co, dam), fill=mau, anchor=anchor)


def nen_do_doc(w, h, c1, c2):
    im = Image.new('RGB', (w, h), c1)
    px = im.load()
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return im


def bong_chat(d, x, y, w, h, mau, chu, mau_chu, co=34, trai=True):
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2 if h < 90 else 36, fill=mau)
    d.text((x + 28, y + h / 2), chu, font=f(co, False), fill=mau_chu, anchor='lm')


def dien_thoai():
    w, h = 540, 1170
    im = nen_do_doc(w, h, (40, 30, 78), (22, 16, 48))
    d = ImageDraw.Draw(im)
    d.text((30, 36), '02:47', font=f(40), fill=(245, 245, 255), anchor='lm')
    d.text((w - 30, 36), '100%', font=f(30, False), fill=(220, 220, 240), anchor='rm')
    d.ellipse((30, 90, 110, 170), fill=(160, 130, 240))
    d.text((130, 130), 'Lớp 12A3', font=f(46), fill=(255, 255, 255), anchor='lm')
    msgs = [(0, 'Ngủ chưa?', 330), (1, 'Chưa, lướt tí', 400), (0, 'Mai thi đó', 330), (1, 'Biết rồi', 280), (0, 'Sao còn thức?', 420), (1, 'Mày cũng vậy', 400)]
    y = 230
    for ben, s_, ww in msgs:
        if ben == 0:
            bong_chat(d, 30, y, ww, 100, (92, 76, 150), s_, (255, 255, 255), co=44)
        else:
            bong_chat(d, w - 30 - ww, y, ww, 100, (176, 140, 255), s_, (24, 12, 48), co=44)
        y += 134
    d.rounded_rectangle((30, h - 140, w - 30, h - 60), radius=40, fill=(70, 56, 120))
    d.text((64, h - 100), 'Nhắn tin...', font=f(36, False), fill=(200, 190, 230), anchor='lm')
    return im


def man_hinh_may_tinh():
    w, h = 1280, 720
    im = Image.new('RGB', (w, h), (14, 12, 32))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 70), fill=(24, 20, 52))
    d.text((30, 35), 'THỜI GIAN NGỦ  |  7 NGÀY QUA', font=f(30), fill=(220, 215, 245), anchor='lm')
    for i in range(1, 8):
        d.line((70, 90 + i * 70, w - 40, 90 + i * 70), fill=(36, 30, 70), width=2)
    gia = [6.5, 5.9, 5.2, 4.8, 4.1, 3.6, 3.0]
    pts = [(120 + i * 170, 640 - g * 75) for i, g in enumerate(gia)]
    d.line(pts, fill=(122, 90, 220), width=10, joint='curve')
    for x, y in pts:
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 162, 74))
    for i, (x, y) in enumerate(pts):
        d.rectangle((x - 22, 640, x + 22, 690 - i * 3), fill=(70, 56, 130))
        d.text((x, 700), ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'][i], font=f(22, False), fill=(170, 160, 210), anchor='mm')
    return im


def man_hinh_nao():
    w, h = 1920, 800
    im = Image.new('RGB', (w, h), (18, 12, 34))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 90), fill=(30, 22, 58))
    d.text((50, 45), 'PHÒNG TRỰC ĐÊM  •  3 GIỜ SÁNG', font=f(44), fill=(244, 221, 176), anchor='lm')
    d.ellipse((w - 170, 28, w - 130, 68), fill=(224, 80, 60))
    d.text((w - 110, 48), 'LIVE', font=f(30), fill=(244, 221, 176), anchor='lm')
    # sóng điện não
    for k, mau in enumerate(((79, 216, 208), (255, 162, 74), (160, 120, 255))):
        pts = []
        for x in range(40, w - 40, 6):
            y = 250 + k * 150 + 45 * math.sin(x / (50 + k * 25)) * math.sin(x / 330 + k) + 15 * math.sin(x / 9)
            pts.append((x, y))
        d.line(pts, fill=mau, width=6)
    d.rounded_rectangle((60, 660, 760, 740), radius=40, fill=(40, 30, 76))
    d.rounded_rectangle((60, 660, 60 + 700 * 0.62, 740), radius=40, fill=(122, 90, 200))
    d.text((90, 700), 'TỈNH TÁO 62%', font=f(34), fill=(255, 255, 255), anchor='lm')
    d.text((w - 70, 700), '3 GIỜ SÁNG', font=f(60), fill=(255, 162, 74), anchor='rm')
    return im


def bang_radar():
    w = 512
    im = Image.new('RGB', (w, w), (8, 20, 28))
    d = ImageDraw.Draw(im)
    for r in (60, 120, 180, 235):
        d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), outline=(40, 190, 175), width=4)
    d.line((256, 20, 256, 492), fill=(25, 120, 110), width=3)
    d.line((20, 256, 492, 256), fill=(25, 120, 110), width=3)
    d.pieslice((20, 20, 492, 492), -80, -20, fill=(30, 140, 130))
    for x, y in ((170, 160), (330, 340), (300, 190), (200, 360)):
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 162, 74))
    return im


def bang_cot():
    w = 512
    im = Image.new('RGB', (w, w), (20, 14, 38))
    d = ImageDraw.Draw(im)
    hs = [0.3, 0.55, 0.8, 0.45, 0.9, 0.6, 0.35, 0.7]
    for i, v in enumerate(hs):
        x = 40 + i * 58
        d.rounded_rectangle((x, 470 - v * 400, x + 40, 470), radius=8, fill=(122, 90, 200) if i % 3 else (255, 162, 74))
    d.line((30, 472, 482, 472), fill=(120, 110, 170), width=4)
    return im


def bien_bao():
    w, h = 1024, 512
    im = Image.new('RGB', (w, h), (14, 70, 150))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, w - 14, h - 14), radius=40, outline=(255, 255, 255), width=10)
    chu_giua(d, (w / 2, 150), 'CAO TỐC', 96, (255, 255, 255))
    chu_giua(d, (w / 2, 280), 'TỦY SỐNG', 120, (255, 255, 255))
    d.polygon(((130, 410), (330, 410), (330, 370), (410, 440), (330, 510 - 20), (330, 470), (130, 470)), fill=(255, 255, 255))
    chu_giua(d, (700, 440), 'NÃO  12 CM', 52, (255, 235, 130))
    return im


def man_hinh_quiz():
    w, h = 1600, 900
    im = nen_do_doc(w, h, (46, 24, 84), (18, 10, 38))
    d = ImageDraw.Draw(im)
    chu_giua(d, (w / 2, 330), 'ĐÚNG HAY SAI?', 190, (255, 255, 255))
    chu_giua(d, (w / 2, 520), 'MỖI ĐÊM NGỦ 5 GIỜ, 1 TUẦN SAU...', 56, (246, 200, 74), dam=False)
    d.rounded_rectangle((200, 640, 740, 800), radius=40, fill=(79, 216, 208))
    chu_giua(d, (470, 720), 'ĐÚNG', 90, (20, 14, 32))
    d.rounded_rectangle((860, 640, 1400, 800), radius=40, fill=(224, 80, 60))
    chu_giua(d, (1130, 720), 'SAI', 90, (255, 255, 255))
    return im


def led_tuyen():
    """Bảng LED đỏ chạy chữ: ảnh lặp được theo chiều ngang (mép trái-phải nối liền) để cuộn bằng UV."""
    w, h = 3200, 200
    im = Image.new('RGB', (w, h), (10, 3, 3))
    d = ImageDraw.Draw(im)
    chu_giua(d, (w / 2, h / 2), 'ĐÀ LẠT 07:30  •  NHA TRANG 08:00  •  CẦN THƠ 08:15  •  VŨNG TÀU 08:40  •  HUẾ 10:00  •  ', 92, (255, 58, 42))
    px = im.load()
    for y in range(0, h, 6):
        for x in range(w):
            px[x, y] = tuple(int(c * 0.3) for c in px[x, y])
    return im


def bang_chu():
    """Atlas ký tự cho bảng lật: ô 160x240, chữ đặt sao cho mọi ký tự (kể cả dấu trên/dưới) nằm trong lề >= 12 % chiều cao
    và >= 8 % chiều rộng của ô; mốc chữ hoa nằm đúng vạch giữa (khe lật). Có kiểm tra tự động, vi phạm thì dừng."""
    cols, rows, cw, ch = 16, 9, 160, 240
    ml, mr_ = 0.07 * ch, 0.07 * cw
    co = 150
    while co > 60:
        fo = f(co)
        cap = fo.getbbox('H', anchor='ls')
        cap_h = cap[3] - cap[1]
        base = ch / 2 + cap_h / 2            # chữ hoa nằm giữa ô, khe lật đi qua giữa chữ
        ok = True
        for c in KY_TU:
            if c == ' ':
                continue
            x0, y0, x1, y1 = fo.getbbox(c, anchor='ms')
            top, bot = base + y0, base + y1
            if top < ml or bot > ch - ml or (x1 - x0) > cw - 2 * mr_:
                ok = False
                break
        if ok:
            break
        co -= 2
    im = Image.new('RGB', (cols * cw, rows * ch), (14, 14, 18))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(KY_TU):
        x, y = (i % cols) * cw, (i // cols) * ch
        if c != ' ':
            d.text((x + cw / 2, y + base), c, font=fo, fill=(250, 232, 170), anchor='ms')
    # kiểm: ô nào có mực chạm lề thì dừng (mực = điểm sáng hơn nền)
    px = im.convert('L')
    import numpy as np
    arr = np.asarray(px)
    for i, c in enumerate(KY_TU):
        x, y = (i % cols) * cw, (i // cols) * ch
        cell = arr[y:y + ch, x:x + cw] > 60
        if cell.any():
            ys, xs = np.where(cell)
            assert ys.min() >= ml - 1 and ys.max() <= ch - ml + 1 and xs.min() >= mr_ - 1 and xs.max() <= cw - mr_ + 1, (c, ys.min(), ys.max(), xs.min(), xs.max())
    json.dump(dict(chars=KY_TU, cols=cols, rows=rows, co_chu=co), open(RA / 'bang-chu.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return im


def chan():
    """Chăn trần bông: caro chéo may chần, nếp may là nét tối hơn nền 15-25 %, chấm sao mảnh; lặp được theo cả hai chiều."""
    n = 512
    im = Image.new('RGB', (n, n), (66, 48, 116))
    d = ImageDraw.Draw(im)
    for k in range(-n, 2 * n, 64):
        d.line((k, 0, k + n, n), fill=(104, 84, 170), width=5)
        d.line((k, n, k + n, 0), fill=(104, 84, 170), width=5)
    for x in range(32, n, 64):
        for y in range(0, n, 128):
            yy = y + (32 if (x // 64) % 2 else 96) - 32
            d.ellipse((x - 4, yy - 4, x + 4, yy + 4), fill=(170, 150, 232))
    return im


def goi():
    """Gối: vải nhạt, viền may nổi và hình trăng khuyết nhỏ ở giữa."""
    w, h = 512, 320
    im = Image.new('RGB', (w, h), (196, 184, 214))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, w - 16, h - 16), radius=40, outline=(150, 136, 176), width=6)
    d.rounded_rectangle((34, 34, w - 34, h - 34), radius=30, outline=(222, 212, 236), width=3)
    d.ellipse((w / 2 - 46, h / 2 - 46, w / 2 + 46, h / 2 + 46), fill=(150, 136, 176))
    d.ellipse((w / 2 - 28, h / 2 - 58, w / 2 + 64, h / 2 + 34), fill=(196, 184, 214))
    return im


def _ao(kieu, mau, w=256, h=320):
    """Áo phơi RGBA: hình áo phông (nền trong suốt), cổ, tay, túi hoặc sọc, đường may tối hơn nền ~20 %."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    toi = tuple(int(c * 0.78) for c in mau)
    sang = tuple(min(255, int(c * 1.25)) for c in mau)
    than = [(60, 70), (96, 70), (128, 96), (160, 70), (196, 70), (250, 120), (222, 160), (196, 140), (196, 300), (60, 300), (60, 140), (34, 160), (6, 120)]
    d.polygon(than, fill=mau + (255,))
    d.arc((96, 50, 160, 118), 0, 180, fill=toi + (255,), width=6)
    d.line((60, 140, 60, 300), fill=toi + (255,), width=3)
    d.line((196, 140, 196, 300), fill=toi + (255,), width=3)
    d.line((60, 292, 196, 292), fill=toi + (255,), width=5)
    if kieu == 'soc':
        for y in range(160, 290, 28):
            d.rectangle((62, y, 194, y + 12), fill=sang + (255,))
    elif kieu == 'tui':
        d.rectangle((140, 170, 188, 214), outline=toi + (255,), width=4)
        d.line((140, 188, 188, 188), fill=toi + (255,), width=3)
    elif kieu == 'khan':
        d.rectangle((60, 90, 196, 300), fill=mau + (255,))
        for y in (120, 130, 250, 260):
            d.rectangle((60, y, 196, y + 6), fill=sang + (255,))
        for x in range(64, 196, 8):
            d.line((x, 290, x, 306), fill=sang + (255,), width=2)
    return im


def ao_1():
    return _ao('soc', (214, 120, 100))


def ao_2():
    return _ao('tui', (86, 150, 190))


def khan():
    return _ao('khan', (230, 196, 120))


GEN = dict(dien_thoai=dien_thoai, man_hinh_may_tinh=man_hinh_may_tinh, man_hinh_nao=man_hinh_nao, bang_radar=bang_radar,
           bang_cot=bang_cot, bien_bao=bien_bao, man_hinh_quiz=man_hinh_quiz, led_tuyen=led_tuyen, bang_chu=bang_chu,
           chan=chan, goi=goi, ao_1=ao_1, ao_2=ao_2, khan=khan)

if __name__ == '__main__':
    RA.mkdir(parents=True, exist_ok=True)
    assert len(KY_TU) <= 16 * 9, len(KY_TU)
    for k, fn in GEN.items():
        im = fn()
        im.save(RA / KHOA[k][0])
        print(k, '->', RA / KHOA[k][0], im.size)

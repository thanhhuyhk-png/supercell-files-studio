"""Ảnh màn hình điện thoại cho nhóm phòng họp 8 AM (S23–S27). Chạy: python -I man_hop.py

Dùng lại hàm vẽ của tao-man-hinh.py (chỉ đọc). Chữ duy nhất là `MOM` (kịch bản STT 25). Sửa lỗi K6: chữ MOM chiếm gần hết bề
ngang mặt kính, đậm, tương phản cao, để còn đọc được khi khung thu về 360 px; avatar nhỏ lại, bỏ nút đỏ/xanh nằm sát chữ.
Ra: studio/out/goha-moi/tap-dem/tex/man-hop-mom.png (máy đang gọi) và man-hop-cho.png (màn hình chờ: tím mờ, không chữ).
"""
import importlib.util
from pathlib import Path

from PIL import ImageDraw, ImageFilter

_spec = importlib.util.spec_from_file_location('tmh', Path(__file__).resolve().parent / 'tao-man-hinh.py')
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
W, H = T.W, T.H


def hop_mom():
    im = T.quang(T.nen((70, 28, 122), (20, 8, 40)), (W // 2, 560), 300, (190, 120, 255), 0.85)
    d = ImageDraw.Draw(im)
    T.avatar(d, (W // 2, 300), 96)
    # bóng mờ sau chữ để chữ trắng tách khỏi nền tím khi nhoè ở cỡ nhỏ
    bong = im.copy()
    ImageDraw.Draw(bong).text((W // 2, 640), 'MOM', font=T.vua(d, 'MOM', 260, W - 20), fill=(10, 0, 24), anchor='mm')
    im = T.Image.blend(im, bong.filter(ImageFilter.GaussianBlur(10)), 0.55)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 630), 'MOM', font=T.vua(d, 'MOM', 260, W - 20), fill=T.TRANG, anchor='mm')
    for x, mau in ((150, (236, 70, 78)), (W - 150, (70, 200, 120))):  # nút từ chối / nghe, xa chữ
        d.ellipse((x - 54, 1010 - 54, x + 54, 1010 + 54), fill=mau)
    T.luu(im, 'hop-mom')


def hop_cho():
    im = T.quang(T.nen((40, 18, 74), (12, 6, 24)), (W // 2, 420), 240, (120, 80, 200), 0.5)
    T.luu(im, 'hop-cho')


if __name__ == '__main__':
    hop_mom()
    hop_cho()

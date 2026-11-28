"""Bếp 4 AM của căn nhà ống Việt đô thị (bối cảnh mới của tập "Thức trắng đêm trước ngày lớn").

Phòng rộng 4 m (x −2..2), sâu 3,6 m (y 0..3,6), cao 2,7 m; thiếu tường phía máy (−Y). Dãy tủ bếp + mặt đá dọc tường cuối, chậu
rửa dưới cửa sổ có song sắt (ngoài trời đen, xa xa vài ô cửa sổ nhà đối diện còn sáng), bếp ga hai lò, nồi cơm, lò vi sóng có đồng
hồ số, giá bát, thớt, chai nước mắm, rổ trái cây; tủ lạnh hai cánh ở góc phải, cánh mở hắt nêm sáng lạnh xuống nền gạch; bàn ăn nhỏ
và ghế nhựa ở tiền cảnh trái (khối tối cho sâu trường ảnh). Đèn trần tắt.

Nguồn sáng (đều là vật thấy được): khoang tủ lạnh (đèn chính, lạnh, tương phản cao), số đồng hồ lò vi sóng, ánh phố mờ qua
cửa sổ. dung(gio='4:00') -> dict(tu_lanh=(x, y, z) tâm khoang, cho_dung=(x, y), dong_ho=đối tượng chữ).
"""
import math

import bpy

from the_gioi import loi
from the_gioi.loi import cau, chu, den, duong_cong, hop, mat_phang, ong, sang, tru, vl

TEN = 'bep_dem'


def _tuong_va_san(B):
    tuong = vl(loi.tron('#3A2E3A', B['nen'], 0.25), 0.9, ten='bep-tuong')
    gach_nen = loi.vl_caro('#2A2A34', '#34343F', 10, 9, 0.35, 0.4, 'bep-gach-nen')
    gach_op = loi.vl_gach(14, 9, '#C9C7C2', '#B9B8B4', '#55525A', hat=3, nham=0.25, ten='bep-gach-op')
    mat_phang('bep-san', (4.0, 3.6), (0, 1.8, 0), gach_nen)
    hop('bep-tran', (4.1, 3.7, 0.1), (0, 1.8, 2.75), vl('#2A2430', 0.95, ten='bep-tran'), bo=0)
    # tường cuối có lỗ cửa sổ x −0.25..0.85, z 1.15..2.0
    hop('bep-tuong-cuoi-trai', (1.75, 0.12, 2.7), (-1.125, 3.66, 1.35), tuong, bo=0)
    hop('bep-tuong-cuoi-phai', (1.15, 0.12, 2.7), (1.425, 3.66, 1.35), tuong, bo=0)
    hop('bep-tuong-cuoi-duoi', (1.1, 0.12, 1.15), (0.3, 3.66, 0.575), tuong, bo=0)
    hop('bep-tuong-cuoi-tren', (1.1, 0.12, 0.7), (0.3, 3.66, 2.35), tuong, bo=0)
    hop('bep-tuong-trai', (0.12, 3.7, 2.7), (-2.06, 1.8, 1.35), tuong, bo=0)
    hop('bep-tuong-phai', (0.12, 3.7, 2.7), (2.06, 1.8, 1.35), tuong, bo=0)
    # gạch ốp tường sau mặt bếp (lát mỏng trước tường)
    tam = mat_phang('bep-op-trai', (1.75, 0.6), (-1.125, 3.595, 1.2), gach_op, xoay=(math.radians(90), 0, 0))
    tam.rotation_euler = (math.radians(90), 0, 0)
    mat_phang('bep-op-phai', (0.45, 0.6), (1.075, 3.595, 1.2), gach_op, xoay=(math.radians(90), 0, 0))
    hop('bep-chan-tuong', (4.0, 0.02, 0.08), (0, 3.59, 0.04), vl('#1A161E', 0.6), bo=0)


def _cua_so():
    sat = vl('#14121A', 0.45, kim=0.6, ten='bep-sat')
    khung = vl('#2C2630', 0.5, ten='bep-khung-cs')
    hop('bep-cs-khung-tren', (1.14, 0.1, 0.05), (0.3, 3.62, 2.0), khung, bo=0.005)
    hop('bep-cs-khung-duoi', (1.14, 0.16, 0.04), (0.3, 3.58, 1.15), khung, bo=0.005)
    for i in range(7):  # song sắt dọc
        x = -0.2 + i * (1.0 / 6)
        tru(f'bep-song{i}', 0.008, 0.85, (x, 3.6, 1.575), sat, seg=8)
    for z in (1.4, 1.75):
        hop(f'bep-song-ngang{z}', (1.1, 0.012, 0.012), (0.3, 3.6, z), sat, bo=0.002)
    # ngoài trời: tường nhà đối diện tối, vài ô cửa sổ còn sáng mờ; trời đen tím
    mat_phang('bep-ngoai-troi', (8, 5), (0.3, 7.5, 2.0), vl('#06050C', 1.0, phat='#151230', cuong_do=0.6, ten='bep-troi'),
              xoay=(math.radians(90), 0, 0))
    mat_phang('bep-nha-doi-dien', (5, 4), (0.3, 6.0, 1.6), loi.vl_cua_so(9, 7, hat=5, mau_sang='#E8A860', cuong_do=0.35,
                                                                              ten='bep-cs-doi-dien'),
              xoay=(math.radians(90), 0, 0))
    den('AREA', (0.3, 4.2, 1.6), '#5A64C0', 22.0, 0.9, nhin=(0.3, 2.5, 1.0), ten='bep-anh-pho', that=True)


def _tu_bep(B):
    go = vl('#4A3A34', 0.6, ten='bep-go-tu')
    go_toi = vl('#2E2420', 0.55, ten='bep-go-toi')
    da = vl('#1E1C24', 0.25, phu=0.5, ten='bep-mat-da')
    tay = vl('#9A9AA4', 0.3, kim=0.8, ten='bep-tay-nam')
    # tủ dưới: x −1.95..1.0 (chừa chỗ tủ lạnh), sâu 0,6
    for i, (x0, x1) in enumerate(((-1.95, -1.25), (-1.25, -0.55), (-0.55, 0.15), (0.15, 0.6), (0.6, 1.0))):
        w = x1 - x0
        hop(f'bep-tu-duoi{i}', (w - 0.01, 0.6, 0.8), ((x0 + x1) / 2, 3.3, 0.45), go, bo=0.008)
        hop(f'bep-tu-duoi-tay{i}', (0.12, 0.02, 0.015), ((x0 + x1) / 2, 2.995, 0.75), tay, bo=0.004)
    hop('bep-tu-chan', (2.95, 0.55, 0.05), (-0.475, 3.32, 0.025), go_toi, bo=0)
    hop('bep-mat-da', (2.97, 0.64, 0.035), (-0.475, 3.29, 0.868), da, bo=0.006)
    # tủ trên bên trái cửa sổ
    for i, (x0, x1) in enumerate(((-1.95, -1.3), (-1.3, -0.65), (-0.65, -0.3))):
        hop(f'bep-tu-tren{i}', (x1 - x0 - 0.01, 0.34, 0.7), ((x0 + x1) / 2, 3.43, 1.9), go, bo=0.008)
        hop(f'bep-tu-tren-tay{i}', (0.015, 0.02, 0.1), (x1 - 0.06, 3.255, 1.62), tay, bo=0.004)
    # chậu rửa + vòi dưới cửa sổ
    hop('bep-chau', (0.62, 0.42, 0.02), (0.3, 3.28, 0.889), vl('#8C8E96', 0.2, kim=0.9, ten='bep-inox'), bo=0.01)
    hop('bep-chau-long', (0.54, 0.34, 0.012), (0.3, 3.28, 0.892), vl('#202128', 0.3, kim=0.7, ten='bep-inox-toi'), bo=0.01)
    inox = vl('#A4A6AE', 0.18, kim=0.9, ten='bep-voi')
    tru('bep-voi-chan', 0.018, 0.22, (0.3, 3.5, 0.99), inox)
    duong_cong('bep-voi-cong', [(0.3, 3.5, 1.1), (0.3, 3.46, 1.17), (0.3, 3.38, 1.17), (0.3, 3.33, 1.12)], 0.012, inox)
    # bếp ga hai lò, ấm trên một lò
    hop('bep-ga', (0.62, 0.4, 0.06), (-1.2, 3.25, 0.915), vl('#0C0C10', 0.12, phu=0.8, ten='bep-kinh-den'), bo=0.01)
    for i, x in enumerate((-1.36, -1.04)):
        loi.vanh(f'bep-ga-vong{i}', 0.07, 0.008, (x, 3.25, 0.95), vl('#3A3A40', 0.4, kim=0.6), seg=24)
        hop(f'bep-ga-nut{i}', (0.035, 0.02, 0.035), (x, 3.04, 0.915), tay, bo=0.008)
    tru('bep-am', 0.1, 0.16, (-1.04, 3.25, 1.04), vl('#B8584A', 0.35, phu=0.4, ten='bep-am-men'), r2=0.075)
    duong_cong('bep-am-quai', [(-1.12, 3.25, 1.12), (-1.04, 3.25, 1.2), (-0.96, 3.25, 1.12)], 0.007, vl('#1A1A1E', 0.4))
    ong('bep-am-voi', (-0.95, 3.25, 1.04), (-0.88, 3.22, 1.1), 0.012, vl('#B8584A', 0.35))
    # nồi cơm điện góc trái
    tru('bep-noi-com', 0.13, 0.2, (-1.75, 3.3, 0.99), vl('#E6E0D6', 0.35, ten='bep-noi-com'))
    cau('bep-noi-com-nap', 0.13, (-1.75, 3.3, 1.07), vl('#E6E0D6', 0.35), ti_le=(1, 1, 0.35))
    hop('bep-noi-com-nut', (0.05, 0.01, 0.03), (-1.75, 3.168, 0.95), sang('#FF7A3A', 1.2), bo=0.004)


def _lo_vi_song(gio):
    vo = vl('#2A2A30', 0.35, kim=0.4, ten='bep-lvs-vo')
    hop('bep-lvs', (0.5, 0.36, 0.3), (-0.45, 3.32, 1.035), vo, bo=0.015)
    hop('bep-lvs-cua', (0.34, 0.01, 0.24), (-0.51, 3.135, 1.035), vl('#08080C', 0.1, phu=0.8, ten='bep-lvs-kinh'), bo=0.01)
    hop('bep-lvs-bang', (0.13, 0.01, 0.24), (-0.27, 3.135, 1.035), vl('#121216', 0.4), bo=0.006)
    so = chu('bep-lvs-so', gio, (-0.27, 3.128, 1.105), 0.05, sang('#5CFF9A', 9.0), day=0.001)
    den('POINT', (-0.27, 3.08, 1.11), '#5CFF9A', 0.6, 0.03, bong=False, ten='bep-lvs-den', that=True)
    return so


def _do_vat():
    # giá bát + bát đĩa, thớt dựng, chai nước mắm, chai dầu, rổ trái cây, khăn treo
    sat = vl('#9C9CA6', 0.3, kim=0.7)
    hop('bep-gia-bat', (0.34, 0.24, 0.02), (0.78, 3.3, 0.9), sat, bo=0.004)
    for i in range(5):
        tru(f'bep-dia{i}', 0.09, 0.012, (0.64 + 0.06 * i, 3.3, 0.99), vl('#EDE8E0', 0.3, ten='bep-su'),
            xoay=(0, math.radians(80), 0))
    for i in range(3):
        cau(f'bep-bat{i}', 0.055, (0.86, 3.24 + 0.05 * i, 0.94 + 0.03 * i), vl('#3C6CA8', 0.3, ten='bep-bat-xanh'), ti_le=(1, 1, 0.55))
    hop('bep-thot', (0.3, 0.025, 0.4), (-0.05, 3.55, 1.08), vl('#8A6040', 0.7, ten='bep-thot'), bo=0.02,
        xoay=(math.radians(-12), 0, 0))
    for i, (x, mau, h) in enumerate(((-0.82, '#6A3A18', 0.24), (-0.76, '#C8A040', 0.28), (-0.7, '#2C5A30', 0.22))):
        tru(f'bep-chai{i}', 0.028, h, (x, 3.45, 0.885 + h / 2), vl(mau, 0.15, phu=0.6, alpha=0.9, ten='bep-chai'))
        tru(f'bep-chai-nap{i}', 0.014, 0.03, (x, 3.45, 0.885 + h + 0.015), vl('#C02020', 0.5))
    tru('bep-ro', 0.14, 0.08, (-0.05, 3.18, 0.925), vl('#9A7A48', 0.85, ten='bep-ro-may'), r2=0.11)
    for i, (dx, dy, mau) in enumerate(((-0.05, 0.0, '#E8A020'), (0.05, 0.02, '#D8402A'), (0.0, -0.05, '#E8C840'),
                                       (0.04, -0.04, '#6AA040'))):
        cau(f'bep-qua{i}', 0.045, (-0.05 + dx, 3.18 + dy, 0.985), vl(mau, 0.5))
    hop('bep-khan', (0.2, 0.01, 0.35), (-1.65, 2.99, 0.6), vl('#7A4A8A', 0.95, ten='bep-khan'), bo=0.01)
    # móc treo muôi trên tường trái
    hop('bep-thanh-moc', (0.02, 0.8, 0.02), (-1.99, 2.4, 1.55), sat, bo=0.004)
    for i in range(4):
        y = 2.1 + 0.2 * i
        ong(f'bep-muoi{i}', (-1.97, y, 1.53), (-1.97, y, 1.25), 0.008, sat)
        cau(f'bep-muoi-dau{i}', 0.035, (-1.96, y, 1.24), sat, ti_le=(0.6, 1, 0.4))
    # lịch treo tường (tờ lịch xé, chỉ màu, không chữ) và công tắc
    hop('bep-lich', (0.01, 0.24, 0.32), (-1.995, 1.4, 1.5), vl('#E8E0D0', 0.8, ten='bep-lich'), bo=0.003)
    hop('bep-lich-dau', (0.012, 0.24, 0.06), (-1.993, 1.4, 1.63), vl('#C83030', 0.6), bo=0.003)
    hop('bep-cong-tac', (0.01, 0.08, 0.12), (-1.995, 0.6, 1.3), vl('#D8D4CC', 0.5), bo=0.004)
    # đèn trần (tắt)
    tru('bep-den-tran', 0.2, 0.05, (0.0, 1.8, 2.68), vl('#D8D8E0', 0.4, ten='bep-den-tat'))


def _tu_lanh(goc_cua=105.0):
    """Tủ lạnh hai cánh ở góc phải; cánh phải mở ~105° về phía máy; khoang sáng lạnh. Trả tâm khoang."""
    vo = vl('#9AA0AC', 0.22, kim=0.55, ten='bep-tl-vo')
    trong = vl('#E8F0F8', 0.5, phat='#DDEBFF', cuong_do=1.2, ten='bep-tl-trong')
    x0, x1, y0, y1 = 1.18, 1.92, 2.92, 3.58  # thân
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    # vỏ: lưng, hai hông, nóc, đáy; mặt trước để trống (khoang)
    hop('bep-tl-lung', (x1 - x0, 0.04, 1.8), (xc, y1 - 0.02, 0.9), vo, bo=0.01)
    hop('bep-tl-hong-t', (0.04, y1 - y0, 1.8), (x0 + 0.02, yc, 0.9), vo, bo=0.01)
    hop('bep-tl-hong-p', (0.04, y1 - y0, 1.8), (x1 - 0.02, yc, 0.9), vo, bo=0.01)
    hop('bep-tl-noc', (x1 - x0, y1 - y0, 0.04), (xc, yc, 1.78), vo, bo=0.01)
    hop('bep-tl-day', (x1 - x0, y1 - y0, 0.1), (xc, yc, 0.05), vo, bo=0.01)
    hop('bep-tl-ngan-da', (x1 - x0 - 0.06, y1 - y0 - 0.04, 0.03), (xc, yc, 1.2), vo, bo=0.005)
    # khoang mát (dưới ngăn đá) sáng; ngăn đá trên có cánh đóng
    hop('bep-tl-khoang', (x1 - x0 - 0.1, 0.02, 1.0), (xc, y1 - 0.05, 0.68), trong, bo=0.005)
    for i, z in enumerate((0.42, 0.7, 0.98)):
        hop(f'bep-tl-ke{i}', (x1 - x0 - 0.1, y1 - y0 - 0.1, 0.012), (xc, yc + 0.02, z), vl('#CFE0F0', 0.1, alpha=0.6, ten='bep-tl-kinh'),
            bo=0.002)
    # đồ trong tủ: chai sữa, hộp, trứng, rau
    mau = (('#F2F2F2', 0.03, 0.2), ('#3A8AD8', 0.035, 0.24), ('#E8C040', 0.04, 0.12))
    for i, (m, r_, h) in enumerate(mau):
        tru(f'bep-tl-chai{i}', r_, h, (x0 + 0.15 + i * 0.13, yc + 0.05, 0.43 + h / 2), vl(m, 0.3))
    hop('bep-tl-hop', (0.2, 0.15, 0.1), (xc + 0.12, yc + 0.05, 0.765), vl('#D86A3A', 0.4), bo=0.02)
    for i in range(4):
        cau(f'bep-tl-trung{i}', 0.022, (x0 + 0.15 + i * 0.05, yc - 0.05, 0.725), vl('#F0DCC0', 0.5), ti_le=(1, 1, 1.25))
    cau('bep-tl-rau', 0.08, (xc - 0.1, yc + 0.05, 1.05), vl('#4A9A48', 0.7), ti_le=(1.3, 1, 0.7))
    # cánh ngăn đá (đóng) + cánh khoang mát (mở về phía máy, bản lề mép phải)
    hop('bep-tl-canh-tren', (x1 - x0, 0.06, 0.56), (xc, y0 - 0.03, 1.5), vo, bo=0.015)
    canh = loi.rong('bep-tl-ban-le', (x1, y0 - 0.03, 0.0))
    hop('bep-tl-canh', (x1 - x0, 0.06, 1.15), (-(x1 - x0) / 2, 0, 0.62), vo, bo=0.015, cha=None)
    o = bpy.data.objects['bep-tl-canh']
    o.parent = canh
    o.location = (-(x1 - x0) / 2, 0, 0.62)
    hop('bep-tl-canh-trong', (x1 - x0 - 0.08, 0.02, 1.05), (-(x1 - x0) / 2, 0.04, 0.62), vl('#A8B0BC', 0.5), bo=0.01)
    bpy.data.objects['bep-tl-canh-trong'].parent = canh
    bpy.data.objects['bep-tl-canh-trong'].location = (-(x1 - x0) / 2, 0.04, 0.62)
    for i, z in enumerate((0.35, 0.65, 0.95)):  # khay cánh
        hop(f'bep-tl-khay{i}', (x1 - x0 - 0.12, 0.08, 0.06), (-(x1 - x0) / 2, 0.09, z), vl('#CFE0F0', 0.2, alpha=0.7), bo=0.01)
        bpy.data.objects[f'bep-tl-khay{i}'].parent = canh
        bpy.data.objects[f'bep-tl-khay{i}'].location = (-(x1 - x0) / 2, 0.09, z)
    canh.rotation_euler = (0, 0, math.radians(goc_cua))  # cánh quay ra phía máy (−Y); 0 = đóng
    # đèn khoang: nêm sáng lạnh hắt ra phía máy, xiên xuống nền gạch
    # mọi đèn nằm TRONG khoang: bóng trần khoang (spot hắt nêm xuống nền) + tấm sáng lưng khoang (soi kệ, đồ, người đứng trước)
    den('SPOT', (xc, y1 - 0.12, 1.12), '#D6F0FF', 480, 0.08, nhin=(xc - 0.9, y0 - 2.2, 0.0), goc=58, ten='bep-tl-den', that=True)
    den('AREA', (xc, y1 - 0.09, 0.7), '#D6F0FF', 70, 0.5, nhin=(xc - 0.4, y0 - 2.0, 0.9), ten='bep-tl-trong-den', that=True)
    den('POINT', (xc, yc, 1.1), '#E6F4FF', 6, 0.05, bong=False, ten='bep-tl-bong', that=True)
    return (xc, y0, 0.7)


def _ban_an():
    go = vl('#3A2A24', 0.55, ten='bep-ban-go')
    bx, by = -1.5, 1.45
    hop('bep-ban', (0.9, 0.6, 0.035), (bx, by, 0.74), go, bo=0.008)
    for dx in (-0.4, 0.4):
        for dy in (-0.25, 0.25):
            hop(f'bep-ban-chan{dx}{dy}', (0.04, 0.04, 0.72), (bx + dx, by + dy, 0.36), go, bo=0.005)
    nhua = vl('#B8302A', 0.5, ten='bep-ghe-nhua')
    for i, (x, y) in enumerate(((-1.25, 0.95), (-1.0, 1.75))):
        tru(f'bep-ghe{i}', 0.17, 0.04, (x, y, 0.45), nhua)
        tru(f'bep-ghe-chan{i}', 0.15, 0.42, (x, y, 0.21), nhua, r2=0.17, nap=False)
    tru('bep-ban-binh', 0.06, 0.2, (bx + 0.25, by + 0.1, 0.857), vl('#4A4038', 0.5, ten='bep-binh-thuy'))
    hop('bep-ban-hop-giay', (0.18, 0.1, 0.08), (bx - 0.2, by - 0.05, 0.8), vl('#E0D6C8', 0.6), bo=0.01)


def tien_canh(vi, xoay=0.0):
    """Khối tối nhoè cho tiền cảnh (sâu trường ảnh): góc bàn gỗ, bình thuỷ, khăn vắt mép bàn. vi = góc bàn (x, y, z mặt bàn)."""
    go = vl('#2A1E1A', 0.55, ten='bep-tc-go')
    vat = []
    goc = loi.rong('bep-tc', (vi[0], vi[1], 0.0), xoay=(0, 0, math.radians(xoay)))
    vat.append(hop('bep-tc-ban', (0.7, 0.45, 0.035), (0.0, 0.0, vi[2]), go, bo=0.008))
    vat.append(hop('bep-tc-chan', (0.04, 0.04, vi[2]), (-0.3, 0.18, vi[2] / 2), go, bo=0.005))
    vat.append(tru('bep-tc-binh', 0.065, 0.3, (0.12, 0.05, vi[2] + 0.17), vl('#3C2E3A', 0.35, kim=0.3, ten='bep-tc-binh')))
    vat.append(tru('bep-tc-binh-nap', 0.05, 0.05, (0.12, 0.05, vi[2] + 0.345), vl('#1C1820', 0.5)))
    vat.append(hop('bep-tc-khan', (0.22, 0.01, 0.3), (-0.12, -0.23, vi[2] - 0.13), vl('#4A2E52', 0.95, ten='bep-tc-khan'), bo=0.01))
    for o in vat:
        o.parent = goc  # toạ độ trên là toạ độ trong hệ góc bàn (không bù nghịch đảo)
    return goc


def dung(gio='4:00', goc_cua=105.0):
    B = loi.bm_mau(None)
    loi.bat_dau(TEN)
    _tuong_va_san(B)
    _cua_so()
    _tu_bep(B)
    so = _lo_vi_song(gio)
    _do_vat()
    tam_tl = _tu_lanh(goc_cua)
    _ban_an()
    loi.tat_bong_vat_sang()
    return dict(tu_lanh=tam_tl, cho_dung=(0.95, 2.35) if gio == '4:01' else (0.68, 2.3), dong_ho=so)

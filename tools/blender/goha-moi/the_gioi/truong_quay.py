"""Thế giới 5: trường quay game show truyền hình Việt (câu hỏi "đúng hay sai?" cho thí nghiệm khoa học).

Sân khấu ba bậc thang viền LED, ba bục thí sinh xếp chéo (nút bấm vòm ba màu, bảng điểm LẬT SỐ treo trên mỗi bục), bục MC cao lệch bên phải
phía trước (micro, thẻ câu hỏi), tường LED lớn đặt lệch sang phải và xoay nhẹ, sau lưng là mành đèn dải thẳng đứng nhiều màu, giàn đèn chéo,
khán đài bậc thang 72 chỗ nằm bên trái nhìn vào sân khấu. Không có khung bóng đèn, cột neon đối xứng hay vòng sáng trên sàn.

bien_the: so_khan_gia (mặc định 36 mỗi cụm = 72), nhay (bool, dải LED sàn nhấp nháy theo khung), mau_a / mau_b / mau_c (khoá bảng màu ba bục,
mặc định 'lanh', 'tim', 'am'), diem_tu / diem_sang (ba số điểm trước và sau khi lật, mặc định ['07','05','04'] -> ['09','05','06']), khung_lat, hat.
"""
import math

import bpy

from . import loi
from .bang_lat import dung_bang
from .bien_dong_nguoi import _luoi_nguoi
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_anh, vl_mau_vat, vl_phat_mau_vat, den, rong, tam_dung, mat_phang, ban_sao, goi_y, rng,
                  duong_tex, cung_khoi)

TEN = 'truong_quay'


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(so_khan_gia=36, nhay=True, mau_a='lanh', mau_b='tim', mau_c='am', hat=9, diem_tu=['07', '05', '04'], diem_sang=['09', '08', '06'],
              khung_lat=26)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(bt['hat'])
    mau3 = (B[bt['mau_a']], B[bt['mau_b']], B[bt['mau_c']])

    san = vl('#0B0714', 0.12, phu=0.85, ten='san-bong')
    bac_m = vl(loi.tron(B['tim_dam'], B['nen'], 0.55), 0.18, phu=0.7, ten='bac-san-khau')
    den_mo = vl('#0B0912', 0.45, ten='den-mo')
    sat = vl('#1A1622', 0.5, kim=0.6, ten='sat')
    rem_toi = vl(loi.tron(B['tim_dam'], B['nen'], 0.4), 0.9, ten='rem')

    # ------------------------------------------------ sàn bóng + sân khấu ba bậc thang viền LED
    tru('san', 40, 0.2, (0, 4, -0.1), san, seg=96)
    bac = ((10.0, 5.6, 0.0, 0.18, (0.6, 2.3)), (8.0, 3.8, 0.18, 0.36, (0.9, 3.3)), (6.0, 2.2, 0.36, 0.54, (1.3, 4.1)))
    for k, (w, d, z0, z1, (cx, cy)) in enumerate(bac):
        hop(f'bac{k}', (w, d, z1 - z0), (cx, cy, (z0 + z1) / 2), bac_m, bo=0.02)
        o = hop(f'bac-led{k}', (w, 0.04, 0.035), (cx, cy - d / 2 - 0.005, z1 - 0.03), sang(mau3[k], 5.0), bo=0.0)
        vat_sang_ds.append(o.name)
        for sx in (-1, 1):
            o = hop(f'bac-led-hong{k}', (0.04, d, 0.035), (cx + sx * (w / 2 + 0.005), cy, z1 - 0.03), sang(mau3[k], 4.0), bo=0.0)
            vat_sang_ds.append(o.name)
    # dải LED chéo trên sàn (nhấp nháy theo khung)
    for i, (x, y, ang, c) in enumerate(((-6.5, -2.5, 28, B['tim']), (4.0, -4.0, 28, B['lanh']), (8.0, 0.0, 28, B['am']))):
        o = hop(f'san-led{i}', (9.0, 0.08, 0.02), (x, y, 0.01), sang(c, 3.0), bo=0.0, xoay=(0, 0, math.radians(ang)))
        vat_sang_ds.append(o.name)
        if bt['nhay']:
            f_ = o.driver_add('scale', 1)
            f_.driver.type = 'SCRIPTED'
            f_.driver.expression = f'1.0+0.6*sin(frame*0.3+{i * 2.1:.2f})'

    # ------------------------------------------------ ba bục thí sinh chéo + bảng điểm lật số trên mỗi bục
    buc_vt = ((-3.7, 1.7), (-2.0, 1.1), (-0.3, 0.5))
    for k, ((bx, by), c, nhan) in enumerate(zip(buc_vt, mau3, ('A', 'B', 'C'))):
        hop(f'buc{nhan}', (1.1, 0.8, 1.0), (bx, by, 0.72), vl(loi.tron(c, B['nen'], 0.72), 0.4, phu=0.4), bo=0.05)
        hop(f'buc-mat{nhan}', (1.2, 0.9, 0.06), (bx, by, 1.25), vl('#150E20', 0.3, phu=0.5), bo=0.02)
        tru(f'nut-de{nhan}', 0.28, 0.06, (bx, by + 0.05, 1.31), vl('#150E20', 0.4), seg=40)
        v = cau(f'nut-vom{nhan}', 0.24, (bx, by + 0.05, 1.33), sang(c, 5.0), ti_le=(1, 1, 0.55), seg=40)
        vat_sang_ds.append(v.name)
        den_that.append(den('POINT', (bx, by + 0.05, 1.55), c, 70, 0.2, ten=f'nut-vom{nhan}-den').name)
        chu(f'buc-chu{nhan}', nhan, (bx, by - 0.405, 0.78), 0.5, sang(c, 4.0), day=0.02)
        vat_sang_ds.append(f'buc-chu{nhan}')
        # bảng điểm lật số treo trên mỗi bục (2 ô số), cột cáp lên giàn
        dung_bang((bx, by + 0.3, 2.45), 2, 1, 0.34, 0.5, [bt['diem_tu'][k]], [bt['diem_sang'][k]], bt['khung_lat'] + 4 * k, 2.0, 9, tex, R,
                  loi.tron(c, B['nen'], 0.3), ten=f'diem{nhan}')
        for sx in (-0.3, 0.3):
            ong('cap-diem', (bx + sx, by + 0.3, 2.9), (bx + sx * 0.8, by + 0.3, 7.4), 0.01, sat)
        den_that.append(den('AREA', (bx, by - 0.8, 3.1), '#FFF0D8', 25, 0.8, nhin=(bx, by + 0.3, 2.45), bong=False, ten=f'diem{nhan}-den').name)

    # ------------------------------------------------ bục MC cao, lệch phải phía trước: micro + thẻ câu hỏi
    mx, my = 3.5, -0.4
    hop('mc-than', (0.9, 0.7, 1.15), (mx, my, 0.575), vl(loi.tron(B['nau'], B['nen'], 0.3), 0.4, phu=0.4), bo=0.05)
    hop('mc-mat', (1.0, 0.8, 0.06), (mx, my, 1.18), vl('#150E20', 0.3, phu=0.5), bo=0.02)
    hop('mc-mat-nghieng', (0.8, 0.5, 0.04), (mx, my - 0.05, 1.3), vl('#150E20', 0.3, phu=0.5), bo=0.01, xoay=(math.radians(-25), 0, 0))
    hop('mc-the', (0.5, 0.01, 0.3), (mx - 0.05, my - 0.22, 1.36), vl(B['kem'], 0.6), bo=0.004, xoay=(math.radians(65), 0, 0))
    o = chu('mc-logo', 'ĐÚNG HAY SAI', (mx, my - 0.36, 0.8), 0.14, sang(B['vang'], 4.0), day=0.015)
    vat_sang_ds.append(o.name)
    ong('mic-can', (mx + 0.3, my, 1.2), (mx + 0.25, my - 0.4, 1.7), 0.012, sat)
    cau('mic-dau', 0.045, (mx + 0.25, my - 0.4, 1.74), vl('#2A2630', 0.4, kim=0.5))
    den_that.append(den('SPOT', (mx - 1.5, my - 3.0, 4.5), '#FFF0D8', 300, 0.15, nhin=(mx, my, 1.4), goc=35, ten='mc-den').name)

    # ------------------------------------------------ tường LED lớn lệch phải + xoay nhẹ, mành đèn dải thẳng đứng phía sau
    mh = vl_anh(duong_tex(tex, 'man_hinh_quiz', 'man-hinh-quiz.png'), cuong_do=1.7, ten='man-hinh-quiz')
    w, h = 6.6, 3.7
    led = tam_dung('tuong-led', (w, h), (3.0, 7.0, 3.4), mh, huong_z=math.radians(-14))
    vat_sang_ds.append(led.name)
    hop('tuong-led-vien', (w + 0.3, 0.16, h + 0.3), (3.0, 7.1, 3.4), den_mo, bo=0.04, xoay=(0, 0, math.radians(-14)))
    den_that.append(den('AREA', (2.0, 5.0, 3.4), loi.tron(B['tim'], '#FFFFFF', 0.5), 200, 4.5, nhin=(-1, -4, 1.5), bong=False, ten='tuong-led-den').name)
    soi = hop('soi-goc', (0.04, 0.04, 6.0), (0, -30, 0), sang(B['kem'], 5.0), bo=0.0)
    mau_soi = (B['tim'], B['lanh'], B['am'], B['kem'], '#F08AC0')
    for i in range(70):
        x = -9.0 + 17.0 * R()
        if x > -0.3 and x < 6.4:
            x += 7.0 if x > 3 else -3.8   # chừa tường LED, đưa sợi ra hai bên
        z0 = 0.8 + 3.0 * R()
        s = ban_sao(soi, vt=(x, 7.8, z0 + 3.0), mau=mau_soi[int(R() * 5)])
        s.scale = (1, 1, 0.4 + 0.7 * R())
        s.name = f'soi-den{i}'
        vat_sang_ds.append(s.name)
    bpy.data.objects.remove(soi)

    # ------------------------------------------------ giàn đèn chéo + đèn chiếu (đèn thật)
    for i, (x0, y0, x1, y1) in enumerate(((-7.0, -1.0, 6.0, 5.0), (-6.0, 4.5, 8.0, 0.0))):
        ang = math.atan2(y1 - y0, x1 - x0)
        dai = math.hypot(x1 - x0, y1 - y0)
        hop(f'giang{i}', (dai, 0.28, 0.28), ((x0 + x1) / 2, (y0 + y1) / 2, 7.3 + 0.2 * i), sat, bo=0.04, xoay=(0, 0, ang))
    mau_den = (mau3[0], mau3[1], mau3[2], B['kem'])
    for i in range(8):
        t = (i + 0.5) / 8
        x, y = -7.0 + 13.0 * t, -1.0 + 6.0 * t
        c = mau_den[i % 4]
        tru(f'lon-den{i}', 0.17, 0.4, (x, y, 6.95), sat, xoay=(math.radians(25), 0, 0))
        cau(f'kinh-den{i}', 0.15, (x, y + 0.1, 6.78), sang(c, 8.0), ti_le=(1, 1, 0.4))
        den_that.append(den('SPOT', (x, y + 0.1, 6.8), c, 380, 0.15, nhin=(x * 0.3 - 1, 1.5, 0.3), goc=36, ten=f'den-chieu{i}').name)

    # ------------------------------------------------ khán đài bậc thang bên trái nhìn vào sân khấu
    mats = [vl_mau_vat(0.6, 0.0, 'ao-kg'), vl('#E4C4A4', 0.6, ten='da'), vl_phat_mau_vat(0.0, 'dt-tat'), vl('#1B1626', 0.6)]
    luoi = _luoi_nguoi(mats)
    mau_kg = (loi.tron(B['tim'], '#FFFFFF', 0.2), loi.tron(B['kem'], B['tim_dam'], 0.3), '#E8E4F0', loi.tron(B['lanh'], '#FFFFFF', 0.4), B['tim_dam'])
    mat_bac = vl(loi.tron(B['nau'], B['nen'], 0.5), 0.5, ten='bac-khan-dai')
    ghi = 0
    n_moi = bt['so_khan_gia']
    for cum, (y0, y1) in enumerate(((-1.0, 3.0), (3.4, 7.2))):
        for b in range(3):
            xb = -6.2 - b * 1.0
            hop(f'khan-bac{cum}{b}', (1.0, y1 - y0, 0.4 + 0.4 * b), (xb - 0.0, (y0 + y1) / 2, (0.4 + 0.4 * b) / 2), mat_bac, bo=0.02)
            so = int(n_moi / 3)
            for i in range(so):
                y = y0 + 0.3 + (y1 - y0 - 0.6) * (i + 0.5) / so
                o = bpy.data.objects.new(f'khan-gia{ghi}', luoi)
                o.location = (xb + 0.05, y, 0.4 + 0.4 * b)
                o.rotation_euler = (0, 0, math.radians(90 + 8 * (R() - 0.5)))
                o.scale = (1.1, 1.1, 1.1)
                o.color = loi.hexrgb(mau_kg[int(R() * len(mau_kg))])
                loi.link(o)
                ghi += 1
    loi.tat_bong_vat_sang()

    may = dict(
        toan=goi_y((3.4, -8.6, 2.4), (-0.8, 3.8, 1.9), 26, 6.3, (-1.5, 1.2, 1.4), 'toàn chéo: bục MC lệch phải tiền cảnh, ba bục chéo có bảng điểm lật số, tường LED lệch, khán đài bên trái', 60),
        trung=goi_y((-1.2, -3.4, 1.5), (-2.2, 1.0, 1.5), 42, 2.8, (-2.0, 1.1, 1.35), 'trung: ba nút bấm vòm ba màu, bảng điểm lật số phía trên', 60),
        can=goi_y((-2.0, -1.3, 2.35), (-2.0, 1.4, 2.5), 75, 2.0, (-2.0, 1.4, 2.45), 'cận: bảng điểm lật số của bục B đang lật (chủ thể: lá lật + chữ số)', 37),
        troi=dict(tu=goi_y((5.5, -8.0, 4.0), (-1.0, 3.0, 2.0), 24, 4.5, (-1.5, 1.2, 1.4)),
                  den=goi_y((1.0, -4.5, 2.0), (-1.6, 1.1, 1.8), 32, 3.0, (-1.8, 1.0, 1.5))),
    )
    cho_dung = [dict(ten='goha-san-khau', vi_tri=(-1.0, 2.0, 0.18), xoay_z=-20, tu_the='dung', ghi_chu='đứng trên bậc dưới, sau bục B')]
    return dict(ten=TEN, may=may, cho_dung=cho_dung, cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(26, 18, 7.6), bien_the=bt, troi_tam_cuong_do=0.04, khung_chup=60, so_khan_gia=ghi)


def den_tam(kq):
    """ĐÈN TẠM của script thử: lấp tím nhẹ để thấy hình khối khán đài và mặt sàn."""
    den('AREA', (0.0, -6.0, 6.5), '#9A8CE8', 55, 6.0, nhin=(0, 2, 0.5), bong=False, ten='tam-lap', that=False)

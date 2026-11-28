"""Thư viện 3D bão — sa bàn cắt ngang "soi xuyên tường" (chữ ký hình của kênh) và bóng người không mặt.

    import sa_ban
    S = sa_ban.mat_cat(cho_tru='tang_ham', nguoi=True)      # mặt đất cắt ở y = 0, nhìn từ phía -Y
    # cho_tru: 'tang_ham' (tầng hầm bê tông dưới nhà) | 'phong_an_toan' (phòng bê tông trong nhà, trên mặt đất)
    #          | 'khong' (nhà không có chỗ trú: người ở phòng giữa tầng trệt)
Máy quay gợi ý: (-4.5, -19, 0.5) nhìn (-2.5, 60, 9.5), lens 22 (xem tap/EP001-joplin-2011/3d/bia_3d.py).
Luật kênh: bóng người trắng phẳng, không mặt, không diễn cảnh bị thương.
"""
import math

import nen
from nen import P, toon

HX, HY, HZ = 4.6, 10.0, 3.6  # nửa rộng, sâu, độ sâu tầng hầm


def bong_nguoi(ten='nguoi', loc=(0, 0, 0), tu_the='ngoi', s=1.0, sang=1.4, parent=None):
    """Bóng người trắng phẳng không mặt (phát sáng nhẹ để nổi trên nền tối). tu_the: ngoi | dung | cui (thu mình)."""
    m = toon.phat_sang('#E6EEF0', sang, 'bong-nguoi')
    g = toon.rong(ten, tuple(loc))
    if parent:
        g.parent = parent
    g.scale = (s, s, s)
    if tu_the == 'dung':
        toon.cau(f'{ten}-dau', 0.13, (0, 0, 1.62), m, seg=16, parent=g)
        toon.tru(f'{ten}-than', 0.2, 1.45, (0, 0, 0.74), m, r2=0.15, seg=16, parent=g)
    elif tu_the == 'cui':
        toon.cau(f'{ten}-dau', 0.12, (0.4, 0, 0.6), m, seg=16, parent=g)
        b = toon.tru(f'{ten}-lung', 0.17, 0.5, (0.08, 0, 0.36), m, r2=0.13, seg=16, parent=g)
        b.rotation_euler.y = math.radians(55)
        toon.hop(f'{ten}-goi', (0.3, 0.26, 0.2), (0.12, 0, 0.1), m, bevel=0.06, parent=g)
    else:  # ngồi bó gối
        toon.cau(f'{ten}-dau', 0.13, (0, 0, 0.62 * 1.1), m, seg=16, parent=g)
        toon.tru(f'{ten}-than', 0.17, 0.42, (0, 0, 0.32 * 1.1), m, r2=0.12, seg=16, parent=g)
        toon.hop(f'{ten}-chan', (0.36, 0.28, 0.16), (0.14, -0.04, 0.08), m, bevel=0.05, parent=g)
    return g


def mat_cat(cho_tru='tang_ham', nguoi=True, den_am=True, vien=True, mau_nha='#8FA7AE'):
    """Đất cắt ngang + (tầng hầm) + sàn nhà gỗ cắt mặt trước, viền teal dọc mép cắt. Trả dict các phần."""
    DAT, CO, DAT2 = toon.toon(P['dat_cat'], 'dat-cat'), toon.toon(P['dat'], 'co'), toon.toon('#2E241E', 'dat-sau')
    BT = toon.toon('#3E464A', 'be-tong')
    k = nen.khoi
    ham = cho_tru == 'tang_ham'
    day = -HZ - 0.3 if ham else -0.3
    k('dat-trai', -260, -HX, 0, HY + 0.3, -8, -0.3, DAT)
    k('dat-phai', HX, 260, 0, HY + 0.3, -8, -0.3, DAT)
    k('dat-duoi', -HX, HX, 0, HY + 0.3, -8, day, DAT)
    k('co-trai', -260, -HX, 0, HY + 0.3, -0.3, 0, CO)
    k('co-phai', HX, 260, 0, HY + 0.3, -0.3, 0, CO)
    k('dat-sau', -260, 260, HY + 0.3, 500, -8, 0, CO)
    for i, z in enumerate((-1.6, -3.1, -5.2, -6.6)):  # vân lớp đất, không đi qua lòng hầm
        for s in (-1, 1):
            toon.hop(f'van{i}{s}', (255, 0.05, 0.18), (s * (HX + 0.1 + 127.5), -0.03, z), DAT2, bevel=0.0)
        if z < day or not ham:
            toon.hop(f'van{i}g', (2 * HX + 0.2, 0.05, 0.18), (0, -0.03, z), DAT2, bevel=0.0)
    out = {}
    if ham:
        k('ham-sau', -HX, HX, HY, HY + 0.3, day, 0, toon.toon('#5E4632', 'ham-am'))
        k('ham-trai', -HX, -HX + 0.3, 0, HY, day, 0, BT)
        k('ham-phai', HX - 0.3, HX, 0, HY, day, 0, BT)
        k('ham-nen', -HX, HX, 0, HY, day, -HZ, toon.toon('#3A2E26', 'nen-ham'))
        k('ham-tran', -HX, HX, 0, HY, -0.3, 0.0, toon.toon('#6E7478', 'san'))
        if den_am:
            toon.cau('bong-den', 0.22, (-1.0, HY - 0.6, -0.75), toon.phat_sang('#FFC870', 12.0, 'bong-den'), seg=12)
            nen.chung.den('POINT', (-1.5, 6.5, -1.0), P['amber'], 1400, size=1.2)
            nen.chung.den('POINT', (2.5, 3.0, -2.2), '#F2C27A', 120, size=1.0, bong=False)
        if nguoi:
            out['nguoi'] = bong_nguoi('nguoi', (1.2, 5.5, -HZ), 'ngoi', s=2.4)
        if vien:
            VT = toon.phat_sang(P['teal'], 6.0, 'vien')
            for ten, (x0, z0), (x1, z1) in (('v-trai', (-HX, day), (-HX, 0)), ('v-phai', (HX, day), (HX, 0)),
                                             ('v-day', (-HX, day), (HX, day)), ('v-tren', (-HX, 0), (HX, 0))):
                toon.hop(ten, (abs(x1 - x0) + 0.12, 0.06, abs(z1 - z0) + 0.12), ((x0 + x1) / 2, -0.05, (z0 + z1) / 2), VT,
                         bevel=0.0)
    else:
        k('dat-lap', -HX, HX, 0, HY + 0.3, -8, -0.3, DAT)
        k('co-giua', -HX, HX, 0, HY + 0.3, -0.3, 0, CO)
    # nhà gỗ phía trên: sàn, tường sau + hông, khung cột lộ ở mặt cắt
    GO, TUONG, TRONG = toon.toon(P['go'], 'go'), toon.toon(mau_nha, 'tuong-nha'), toon.toon('#1A262B', 'trong-nha')
    k('nha-san', -HX - 0.3, HX + 0.3, -0.2, HY + 0.3, 0, 0.35, GO)
    k('nha-sau', -HX, HX, HY - 0.2, HY + 0.1, 0.35, 3.3, TRONG)
    k('nha-trai', -HX, -HX + 0.25, 1.5, HY, 0.35, 3.3, TUONG)
    for x in (-HX, -1.5, 1.5, HX - 0.2):
        k(f'cot{x}', x, x + 0.22, -0.1, 0.15, 0.35, 3.3, GO)
    k('dam-tren', -HX, HX, -0.1, 0.15, 3.1, 3.35, GO)
    if cho_tru == 'phong_an_toan':  # phòng bê tông nhỏ giữa nhà, sáng ấm
        k('pat-tuong-sau', -1.8, 1.8, 6.0, 6.3, 0.35, 2.8, BT)
        k('pat-trai', -1.8, -1.5, 3.0, 6.3, 0.35, 2.8, BT)
        k('pat-phai', 1.5, 1.8, 3.0, 6.3, 0.35, 2.8, BT)
        k('pat-tran', -1.8, 1.8, 3.0, 6.3, 2.8, 3.1, BT)
        nen.chung.den('POINT', (0, 4.6, 2.2), P['amber'], 500, size=0.6)
        if vien:
            VT = toon.phat_sang(P['teal'], 6.0, 'vien')
            for ten, (x0, z0), (x1, z1) in (('pv-trai', (-1.8, 0.35), (-1.8, 3.1)), ('pv-phai', (1.8, 0.35), (1.8, 3.1)),
                                             ('pv-tren', (-1.8, 3.1), (1.8, 3.1)), ('pv-day', (-1.8, 0.35), (1.8, 0.35))):
                toon.hop(ten, (abs(x1 - x0) + 0.1, 0.05, abs(z1 - z0) + 0.1), ((x0 + x1) / 2, 2.95, (z0 + z1) / 2), VT, bevel=0.0)
        if nguoi:
            out['nguoi'] = bong_nguoi('nguoi', (0.2, 4.6, 0.35), 'ngoi', s=2.4)
    elif cho_tru == 'khong' and nguoi:
        out['nguoi'] = bong_nguoi('nguoi', (0.4, 5.0, 0.35), 'cui', s=2.4, sang=0.9)
    return out

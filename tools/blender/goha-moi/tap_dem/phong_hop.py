"""Phòng họp 8 AM (bối cảnh mới của tập "Thức trắng đêm trước ngày lớn").

Phòng 6 x 6 m (x −3..3, y 0..6), cao 2,8 m. Bàn họp dài dọc trục Y (y 1,2..4,6), ghế văn phòng chân sao, đầu bàn xa (y ≈ 5)
là chỗ Lantern. Tường cuối có cửa sổ rèm lá (ánh sáng ban ngày trắng lạnh lọt qua khe) và bảng trắng có nét bút (không chữ),
đồng hồ treo tường kim chỉ 8:00, tivi tắt; trần có ba tấm đèn LED (nguồn sáng chính, trắng lạnh). Trên bàn: laptop, giấy,
cốc cà phê, chai nước, sổ, bút. Người phụ (the_gioi/nguoi_phu.py, dáng mặt đơn giản, không giống người thật) ngồi hai bên bàn,
quay mặt nhìn về đầu bàn của Lantern.

dung(nhin_ve=(x, y, z)) -> dict(nguoi=[...], ban_z=mặt bàn).
"""
import math

import bpy

from the_gioi import loi, nguoi_phu
from the_gioi.loi import cau, den, hop, mat_phang, ong, sang, tru, vl

TEN = 'phong_hop'
BAN_Z = 0.74


W0 = -0.6  # tường đầu phòng (đối diện Lantern, máy nhìn về phía này): cửa sổ rèm lá, bảng trắng, đồng hồ


def _vo_phong():
    tuong = vl('#3A3E4A', 0.85, ten='hop-tuong')
    mat_phang('hop-san', (6, 6.8), (0, 2.8, 0), loi.vl_caro('#2C2E38', '#30323C', 12, 13, 0.9, 0.0, 'hop-tham'))
    hop('hop-tran', (6.1, 6.9, 0.1), (0, 2.8, 2.85), vl('#5A5E6A', 0.9, ten='hop-tran'), bo=0)
    hop('hop-tuong-trai', (0.1, 6.9, 2.8), (-3.05, 2.8, 1.4), tuong, bo=0)
    hop('hop-tuong-phai', (0.1, 6.9, 2.8), (3.05, 2.8, 1.4), tuong, bo=0)
    hop('hop-tuong-cuoi', (6.1, 0.1, 2.8), (0, 6.25, 1.4), tuong, bo=0)
    # tường đầu có ô cửa sổ x −2.6..−0.6, z 0.8..2.4
    hop('hop-tuong-dau-a', (0.4, 0.1, 2.8), (-2.85, W0 - 0.05, 1.4), tuong, bo=0)
    hop('hop-tuong-dau-b', (3.6, 0.1, 2.8), (1.2, W0 - 0.05, 1.4), tuong, bo=0)
    hop('hop-tuong-dau-duoi', (2.0, 0.1, 0.8), (-1.6, W0 - 0.05, 0.4), tuong, bo=0)
    hop('hop-tuong-dau-tren', (2.0, 0.1, 0.4), (-1.6, W0 - 0.05, 2.6), tuong, bo=0)
    hop('hop-chan-tuong', (6.0, 0.02, 0.08), (0, W0 + 0.01, 0.04), vl('#22242C', 0.6), bo=0)


def _cua_so():
    """Rèm lá ngang trước ô cửa sổ, ngoài trời sáng trắng lạnh (ánh sáng ngày lọt qua khe)."""
    mat_phang('hop-troi', (4, 3), (-1.6, W0 - 1.2, 1.6), vl('#000000', 1.0, phat='#DCE6F5', cuong_do=3.0, ten='hop-troi'),
              xoay=(math.radians(90), 0, 0))
    la = vl('#C8CCD4', 0.6, ten='hop-la-rem')
    for i in range(20):
        hop(f'hop-la{i}', (2.0, 0.05, 0.006), (-1.6, W0, 0.84 + i * 0.08), la, bo=0.002, xoay=(math.radians(-35), 0, 0))
    hop('hop-rem-hop', (2.1, 0.08, 0.08), (-1.6, W0 + 0.02, 2.42), la, bo=0.01)
    den('AREA', (-1.6, W0 - 0.3, 1.6), '#DCE6F5', 260, 1.8, nhin=(-0.6, 3.0, 1.0), ten='hop-anh-ngay', that=True)


def _tuong_do():
    trang = vl('#E6E8EC', 0.3, ten='hop-bang')
    y = W0 + 0.015
    hop('hop-bang-trang', (1.8, 0.03, 1.0), (1.2, y, 1.45), trang, bo=0.01)
    hop('hop-bang-khung', (1.86, 0.02, 1.06), (1.2, y - 0.01, 1.45), vl('#9A9EA8', 0.3, kim=0.6), bo=0.01)
    but = [vl('#2A5AC8', 0.5), vl('#C83A3A', 0.5), vl('#2A2A30', 0.5)]
    pts = [[(0.5, 1.75), (0.9, 1.6), (1.2, 1.7), (1.5, 1.45)], [(0.5, 1.3), (0.8, 1.35), (1.1, 1.2), (1.6, 1.3), (1.9, 1.15)],
           [(0.6, 1.05), (1.0, 1.08)], [(1.3, 1.05), (1.8, 1.02)]]
    for i, ds in enumerate(pts):  # nét bút: biểu đồ đi xuống, gạch đầu dòng (không chữ)
        loi.duong_cong(f'hop-net{i}', [(x, y + 0.02, z) for x, z in ds], 0.006, but[i % 3])
    # đồng hồ treo tường kim chỉ 8:00 (nhìn từ phía Lantern: phải người xem là −X)
    cx, cz = -0.2, 2.2
    tru('hop-dong-ho', 0.17, 0.03, (cx, y, cz), vl('#F0F0F2', 0.4), xoay=(math.radians(90), 0, 0), seg=40)
    loi.vanh('hop-dong-ho-vien', 0.17, 0.012, (cx, y + 0.015, cz), vl('#2A2A30', 0.4), xoay=(math.radians(90), 0, 0))
    for dx, dz, day in ((0.0, 0.13, 0.006), (0.866 * 0.085, -0.5 * 0.085, 0.009)):  # phút chỉ 12, giờ chỉ 8
        ong(f'hop-kim{day}', (cx, y + 0.025, cz), (cx + dx, y + 0.025, cz + dz), day, vl('#18181C', 0.4))
    # tivi tắt trên tường phải, tủ thấp, cây cảnh góc
    hop('hop-tivi', (0.04, 1.4, 0.8), (2.98, 2.4, 1.5), vl('#0C0C10', 0.12, phu=0.8), bo=0.01)
    hop('hop-tu-thap', (0.45, 1.8, 0.7), (2.75, 2.4, 0.35), vl('#5A4636', 0.6), bo=0.01)
    tru('hop-chau-cay', 0.18, 0.4, (2.55, W0 + 0.4, 0.2), vl('#2A2A30', 0.6), r2=0.14)
    for i in range(7):
        a = i * 0.9
        cau(f'hop-la-cay{i}', 0.16, (2.55 + 0.15 * math.cos(a), W0 + 0.4 + 0.15 * math.sin(a), 0.6 + 0.1 * i), vl('#2E6A44', 0.7),
            ti_le=(1, 0.5, 1.6))


def _den_tran():
    for i, y in enumerate((1.6, 3.2, 4.8)):
        hop(f'hop-led{i}', (1.2, 0.6, 0.03), (0, y, 2.78), sang('#EEF4FF', 6.0), bo=0.005)
        hop(f'hop-led-vien{i}', (1.26, 0.66, 0.02), (0, y, 2.795), vl('#B8BCC4', 0.4), bo=0.005)
        den('AREA', (0, y, 2.74), '#E6F0FF', 160, 1.0, nhin=(0, y, 0), ten=f'hop-led-den{i}', that=True)


def _ghe(ten, x, y, yaw):
    den_m = vl('#1E2028', 0.5, ten='hop-ghe')
    goc = loi.rong(ten, (x, y, 0), (0, 0, math.radians(yaw)))
    hop(f'{ten}-dem', (0.48, 0.46, 0.08), (0, 0, 0.46), den_m, bo=0.03, cha=None).parent = goc
    hop(f'{ten}-tua', (0.46, 0.06, 0.55), (0, 0.24, 0.8), den_m, bo=0.03).parent = goc
    tru(f'{ten}-truc', 0.025, 0.36, (0, 0, 0.24), vl('#8A8E98', 0.3, kim=0.8)).parent = goc
    for k in range(5):
        a = k * 2 * math.pi / 5
        ong(f'{ten}-sao{k}', (0, 0, 0.06), (0.28 * math.cos(a), 0.28 * math.sin(a), 0.04), 0.018, den_m).parent = goc
    return goc


def _ban_va_do():
    go = vl('#4A3A30', 0.35, phu=0.4, ten='hop-mat-ban')
    hop('hop-ban', (1.4, 3.6, 0.05), (0, 2.9, BAN_Z - 0.025), go, bo=0.02)
    hop('hop-ban-yem-t', (0.04, 3.0, 0.5), (-0.55, 2.9, 0.45), vl('#2A2420', 0.6), bo=0.005)
    hop('hop-ban-yem-p', (0.04, 3.0, 0.5), (0.55, 2.9, 0.45), vl('#2A2420', 0.6), bo=0.005)
    # laptop, giấy, cốc, chai nước, sổ, bút trước từng chỗ ngồi
    vo = vl('#9A9EA8', 0.3, kim=0.6, ten='hop-laptop')
    for i, (x, y, yaw) in enumerate(((-0.42, 2.0, -90), (0.42, 3.4, 90), (-0.42, 3.4, -90))):
        g = loi.rong(f'hop-laptop{i}', (x, y, BAN_Z), (0, 0, math.radians(yaw)))
        hop(f'hop-laptop-de{i}', (0.32, 0.22, 0.012), (0, 0, 0.006), vo, bo=0.004).parent = g
        nap = hop(f'hop-laptop-nap{i}', (0.32, 0.01, 0.21), (0, 0.11, 0.1), vo, bo=0.004, xoay=(math.radians(-15), 0, 0))
        nap.parent = g
        hop(f'hop-laptop-man{i}', (0.29, 0.004, 0.18), (0, 0.104, 0.1), sang('#A8C0E8', 0.8), bo=0.002,
            xoay=(math.radians(-15), 0, 0)).parent = g
    giay = vl('#ECEAE4', 0.8, ten='hop-giay')
    for i, (x, y, g_) in enumerate(((0.35, 2.1, 8), (-0.3, 2.8, -12), (0.3, 4.1, 4), (-0.25, 4.15, -6), (0.38, 2.7, 15))):
        hop(f'hop-giay{i}', (0.21, 0.297, 0.004), (x, y, BAN_Z + 0.002), giay, bo=0.001, xoay=(0, 0, math.radians(g_)))
    for i, (x, y, mau) in enumerate(((0.5, 2.45, '#E8E2D8'), (-0.5, 3.0, '#3A5A8A'), (0.48, 3.85, '#E8E2D8'), (-0.5, 4.2, '#8A3A3A'))):
        tru(f'hop-coc{i}', 0.04, 0.1, (x, y, BAN_Z + 0.05), vl(mau, 0.4), r2=0.045)
        tru(f'hop-cafe{i}', 0.036, 0.004, (x, y, BAN_Z + 0.09), vl('#3A2016', 0.2))
    for i, (x, y) in enumerate(((0.2, 1.6), (-0.15, 3.7), (0.15, 4.4))):
        tru(f'hop-chai{i}', 0.032, 0.22, (x, y, BAN_Z + 0.11), vl('#A8C8E8', 0.1, alpha=0.6))
        tru(f'hop-chai-nap{i}', 0.018, 0.03, (x, y, BAN_Z + 0.235), vl('#2A6AC8', 0.4))
    hop('hop-so', (0.16, 0.22, 0.015), (-0.12, 4.45, BAN_Z + 0.008), vl('#2A2A34', 0.6), bo=0.004, xoay=(0, 0, math.radians(10)))
    tru('hop-but', 0.004, 0.14, (0.05, 4.5, BAN_Z + 0.006), vl('#C8A040', 0.3, kim=0.5), xoay=(0, math.radians(90), math.radians(30)))


CHO = (  # (x, y, kiểu, màu áo, tỉ lệ): hai bên bàn + một người ở đầu gần (tiền cảnh khi máy đặt ở đầu xa)
    (-0.95, 1.9, 0, '#5A6080', 1.3), (-0.95, 3.25, 2, '#7A5A4A', 1.25), (0.95, 2.4, 1, '#4A6A6A', 1.3),
    (0.95, 3.75, 3, '#6A4A6A', 1.25), (0.0, 0.75, 1, '#3A3A48', 1.32),
)


def dung(nhin_ve=(0.0, 5.0, 1.25)):
    loi.bat_dau(TEN)
    _vo_phong()
    _cua_so()
    _tuong_do()
    _den_tran()
    _ban_va_do()
    nguoi = []
    for i, (x, y, kieu, mau, k) in enumerate(CHO):
        yaw = math.degrees(math.atan2(nhin_ve[0] - x, -(nhin_ve[1] - y)))
        _ghe(f'hop-ghe{i}', x, y, yaw)
        # người phụ là dáng đứng thấp (~1,13 m x tỉ lệ): hạ 0,15 m để vai ngang mặt bàn như đang ngồi; thân che mặt ghế
        n = nguoi_phu.tao(f'hop-nguoi{i}', (x, y, -0.15), yaw, k, mau, kieu=kieu, co_dt=False,
                          bieu_cam='tho' if i % 2 else 'thuong')
        nguoi_phu.dat_dang(n, cui=-6.0, may=6.0 if i % 2 else 2.0)
        nguoi.append(n)
    _ghe('hop-ghe-lantern', nhin_ve[0], nhin_ve[1] + 0.05, 0)
    loi.tat_bong_vat_sang()
    for n in nguoi:
        n['ti_le'] = n['than'].scale[0]
    return dict(nguoi=nguoi, ban_z=BAN_Z)


# ----------------------------------------------------------------------------- chuyển động người phụ (khoá từng khung)
def _muot(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lich_chop(seed, f0, f1, khoang=(55, 120)):
    """Khung bắt đầu các cái chớp mắt trong [f0, f1] (khung toàn cục để liền mạch qua các cảnh)."""
    import random
    r = random.Random(seed)
    f, ds = f0 - r.randint(0, khoang[1]), []
    while f < f1:
        f += r.randint(*khoang)
        ds.append(f)
    return ds


def song(n, i, g0, so_khung, huong, noi=None):
    """Người phụ `n` (số i) sống suốt cảnh: thở (ngực nở), chớp mắt, đầu lắc nhẹ theo `huong(f) -> (cui, ngang, may)`,
    nói (miệng mấp máy) khi noi(f) > 0. g0 = khung toàn cục của khung cục bộ 0 (thở, chớp liền qua các cảnh).
    Khung Blender = khung cục bộ + 1."""
    chop = lich_chop(31 + i * 7, g0 - 200, g0 + so_khung + 10)
    k = n['ti_le']
    for f in range(so_khung + 1):
        g = g0 + f
        nhay = 0.0
        for c in chop:
            d = g - c
            if 0 <= d < 5:
                nhay = (0.5, 1.0, 1.0, 0.6, 0.2)[d]
        cui, ngang, may = huong(f)
        s = math.sin(2 * math.pi * g / (95 + 9 * i) + i * 1.7)
        cui += 1.5 * s  # gật rất nhẹ theo nhịp thở
        ngang += 1.2 * math.sin(2 * math.pi * g / (140 + 13 * i) + i)
        ngap = max(0.0, noi(f)) if noi else 0.0
        nguoi_phu.dat_dang(n, cui=cui, ngang=ngang, nhay=nhay, may=may, ngap=ngap)
        fb = f + 1
        n['than'].scale = (k * (1 - 0.006 * s), k * (1 + 0.012 * s), k * (1 + 0.018 * s))
        n['than'].keyframe_insert('scale', frame=fb)
        n['dau'].keyframe_insert('rotation_euler', frame=fb)
        for o in n['mat']:
            o.keyframe_insert('scale', frame=fb)
        for o in n['anh']:
            o.keyframe_insert('hide_render', frame=fb)
        n['mieng'].keyframe_insert('scale', frame=fb)
        n['mieng'].keyframe_insert('location', frame=fb)
        for o in n['may']:
            o.keyframe_insert('location', frame=fb)
    for o in [n['than'], n['dau'], n['mieng'], *n['mat'], *n['may']]:
        ad = o.animation_data
        for fc in (ad.action.fcurves if ad and ad.action and hasattr(ad.action, 'fcurves') else ()):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'


def noi_sin(f0, f1, toc=7.0, bien=0.28):
    """Hàm miệng nói từ khung f0 tới f1 (mấp máy không đều)."""
    def h(f):
        if not f0 <= f <= f1:
            return 0.0
        return bien * max(0.0, math.sin(f / toc * math.pi) * 0.7 + 0.3 * math.sin(f / 2.3))
    return h

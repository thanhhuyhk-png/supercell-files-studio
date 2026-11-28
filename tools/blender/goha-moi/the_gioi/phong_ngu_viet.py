"""Thế giới 1: phòng ngủ nhà ống Việt ban đêm ("thế giới thật" nơi hành vi diễn ra).

Phòng rộng 3,4 m (x -1,7..1,7), sâu 5,2 m (y 0..5,2), cao 2,8 m; thiếu bức tường phía máy (-Y). Giường dựa tường trái, bàn máy tính
tường phải, cửa ban công ở cuối phòng, ngoài ban công là dây phơi đồ, lan can sắt, dây điện chằng chịt, nhà đối diện sáng đèn.
Nguồn sáng thật: màn hình điện thoại, đèn ngủ, dải LED tím sau đầu giường, màn hình bàn, đèn neon "PHỞ" ngoài phố, đèn đường.

dung(bien_the, bang_mau, tex) -> dict (xem __init__). bien_the: den_tuyp (bool, bật đèn tuýp trần), quat (bool, quạt quay theo khung),
phone_sang (số, hệ số sáng điện thoại, mặc định 1).
"""
import math

from . import loi
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_anh, vl_caro, vl_mau_vat, vl_phat_mau_vat, den, vat_sang, rong,
                  tam_dung, mat_phang, duong_cong, ban_sao, dat_mau, goi_y, rng, duong_tex)

TEN = 'phong_ngu_viet'


def bpy_remove(o):
    import bpy
    bpy.data.objects.remove(o)


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(den_tuyp=False, quat=True, phone_sang=1.0)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(11)

    # ------------------------------------------------ vật liệu
    tuong = vl(loi.tron(B['nen2'], B['nen'], 0.35), 0.92, ten='tuong')
    tuong_toi = vl(loi.tron(B['nen2'], B['nen'], 0.7), 0.92, ten='tuong-toi')
    tran = vl(loi.tron(B['nen2'], B['kem'], 0.12), 0.95, ten='tran')
    phao = vl(loi.tron(B['kem'], B['nen2'], 0.35), 0.6, ten='phao')
    go = vl(B['nau'], 0.55, ten='go')
    go_toi = vl(loi.tron(B['nau'], B['nen'], 0.5), 0.5, ten='go-toi')
    den_mo = vl('#0B0912', 0.45, phu=0.3, ten='den-mo')
    vai_tim = vl(loi.tron(B['tim'], B['nen'], 0.35), 0.9, ten='vai-tim')
    vai_dam = vl(B['tim_dam'], 0.92, ten='vai-dam')
    goi_m = loi.vl_hoa_van(loi.duong_tex(tex, 'goi', 'goi.png'), 0.9, ten='goi-hoa-van')
    chan_m = loi.vl_hoa_van(loi.duong_tex(tex, 'chan', 'chan.png'), 0.9, lap=(3, 3), ten='chan-hoa-van')
    chan_gap_m = loi.vl_hoa_van(loi.duong_tex(tex, 'chan', 'chan.png'), 0.9, lap=(4, 1), ten='chan-gap-hoa-van')
    kem = vl(B['kem'], 0.8, ten='kem')
    kim_loai = vl('#2A2630', 0.35, kim=0.7, ten='kim-loai')
    sat = vl('#181520', 0.5, kim=0.6, ten='sat')
    nhua_xanh = vl('#2F6FD8', 0.5, ten='nhua-xanh')
    la = vl('#2E7A56', 0.7, ten='la')
    do_m = vl(B['do'], 0.7, ten='do')
    vang_m = vl(B['vang'], 0.6, ten='vang')
    gach = vl_caro(loi.tron(B['nen2'], B['kem'], 0.30), loi.tron(B['nen2'], B['kem'], 0.22), 5.67, 8.67, 0.3, 0.45, 'gach')
    gach_bc = vl_caro(loi.tron(B['nen2'], B['kem'], 0.26), loi.tron(B['nen2'], B['kem'], 0.2), 3.7, 1.8, 0.4, 0.3, 'gach-bc')

    # ------------------------------------------------ vỏ phòng
    mat_phang('san', (3.4, 5.2), (0, 2.6, 0), gach)
    hop('tran', (3.5, 5.3, 0.1), (0, 2.6, 2.85), tran, bo=0)
    hop('tuong-trai', (0.1, 5.3, 2.8), (-1.75, 2.6, 1.4), tuong_toi, bo=0)
    hop('tuong-phai', (0.1, 5.3, 2.8), (1.75, 2.6, 1.4), tuong_toi, bo=0)
    # tường cuối có ô cửa ban công x 0,0..1,5; cao 2,2
    hop('tuong-cuoi-a', (1.8, 0.1, 2.8), (-0.9, 5.25, 1.4), tuong, bo=0)
    hop('tuong-cuoi-b', (0.3, 0.1, 2.8), (1.65, 5.25, 1.4), tuong, bo=0)
    hop('tuong-cuoi-tren', (1.5, 0.1, 0.6), (0.75, 5.25, 2.5), tuong, bo=0)
    for nm, kt, vt in (('phao-t', (0.04, 5.2, 0.12), (-1.68, 2.6, 0.06)), ('phao-p', (0.04, 5.2, 0.12), (1.68, 2.6, 0.06)),
                       ('phao-c', (1.8, 0.04, 0.12), (-0.8, 5.18, 0.06))):
        hop(nm, kt, vt, phao, bo=0.006)
    # khung cửa nhôm + cánh trượt mở một nửa
    for nm, kt, vt in (('khung-t', (0.05, 0.12, 2.2), (0.0, 5.25, 1.1)), ('khung-p', (0.05, 0.12, 2.2), (1.5, 5.25, 1.1)),
                       ('khung-tren', (1.55, 0.12, 0.05), (0.75, 5.25, 2.2))):
        hop(nm, kt, vt, kim_loai, bo=0.008)
    hop('canh-trai', (0.04, 0.05, 2.1), (0.05, 5.1, 1.1), kim_loai, bo=0.006)
    hop('canh-tren', (0.76, 0.05, 0.04), (0.42, 5.1, 2.1), kim_loai, bo=0.006)
    hop('canh-duoi', (0.76, 0.05, 0.04), (0.42, 5.1, 0.04), kim_loai, bo=0.006)
    hop('canh-giua', (0.04, 0.05, 2.1), (0.8, 5.1, 1.1), kim_loai, bo=0.006)
    # rèm kéo gọn sang trái
    for i in range(7):
        x = -0.12 - i * 0.075
        hop(f'rem{i}', (0.07, 0.08, 2.35 - 0.04 * (i % 2)), (x, 5.05, 1.2), vai_tim if i % 2 else vai_dam, bo=0.025)
    hop('thanh-rem', (1.9, 0.03, 0.03), (-0.55, 5.05, 2.4), kim_loai, bo=0.005)

    # ------------------------------------------------ đèn tuýp + quạt trần
    o_tuyp = hop('den-tuyp', (0.06, 1.2, 0.06), (0.0, 1.5, 2.77), sang('#E6EEFF', 3.0 if bt['den_tuyp'] else 0.0) if bt['den_tuyp'] else vl('#D8D8E0', 0.3), bo=0.02)
    hop('den-tuyp-khung', (0.14, 1.3, 0.04), (0.0, 1.5, 2.795), kim_loai, bo=0.01)
    if bt['den_tuyp']:
        den_that.append(den('AREA', (0.0, 1.5, 2.7), '#E8F0FF', 200, 1.2, nhin=(0, 1.5, 0), ten='den-tuyp').name)
        vat_sang_ds.append(o_tuyp.name)
    fan = rong('quat-goc', (0.0, 3.0, 2.8))
    tru('quat-can', 0.012, 0.25, (0.0, 3.0, 2.675), kim_loai, cha=fan)
    quay = rong('quat-quay', (0.0, 3.0, 2.54), cha=fan)
    tru('quat-dong-co', 0.09, 0.09, (0.0, 3.0, 2.54), vl('#26212E', 0.4, kim=0.5), cha=fan)
    cau('quat-chop', 0.07, (0.0, 3.0, 2.48), vl('#26212E', 0.4, kim=0.5), cha=fan, ti_le=(1, 1, 0.6))
    for i in range(3):
        a = i * 2 * math.pi / 3
        hop(f'quat-canh{i}', (0.42, 0.12, 0.012), (0.32 * math.cos(a), 3.0 + 0.32 * math.sin(a), 2.545), vl(B['nau_sang'], 0.5), bo=0.004,
            xoay=(0, math.radians(4), a), cha=quay)
    if bt['quat']:
        fc = quay.driver_add('rotation_euler', 2)
        fc.driver.type = 'SCRIPTED'
        fc.driver.expression = 'frame * 0.33'

    # ------------------------------------------------ giường (tường trái)
    hop('giuong-khung', (1.62, 2.1, 0.28), (-0.9, 3.55, 0.14), go, bo=0.02)
    hop('giuong-chan', (1.5, 0.05, 0.12), (-0.9, 2.47, 0.12), go_toi, bo=0.01)
    hop('nem', (1.52, 2.0, 0.22), (-0.9, 3.55, 0.39), vl(B['kem'], 0.85, ten='nem'), bo=0.06, seg=3)
    hop('ga-giuong', (1.54, 2.02, 0.05), (-0.9, 3.55, 0.485), vai_dam, bo=0.02, seg=3)
    hop('dau-giuong', (1.7, 0.12, 1.0), (-0.9, 4.68, 0.7), vl(loi.tron(B['nau'], B['tim_dam'], 0.5), 0.8, ten='dau-giuong'), bo=0.05, seg=3)
    # chăn trùm nửa dưới, nếp gấp bằng vài khối tròn
    cau('chan', 1.0, (-0.9, 3.0, 0.52), chan_m, ti_le=(0.77, 0.56, 0.1), seg=32)
    for i, (x, y, s) in enumerate(((-1.35, 2.9, 0.2), (-0.65, 2.75, 0.17), (-1.0, 3.3, 0.15), (-0.5, 3.25, 0.13))):
        cau(f'chan-nep{i}', s, (x, y, 0.62), chan_m, ti_le=(1.7, 1.3, 0.4))
    cau('chan-gap', 0.13, (-0.9, 3.5, 0.6), chan_gap_m, ti_le=(5.2, 1.0, 0.75), seg=32)
    for i, x in enumerate((-1.2, -0.55)):
        cau(f'goi{i}', 0.3, (x, 4.38, 0.62), goi_m, ti_le=(1.1, 0.7, 0.45))
    # gấu bông
    gb = vl(B['nau_sang'], 0.92, ten='gau')
    cau('gau-than', 0.12, (-1.45, 3.9, 0.67), gb, ti_le=(1, 0.9, 1.1))
    cau('gau-dau', 0.09, (-1.45, 3.88, 0.84), gb)
    for s in (-1, 1):
        cau('gau-tai', 0.035, (-1.45 + s * 0.065, 3.88, 0.92), gb)
        cau('gau-tay', 0.04, (-1.45 + s * 0.13, 3.9, 0.7), gb)
    # dải LED tím sau đầu giường (đèn thật)
    led = hop('led-tim', (1.5, 0.02, 0.025), (-0.9, 4.595, 1.17), sang(B['tim'], 7.0), bo=0.01)
    vat_sang_ds.append(led.name)
    den_that.append(den('AREA', (-0.9, 4.55, 1.2), B['tim'], 16, 1.4, nhin=(-0.9, 3.0, 0.7), ten='led-tim-den').name)
    den_that.append(den('POINT', (-0.9, 4.5, 0.95), B['tim'], 8, 0.3, bong=False, ten='led-tim-hat').name)

    # ------------------------------------------------ tủ đầu giường + đèn ngủ + đồng hồ
    hop('tu-dau', (0.45, 0.42, 0.5), (0.22, 4.45, 0.25), go, bo=0.02)
    hop('tu-dau-ngan', (0.4, 0.01, 0.16), (0.22, 4.235, 0.34), go_toi, bo=0.004)
    cau('tu-dau-nut', 0.012, (0.22, 4.225, 0.34), vl(B['vang'], 0.3, kim=0.8))
    tru('den-de', 0.07, 0.025, (0.22, 4.45, 0.512), kim_loai)
    tru('den-than', 0.012, 0.28, (0.22, 4.45, 0.65), kim_loai)
    chao = tru('den-chao', 0.15, 0.2, (0.22, 4.45, 0.84), sang(B['kem'], 4.0), r2=0.09)
    vat_sang_ds.append(chao.name)
    den_that.append(den('POINT', (0.22, 4.4, 0.84), B['am'], 150, 0.1, ten='den-ngu').name)
    den_that.append(den('SPOT', (0.22, 4.45, 0.9), B['am'], 120, 0.1, nhin=(-0.2, 4.0, 2.5), goc=80, ten='den-ngu-tran').name)
    # ly nước, đồng hồ báo thức, sạc
    tru('ly-nuoc', 0.035, 0.11, (0.36, 4.3, 0.565), vl('#B7D8F0', 0.1, alpha=0.5))
    hop('dong-ho', (0.12, 0.06, 0.07), (0.06, 4.3, 0.545), den_mo, bo=0.012)
    chu('dong-ho-so', loi.t('02:47', '2:47'), (0.06, 4.267, 0.545), 0.036, sang(B['do'], 5.0), day=0.002)
    vat_sang_ds.append('dong-ho-so')

    # ------------------------------------------------ điện thoại trên đùi (đèn thật, nguồn sáng chính)
    ph = vl_anh(duong_tex(tex, 'dien_thoai', 'dien-thoai.png'), cuong_do=2.2 * bt['phone_sang'], ten='man-dien-thoai')
    dt = rong('dien-thoai')  # dựng ở gốc rồi mới dời + nghiêng: con giữ vị trí tương đối
    hop('dt-than', (0.075, 0.155, 0.008), (0, 0, 0), den_mo, bo=0.004, cha=dt)
    man = mat_phang('dt-man', (0.068, 0.148), (0, 0, 0.0046), ph, cha=dt)
    vat_sang_ds.append(man.name)
    from mathutils import Matrix
    dt.location = (-0.85, 3.64, 0.86)
    dt.rotation_euler = (Matrix.Rotation(math.radians(-40), 4, 'X') @ Matrix.Rotation(math.radians(180), 4, 'Z')).to_euler()  # màn hình hướng +Y/lên, đỉnh màn hình về -Y: chữ thẳng với người ngồi và với máy cận qua vai
    den_that.append(den('AREA', (-0.85, 3.58, 0.98), '#BFE8FF', 2.5 * bt['phone_sang'], 0.2,
                        nhin=(-0.85, 4.0, 1.0), ten='dien-thoai-den').name)
    den_that.append(den('POINT', (-0.85, 3.52, 0.9), '#9FD8FF', 1.2 * bt['phone_sang'], 0.1, bong=False, ten='dien-thoai-hat').name)

    # ------------------------------------------------ bàn máy tính (tường phải)
    hop('ban-mat', (0.62, 1.4, 0.04), (1.38, 2.1, 0.75), go, bo=0.01)
    for sy in (1.45, 2.75):
        hop('ban-chan', (0.58, 0.04, 0.73), (1.38, sy, 0.365), go_toi, bo=0.005)
    hop('ban-hoc-tu', (0.45, 0.5, 0.5), (1.45, 2.55, 0.5), go_toi, bo=0.01)
    mh = vl_anh(duong_tex(tex, 'man_hinh_may_tinh', 'man-hinh-may-tinh.png'), cuong_do=1.8, ten='man-hinh-ban')
    mh_o = tam_dung('man-hinh', (0.56, 0.32), (1.55, 2.1, 1.1), mh, huong_z=math.radians(-90))
    hop('man-hinh-vien', (0.025, 0.6, 0.36), (1.58, 2.1, 1.1), den_mo, bo=0.01)
    tru('man-hinh-chan', 0.008, 0.18, (1.6, 2.1, 0.86), kim_loai)
    hop('man-hinh-de', (0.14, 0.2, 0.012), (1.58, 2.1, 0.776), kim_loai, bo=0.004)
    vat_sang_ds.append(mh_o.name)
    den_that.append(den('AREA', (1.3, 2.1, 1.1), B['lanh'], 40, 0.55, nhin=(0.6, 2.1, 0.9), ten='man-hinh-den').name)
    hop('ban-phim', (0.16, 0.42, 0.02), (1.28, 2.1, 0.78), den_mo, bo=0.006)
    cau('chuot', 0.03, (1.3, 2.5, 0.78), den_mo, ti_le=(1, 0.65, 0.5))
    # loa, cốc cà phê, tai nghe
    for sy in (1.7, 2.5):
        hop('loa', (0.1, 0.1, 0.18), (1.52, sy, 0.86), den_mo, bo=0.02)
        cau('loa-nut', 0.012, (1.47, sy, 0.84), sang(B['lanh'], 4.0))
    tru('coc', 0.04, 0.09, (1.2, 1.65, 0.8), kem)
    tru('coc-cf', 0.034, 0.005, (1.2, 1.65, 0.846), vl('#2A160C', 0.3))
    loi.vanh('coc-quai', 0.025, 0.007, (1.2, 1.605, 0.8), kem, xoay=(math.radians(90), 0, 0))
    # ghế xoay
    gh = rong('ghe', (0.7, 2.15, 0), (0, 0, math.radians(-25)))
    tru('ghe-chan', 0.02, 0.4, (0.7, 2.15, 0.2), kim_loai, cha=gh)
    for i in range(5):
        a = i * 2 * math.pi / 5
        ong('ghe-banh', (0.7, 2.15, 0.06), (0.7 + 0.25 * math.cos(a), 2.15 + 0.25 * math.sin(a), 0.04), 0.014, kim_loai, cha=gh)
        cau('ghe-bx', 0.025, (0.7 + 0.25 * math.cos(a), 2.15 + 0.25 * math.sin(a), 0.03), den_mo, cha=gh)
    hop('ghe-ngoi', (0.46, 0.46, 0.1), (0.7, 2.15, 0.46), vl(B['tim_dam'], 0.8, ten='ghe-vai'), bo=0.04, seg=3, cha=gh)
    hop('ghe-lung', (0.44, 0.08, 0.5), (0.7, 2.37, 0.76), vl(B['tim_dam'], 0.8), bo=0.04, seg=3, cha=gh)
    # balo
    hop('balo', (0.32, 0.17, 0.42), (0.55, 1.55, 0.21), vl(B['do'], 0.8, ten='balo'), bo=0.06, seg=3, xoay=(math.radians(-8), 0, math.radians(20)))
    hop('balo-tui', (0.24, 0.05, 0.16), (0.55, 1.45, 0.14), vl(B['nau'], 0.8), bo=0.02, xoay=(math.radians(-8), 0, math.radians(20)))

    # ------------------------------------------------ tủ quần áo, máy lạnh, kệ, router
    hop('tu-ao', (0.6, 0.95, 2.1), (1.4, 0.75, 1.05), go, bo=0.02)
    hop('tu-ao-khe', (0.012, 0.01, 2.0), (1.098, 0.75, 1.05), go_toi, bo=0.002)
    for sy in (0.62, 0.88):
        hop('tu-ao-tay', (0.02, 0.02, 0.28), (1.088, sy, 1.0), vl(B['vang'], 0.3, kim=0.8), bo=0.006)
    hop('tu-ao-guong', (0.012, 0.34, 1.2), (1.098, 0.45, 1.25), vl('#2A2638', 0.05, kim=0.9), bo=0.005)
    hop('may-lanh', (0.28, 0.9, 0.28), (1.58, 3.55, 2.35), vl('#D8D4E0', 0.45, ten='may-lanh'), bo=0.06, seg=3)
    hop('may-lanh-khe', (0.02, 0.8, 0.03), (1.435, 3.55, 2.27), den_mo, bo=0.006)
    ml = cau('may-lanh-led', 0.011, (1.435, 3.2, 2.4), sang(B['xanh_la'], 6.0))
    vat_sang_ds.append(ml.name)
    hop('ke', (0.22, 0.9, 0.03), (1.62, 3.4, 1.7), go, bo=0.005)
    router = hop('router', (0.08, 0.2, 0.035), (1.62, 3.4, 1.735), den_mo, bo=0.008)
    for i, c in enumerate((B['xanh_la'], B['xanh_la'], B['am'])):
        cau(f'router-led{i}', 0.006, (1.58, 3.33 + i * 0.03, 1.755), sang(c, 8.0))
    for sy in (3.3, 3.5):
        tru('router-anten', 0.005, 0.2, (1.62, sy, 1.85), den_mo)
    for i, c in enumerate((B['tim'], B['am'], B['lanh'], B['do'], B['kem'])):
        hop(f'sach{i}', (0.15, 0.04, 0.2 + (i % 2) * 0.04), (1.62, 3.72 + i * 0.05, 1.82), vl(c, 0.8), bo=0.004, xoay=(0, 0, math.radians((i - 2) * 1.5)))
    # lịch + poster trên tường phải
    hop('lich', (0.02, 0.28, 0.4), (1.69, 2.9 + 0.0, 1.75), do_m, bo=0.006)
    chu('lich-chu', '11', (1.675, 2.9, 1.78), 0.18, vl(B['kem'], 0.6), xoay=(math.radians(90), 0, math.radians(90)), day=0.003)
    hop('poster', (0.02, 0.5, 0.7), (1.69, 1.7, 1.75), vl(B['tim_dam'], 0.8, ten='poster'), bo=0.006)
    chu('poster-chu', 'CHILL', (1.675, 1.7, 1.75), 0.1, vl(B['am'], 0.5), xoay=(math.radians(90), 0, math.radians(90)), day=0.003)

    # ------------------------------------------------ dây đèn nháy ấm dọc tường trái (đèn thật) + khung tranh + kệ trên đầu giường
    bong_day = cau('bong-day-goc', 0.022, (0, -20, 0), sang(B['am'], 9.0), seg=10)
    pts_day = []
    for i in range(23):
        t = i / 22
        y = 0.6 + 4.0 * t
        z = 2.35 - 0.18 * math.sin(math.pi * t * 3) ** 2
        pts_day.append((-1.69, y, z))
        b = ban_sao(bong_day, vt=(-1.69, y, z))
        b.name = f'bong-day{i}'
        vat_sang_ds.append(b.name)
    duong_cong('day-den-nhay', pts_day, 0.004, vl('#0A0810', 0.5))
    bpy_remove(bong_day)
    for i, y in enumerate((1.4, 2.8, 4.2)):
        den_that.append(den('POINT', (-1.55, y, 2.3), B['am'], 40, 0.1, bong=False, ten=f'day-den-nhay{i}').name)
    for i, (y, z, w_, h_, c) in enumerate(((2.5, 1.65, 0.5, 0.7, B['tim']), (3.3, 1.7, 0.4, 0.5, B['am']), (4.0, 1.55, 0.35, 0.35, B['lanh']))):
        hop(f'tranh{i}', (0.025, w_, h_), (-1.7, y, z), vl(loi.tron(c, B['nen'], 0.5), 0.8), bo=0.006)
        hop(f'tranh-vien{i}', (0.02, w_ + 0.05, h_ + 0.05), (-1.715, y, z), vl(B['kem'], 0.5), bo=0.008)
    hop('ke-dau-giuong', (0.24, 1.0, 0.03), (-1.6, 3.2, 1.85), go, bo=0.005)
    for i, (y, c, hh) in enumerate(((2.8, B['tim'], 0.2), (2.9, B['am'], 0.24), (3.0, B['do'], 0.18), (3.5, B['kem'], 0.1))):
        hop(f'ke-do{i}', (0.15, 0.07, hh), (-1.6, y, 1.865 + hh / 2), vl(c, 0.7), bo=0.01)
    cau('ke-chau', 0.07, (-1.6, 3.8, 1.95), la)

    # ------------------------------------------------ đồ sàn
    hop('tham', (2.0, 2.2, 0.012), (0.1, 1.3, 0.006), vl(loi.tron(B['tim_dam'], B['nen2'], 0.3), 0.95, ten='tham'), bo=0.005)
    for dx in (0.0, 0.12):
        hop('dep', (0.09, 0.24, 0.025), (-0.15 + dx, 1.9, 0.02), vang_m, bo=0.01, xoay=(0, 0, math.radians(15)))
    hop('ro-do', (0.4, 0.3, 0.36), (-1.45, 1.6, 0.18), vl('#C77AA8', 0.6, ten='ro'), bo=0.04, seg=3)
    for i, (dx, dy, c) in enumerate(((-0.08, -0.03, B['kem']), (0.05, 0.04, B['xanh_la']), (0.0, 0.0, B['tim']))):
        hop(f'ro-ao{i}', (0.3, 0.2, 0.1), (-1.45 + dx, 1.6 + dy, 0.40 + i * 0.04), vl(c, 0.9), bo=0.04, seg=3, xoay=(0, 0, math.radians(i * 20)))
    # quạt đứng nhỏ trong góc trái
    tru('quat-dung-de', 0.12, 0.02, (-1.45, 0.9, 0.01), sat)
    tru('quat-dung-tru', 0.015, 0.7, (-1.45, 0.9, 0.36), sat)
    tru('quat-dung-lon', 0.19, 0.06, (-1.45, 0.9, 0.78), vl(B['kem'], 0.6), xoay=(math.radians(90), 0, 0))

    # ------------------------------------------------ ban công + dây phơi + lan can
    hop('ban-cong-san', (1.95, 1.2, 0.1), (0.72, 5.9, -0.05), vl(loi.tron(B['nen2'], B['kem'], 0.15), 0.8), bo=0.01)
    for i in range(17):
        hop(f'lan-can{i}', (0.025, 0.025, 0.95), (-0.2 + i * 0.115, 6.5, 0.475), sat, bo=0.004)
    hop('lan-can-ngang', (2.0, 0.04, 0.04), (0.72, 6.5, 1.0), sat, bo=0.008)
    hop('lan-can-duoi', (2.0, 0.04, 0.04), (0.72, 6.5, 0.12), sat, bo=0.008)
    for sx in (-0.2, 1.65):
        hop('tru-ban-cong', (0.05, 0.05, 2.2), (sx, 6.5, 1.1), sat, bo=0.008)
    ong('day-phoi', (-0.2, 6.2, 2.05), (1.65, 6.2, 2.05), 0.006, kim_loai)
    ao_tex = (('ao_1', 'ao-1.png'), ('ao_2', 'ao-2.png'), ('khan', 'khan.png'), ('ao_2', 'ao-2.png'), ('ao_1', 'ao-1.png'), ('khan', 'khan.png'))
    for i in range(6):
        x = -0.02 + i * 0.3
        m_ao = loi.vl_hoa_van(loi.duong_tex(tex, ao_tex[i][0], ao_tex[i][1]), 0.92, alpha=True, ten=f'ao-phoi-{i % 3}')
        o = tam_dung(f'ao-phoi{i}', (0.27, 0.34), (x, 6.2, 1.86 - 0.02 * (i % 3)), m_ao, huong_z=math.radians(6 * ((i % 3) - 1)))
        o.rotation_euler[1] = math.radians(2 * (i % 2 * 2 - 1))
    tru('chau-cay', 0.1, 0.18, (1.45, 5.75, 0.09), vl(B['do'], 0.6), r2=0.13)
    for i in range(7):
        a = i * 2 * math.pi / 7
        cau(f'cay{i}', 0.08, (1.45 + 0.09 * math.cos(a), 5.75 + 0.09 * math.sin(a), 0.3 + 0.07 * (i % 3)), la, ti_le=(1, 1, 0.8))
    cau('cay-giua', 0.1, (1.45, 5.75, 0.45), la)
    ghe_n = rong('ghe-nhua', (0.35, 5.7, 0))
    tru('ghe-nhua-mat', 0.14, 0.04, (0.35, 5.7, 0.3), nhua_xanh, cha=ghe_n)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        tru('ghe-nhua-chan', 0.016, 0.3, (0.35 + 0.1 * math.cos(a), 5.7 + 0.1 * math.sin(a), 0.15), nhua_xanh, cha=ghe_n)

    # ------------------------------------------------ phố ngoài: nhà đối diện, dây điện, biển neon, đèn đường
    toi = vl(loi.tron(B['nen'], '#000000', 0.2), 0.9, ten='nha-toi')
    cua_so_mat = loi.hexrgb('#000000')
    nha = [(-8, 9.0, 3.4, 9.0), (-4.3, 9.2, 3.0, 7.0), (-1.2, 9.0, 3.2, 10.5), (2.2, 9.3, 3.0, 8.0), (5.5, 9.0, 3.6, 11.0),
           (-12, 11, 4, 8), (9.5, 10.0, 4, 8)]
    mau_cs = (B['am'], B['am'], '#FFD89A', B['lanh'], '#FFE8C0', B['tim'])
    cs_goc = hop('cua-so-goc', (0.38, 0.03, 0.5), (0, -20, 0), vl_phat_mau_vat(2.2), bo=0.02)
    for bi, (cx, cy, rong_n, cao_n) in enumerate(nha):
        hop(f'nha{bi}', (rong_n, 3.0, cao_n), (cx, cy + 1.5, cao_n / 2 - 0.5), toi, bo=0.02)
        hop(f'nha-mai{bi}', (rong_n + 0.15, 3.1, 0.15), (cx, cy + 1.5, cao_n - 0.42), vl(loi.tron(B['nen2'], '#000000', 0.2), 0.8), bo=0.02)
        cols = max(2, int(rong_n / 0.9))
        for r_ in range(int(cao_n / 1.15)):
            for c_ in range(cols):
                if R() < 0.42:
                    continue
                cs = ban_sao(cs_goc, vt=(cx - rong_n / 2 + (c_ + 0.5) * rong_n / cols, cy - 0.02, 0.3 + r_ * 1.15),
                             mau=mau_cs[int(R() * len(mau_cs))] if R() > 0.2 else B['lanh'])
                cs.name = f'cua-so-sang{bi}-{r_}-{c_}'
    bpy_remove(cs_goc)
    # đèn neon "PHỞ" ngoài phố (đèn thật)
    nb = hop('neon-bien', (1.4, 0.04, 0.55), (2.6, 8.9, 3.3), vl('#120C1A', 0.6), bo=0.02)
    neon = chu('neon-pho', loi.t('PHỞ 24H', 'DINER 24H'), (2.6, 8.86, 3.3), 0.3, sang('#FF4FA0', 9.0), day=0.01)
    vat_sang_ds.append(neon.name)
    den_that.append(den('POINT', (2.4, 8.3, 3.3), '#FF4FA0', 900, 0.3, ten='neon-pho-den').name)
    # cột điện + dây điện chằng chịt
    hop('cot-dien', (0.3, 0.3, 7.0), (-2.6, 7.6, 3.2), vl('#2A2530', 0.8, ten='cot-dien'), bo=0.02)
    hop('xa-ngang', (2.4, 0.08, 0.08), (-2.6, 7.6, 5.2), sat, bo=0.01)
    hop('xa-ngang2', (2.0, 0.08, 0.08), (-2.6, 7.6, 4.6), sat, bo=0.01)
    tru('bien-ap', 0.28, 0.6, (-2.0, 7.6, 4.2), vl('#3A3440', 0.5, kim=0.4))
    day_mat = vl('#0A0810', 0.4, ten='day-dien')
    for i in range(9):
        z0 = 4.5 + i * 0.12
        y0 = 7.5 + (i % 3) * 0.12
        diem = []
        for k in range(13):
            t = k / 12
            diem.append((-3.8 + t * 10.0, y0 + 0.2 * math.sin(i + t * 3), z0 - 0.8 * (1 - (2 * t - 1) ** 2)))
        duong_cong(f'day-dien{i}', diem, 0.012, day_mat)
    # đèn đường: ánh sáng xanh tím lạnh hắt vào cửa ban công
    den_that.append(den('AREA', (0.8, 8.0, 2.2), '#6A7CFF', 25, 2.0, nhin=(0.8, 4.0, 1.0), ten='den-duong').name)
    den_that.append(den('AREA', (-1.0, 8.0, 3.0), '#FF9A5A', 40, 1.5, nhin=(0.4, 4.5, 0.8), bong=False, ten='den-duong-am').name)

    loi.tat_bong_vat_sang()

    # ------------------------------------------------ gợi ý máy + chỗ đứng
    may = dict(
        toan=goi_y((0.55, -0.5, 1.15), (-0.55, 3.9, 1.0), 24, 5.6, (-0.8, 3.3, 0.8), 'toàn phòng từ cửa: giường, bàn, ban công, quạt'),
        trung=goi_y((-0.15, 0.7, 1.0), (-0.85, 3.7, 0.85), 32, 2.8, (-0.85, 3.9, 0.9), 'trung: nhân vật ngồi trên giường, ánh điện thoại'),
        can=goi_y((-0.2, 4.3, 1.4), (-0.85, 3.64, 0.86), 60, 2.0, (-0.85, 3.64, 0.86), 'cận qua vai: màn hình điện thoại (chat tiếng Việt đọc được) là chủ thể, chăn trần bông nhận ánh sáng phía dưới'),
        troi=dict(tu=goi_y((1.1, -1.0, 1.55), (-0.3, 3.6, 1.0), 24, 4.0, (-0.8, 3.7, 0.9)),
                  den=goi_y((0.5, 0.9, 1.15), (-0.8, 3.8, 0.8), 30, 3.2, (-0.8, 3.7, 0.9))),
    )
    cho_dung = [
        dict(ten='goha-giuong', vi_tri=(-0.85, 3.98, 0.50), xoay_z=0, tu_the='ngoi', ghi_chu='ngồi dựa đầu giường, nhìn điện thoại'),
        dict(ten='goha-ban', vi_tri=(1.0, 3.4, 0.0), xoay_z=20, tu_the='dung', ghi_chu='đứng cạnh ghế xoay (cảnh nói chuyện)'),
        dict(ten='goha-ban-cong', vi_tri=(0.9, 5.7, 0.0), xoay_z=200, tu_the='dung', ghi_chu='đứng ngoài ban công, quay lưng vào phòng'),
    ]
    return dict(ten=TEN, may=may, cho_dung=cho_dung[:2], cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(3.4, 5.2, 2.8), bien_the=bt, troi_tam_cuong_do=0.12, khung_chup=12)


def den_tam(kq):
    """ĐÈN TẠM của script thử (không thuộc thế giới): lấp tím từ phía máy + bật sáng nhẹ vùng cạnh giường."""
    den('AREA', (0.3, -0.6, 2.5), '#9A8CE8', 28, 3.0, nhin=(-0.3, 3.2, 0.6), bong=False, ten='tam-lap', that=False)
    den('POINT', (-1.0, 1.4, 1.9), '#B06AFF', 10, 0.4, bong=False, ten='tam-tim', that=False)

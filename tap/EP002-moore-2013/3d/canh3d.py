"""EP002 Moore 2013 — 21 cảnh 3D Blender (toon, màu kênh), mỗi cảnh một hàm dựng.
  blender -b --factory-startup --python-exit-code 1 -P tap/EP002-moore-2013/3d/canh3d.py -- <CẢNH> <thư mục ra> [--res 100] [--n N] [--chi 1,40]
Luật: không người thật/mặt, không tên công trình, không chữ/logo; cảnh trường và người mất dùng hình trung tính (không dựng sụp có người).
Dạng lốc theo thời điểm (NWS-OUN-13, NIST 2.2): chạm đất nhỏ rồi lớn nhanh; mạnh nhất là nêm rộng > 1 dặm; tan dạng dây.
0 credit. Ra <thư mục>/####.png.
"""
import math
import random
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / 'tools' / 'blender' / 'thu-vien-bao'))
import nen  # noqa: E402
import loc  # noqa: E402
import nha  # noqa: E402
import pho  # noqa: E402
import sa_ban  # noqa: E402
from nen import P, toon, chung  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:]
CANH, RA = arg[0], Path(arg[1])
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100
N_ARG = int(arg[arg.index('--n') + 1]) if '--n' in arg else None
CHI = [int(x) for x in arg[arg.index('--chi') + 1].split(',')] if '--chi' in arg else None


# ------------------------------------------------------------------ khối dùng riêng cho tập
def benh_vien_thap(loc_=(0, 0, 0), rz=0.0, vo=0.0, seed=5, ten='bv'):
    """Bệnh viện khu nhà 1–2 tầng nối nhau (NIST 4.1). vo 0..1: tỉ lệ ô kính vỡ (lộ bên trong tối); khung không sập."""
    g = toon.rong(ten, loc_)
    g.rotation_euler.z = math.radians(rz)
    rng = random.Random(seed)
    tuong, kinh, lo = toon.toon('#C9C6BC', 'bv-tuong'), toon.toon(P['kinh'], 'bv-kinh'), toon.toon('#0E1418', 'bv-lo')
    mai = toon.toon('#5E6466', 'bv-mai')
    canh = [(-38, 26, 4.2), (0, 44, 8.4), (36, 28, 4.2)]  # (tâm x, dài, cao)
    for k, (cx, w, h) in enumerate(canh):
        toon.hop(f'{ten}-k{k}', (w, 22, h), (cx, 0, h / 2), tuong, bevel=0.02, parent=g)
        toon.hop(f'{ten}-m{k}', (w + 0.6, 22.6, 0.5), (cx, 0, h + 0.25), mai, bevel=0.0, parent=g)
        for t in range(int(h // 4.2)):
            for c in range(int(w // 3.2)):
                v = rng.random() < vo
                toon.hop(f'{ten}-cs{k}-{t}-{c}', (2.2, 0.08, 1.6), (cx - w / 2 + 1.8 + c * 3.2, -11.05, 2.1 + t * 4.2),
                         lo if v else kinh, bevel=0.0, parent=g)
    toon.hop(f'{ten}-sanh', (10, 4, 3.2), (0, -13, 1.6), tuong, bevel=0.02, parent=g)
    return g


def phong_an_toan(loc_=(0, 0, 0), cua_mo=0.0, ten='ham', manh=False):
    """Phòng an toàn trên mặt đất bằng bê tông, cửa thép, viền teal trên mép mái (màu nhận diện 'chỗ trú')."""
    x, y, z = loc_
    bt, thep, vien = toon.toon(P['betong'], f'{ten}-bt'), toon.toon('#5E6A6E', f'{ten}-thep'), toon.toon(P['teal'], f'{ten}-vien')
    nen.khoi(f'{ten}', x - 1.3, x + 1.3, y - 1.3, y + 1.3, z, z + 2.6, bt)
    nen.khoi(f'{ten}-mai', x - 1.45, x + 1.45, y - 1.45, y + 1.45, z + 2.6, z + 2.8, bt)
    for k, (a, b, c, d) in enumerate([(-1.47, 1.47, -1.47, -1.41), (-1.47, 1.47, 1.41, 1.47), (-1.47, -1.41, -1.47, 1.47), (1.41, 1.47, -1.47, 1.47)]):
        nen.khoi(f'{ten}-vien{k}', x + a, x + b, y + c, y + d, z + 2.76, z + 2.84, vien)
    cua = toon.hop(f'{ten}-cua', (0.9, 0.06, 2.05), (x, y - 1.33, z + 1.08), thep, bevel=0.0)
    if cua_mo > 0:
        cua.location.x -= 0.45
        cua.rotation_euler.z = math.radians(-100 * cua_mo)
        cua.location = (x - 0.45 + 0.45 * math.cos(math.radians(100 * cua_mo)), y - 1.33 - 0.45 * math.sin(math.radians(100 * cua_mo)), z + 1.08)
        toon.hop(f'{ten}-trong', (0.86, 0.04, 2.0), (x, y - 1.31, z + 1.08), toon.phat_sang('#F2D08A', 2.2, f'{ten}-am'), bevel=0.0)
    if manh:  # mảnh kim loại bay xuyên tường (FEMA Quan sát 5)
        m = toon.toon('#B9C2C4', f'{ten}-manh')
        b = toon.tru(f'{ten}-thanh', 0.05, 2.4, (x + 1.9, y - 0.4, z + 1.7), m, seg=10)
        b.rotation_euler = (math.radians(80), 0, math.radians(-35))
    return cua


def nang_sang_som():
    """Nắng sớm xiên ấm thêm vào ánh 'sau_bao' (bóng đổ dài, đỡ phẳng màu)."""
    chung.den('SUN', (-200, -60, 30), '#F2C08A', 2.2, size=3, nhin=(0, 0, 0), bong=True)


def den_cuu_ho(vt, n, k0=0):
    """Đèn xe cứu hộ đỏ/xanh nhấp nháy xen kẽ."""
    for j, mau in enumerate(('#FF3B30', '#3B6BFF')):
        d = chung.den('POINT', (vt[0] + j * 1.2, vt[1], vt[2]), mau, 0, size=0.3, bong=False)
        pairs = []
        for f in range(1, n + 1, 6):
            on = ((f // 6) + j + k0) % 2 == 0
            pairs.append((f, 1800.0 if on else 0.0))
        nen.kf(d.data, 'energy', pairs, 'CONSTANT')


def pho_ranch(y0=24, hu=(0, 0, 0, 0, 0), mau=None, seed=1):
    """Dãy nhà ranch hai bên đường như khu dân cư Moore."""
    mau = mau or ['#A99C86', '#8FA7AE', '#B9A88E', '#9AA4A6', '#A99C86']
    out = []
    for k, (x, dy, rz) in enumerate([(9, 0, -8), (-15, 3, 10), (30, 10, -4), (-36, 16, 6), (52, 24, -10)]):
        out.append(nha.nha_go((x, y0 + dy, 0), rz=rz, hu=hu[k], mau=mau[k], seed=seed + k))
    return out


# ------------------------------------------------------------------ các cảnh
def C1(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(); pho.duong(y=9); pho.hang_cay(y0=110, y1=150)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5)
    pho_ranch(hu=(0, 0, 0, 1, 0))
    pho.cay_la('c1a', (-5, 20, 0), 1.0, 1); pho.xe('c1x', pho.VO_XE[0], (6, 12.4, 0), rz=-3)
    L = loc.loc('nem', (-60, 300, 0), ti_le=2.8, mua=0.06, bui=0.8, manh=150, seed=2)
    loc.may_bao((-60, 300, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.8)
    loc.quay(L, n=n, vong=0.5, troi=(40, -10))
    nen.chop([40], loc=(-40, 320, 150))
    nen.may_quay('lia', n, (0, -10, 2.0), (-20, 200, 30), lens=26, rong=6, rung=0.05)


def C2(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(); pho.hang_cay(y0=60, y1=200, rong=300, n=120, seed=8)
    rng = random.Random(4)
    for k in range(36):
        nha.nha_go((rng.uniform(-120, 120), rng.uniform(30, 170), 0), rz=rng.uniform(-15, 15), seed=k,
                   mau=rng.choice(['#A99C86', '#8FA7AE', '#B9A88E', '#9AA4A6']))
    L = loc.loc('nem', (0, 260, 0), ti_le=4.2, mua=0.05, bui=0.9, manh=200, seed=3)
    loc.may_bao((0, 260, 0), cao=L['cao_may'], ti_le_tuong=22 * 4.2, rong=600)
    loc.quay(L, n=n, vong=0.4, troi=(6, -20))
    nen.may_quay('nang', n, (0, -60, 22), (0, 220, 50), lens=28, cao=5, rung=0.04)


def C3(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(); pho.duong(y=9); pho.hang_cay(y0=110, y1=150)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5, nghieng={5: (8, 0), 6: (14, 4)})
    N1 = nha.nha_go((9, 24, 0), rz=-8, mau='#A99C86', mai='#3E3634')
    nha.nha_go((-15, 27, 0), rz=10); nha.nha_go((30, 34, 0), rz=-4, mau='#B9A88E', hu=1, seed=3)
    nha.nha_go((-36, 40, 0), rz=6, mau='#9AA4A6', seed=4); nha.nha_go((52, 48, 0), rz=-10, hu=1, seed=5)
    pho.cay_la('c3a', (-5, 20, 0), 1.0, 1); pho.cay_la('c3b', (20, 22, 0), 1.1, 2)
    pho.xe('c3x', pho.VO_XE[2], (-8.5, 12.6, 0), rz=2); pho.vun(tam=(40, 60), rong=40, sau=20, n=40, seed=9)
    L = loc.loc('nem', (25, 230, 0), ti_le=3.0, mua=0.05, bui=0.85, manh=170, seed=7)
    loc.may_bao((25, 230, 0), cao=L['cao_may'], ti_le_tuong=22 * 3.0)
    loc.quay(L, n=n, vong=0.55, troi=(-8, -36))
    # mái bị giật: nhấc chậm, lật nghiêng mạnh, bay ra xa (không còn "cái ô" phẳng)
    nha.mai_bay(N1, n=n, len_=9.0, nghieng=70, troi=(14, 26))
    nen.chop([28, 71], loc=(60, 260, 150))
    nen.may_quay('day_vao', n, (0, -8, 1.7), (18, 200, 40), lens=24, quang=5, rung=0.07)


def C4(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(mau='#3A4A30')
    ch = toon.toon('#7A3A30', 'chuong'); mai = toon.toon('#4A4A4A', 'chuong-mai')
    toon.hop('chuong', (14, 20, 7), (-22, 40, 3.5), ch, bevel=0.02)
    toon.hop('chuong-mai', (15, 21, 0.6), (-22, 40, 7.3), mai, bevel=0.0)
    toon.tru('silo', 3.2, 14, (-34, 46, 7), toon.toon('#9AA4A6', 'silo'), seg=24)
    hang = toon.toon('#3A3028', 'hang-rao')
    for k in range(30):
        toon.hop(f'rao{k}', (0.12, 0.12, 1.2), (-40 + k * 3, 14, 0.6), hang, bevel=0.0)
    bon = toon.toon('#D6DADA', 'bon')
    t1 = toon.tru('bon1', 1.05, 6.1, (4, 34, 1.1), bon, seg=24, rot=(0, math.radians(90), 0))
    t2 = toon.tru('bon2', 1.05, 6.1, (10, 37, 1.1), bon, seg=24, rot=(0, math.radians(90), math.radians(12)))
    # NIST 4.3: bồn propane ~10 tấn bị nhấc, rơi cách khoảng nửa dặm — nhấc chậm, xoay, trôi ra khỏi khung
    nen.kf(t1, 'location', [(1, (4, 34, 1.1)), (int(n * 0.35), (4, 34, 1.4)), (n, (30, 60, 26))], 'BEZIER')
    nen.kf(t1, 'rotation_euler', [(1, (0, math.radians(90), 0)), (n, (math.radians(70), math.radians(150), math.radians(40)))])
    nen.kf(t2, 'location', [(1, (10, 37, 1.1)), (int(n * 0.5), (10, 37, 1.3)), (n, (34, 64, 18))], 'BEZIER')
    nen.kf(t2, 'rotation_euler', [(1, (0, math.radians(90), math.radians(12))), (n, (math.radians(-50), math.radians(140), math.radians(80)))])
    L = loc.loc('nem', (40, 150, 0), ti_le=2.6, mua=0.05, bui=0.9, manh=160, seed=11)
    loc.may_bao((40, 150, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.6)
    loc.quay(L, n=n, vong=0.5, troi=(-6, -30))
    nen.may_quay('day_vao', n, (-6, -16, 2.2), (14, 80, 14), lens=28, quang=3, rung=0.06)


def D9(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(mau='#34483A'); pho.hang_cay(y0=90, y1=130, rong=300, n=50, seed=3)
    hang = toon.toon('#3A3028', 'rao')
    for k in range(40):
        toon.hop(f'rao{k}', (0.12, 0.12, 1.2), (-60 + k * 3, 12, 0.6), hang, bevel=0.0)
    L = loc.loc('non', (10, 260, 0), ti_le=1.2, mua=0.02, bui=0.4, manh=30, seed=4)
    loc.may_bao((10, 260, 0), cao=L['cao_may'] * 1.2 / 1.2, ti_le_tuong=22 * 2.2)
    loc.quay(L, n=n, vong=0.4, troi=(4, -10))
    nen.kf(L['goc'], 'scale', [(1, (0.6, 0.6, 1.2)), (n, (1.5, 1.5, 1.4))], 'BEZIER')   # chạm đất rồi lớn dần
    nen.may_quay('day_vao', n, (0, -10, 1.6), (10, 200, 40), lens=30, quang=4, rung=0.03)


def D10(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(mau='#34483A'); pho.hang_cay(y0=80, y1=130, rong=300, n=60, seed=6)
    pho.cot_dien([k * 22 - 60 for k in range(0, 8)], y=40)
    L = loc.loc('non', (-30, 200, 0), ti_le=2.0, mua=0.04, bui=0.7, manh=90, seed=5)
    loc.may_bao((-30, 200, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.4)
    loc.quay(L, n=n, vong=0.5, troi=(30, -6))
    nen.kf(L['goc'], 'scale', [(1, (1.7, 1.7, 1.9)), (n, (2.3, 2.3, 2.1))], 'BEZIER')
    nen.may_quay('lia', n, (0, -10, 1.8), (-10, 180, 36), lens=28, rong=8, rung=0.03)


def D11(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(mau='#34483A'); pho.hang_cay(y0=70, y1=110, rong=300, n=60, seed=7)
    L = loc.loc('nem', (0, 170, 0), ti_le=2.6, mua=0.05, bui=0.9, manh=180, seed=6)
    loc.may_bao((0, 170, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.6)
    loc.quay(L, n=n, vong=0.7, troi=(0, -14))
    nen.kf(L['goc'], 'scale', [(1, (2.0, 2.0, 2.4)), (n, (2.8, 2.8, 2.6))], 'BEZIER')   # mạnh lên trong vài phút
    nen.chop([55], loc=(40, 200, 150))
    nen.may_quay('day_vao', n, (0, -12, 1.6), (0, 160, 40), lens=24, quang=4, rung=0.06)


def H4(n):
    nen.anh_sang('hoang_hon')
    pho.nen_dat(mau='#3A4030'); pho.duong(y=6, rong=7)
    xe = toon.toon('#E6E6E2', 'doppler-xe')
    toon.hop('dw-than', (7.0, 2.4, 2.6), (2, 6, 1.6), xe, bevel=0.08)
    toon.hop('dw-cabin', (2.4, 2.4, 2.0), (-2.6, 6, 1.4), xe, bevel=0.08)
    for k, x in enumerate((-2.6, 0.4, 4.0)):
        for s in (-1, 1):
            toon.tru(f'dw-banh{k}{s}', 0.5, 0.35, (x, 6 + s * 1.2, 0.5), toon.toon('#1A1A1A', 'banh'), rot=(math.radians(90), 0, 0), seg=16)
    toon.tru('dw-tru', 0.18, 1.6, (3.5, 6, 3.7), toon.toon('#9AA4A6', 'dw-tru'), seg=12)
    dia = toon.tru('dw-dia', 2.1, 0.25, (3.5, 6, 5.2), toon.toon('#D6DADA', 'dw-dia'), r2=1.2, seg=32)
    dia.rotation_euler = (math.radians(70), 0, math.radians(15))
    L = loc.loc('non', (30, 230, 0), ti_le=2.6, mua=0.05, bui=0.8, manh=110, seed=9)
    loc.may_bao((30, 230, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.6)
    loc.quay(L, n=n, vong=0.5, troi=(-10, -20))
    nen.may_quay('quay_quanh', n, (-14, -8, 2.0), (6, 40, 6), lens=28, goc=16)


def H6(n):
    nen.anh_sang('hoang_hon')
    pho.nen_dat(mau='#3A4030')
    rng = random.Random(12)
    for k in range(14):
        nha.nha_di_dong((rng.uniform(-60, 60), rng.uniform(40, 90), 0), rz=rng.uniform(70, 110), hu=2, seed=k)
    pho.vun(tam=(0, 40), rong=110, sau=60, n=160, seed=31)
    pho.cay_tro('h6a', (-14, 14, 0), seed=5); pho.cay_tro('h6b', (22, 30, 0), seed=6, cao=4.6)
    pho.vun(tam=(0, 14), rong=40, sau=14, n=120, seed=32)
    pho.xe('h6x', pho.VO_XE[0], (5, 8, 0), rz=130, lat=True)
    L = loc.loc('non', (-120, 420, 0), ti_le=2.2, mua=0.06, bui=0.5, manh=40, seed=17)
    loc.may_bao((-120, 420, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.2)
    loc.quay(L, n=n, vong=0.4, troi=(20, 10))
    nen.may_quay('lia', n, (0, -6, 3.6), (0, 40, 0.8), lens=26, rong=8)


def T1(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(); pho.duong(y=9); pho.hang_cay(y0=110, y1=150)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5)
    pho_ranch(seed=20)
    pho.cay_la('t1a', (18, 18, 0), 1.0, 3)
    L = loc.loc('non', (-40, 320, 0), ti_le=2.4, mua=0.08, bui=0.6, manh=70, seed=13)
    loc.may_bao((-40, 320, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.4)
    loc.quay(L, n=n, vong=0.5, troi=(20, -10))
    nen.may_quay('nang', n, (0, -10, 1.6), (-10, 220, 34), lens=26, cao=2)


def S6(n):
    nen.anh_sang('sau_bao'); nang_sang_som()
    pho.nen_dat(mau='#3A3E30')
    nha.truong_hoc((0, 40, 0), rz=0, hu=2, seed=21)
    gach = toon.toon('#8A5A44', 's6-gach')
    for k, (x, w, h) in enumerate([(-30, 8, 3.6), (-12, 5, 2.2), (6, 10, 4.2), (22, 4, 1.6), (44, 12, 6.5)]):
        toon.hop(f's6-tuong{k}', (w, 0.45, h), (x, 31.2, h / 2), gach, bevel=0.0)
        for c in range(int(w // 3)):
            toon.hop(f's6-lo{k}{c}', (1.6, 0.5, 1.2), (x - w / 2 + 1.5 + c * 3, 31.15, min(h - 0.9, 2.4)), toon.toon('#14181A', 's6-lo'), bevel=0.0)
    for k in range(7):
        toon.hop(f's6-manh{k}', (3 + k % 3, 0.4, 0.8 + (k * 37 % 5) * 0.4), (-30 + k * 9, 29.5 - (k % 2) * 2, 0.6), gach, bevel=0.0,
                 rot=(0, 0, 0.3 * ((k % 3) - 1)))
    pho.vun(tam=(0, 28), rong=90, sau=24, n=220, seed=23)
    pho.vun(tam=(-10, 18), rong=40, sau=10, n=80, seed=24)
    pho.cay_tro('s6a', (-34, 18, 0), seed=7); pho.cay_tro('s6b', (30, 20, 0), seed=8, cao=5)
    pho.cot_dien([k * 22 - 60 for k in range(0, 7)], y=12, nghieng={2: (25, 0), 3: (30, 8)})
    nen.may_quay('lia', n, (0, -6, 2.2), (0, 40, 3), lens=26, rong=10)


def _benh_vien(n, vo, sang, loc_kieu=None, cam=None):
    nen.anh_sang(sang)
    if sang == 'sau_bao':
        nang_sang_som()
    pho.nen_dat(); pho.duong(y=8, rong=12)
    benh_vien_thap((0, 40, 0), vo=vo)
    for k in range(12):
        pho.xe(f'bvx{k}', pho.VO_XE[k % 3], (-40 + k * 7, 16 + (k % 2) * 6, 0), rz=90, lat=(vo > 0.6 and k % 3 == 0))
    if vo > 0.3:
        pho.vun(tam=(0, 26), rong=110, sau=26, n=120, seed=33)
    if loc_kieu:
        L = loc.loc('nem', loc_kieu, ti_le=2.8, mua=0.06, bui=0.9, manh=170, seed=14)
        loc.may_bao(loc_kieu, cao=L['cao_may'], ti_le_tuong=22 * 2.8)
        loc.quay(L, n=n, vong=0.55, troi=(-22, -30))
    cam(n)


def B1(n):
    _benh_vien(n, 0.0, 'bao_chieu', loc_kieu=(120, 220, 0),
               cam=lambda n: nen.may_quay('day_vao', n, (-20, -30, 3.0), (20, 60, 12), lens=26, quang=4, rung=0.04))


def B2(n):
    _benh_vien(n, 0.55, 'bao_chieu', loc_kieu=(40, 120, 0),
               cam=lambda n: nen.may_quay('lia', n, (-6, -2, 2.4), (0, 40, 5), lens=30, rong=8, rung=0.08))


def B3(n):
    _benh_vien(n, 0.8, 'sau_bao',
               cam=lambda n: nen.may_quay('nang', n, (-24, -20, 3.0), (0, 40, 4), lens=28, cao=4))


def C7(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat()
    nhua, vach = toon.toon(P['nhua'], 'i35'), toon.toon('#D8C08A', 'vach')
    toon.hop('i35', (40, 600, 0.1), (0, 200, 0.05), nhua, bevel=0.0)
    for k in range(60):
        toon.hop(f'vach{k}', (0.25, 4, 0.02), (0, -60 + k * 10, 0.11), vach, bevel=0.0)
    toon.hop('dai-phan-cach', (1.0, 600, 0.9), (0, 200, 0.45), toon.toon('#9AA4A6', 'jersey'), bevel=0.0)
    rng = random.Random(41)
    for k in range(14):
        nha.nha_go((rng.uniform(32, 90), rng.uniform(30, 180), 0), rz=rng.uniform(-10, 10), hu=rng.choice([0, 1, 2]), seed=k)
    for k in range(6):
        pho.xe(f'c7x{k}', pho.VO_XE[k % 3], (rng.choice([-12, -6, 6, 12]), 20 + k * 25, 0), rz=90 + rng.uniform(-20, 20), lat=k == 2)
    L = loc.loc('nem', (30, 180, 0), ti_le=2.4, mua=0.05, bui=0.9, manh=160, seed=15)
    loc.may_bao((30, 180, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.4)
    loc.quay(L, n=n, vong=0.5, troi=(30, 4))
    nen.may_quay('nang', n, (-18, -40, 10), (20, 160, 20), lens=26, cao=4, rung=0.04)


def C8(n):
    nen.anh_sang('bao_chieu')
    pho.nen_dat(); pho.hang_cay(y0=80, y1=140, rong=300, n=70, seed=9)
    L = loc.loc('day', (0, 200, 0), ti_le=2.6, mua=0.0, bui=0.3, manh=12, seed=16)
    loc.may_bao((0, 200, 0), cao=L['cao_may'], ti_le_tuong=22 * 1.6, tuong=False)
    loc.quay(L, n=n, vong=0.4, troi=(10, 0))
    # tan: phễu mảnh dần và nhấc khỏi mặt đất
    nen.kf(L['goc'], 'scale', [(1, (2.6, 2.6, 2.6)), (n, (1.6, 1.6, 2.6))], 'BEZIER')
    nen.kf(L['goc'], 'location', [(1, (0, 200, 0)), (int(n * 0.6), (4, 200, 0)), (n, (8, 200, 24))], 'BEZIER')
    nen.may_quay('day_vao', n, (0, -10, 1.8), (0, 180, 50), lens=30, quang=3)


def C9(n):
    nen.anh_sang('sau_bao')
    pho.nen_dat(); pho.duong(y=9)
    pho_ranch(hu=(1, 2, 1, 1, 2), seed=30)
    pho.vun(tam=(0, 28), rong=90, sau=30, n=150, seed=34)
    pho.cay_tro('c9a', (-6, 18, 0), seed=9); pho.cay_tro('c9b', (16, 20, 0), seed=10, cao=4.8)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5, nghieng={3: (20, 0), 4: (30, 5), 5: (12, -4)})
    pho.xe('c9xe', pho.VO_XE[0], (-12, 11.5, 0), rz=8, lat=True)
    xe_cuu = toon.toon('#E8E8E4', 'xe-cuu')
    toon.hop('xe-cuu', (6.5, 2.4, 2.6), (14, 6.5, 1.5), xe_cuu, bevel=0.08)
    den_cuu_ho((13.4, 6.5, 3.0), n)
    nen.may_quay('lia', n, (0, -10, 2.0), (0, 40, 2), lens=28, rong=8)


def F4(n):
    nen.anh_sang('sau_bao'); nang_sang_som()
    pho.nen_dat(mau='#3A3E30')
    gach = toon.toon('#8A5A44', 'f4-gach')
    nen.khoi('f4-san', -30, 30, 10, 40, 0, 0.02, toon.toon('#5E625C', 'f4-san'))
    # phòng nhỏ tường gạch block cốt thép còn đứng giữa đống đổ (NIST 4: đứng vững hơn hành lang bên cạnh)
    nen.khoi('f4-phong', -3, 3, 22, 27, 0.02, 3.3, toon.toon('#9AA0A0', 'f4-block'))
    nen.khoi('f4-cua', -0.6, 0.6, 21.94, 22.0, 0.02, 2.1, toon.toon('#4A5458', 'f4-cuasat'))
    for k in range(5):
        nen.khoi(f'f4-tuong-gay{k}', -26 + k * 11, -20 + k * 11, 30, 30.4, 0.02, 0.8 + (k % 3) * 1.1, gach)
    pho.vun(tam=(0, 24), rong=56, sau=26, n=260, seed=41)
    pho.vun(tam=(-6, 18), rong=14, sau=8, n=80, seed=42)
    pho.cay_tro('f4a', (14, 34, 0), seed=11)
    nen.may_quay('quay_quanh', n, (-10, 8, 2.2), (0, 24, 1.8), lens=30, goc=24)


def _ham_canh(n, cua_mo=0.0, nguoi=0, manh=False, seed=11):
    nen.anh_sang('sau_bao'); nang_sang_som()
    pho.nen_dat(mau='#3A3A30'); pho.duong(y=-2)
    nha.nha_go((0, 20, 0), rz=0, hu=2, seed=seed, w=12, d=14)
    phong_an_toan((0, 20.1, 0.3), cua_mo=cua_mo, manh=manh)
    nha.nha_go((-20, 24, 0), rz=8, hu=2, seed=seed + 1); nha.nha_go((19, 26, 0), rz=-6, hu=2, seed=seed + 2)
    nha.nha_go((-36, 38, 0), rz=4, hu=1, seed=seed + 3); nha.nha_go((34, 40, 0), rz=-8, hu=1, seed=seed + 4)
    pho.vun(tam=(0, 16), rong=26, sau=18, n=70, seed=seed + 10); pho.vun(tam=(-14, 30), rong=30, sau=20, n=50, seed=seed + 11)
    pho.cay_tro('tro-a', (-8, 12, 0), seed=3); pho.cay_tro('tro-b', (10, 30, 0), seed=4, cao=5.0)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=42, nghieng={3: (22, 0), 4: (35, 6), 6: (12, -4)})
    pho.xe('xe-lat', pho.VO_XE[1], (7.5, 11, 0), rz=40, lat=True)
    for k in range(nguoi):  # gia đình hư cấu, bóng không mặt, bước ra khỏi phòng an toàn
        g = sa_ban.bong_nguoi(f'ng{k}', (-0.2 - k * 0.9, 17.6 - k * 0.5, 0.3), tu_the='dung', s=1.0 - k * 0.22)
        nen.kf(g, 'location', [(1, (-0.2 - k * 0.6, 18.6, 0.3)), (n, (-1.2 - k * 1.0, 16.4 - k * 0.6, 0.3))], 'BEZIER')


def F6(n):
    _ham_canh(n)
    nen.may_quay('quay_quanh', n, (-11, 2, 3.4), (0, 20, 1.5), lens=34, goc=22)


def F7(n):
    _ham_canh(n, cua_mo=1.0, nguoi=3, seed=31)
    nen.may_quay('day_vao', n, (-6, 6, 1.8), (0, 19, 1.3), lens=34, quang=2)


def F8(n):
    _ham_canh(n, manh=True, seed=51)
    nen.may_quay('day_vao', n, (8, 10, 2.2), (0.8, 19.6, 1.6), lens=36, quang=2)


CANH_MAP = {k: v for k, v in globals().items() if k in (
    'C1 C2 C3 C4 D9 D10 D11 H4 H6 T1 S6 B1 B2 B3 C7 C8 C9 F4 F6 F7 F8').split()}
KHUNG = dict(C1=96, C2=69, C3=80, C4=90, D9=139, D10=100, D11=100, H4=96, H6=120, T1=107, S6=141, B1=127, B2=120, B3=64,
             C7=94, C8=99, C9=139, F4=135, F6=170, F7=113, F8=122)

N = N_ARG or KHUNG[CANH] + 6
gio = 'ngay' if CANH in ('S6', 'B3', 'C9', 'F4', 'F6', 'F7', 'F8') else ('hoang-hon' if CANH in ('H4', 'H6') else 'bao')
sc = nen.khoi_tao(samples=32, res=RES, gio=gio)
sc.frame_start, sc.frame_end = 1, N
CANH_MAP[CANH](N)
if CHI:
    for f in CHI:
        nen.render_anh(sc, RA / f'{f:04d}.png', f)
else:
    nen.render_khung(sc, RA, 1, N)
print('RESULT', CANH, RA, N, flush=True)

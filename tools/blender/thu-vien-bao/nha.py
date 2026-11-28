"""Thư viện 3D bão — 5 kiểu công trình Mỹ hay gặp trong báo cáo NWS/NIST, mỗi kiểu 3 mức hư hại:
  hu=0 nguyên vẹn · hu=1 mất mái (mái trả riêng để làm hoạt hình bay) · hu=2 đổ tường (chỉ còn sàn/khung + đống vụn)

    import nha
    N = nha.nha_go((0, 30, 0), rz=10, hu=0)          # dict: goc, mai (hoặc None), cac_phan
    nha.mai_bay(N, n=90, len_=8, nghieng=30)          # hoạt hình mái bị giật lên
Kiểu: nha_go (ranch một tầng), nha_di_dong (mobile home), cua_hang_hop (big-box, tường bê tông, mái thép nhẹ),
truong_hoc (một tầng dài, gạch), benh_vien (khối nhiều tầng lưới cửa sổ + khối thấp).
Màu trung tính, không chữ, không logo, không biển tên (luật kênh: không nêu tên công trình có thật).
"""
import math
import random

import nen
from nen import P, toon

KINH_TOI = '#1A262B'


def _goc(ten, loc, rz):
    g = toon.rong(ten, tuple(loc))
    g.rotation_euler.z = math.radians(rz)
    return g


def _vun(ten, goc, rong, sau, n, mau, seed=1, cao=0.6):
    """Đống vụn thấp trên nền (ván, tấm)."""
    rng = random.Random(seed)
    out = []
    for k in range(n):
        out.append(toon.hop(f'{ten}-vun{k}', (rng.uniform(0.6, 2.4), rng.uniform(0.12, 0.4), rng.uniform(0.04, 0.12)),
                            (rng.uniform(-rong / 2, rong / 2), rng.uniform(-sau / 2, sau / 2), rng.uniform(0.05, cao)),
                            mau if k % 3 else toon.toon('#4A3C38', 'vun-mai'), bevel=0.0,
                            rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, math.pi)), parent=goc))
    return out


def _mai_doc(ten, w, d, h_tuong, mau, parent, nho_ra=1.08, cao_mai=1.6):
    """Mái dốc hai phía (đỉnh theo trục Y)."""
    r = toon.hop(ten, (w * nho_ra, d * 1.1, cao_mai), (0, 0, h_tuong + cao_mai / 2), toon.toon(mau, 'mai'), bevel=0.0,
                 parent=parent)
    for v in r.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.04
    return r


def nha_go(loc=(0, 0, 0), rz=0.0, hu=0, mau='#8FA7AE', mai='#3A3036', w=8.0, d=11.0, h=3.0, seed=1, ten='nha-go'):
    """Nhà gỗ một tầng kiểu ranch Missouri/Oklahoma, mái dốc, cửa sổ tối, cửa chính, ống khói nhỏ."""
    g = _goc(ten, loc, rz)
    tuong, go = toon.toon(mau, 'tuong'), toon.toon(P['go'], 'go')
    ks = toon.toon(KINH_TOI, 'cua-so')
    phan = {}
    toon.hop(f'{ten}-nen', (w + 0.4, d + 0.4, 0.3), (0, 0, 0.15), toon.toon(P['betong'], 'nen'), bevel=0.0, parent=g)
    if hu < 2:
        phan['tuong'] = toon.hop(f'{ten}-tuong', (w, d, h), (0, 0, 0.3 + h / 2), tuong, bevel=0.04, parent=g)
        for y in (-d * 0.3, d * 0.1, d * 0.34):
            for s in (-1, 1):
                toon.hop(f'{ten}-cs{y:.0f}{s}', (0.06, 1.3, 1.0), (s * (w / 2 + 0.02), y, 1.9), ks, bevel=0.0, parent=g)
        toon.hop(f'{ten}-cua', (1.0, 0.06, 2.1), (w * 0.15, -d / 2 - 0.02, 1.35), toon.toon('#4A3A2E', 'cua'), bevel=0.0,
                 parent=g)
        if hu == 1:  # mất mái: lộ đỉnh tường + kèo gỗ gãy
            for k in range(6):
                toon.hop(f'{ten}-keo{k}', (w * 0.9, 0.12, 0.12), (0, -d / 2 + 1 + k * d / 6.5, h + 0.36), go, bevel=0.0,
                         rot=(0, math.radians(random.Random(seed + k).uniform(-12, 12)), 0), parent=g)
    else:  # đổ tường: còn sàn, vài cột khung đứng, đống vụn
        for k, (x, y) in enumerate(((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2))):
            toon.hop(f'{ten}-cot{k}', (0.15, 0.15, 1.2 + k * 0.5), (x, y, 0.3 + 0.6 + k * 0.25), go, bevel=0.0, parent=g)
        _vun(ten, g, w, d, 40, go, seed)
    phan['mai'] = _mai_doc(f'{ten}-mai', w, d, 0.3 + h, mai, g) if hu == 0 else None
    if hu == 0:
        toon.hop(f'{ten}-khoi', (0.7, 0.7, 1.6), (-w * 0.25, d * 0.2, h + 1.6), toon.toon('#6A4A3A', 'gach'), bevel=0.0, parent=g)
    return dict(goc=g, mai=phan['mai'], cac_phan=phan, kich_thuoc=(w, d, h))


def mai_bay(N, n=90, len_=8.0, nghieng=30.0, troi=(4.0, 6.0)):
    """Mái bị lực nâng giật lên: nhấc, nghiêng, trôi theo gió trong n khung (EP001 W1/W2: mái như cánh máy bay)."""
    m = N['mai']
    if m is None:
        return
    x, y, z = m.location
    nen.kf(m, 'location', [(1, (x, y, z)), (int(n * 0.25), (x, y, z + 0.4)), (n, (x + troi[0], y + troi[1], z + len_))], 'BEZIER')
    nen.kf(m, 'rotation_euler', [(1, (0, 0, 0)), (int(n * 0.25), (0, math.radians(3), 0)),
                                  (n, (math.radians(-nghieng * 0.4), math.radians(nghieng), math.radians(12)))], 'BEZIER')


def nha_di_dong(loc=(0, 0, 0), rz=0.0, hu=0, mau='#C9C3B4', seed=2, ten='nha-di-dong'):
    """Mobile home ~4,3 x 20 m, mái gần phẳng, kê trên trụ gạch, viền chân (skirting)."""
    g = _goc(ten, loc, rz)
    w, d, h = 4.3, 20.0, 2.6
    vo, ks = toon.toon(mau, 'vo-mh'), toon.toon(KINH_TOI, 'cua-so')
    phan = {}
    toon.hop(f'{ten}-chan', (w - 0.2, d - 0.2, 0.7), (0, 0, 0.35), toon.toon('#6E7478', 'skirt'), bevel=0.0, parent=g)
    if hu < 2:
        phan['than'] = toon.hop(f'{ten}-than', (w, d, h), (0, 0, 0.7 + h / 2), vo, bevel=0.06, parent=g)
        for k in range(5):
            toon.hop(f'{ten}-cs{k}', (0.06, 1.1, 0.8), (w / 2 + 0.02, -d / 2 + 2 + k * 4, 1.9), ks, bevel=0.0, parent=g)
        toon.hop(f'{ten}-soc', (w + 0.02, d + 0.02, 0.18), (0, 0, 1.3), toon.toon('#8A7A6A', 'soc'), bevel=0.0, parent=g)
        if hu == 0:
            phan['mai'] = toon.hop(f'{ten}-mai', (w + 0.2, d + 0.2, 0.25), (0, 0, 0.7 + h + 0.12), toon.toon('#B8B4AC', 'mai-mh'),
                                   bevel=0.02, parent=g)
    else:  # lật/vỡ: thân nghiêng nằm cạnh, mảnh vỏ rải
        t = toon.hop(f'{ten}-than-lat', (w, d * 0.7, h), (w * 0.9, 0, h / 2 - 0.3), vo, bevel=0.06, parent=g)
        t.rotation_euler = (0, math.radians(78), math.radians(8))
        _vun(ten, g, w * 3, d, 45, vo, seed, cao=0.4)
    return dict(goc=g, mai=phan.get('mai'), cac_phan=phan, kich_thuoc=(w, d, h))


def cua_hang_hop(loc=(0, 0, 0), rz=0.0, hu=0, w=60.0, d=40.0, h=7.0, seed=3, ten='cua-hang'):
    """Cửa hàng hộp lớn: tường tấm bê tông đúc nghiêng (tilt-up), mái thép nhẹ phẳng, mái che lối vào.
    hu=1: mất mái thép; hu=2: tường mất giằng, đổ quanh chân (NIST Finding 10–12)."""
    g = _goc(ten, loc, rz)
    bt = toon.toon('#B4B8B6', 'tam-bt')
    phan = {'tam': []}
    toon.hop(f'{ten}-san', (w, d, 0.25), (0, 0, 0.12), toon.toon('#8A9094', 'san'), bevel=0.0, parent=g)
    n_x, n_y = int(w // 7.5), int(d // 7.5)
    tam = []
    for i in range(n_x):  # tường trước/sau
        for s in (-1, 1):
            tam.append(((-w / 2 + (i + 0.5) * w / n_x, s * d / 2), (w / n_x - 0.08, 0.3), 0 if s < 0 else math.pi))
    for i in range(n_y):
        for s in (-1, 1):
            tam.append(((s * w / 2, -d / 2 + (i + 0.5) * d / n_y), (0.3, d / n_y - 0.08), -s * math.pi / 2))
    rng = random.Random(seed)
    for k, ((x, y), (sx, sy), huong) in enumerate(tam):
        o = toon.hop(f'{ten}-tam{k}', (sx, sy, h), (x, y, h / 2), bt, bevel=0.0, parent=g)
        if hu == 2:  # đổ ra ngoài quanh chân: quay quanh mép đáy
            goc_do = math.radians(rng.uniform(70, 88))
            o.location.z = 0.15
            for v in o.data.vertices:
                v.co.z += h / 2
            if sx < sy:  # tường hông (vuông góc X)
                o.rotation_euler.y = math.copysign(goc_do, x)
            else:
                o.rotation_euler.x = -math.copysign(goc_do, y)
        phan['tam'].append(o)
    if hu == 0:
        phan['mai'] = toon.hop(f'{ten}-mai', (w + 0.4, d + 0.4, 0.4), (0, 0, h + 0.2), toon.toon('#9AA0A2', 'mai-thep'),
                               bevel=0.0, parent=g)
        toon.hop(f'{ten}-mai-che', (12, 4, 0.5), (0, -d / 2 - 2, 4.2), toon.toon('#6E7478', 'mai-che'), bevel=0.0, parent=g)
        toon.hop(f'{ten}-cua-kinh', (8, 0.1, 3.2), (0, -d / 2 - 0.2, 1.8), toon.toon(KINH_TOI, 'cua-kinh'), bevel=0.0, parent=g)
    if hu >= 1:
        _vun(ten, g, w * 0.8, d * 0.8, 50, toon.toon('#9AA0A2', 'vun-thep'), seed, cao=0.5)
    return dict(goc=g, mai=phan.get('mai'), cac_phan=phan, kich_thuoc=(w, d, h))


def truong_hoc(loc=(0, 0, 0), rz=0.0, hu=0, w=70.0, d=18.0, h=4.5, seed=4, ten='truong'):
    """Trường một tầng dài, tường gạch, dãy cửa sổ, mái phẳng có gờ; khối nhà thể chất cao hơn ở một đầu."""
    g = _goc(ten, loc, rz)
    gach, ks = toon.toon('#8A5A44', 'gach'), toon.toon(KINH_TOI, 'cua-so')
    phan = {}
    if hu < 2:
        phan['than'] = toon.hop(f'{ten}-than', (w, d, h), (0, 0, h / 2), gach, bevel=0.02, parent=g)
        for k in range(int(w // 4) - 1):
            toon.hop(f'{ten}-cs{k}', (2.2, 0.06, 1.5), (-w / 2 + 3 + k * 4, -d / 2 - 0.02, 2.4), ks, bevel=0.0, parent=g)
        phan['gym'] = toon.hop(f'{ten}-gym', (22, d + 8, h * 2), (w / 2 + 11, 0, h), gach, bevel=0.02, parent=g)
        if hu == 0:
            phan['mai'] = toon.hop(f'{ten}-mai', (w + 0.6, d + 0.6, 0.5), (0, 0, h + 0.25), toon.toon('#5E6264', 'mai-phang'),
                                   bevel=0.0, parent=g)
    else:
        nen.khoi(f'{ten}-chan-tuong', -w / 2, w / 2, -d / 2, d / 2, 0, 1.2, gach, parent=g)
        _vun(ten, g, w, d, 80, gach, seed, cao=1.0)
    return dict(goc=g, mai=phan.get('mai'), cac_phan=phan, kich_thuoc=(w, d, h))


def benh_vien(loc=(0, 0, 0), rz=0.0, hu=0, tang=9, seed=5, ten='benh-vien'):
    """Bệnh viện: khối tháp nhiều tầng lưới cửa sổ + khối thấp. hu=1: vỏ nhà vỡ (cửa kính mất, lộ bên trong tối);
    hu=2 không dùng (NIST: khung chính không sập) — vẫn vẽ như hu=1 kèm vụn quanh chân."""
    g = _goc(ten, loc, rz)
    w, d, ht = 34.0, 22.0, 3.8
    vo, kinh, mat = toon.toon('#C9C6BE', 'vo-bv'), toon.toon(P['kinh'], 'kinh-bv'), toon.toon('#0E1418', 'lo-thung')
    rng = random.Random(seed)
    H = tang * ht
    phan = {'thap': toon.hop(f'{ten}-thap', (w, d, H), (0, 0, H / 2), vo, bevel=0.0, parent=g)}
    toon.hop(f'{ten}-khoi-thap', (w * 1.8, d * 1.3, 2 * ht), (w * 0.2, d * 1.0, ht), vo, bevel=0.0, parent=g)
    cot = 10
    for t in range(tang):
        for c in range(cot):
            vo_kinh = hu >= 1 and rng.random() < 0.45 * (1 - t / tang * 0.4)
            toon.hop(f'{ten}-cs{t}-{c}', (w / cot - 0.9, 0.08, ht * 0.55), (-w / 2 + (c + 0.5) * w / cot, -d / 2 - 0.04,
                                                                             t * ht + ht * 0.55), mat if vo_kinh else kinh,
                     bevel=0.0, parent=g)
    if hu >= 1:
        _vun(ten, g, w * 1.6, d * 1.6, 60, vo, seed, cao=0.4)
    return dict(goc=g, mai=None, cac_phan=phan, kich_thuoc=(w, d, H))

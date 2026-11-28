"""Thư viện 3D bão — đạo cụ phố Mỹ (dựng bằng code, không tài sản ngoài, không logo):
  xe(...)         sedan 4 cửa, 3 màu vỏ trung tính; lat=True: lật ngửa
  cay_la(...)     cây còn lá (trước bão)          cay_tro(...)  cây trơ cành, vỏ bị tước (sau bão)
  cot_dien(...)   hàng cột điện + dây võng        duong(...)    đường nhựa có vạch
  hang_cay(...)   hàng cây viền chân trời         vun(...)      bãi mảnh vụn trên nền
  nen_dat(...)    mặt đất + đồng cỏ xa
Lấy từ EP001 (tap/EP001-joplin-2011/3d/dao_cu_ep001.py, lo_o1i.py), gom về đây để mọi tập dùng chung.
"""
import math
import random

from mathutils import Vector

import nen
from nen import P, toon

VO_XE = ['#C8553D', '#8FA7AE', '#3A6A7A']  # đỏ gạch, xám bạc, xanh rêu


def xe(ten='xe', mau=VO_XE[1], loc=(0, 0, 0), rz=0.0, lat=False):
    """Sedan ~4,8 x 1,8 x 1,45 m, mũi hướng +X."""
    vo, kinh = toon.toon(mau, 'vo'), toon.toon(P['kinh'], 'kinh')
    den_t, den_d = toon.toon(P['trang'], 'den'), toon.toon(P['do'], 'den-sau')
    lop, mam, can = toon.toon('#151B1E', 'lop'), toon.toon(P['betong'], 'mam'), toon.toon('#2B3236', 'can')
    p = [toon.hop(ten + '-than', (4.8, 1.8, 0.62), (0, 0, 0.66), vo, bevel=0.12, seg=3)]
    cb = toon.hop(ten + '-cabin', (2.5, 1.62, 0.55), (-0.25, 0, 1.24), vo, bevel=0.0)
    for v in cb.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.72
            v.co.y *= 0.88
    b = cb.modifiers.new('bv', 'BEVEL'); b.width = 0.07; b.segments = 3
    p.append(cb)
    for s in (-1, 1):
        k = toon.hop(ten + f'-kinh{s}', (2.0, 0.03, 0.38), (-0.25, 0, 1.25), kinh, bevel=0.0)
        for v in k.data.vertices:
            v.co.y += s * (0.82 if v.co.z < 0 else 0.73)
            if v.co.z > 0:
                v.co.x *= 0.74
        p.append(toon.hop(ten + f'-tru{s}', (0.07, 0.06, 0.42), (-0.2, s * 0.79, 1.25), vo, bevel=0.0))
        p.append(k)
    p.append(toon.hop(ten + '-kinh-truoc', (0.03, 1.36, 0.5), (0.72, 0, 1.24), kinh, bevel=0.0, rot=(0, math.radians(-38), 0)))
    p.append(toon.hop(ten + '-kinh-sau', (0.03, 1.36, 0.46), (-1.22, 0, 1.24), kinh, bevel=0.0, rot=(0, math.radians(40), 0)))
    for x in (0.25, -0.75):
        for s in (-1, 1):
            p.append(toon.hop(ten + f'-khe{x}{s}', (0.03, 0.015, 0.55), (x, s * 0.905, 0.78), can, bevel=0.0))
    for x in (2.42, -2.42):
        p.append(toon.hop(ten + f'-can{x}', (0.1, 1.82, 0.22), (x, 0, 0.45), can, bevel=0.05))
    for s in (-1, 1):
        p.append(toon.hop(ten + f'-dt{s}', (0.06, 0.38, 0.14), (2.41, s * 0.62, 0.78), den_t, bevel=0.03))
        p.append(toon.hop(ten + f'-ds{s}', (0.06, 0.38, 0.14), (-2.41, s * 0.62, 0.8), den_d, bevel=0.03))
    for x in (1.5, -1.5):
        for s in (-1, 1):
            p.append(toon.tru(ten + f'-lop{x}{s}', 0.34, 0.24, (x, s * 0.84, 0.34), lop, rot=(math.pi / 2, 0, 0), seg=24))
            p.append(toon.tru(ten + f'-mam{x}{s}', 0.19, 0.26, (x, s * 0.84, 0.34), mam, rot=(math.pi / 2, 0, 0), seg=16))
    o = nen.gom(ten, p)
    o.location = (loc[0], loc[1], 1.52 if lat else loc[2])
    o.rotation_euler = (math.pi if lat else 0, 0, math.radians(rz))
    return o


def _canh(ten, goc, huong, dai, r, cap, m, out, rng):
    huong = huong.normalized()
    r2 = r * rng.uniform(0.55, 0.7)
    o = toon.tru(f'{ten}-c{len(out)}', r, dai, tuple(goc + huong * (dai / 2)), m, r2=r2, seg=max(6, 12 - cap * 2))
    o.rotation_euler = huong.to_track_quat('Z', 'Y').to_euler()
    out.append(o)
    ngon = goc + huong * dai
    for _ in range(rng.randint(1, 3) if cap <= 1 else 0):
        t = rng.uniform(0.3, 0.85)
        a = rng.uniform(0, 2 * math.pi)
        hm = Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.5))).normalized()
        dm = dai * rng.uniform(0.15, 0.3)
        g = goc + huong * (dai * t)
        om = toon.tru(f'{ten}-m{len(out)}', r * 0.45, dm, tuple(g + hm * dm / 2), m, r2=r * 0.3, seg=6)
        om.rotation_euler = hm.to_track_quat('Z', 'Y').to_euler()
        out.append(om)
    if cap >= 4 or (cap >= 2 and rng.random() < 0.3):
        return
    for _ in range(rng.choice((2, 3, 3))):
        lech = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.1, 0.6)))
        h2 = (huong * 0.8 + lech * 1.1).normalized()
        if h2.z < 0.05:
            h2.z = 0.05
            h2.normalize()
        _canh(ten, ngon, h2, dai * rng.uniform(0.5, 0.72), r2 * 0.95, cap + 1, m, out, rng)


def cay_tro(ten='cay-tro', loc=(0, 0, 0), seed=3, cao=4.2):
    """Cây sau lốc mạnh: lá và vỏ bị tước, gỗ trần nhạt, đầy mấu cành gãy."""
    rng = random.Random(seed)
    go_tuoc, goc_cay = toon.toon('#C9B79C', 'go-tuoc'), toon.toon('#5C4A3A', 'goc-cay')
    out = [toon.tru(ten + '-goc', 0.34, 0.5, (0, 0, 0.25), goc_cay, r2=0.26, seg=12)]
    _canh(ten, Vector((0, 0, 0.45)), Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1)), cao * 0.45, 0.26, 0,
          go_tuoc, out, rng)
    for k in range(5):
        a = k * 2 * math.pi / 5 + rng.uniform(-0.3, 0.3)
        h = Vector((math.cos(a), math.sin(a), -0.35)).normalized()
        o = toon.tru(ten + f'-re{k}', 0.12, 0.9, tuple(Vector((0, 0, 0.12)) + h * 0.45), goc_cay, r2=0.03, seg=8)
        o.rotation_euler = h.to_track_quat('Z', 'Y').to_euler()
        out.append(o)
    o = nen.gom(ten, out)
    o.location = loc
    return o


def cay_la(ten='cay', loc=(0, 0, 0), s=1.0, seed=1, mau_la='#2F4A3A'):
    """Cây còn lá: thân côn + 6 khối tán tròn."""
    rng = random.Random(seed)
    goc = toon.rong(ten, tuple(loc))
    toon.tru(ten + '-than', 0.28 * s, 3.2 * s, (0, 0, 1.6 * s), toon.toon('#4A3A2E', 'than'), r2=0.18 * s, parent=goc)
    la = toon.toon(mau_la, 'la')
    for k in range(6):
        toon.cau(ten + f'-la{k}', rng.uniform(1.4, 2.1) * s, (rng.uniform(-1.3, 1.3) * s, rng.uniform(-1.3, 1.3) * s,
                 (3.6 + rng.uniform(0, 1.8)) * s), la, scale=(1, 1, 0.8), seg=12, parent=goc)
    return goc


def cot_dien(x_list, y=14.5, cao=9.0, nghieng=None):
    """Hàng cột điện dọc trục X tại y, dây võng giữa các cột. nghieng: {chỉ số cột: (độ X, độ Y)} cho cột bị xô."""
    mc, day = toon.toon('#3B3029', 'cot'), toon.toon('#11181B', 'day')
    out = []
    dinh = []
    for i, x in enumerate(x_list):
        c = toon.tru(f'cot{i}', 0.16, cao, (x, y, cao / 2), mc, seg=8)
        toon.hop(f'xa{i}', (0.15, 2.4, 0.15), (0, 0, cao / 2 - 0.6), mc, bevel=0.0, parent=c)
        if nghieng and i in nghieng:
            c.rotation_euler = (math.radians(nghieng[i][0]), math.radians(nghieng[i][1]), 0)
        out.append(c)
        dinh.append(x)
    if not nghieng:
        for a, b in zip(dinh, dinh[1:]):
            for s in (-1, 1):
                n = 10
                pts = [(a + (b - a) * i / n, y + s * 1.0, cao - 0.6 - 0.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
                for i in range(n):
                    p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
                    o = toon.tru(f'day{a:.0f}{s}{i}', 0.025, (p1 - p0).length, tuple((p0 + p1) / 2), day, seg=4)
                    o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    return out


def duong(y=9.0, dai=400.0, rong=9.0):
    toon.hop('duong', (dai, rong, 0.04), (0, y, 0.02), toon.toon(P['nhua'], 'nhua'), bevel=0.0)
    vach = toon.toon('#B8A15A', 'vach')
    for k in range(-int(dai / 12), int(dai / 12) + 1):
        toon.hop(f'vach{k}', (2.6, 0.18, 0.05), (k * 6, y, 0.04), vach, bevel=0.0)


def hang_cay(y0=120, y1=160, rong=160, n=40, seed=5):
    rng = random.Random(seed)
    m = toon.toon(P['hang_cay'], 'hang-cay')
    return [toon.cau(f'hang-cay{k}', rng.uniform(2.5, 5), (rng.uniform(-rong, rong), rng.uniform(y0, y1), 1.5), m,
                     scale=(1.6, 1, 0.7), seg=10) for k in range(n)]


def vun(tam=(0, 0), rong=18, sau=12, n=30, seed=7):
    """Bãi ván gỗ/tấm mái vụn nằm trên nền."""
    rng = random.Random(seed)
    mv, mm = toon.toon(P['go'], 'van'), toon.toon('#4A3C38', 'tam-mai')
    return [toon.hop(f'vun{k}', (rng.uniform(0.8, 2.6), rng.uniform(0.16, 0.5), 0.04),
                     (tam[0] + rng.uniform(-rong / 2, rong / 2), tam[1] + rng.uniform(-sau / 2, sau / 2), 0.03),
                     mv if k % 4 else mm, bevel=0.0, rot=(0, rng.uniform(-0.2, 0.2), rng.uniform(0, math.pi))) for k in range(n)]


def nen_dat(mau=None, co_xa=True):
    toon.hop('dat', (900, 900, 0.2), (0, 200, -0.1), toon.toon(mau or P['dat'], 'dat'), bevel=0.0)
    if co_xa:
        toon.hop('co-xa', (900, 500, 0.05), (0, 330, 0.01), toon.toon(P['co'], 'co'), bevel=0.0)

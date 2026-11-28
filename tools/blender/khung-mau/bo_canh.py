"""Set pieces shared by the sample frames: beach ground, sea with a moon path, sky with stars and moon, the far island,
palms, huts, torches, crowds around fires, hero props. Built on phong_cach (toon look) and goha3d props (read only).
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector

import chung
import dao_cu
import phong_cach as pc
from nhan_vat import tron


def mat_dat(ten, x0, x1, y0, y1, z_fn, m, buoc=1.0):
    """A ground grid whose height comes from z_fn(x, y)."""
    bm = bmesh.new()
    nx, ny = int((x1 - x0) / buoc) + 1, int((y1 - y0) / buoc) + 1
    vs = [[bm.verts.new((x0 + i * buoc, y0 + j * buoc, z_fn(x0 + i * buoc, y0 + j * buoc))) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return pc._obj(ten, bm, m)


def troi(tren, chan, cuong_do=1.0):
    """chung.bau_troi with the colours taken as screen hex (linearised)."""
    w = chung.bau_troi(tren, chan, cuong_do)
    for n in w.node_tree.nodes:
        if n.type == 'VALTORGB':
            for el in n.color_ramp.elements:
                el.color = pc._lin4(el.color)
    return w


def cat(c1, c2):
    """Sand: flat colour with painted speckles (dots of a second colour)."""
    return pc.hoa_van('cham', c2, c1, co=3.2, ten='cat')


def bien(ten, z, mau, x0=-600, x1=600, y0=-200, y1=900):
    o = pc.hop(ten, (x1 - x0, y1 - y0, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, z), pc.toon(mau, 'bien'), 0)
    return o


def duong_trang(ten, tu, den, z, n=90, seed=3, mau='#D8D0FF', sang=2.2, rong=1.0):
    """The moon path on the water: short glowing dashes scattered along the line from tu to den (xy), wider far away."""
    rng = random.Random(seed)
    a, b = Vector(tu), Vector(den)
    m = pc.phat_sang(mau, sang, 'trang-nuoc')
    for k in range(n):
        t = rng.random() ** 0.7
        p = a.lerp(b, t)
        w = rong * (0.3 + 2.2 * t)
        p += Vector((rng.uniform(-w, w), rng.uniform(-0.5, 0.5)))
        L = rng.uniform(0.4, 1.6) * (0.6 + t)
        o = pc.hop(f'{ten}{k}', (L, 0.08 + 0.1 * t, 0.01), (p.x, p.y, z + 0.03), m, 0)
        o.visible_shadow = False


def sao(n=260, R=900, seed=4, mau='#FFF4E0'):
    """Stars on a far dome (tiny emissive balls; a few brighter ones bloom)."""
    rng = random.Random(seed)
    m1, m2 = pc.phat_sang(mau, 3.0, 'sao'), pc.phat_sang('#FFFFFF', 9.0, 'sao2')
    for k in range(n):
        az = rng.uniform(-0.9, 0.9) * math.pi / 2
        el = math.radians(rng.uniform(6, 70))
        v = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * R
        to = rng.random() < 0.08
        o = pc.cau(f'sao{k}', 1.0 if to else 0.6, v, m2 if to else m1, seg=6)
        o.visible_shadow = False


def trang(loc, r=14, mau='#FFF0D8'):
    o = pc.cau('trang', r, loc, pc.phat_sang(mau, 6.0, 'trang'), seg=24)
    o.visible_shadow = False
    return o


def dua(loc, s=1.0, rz=0.0, cong=True, toi=None):
    """A Kenney palm, recoloured (toi = a dark silhouette colour for the far shore)."""
    ten = 'palm-detailed-bend' if cong else 'palm-detailed-straight'
    return pc.kenney('pirate-kit', ten, loc, rz, s, mau=toi)


_DUA_N = [0]


def dua_goha(loc, cao=7.0, nghieng=(0.12, 0.0), la='#2E5A50'):
    """goha3d's own palm (bevelled trunk rings, bent fronds), toon-dressed by the caller's toon pass."""
    import dao
    _DUA_N[0] += 1
    return dao.dua(f'dg{_DUA_N[0]}', loc, cao, nghieng, la)


def duoc(ten, loc, cao=1.9, seed=1, den=True):
    """A bamboo torch: a pole with nodes, a small fire on top with its own light."""
    root = pc.rong(ten, loc)
    m = pc.hoa_van('soc', '#C8A060', '#7A5A2E', co=3.0)
    pc.tru(f'{ten}-can', 0.035, cao, (0, 0, cao / 2), m, seg=10, parent=root)
    pc.lua(f'{ten}-lua', (loc[0], loc[1], loc[2] + cao), 0.32, seed=seed, den=False, tro=False).parent = None
    if den:
        chung.den('POINT', (loc[0], loc[1], loc[2] + cao + 0.25), '#FF9A4A', 90, 0.1, bong=False)
    return root


def leu(ten, loc, rz, mau='#E07A3A', sang=True):
    """A canvas tent (Kenney) dressed in a side colour, with a warm lantern glowing inside."""
    pc.kenney('survival-kit', 'tent-canvas', loc, rz, 2.4, mau=None)
    if sang:
        p = Vector(loc) + Vector((0, 0, 0.6))
        o = pc.cau(f'{ten}-den', 0.12, p, pc.phat_sang('#FFC870', 8.0, 'den-leu'), seg=10)
        o.visible_shadow = False
        chung.den('POINT', tuple(p), '#FFB060', 60, 0.2, bong=False)


def ngo_mat(a, b):
    d = Vector(b[:2]) - Vector(a[:2])
    return math.atan2(d.x, -d.y)


def vong_lua(tam, phe, n, seed, ban_kinh=(1.4, 2.2), ngoi=0.5, bo=(), k_mau=8):
    """n crowd members in a loose ring around a fire at tam, facing it; some sit."""
    rng = random.Random(seed)
    goc0 = rng.uniform(0, 6.3)
    for i in range(n):
        if i in bo:
            continue
        a = goc0 + 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        ngoi_i = rng.random() < ngoi
        r = rng.uniform(*ban_kinh) * (0.8 if ngoi_i else 1.0)
        p = (tam[0] + math.cos(a) * r, tam[1] + math.sin(a) * r, tam[2])
        k = rng.randrange(k_mau)
        col = pc.dam_dong_mau(phe, k, tu_the='ngoi' if ngoi_i else None)
        pc.dat(col, p, ngo_mat(p, tam) + rng.uniform(-0.3, 0.3), rng.uniform(0.95, 1.05))


def vai_mo(kieu, loc, rz=0.0, s=1.0, **kw):
    """Hero props from goha3d (dao_cu), placed and scaled."""
    o = dao_cu.tao(kieu, loc, rz, **kw)
    o.scale = (s, s, s)
    return o


def nua_dua(ten, loc, s=1.0):
    o = dao_cu.dua(ten, nua=True)
    o.location = loc
    o.scale = (s, s, s)
    return o


def _co_tam_giac(ten, w, h, m):
    """A pennant: a thin triangle hanging from its top edge (XZ plane, facing -Y)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, -h))]
    bm.faces.new(vs)
    return pc._obj(ten, bm, m, smooth=False)


def day_co(ten, a, b, n=14, mau=('#F2C230', '#D8503A', '#3AA0A0', '#F2E4C4', '#8A4AC8'), vong=0.5, co=0.32, den_long=0,
           sang=True):
    """Bunting: a sagging rope from a to b with triangle pennants (alternating colours), and optionally den_long
    paper lanterns hanging between them (warm emissive balls, a few with real light)."""
    a, b = Vector(a), Vector(b)
    m_day = pc.toon('#3A2A24', 'day-co')
    pts = []
    N = 24
    for i in range(N + 1):
        t = i / N
        p = a.lerp(b, t)
        p.z -= vong * 4 * t * (1 - t)
        pts.append(p)
    for i in range(N):
        p, q = pts[i], pts[i + 1]
        d = q - p
        o = pc.tru(f'{ten}-d{i}', 0.008, d.length, tuple((p + q) / 2), m_day, seg=6)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    huong = math.atan2((b - a).y, (b - a).x)
    for k in range(n):
        t = (k + 0.5) / n
        p = a.lerp(b, t)
        p.z -= vong * 4 * t * (1 - t)
        o = _co_tam_giac(f'{ten}-c{k}', co, co * 1.25, pc.toon(mau[k % len(mau)], 'co'))
        o.location = p
        o.rotation_euler.z = huong
    for k in range(den_long):
        t = (k + 1) / (den_long + 1)
        p = a.lerp(b, t)
        p.z -= vong * 4 * t * (1 - t) + 0.28
        den_long_(f'{ten}-l{k}', tuple(p), sang=sang and k % 2 == 0)


def den_long_(ten, loc, mau='#FFB050', sang=True, r=0.16):
    """A paper lantern: a glowing squashed ball with dark caps, warm light when sang."""
    o = pc.cau(ten, r, loc, pc.phat_sang(mau, 5.0, 'long'), (1, 1, 1.15), 14)
    o.visible_shadow = False
    m = pc.toon('#5A1A1A', 'nap-long')
    for s in (-1, 1):
        pc.tru(f'{ten}-n{s}', r * 0.55, 0.03, (loc[0], loc[1], loc[2] + s * r * 1.12), m, seg=12)
    if sang:
        chung.den('POINT', loc, '#FFA850', 70, 0.15, bong=False)


def nha_san(ten, loc, rz=0.0, rong=4.0, sau=3.0, cao_san=1.5, sang=True):
    """A stilt house: posts, a plank floor, woven bamboo walls, a steep thatched roof, a lit window and a ladder."""
    root = pc.rong(ten, loc)
    root.rotation_euler.z = rz
    m_cot = pc.hoa_van('van-go', '#7A5A3A', '#4A3424', co=4)
    m_san = pc.hoa_van('van-go', '#A07A50', '#5A4028', co=5)
    m_vach = pc.hoa_van('dan', '#C8A46A', '#A8844E', '#6A4A2A', co=5)
    m_mai = pc.hoa_van('la', '#B8A060', '#6A5A30', co=3.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pc.tru(f'{ten}-cot{sx}{sy}', 0.08, cao_san + 0.2, (sx * rong * 0.42, sy * sau * 0.4, (cao_san + 0.2) / 2 - 0.2), m_cot,
                   seg=8, parent=root)
    pc.hop(f'{ten}-san', (rong + 0.4, sau + 0.4, 0.12), (0, 0, cao_san), m_san, 0.02, parent=root)
    pc.hop(f'{ten}-vach', (rong, sau, 1.7), (0, 0, cao_san + 0.85), m_vach, 0.02, parent=root)
    pc.hop(f'{ten}-cua', (0.8, 0.04, 1.3), (-rong * 0.2, -sau / 2 - 0.01, cao_san + 0.68), pc.toon('#3A2418', 'cua'), 0.01, parent=root)
    pc.hop(f'{ten}-so', (0.7, 0.04, 0.55), (rong * 0.22, -sau / 2 - 0.01, cao_san + 1.05),
           pc.phat_sang('#FFC878', 3.0 if sang else 0.6, 'cua-so'), 0.01, parent=root)
    nghieng = math.radians(40)
    dai = (sau / 2 + 0.6) / math.cos(nghieng)
    for s in (-1, 1):
        o = pc.hop(f'{ten}-mai{s}', (rong + 1.0, dai, 0.14), (0, s * (sau / 4 + 0.15), cao_san + 1.7 + dai * math.sin(nghieng) / 2 - 0.05),
                   m_mai, 0.04, parent=root)
        o.rotation_euler.x = -s * nghieng
    for k in range(5):  # the ladder
        pc.hop(f'{ten}-thang{k}', (0.5, 0.05, 0.04), (-rong * 0.2, -sau / 2 - 0.5 - k * 0.12, cao_san - 0.3 - k * 0.3), m_cot, 0, parent=root)
    return root

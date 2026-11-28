"""Set dressing for the island shots: the small things that make a frame feel lived-in (the benchmark is dense with
them). Clouds and birds for empty day skies; beach litter (shells, starfish, driftwood, seaweed, pebbles, bushes,
violet flowers) instanced around the anchor; camp life (fish racks, a clothesline in the side's colours, crates, pots,
side flags, a carved sign, torches with real flames that add small light sources); a wrecked boat and buoys at sea.

Everything repeated is built once as a prototype in a hidden collection and instanced, so a frame with hundreds of
pieces stays cheap.
"""
import math
import random

import bpy
from mathutils import Vector

import chung
import dao
from dao import cau, khoi, tru, vl
from nhan_vat import tron

MAU_PHE = {'nam': ['#B0602A', '#8E3A22', '#C88A3A', '#5A3020'], 'nu': ['#7A3A9A', '#A05AA0', '#5A2A7A', '#8A6AB8']}
_MAU = {}


def _mau(ten, dung):
    """Prototype collection `ten`, built once by `dung()` at the origin and kept out of the scene tree."""
    if ten in _MAU:
        return _MAU[ten]
    col = bpy.data.collections.new(f'mau-{ten}')
    bpy.context.scene.collection.children.link(col)
    truoc = set(bpy.context.scene.collection.objects)
    dung()
    for o in set(bpy.context.scene.collection.objects) - truoc:
        bpy.context.scene.collection.objects.unlink(o)
        col.objects.link(o)
    bpy.context.scene.collection.children.unlink(col)
    _MAU[ten] = col
    return col


def inst(ten, dung, loc, rz=0.0, s=1.0):
    e = bpy.data.objects.new(f'i-{ten}', None)
    e.instance_type = 'COLLECTION'
    e.instance_collection = _mau(ten, dung)
    e.location, e.rotation_euler, e.scale = loc, (0, 0, rz), (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    return e


def reset():
    _MAU.clear()


# ------------------------------------------------------------------ sky
def may_troi(gio, nhin_tu, huong_deg, n=14, seed=5):
    """Puffy clouds: clusters of squashed balls, banked along the horizon in front of the camera."""
    if gio == 'bao':
        n = 22
    col = {'binh-minh': '#F2B8A0', 'ngay': '#F4E4E8', 'hoang-hon': '#E89A80', 'dem': '#3A3050', 'bao': '#5A5664'}[gio]
    m = vl(col, 0.9, 0.0, 'may')
    rng = random.Random(seed)
    for i in range(n):
        a = math.radians(huong_deg + rng.uniform(-70, 70))
        r = rng.uniform(450, 900)
        c = Vector((nhin_tu[0] + math.sin(a) * r, nhin_tu[1] + math.cos(a) * r, rng.uniform(55, 170)))
        s = rng.uniform(18, 40)
        for k in range(rng.randint(4, 7)):
            off = Vector((rng.uniform(-1.6, 1.6), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.5))) * s
            o = cau(f'may{i}-{k}', s * rng.uniform(0.55, 1.0), tuple(c + off), m, (1.0, 0.8, 0.55), 14)
            o.visible_shadow = False


def chim(nhin_tu, huong_deg, n=9, seed=8):
    """A loose flock of gulls: two thin bent wings each, dark against the sky."""
    m = vl('#2A2030', 0.7, ten='chim')
    rng = random.Random(seed)
    a0 = math.radians(huong_deg + rng.uniform(-25, 25))
    tam = Vector((nhin_tu[0] + math.sin(a0) * 70, nhin_tu[1] + math.cos(a0) * 70, 28))
    for i in range(n):
        p = tam + Vector((rng.uniform(-18, 18), rng.uniform(-10, 10), rng.uniform(-5, 8)))
        for sx in (-1, 1):
            khoi(f'chim{i}{sx}', (0.9, 0.18, 0.05), tuple(p + Vector((sx * 0.42, 0, 0.08))), m, 0.02,
                 (0, sx * math.radians(-22), 0))


# ------------------------------------------------------------------ beach litter (prototypes)
def _vo_oc():
    tru('oc', 0.07, 0.16, (0, 0, 0.05), vl('#F0D8D0', 0.5, ten='oc'), r2=0.005, rot=(math.radians(80), 0, 0), seg=10)


def _vo_so():
    cau('so', 0.09, (0, 0, 0.01), vl('#E8C4C8', 0.45, ten='so'), (1, 0.8, 0.3), 10)


def _sao_bien():
    m = vl('#D8642A', 0.6, ten='sao')
    for k in range(5):
        a = 2 * math.pi * k / 5
        khoi(f'sao{k}', (0.16, 0.05, 0.03), (math.cos(a) * 0.08, math.sin(a) * 0.08, 0.015), m, 0.012, (0, 0, a))


def _go_troi():
    tru('go', 0.08, 1.6, (0, 0, 0.06), vl('#9A8270', 0.85, ten='gotroi'), r2=0.05, rot=(0, math.radians(88), 0.3), seg=8)
    tru('nhanh', 0.035, 0.5, (0.3, 0.12, 0.1), vl('#9A8270', 0.85, ten='gotroi'), rot=(0, math.radians(70), 1.0), seg=6)


def _rong():
    m = vl('#3A4A2A', 0.6, ten='rong')
    for k in range(4):
        khoi(f'rong{k}', (0.5, 0.06, 0.01), (0, k * 0.05, 0.005), m, 0.0, (0, 0, k * 0.5))


def _soi():
    rng = random.Random(3)
    for k in range(6):
        cau(f'soi{k}', rng.uniform(0.04, 0.09), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0.02),
            vl(['#6A5A58', '#8A7A70', '#4A3E40'][k % 3], 0.8, ten='soi'), (1, 1, 0.6), 8)


def _bui():
    rng = random.Random(4)
    m = vl('#4E5A32', 0.8, ten='bui')
    m2 = vl('#3E4A2A', 0.8, ten='bui2')
    for k in range(6):
        cau(f'bui{k}', rng.uniform(0.3, 0.5), (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0.2, 0.45)),
            m if k % 2 else m2, (1, 1, 0.85), 12)


def _hoa():
    """Beach morning glory: a low leafy patch with violet and pink flowers (the palette's accent)."""
    rng = random.Random(6)
    la = vl('#4E5A32', 0.7, ten='lahoa')
    for k in range(8):
        cau(f'lh{k}', 0.12, (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.05), la, (1, 1, 0.4), 8)
    for k in range(7):
        c = ['#A05AC8', '#D070B0', '#8A4AB8'][k % 3]
        tru(f'hoa{k}', 0.07, 0.05, (rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), 0.1), vl(c, 0.5, 0.15, 'hoa'),
            r2=0.02, rot=(math.pi, 0, 0), seg=10)


VUN = [('oc', _vo_oc, 0.25), ('so', _vo_so, 0.2), ('sao', _sao_bien, 0.08), ('go', _go_troi, 0.06), ('rong', _rong, 0.12),
       ('soi', _soi, 0.15), ('bui', _bui, 0.07), ('hoa', _hoa, 0.07)]


def rac_bai(tam, ban_kinh=22.0, n=160, seed=1, tranh=(), trong=1.8):
    """Scatter beach litter around `tam`, denser near it, keeping clear of the points in `tranh` and the water."""
    rng = random.Random(seed)
    tong = sum(w for _, _, w in VUN)
    dat = 0
    lan = 0
    while dat < n and lan < n * 6:
        lan += 1
        r = ban_kinh * math.sqrt(rng.random())
        if r < trong:  # keep the centre of the frame (the subject, the props) clear
            continue
        a = rng.uniform(0, 2 * math.pi)
        x, y = tam[0] + r * math.cos(a), tam[1] + r * math.sin(a)
        if any((Vector((x, y)) - Vector(p[:2])).length < 0.7 for p in tranh):
            continue
        z = dao.do_cao(x, y)
        if z < dao.BIEN_Z + 0.08:
            continue
        u = rng.uniform(0, tong)
        for ten, dung, w in VUN:
            u -= w
            if u <= 0:
                break
        if ten in ('bui', 'hoa') and z < dao.BIEN_Z + 0.5:
            continue  # plants grow above the wet band
        inst(ten, dung, (x, y, z), rng.uniform(0, 6.28), rng.uniform(0.8, 1.3))
        dat += 1


# ------------------------------------------------------------------ camp life
def duoc(ten, loc, sang=True):
    """A bamboo torch: a pole, a bowl, a small flame with its own warm light (a source in the set)."""
    x, y, z = loc
    tru(f'{ten}-cot', 0.035, 1.7, (x, y, z + 0.85), vl('#8A6A40', 0.7, ten='tre'), seg=8)
    tru(f'{ten}-bat', 0.09, 0.14, (x, y, z + 1.72), vl('#3A2A20', 0.7, ten='batduoc'), r2=0.05, seg=10)
    if sang:
        for k, (c, h) in enumerate((('#F26A12', 0.32), ('#FFB040', 0.2))):
            f = tru(f'{ten}-lua{k}', 0.07 - 0.02 * k, h, (x, y, z + 1.8 + h / 2), vl(c, 0.5, 3.0, 'luaduoc'), r2=0.003, seg=8)
            f.visible_shadow = False
        chung.den('POINT', (x, y, z + 2.0), '#FF8A3A', 120, 0.15).name = f'{ten}-den'  # firelight (lua_sang)


def co_phe(ten, loc, phe, rz=0.0):
    """A side flag on a pole: brown for the south island, violet for the north."""
    x, y, z = loc
    tru(f'{ten}-cot', 0.03, 3.0, (x, y, z + 1.5), vl('#7A5A40', 0.7, ten='cotco'), seg=8)
    c = MAU_PHE[phe][0]
    f = khoi(f'{ten}-co', (0.9, 0.03, 0.55), (x + 0.45 * math.cos(rz), y + 0.45 * math.sin(rz), z + 2.65), vl(c, 0.8, ten='co'),
             0.01, (0, 0, rz))
    sd = f.modifiers.new('gon', 'SIMPLE_DEFORM')
    sd.deform_method = 'BEND'
    sd.angle = math.radians(25)
    sd.deform_axis = 'Z'


def bien_go(ten, loc, chu, rz=0.0):
    """A carved wooden sign on two posts, the island's name in cream letters."""
    x, y, z = loc
    m = vl('#6A4A30', 0.8, ten='bien')
    for s in (-1, 1):
        tru(f'{ten}-chan{s}', 0.05, 1.5, (x + s * 0.7 * math.cos(rz), y + s * 0.7 * math.sin(rz), z + 0.75), m, seg=8)
    khoi(f'{ten}-tam', (1.8, 0.08, 0.6), (x, y, z + 1.25), m, 0.03, (0, 0, rz))
    f = chung.font_dam()
    cu = bpy.data.curves.new(f'{ten}-chu', 'FONT')
    cu.body, cu.font, cu.size = chu, f, min(0.3, 1.6 / (0.62 * max(1, len(chu))))  # fit the 1.8 m plank
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.extrude = 0.01
    o = bpy.data.objects.new(f'{ten}-chu', cu)
    bpy.context.scene.collection.objects.link(o)
    d = Vector((-math.sin(rz), math.cos(rz), 0)) * -0.05
    o.location = (x + d.x, y + d.y, z + 1.25)
    o.rotation_euler = (math.radians(90), 0, rz)
    cu.materials.append(vl('#EAD4BA', 0.6, ten='chubien'))


def gian_ca(ten, loc, rz=0.0):
    """A drying rack: a crossbar on two forks with a row of hanging fish."""
    x, y, z = loc
    m = vl('#7A5A40', 0.8, ten='gian')
    ux, uy = math.cos(rz), math.sin(rz)
    for s in (-1, 1):
        tru(f'{ten}-chan{s}', 0.04, 1.6, (x + s * 1.1 * ux, y + s * 1.1 * uy, z + 0.8), m, seg=8)
    tru(f'{ten}-ngang', 0.03, 2.3, (x, y, z + 1.55), m, rot=(0, math.radians(90), rz), seg=8)
    mc = vl('#C08A5A', 0.55, ten='ca')
    for k in range(7):
        t = (k - 3) * 0.3
        cau(f'{ten}-ca{k}', 0.07, (x + t * ux, y + t * uy, z + 1.3), mc, (0.5, 1.0, 2.2), 8)


def day_phoi(ten, loc, phe, rz=0.0):
    """A clothesline between two poles with cloths in the side's colours."""
    x, y, z = loc
    m = vl('#7A5A40', 0.8, ten='cotphoi')
    ux, uy = math.cos(rz), math.sin(rz)
    for s in (-1, 1):
        tru(f'{ten}-cot{s}', 0.035, 1.8, (x + s * 1.6 * ux, y + s * 1.6 * uy, z + 0.9), m, seg=8)
    tru(f'{ten}-day', 0.008, 3.2, (x, y, z + 1.72), vl('#C8A27A', 0.8, ten='dayphoi'), rot=(0, math.radians(90), rz), seg=6)
    for k in range(5):
        t = (k - 2) * 0.6
        c = MAU_PHE[phe][k % 4]
        khoi(f'{ten}-khan{k}', (0.42, 0.02, 0.5), (x + t * ux, y + t * uy, z + 1.45), vl(c, 0.85, ten='khan'), 0.01, (0, 0, rz))


def thung(ten, loc, rz=0.0):
    m = vl('#8A6440', 0.75, ten='thung')
    khoi(ten, (0.5, 0.4, 0.4), (loc[0], loc[1], loc[2] + 0.2), m, 0.03, (0, 0, rz))
    khoi(ten + 'b', (0.52, 0.06, 0.06), (loc[0], loc[1], loc[2] + 0.3), vl('#5A3E28', 0.75, ten='dai'), 0.01, (0, 0, rz))


def noi(ten, loc):
    tru(ten, 0.22, 0.24, (loc[0], loc[1], loc[2] + 0.12), vl('#3A3438', 0.4, ten='noi'), r2=0.2, seg=16)


def trai_them(tam, phe, gio, az, seed=2):
    """Camp life around a camp anchor: torches (lit at dusk, night and in storms), a fish rack, a clothesline, crates,
    pots, the side's flag and sign."""
    rng = random.Random(seed)
    sang = gio in ('dem', 'hoang-hon', 'bao', 'binh-minh')

    def p(dx, dy):
        q = dao_quay((dx, dy), az)
        return (tam[0] + q[0], tam[1] + q[1], dao.do_cao(tam[0] + q[0], tam[1] + q[1]))

    for i, (dx, dy) in enumerate(((-4.5, 3.0), (4.8, 4.0), (-9, 10), (9, 11), (0, 15))):
        duoc(f'duoc{i}', p(dx, dy), sang)
    gian_ca('gianca', p(-7.0, 6.5), math.radians(az + 10))
    day_phoi('dayphoi', p(7.5, 8.0), phe, math.radians(az - 8))
    for i in range(3):
        thung(f'thung{i}', p(3.2 + i * 0.55, 2.2 + rng.uniform(-0.2, 0.2)), rng.uniform(0, 1))
    noi('noi0', p(-2.6, 2.6))
    co_phe('co0', p(-11.0, 4.0), phe, math.radians(az + 30))
    co_phe('co1', p(11.5, 6.0), phe, math.radians(az + 30))
    bien_go('bien0', p(-3.5, 9.0), 'ĐẢO NAM' if phe == 'nam' else 'ĐẢO NỮ', math.radians(az))


def dao_quay(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


# ------------------------------------------------------------------ sea
def thuyen_dam(ten, loc, rz=0.0):
    """A small wrecked boat half in the sand, tilted, with a broken mast."""
    m = vl('#7A4A30', 0.7, ten='thuyen')
    m2 = vl('#C8B8A0', 0.7, ten='thuyen2')
    o = khoi(ten, (1.6, 4.2, 0.8), (loc[0], loc[1], loc[2] + 0.25), m, 0.35, (math.radians(8), math.radians(-14), rz))
    khoi(ten + 'vien', (1.7, 4.3, 0.12), (loc[0], loc[1], loc[2] + 0.62), m2, 0.06, (math.radians(8), math.radians(-14), rz))
    tru(ten + 'cot', 0.06, 2.2, (loc[0] + 0.2, loc[1], loc[2] + 1.5), m, rot=(0.3, -0.5, 0), seg=8)
    return o


def phao_noi(ten, loc, col='#C8442A'):
    b = cau(ten, 0.35, (loc[0], loc[1], dao.BIEN_Z + 0.15), vl(col, 0.4, ten='phaonoi'), (1, 1, 0.8), 14)
    tru(ten + 'cot', 0.03, 0.8, (loc[0], loc[1], dao.BIEN_Z + 0.6), vl('#2A2430', 0.5, ten='cotphao'), seg=6)
    return b


def thuyen_thung(ten, loc):
    """A Vietnamese basket boat floating near the shore: a woven half-shell with a rim and one paddle."""
    x, y = loc[0], loc[1]
    z = dao.BIEN_Z
    o = cau(ten, 0.9, (x, y, z + 0.05), vl('#5A4430', 0.85, ten='thung-tre'), (1, 1, 0.42), 20)
    tru(ten + 'vanh', 0.92, 0.06, (x, y, z + 0.4), vl('#3A2A1E', 0.8, ten='vanh'), seg=24)
    tru(ten + 'mai', 0.03, 1.8, (x + 0.6, y, z + 0.8), vl('#8A6A40', 0.7, ten='mai'), rot=(0.2, 0.6, 0), seg=6)
    return o


def coc_luoi(ten, tam, n=7, rz=0.0):
    """A line of fishing stakes standing in the shallows with a net slung between them."""
    m = vl('#4A3628', 0.8, ten='cocluoi')
    ux, uy = math.cos(rz), math.sin(rz)
    for k in range(n):
        t = (k - (n - 1) / 2) * 2.2
        tru(f'{ten}{k}', 0.06, 2.6, (tam[0] + t * ux, tam[1] + t * uy, dao.BIEN_Z + 0.6), m, seg=8)
    khoi(ten + 'luoi', ((n - 1) * 2.2, 0.02, 0.9), (tam[0], tam[1], dao.BIEN_Z + 1.2), vl('#6A5A50', 0.9, ten='luoi'), 0.0,
         (0, 0, rz))


def cot_khoi(ten, loc, cao=14.0, col='#8A7A84'):
    """A rising smoke column: stacked soft balls, wider and paler as they climb, drifting with the wind."""
    rng = random.Random(dao.seed(ten))
    for k in range(9):
        u = k / 8
        p = (loc[0] + u * u * 3.0 + rng.uniform(-0.3, 0.3), loc[1] + u * 1.5, loc[2] + 1.0 + u * cao)
        b = cau(f'{ten}{k}', 0.5 + 1.6 * u, p, vl(tron(col, '#E8D8E0', u * 0.5), 1.0, ten='khoi'), (1, 1, 0.8), 12)
        b.visible_shadow = False


def bo_bien(tam, phe, gio, hb, seed=3):
    """Mid-ground life along a beach: a row of huts on both sides, smoke from the camp, basket boats, stakes."""
    rng = random.Random(seed)
    for i, dx in enumerate((-22, -16, 15, 21, 28)):
        x, y = tam[0] + dx, tam[1] - hb * rng.uniform(3, 9)
        dao.leu(f'leubo{i}', (x, y, dao.do_cao(x, y)), rng.uniform(-30, 30), '#8A6A44' if phe == 'nam' else '#8A6A84')
    for i, dx in enumerate((-18, 24)):
        x, y = tam[0] + dx, tam[1] - hb * 8
        cot_khoi(f'khoi{i}', (x, y, dao.do_cao(x, y)), 12 + 6 * i)
    for i, (dx, dy) in enumerate(((-6, 9), (5, 13), (14, 7))):
        thuyen_thung(f'thung{i}', (tam[0] + dx, tam[1] + hb * dy))
    coc_luoi('cocluoi', (tam[0] - 20, tam[1] + hb * 16), 7, math.radians(10))

"""Set kits of "Sinh tồn 365" for the toon look (GOHA_LOOK=toon): every set gets 6–10 props that tell where we are and
what happens there (the benchmark packs each frame with them), lit at night by its own torches and lanterns, plus the
in-world Vietnamese text of the scene and footprints in the sand behind the named characters.

The text is never written here: it comes from the scene's "chu_canh" in animatic-canh.json:
    "chu_canh": {"bang": ["ĐẢO NAM"], "bang2": ["..."], "gia": ["1 KHÚC GỖ", "= 2 CAN NƯỚC"], "the": ["MUỐI", ...],
                 "vach": 7}
  bang / bang2  the main and the second painted board of the set (lines of text)
  gia           the price board of the market
  the           little tags on the goods (salt, water, dried fish...), in the order the kit lays the goods out
  vach          tally strokes on the day-count post (story days, not data)
Which props a set gets is the kit of its "bo_canh"; a scene may add or replace groups with "kho_canh": ["cho", ...]
(see NHOM). Props are laid out in metres around the set anchor (x right, y away from the camera), so the place keeps
its geography from shot to shot; a prop that would stand in front of the subject, on a named character or in the line
of sight close to the lens is left out, and crowd members standing inside a prop are removed.

    import kho
    kho.dung(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim)
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import chi_tiet as ct
import chung
import dao
import dao_cu
import toon as tn

MAU_PHE = {'nam': ('#E07A3A', '#F2C230', '#C8442A', '#F2E4C4', '#3AA0A0'),
           'nu': ('#8A4AC8', '#F2E4FF', '#D85AA8', '#FFD23A', '#5ABAC8')}
DA_DAT = []  # (world xy, radius) of every prop placed: crowd members inside one are removed


class Bo:
    """Placement context of one scene: the anchor frame, what to keep clear, the time of day."""

    def __init__(self, s, gio, bo, neo, az, nha, nguoi, cam_pos, aim):
        self.s, self.gio, self.bo, self.neo, self.az, self.nha = s, gio, bo, Vector(neo), az, nha
        self.dem = gio in ('dem', 'bao', 'hoang-hon', 'binh-minh')
        self.tranh = [a['j']['root'].matrix_world.translation.xy.copy() for a, _ in nguoi]
        self.cam, self.aim = Vector(cam_pos), Vector(aim)
        self.chu = s.get('chu_canh') or {}
        self.rng = random.Random(s['canh'] * 7 + 3)
        self.n = 0

    def p(self, dx, dy, nuoc=False, r=0.5):
        """World ground point of the local offset, or None when it must stay empty. r: the prop's radius (m); a moving
        camera drifts up to a metre or two, so nothing stands within 2.5 m + r of the lens."""
        q = self.neo + _quay((dx, dy), self.az)
        z = dao.do_cao(q.x, q.y)
        if (q - self.cam.xy).length < 2.5 + r:
            return None
        if not nuoc and z < dao.BIEN_Z + 0.05:
            return None
        if dx * dx < 1.6 ** 2 and dy < 1.8:  # the subject's own space and the stage in front of it
            return None
        if any((q - t).length < 1.3 for t in self.tranh):
            return None
        v, w = self.aim - self.cam, Vector((q.x, q.y, z + 0.6)) - self.cam
        u = w.dot(v) / max(1e-6, v.length_squared)
        if 0.0 < u < 0.95 and (w - v * u).length < 0.9 + 0.15 * u * v.length:
            return None  # in the line of sight between the lens and the subject
        return Vector((q.x, q.y, z))

    def rz(self, them=0.0):
        """Heading (radians) of a prop facing the camera side of the set, plus `them` degrees."""
        return math.radians(self.az + them)

    def ten(self, goc):
        self.n += 1
        return f'kho-{goc}{self.n}'


def _quay(v, deg):
    a = math.radians(deg)
    return Vector((v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)))


def _ghi(p, r):
    DA_DAT.append((p.xy.copy(), r))


# ------------------------------------------------------------------ pieces
def bang(b, dx, dy, dong, rong=1.5, co=0.24, cao_cot=1.0, son='#2E3A2E', them=0.0):
    """A painted board on two posts with the scene's text, lit by a small lamp at night so it reads."""
    if not dong:
        return None
    p = b.p(dx, dy)
    if p is None:
        return None
    rong = max(rong, 0.16 * co / 0.24 * max(len(x) for x in dong) * 1.0)
    o = tn.bang_go(b.ten('bang'), tuple(p), b.rz(them), list(dong), rong_m=rong, co_chu=co, cao_cot=cao_cot,
                   mau_go='#8A5A36', mau_chu='#FFF0C8', son=son)
    if b.dem:
        q = p + Vector((*_quay((0, -0.9), b.az), cao_cot + 0.9))
        chung.den('POINT', tuple(q), '#FFC07A', 60, 0.2, bong=False).name = b.ten('den-bang')
    _ghi(p, rong / 2 + 0.2)
    return o


def vach(b, dx, dy, so):
    if not so:
        return None
    p = b.p(dx, dy)
    if p is None:
        return None
    _ghi(p, 0.4)
    return tn.vach_dem(b.ten('vach'), tuple(p), b.rz(), min(int(so), 30), cao=0.5)


def duoc(b, dx, dy, cao=1.9):
    """A bamboo torch: a banded pole, a small three-layer flame on top, its light at dusk, night and in storms."""
    p = b.p(dx, dy)
    if p is None:
        return None
    ten = b.ten('duoc')
    root = tn.rong(ten, tuple(p))
    tn.tru(f'{ten}-can', 0.035, cao, (0, 0, cao / 2), tn.hoa_van('soc', '#C8A060', '#7A5A2E', co=3.0), seg=10, parent=root)
    if b.dem:
        tn.lua(f'{ten}-lua', (p.x, p.y, p.z + cao), 0.32, seed=b.n, den=False, tro=False)
        chung.den('POINT', (p.x, p.y, p.z + cao + 0.25), '#FF9A4A', 90, 0.1, bong=False).name = f'{ten}-den'
    _ghi(p, 0.3)
    return root


def den_long(ten, loc, sang=True, r=0.16):
    """A paper lantern: a glowing squashed ball with dark caps, a warm light when lit."""
    o = tn.cau(ten, r, loc, tn.phat_sang('#FFB050', 5.0 if sang else 1.2, 'long'), (1, 1, 1.15), 14)
    o.visible_shadow = False
    m = tn.toon('#5A1A1A', 'nap-long')
    for s in (-1, 1):
        tn.tru(f'{ten}-n{s}', r * 0.55, 0.03, (loc[0], loc[1], loc[2] + s * r * 1.12), m, seg=12)
    if sang:
        chung.den('POINT', loc, '#FFA850', 70, 0.15, bong=False).name = f'{ten}-den'


def day_co(b, a_dxy, b_dxy, cao=2.6, n=10, den=0):
    """Bunting on two poles: a sagging rope with pennants in the side's colours, lanterns between them at night."""
    pa, pb = b.p(*a_dxy), b.p(*b_dxy)
    if pa is None or pb is None:
        return
    ten = b.ten('co')
    m_cot = tn.hoa_van('van-go', '#7A5A3A', '#4A3424', co=4)
    for k, p in enumerate((pa, pb)):
        tn.tru(f'{ten}-cot{k}', 0.05, cao, (p.x, p.y, p.z + cao / 2), m_cot, seg=8)
        _ghi(p, 0.3)
    a, c = pa + Vector((0, 0, cao - 0.05)), pb + Vector((0, 0, cao - 0.05))
    m_day = tn.toon('#3A2A24', 'day-co')
    pts = [a.lerp(c, i / 16) - Vector((0, 0, 0.45 * 4 * (i / 16) * (1 - i / 16))) for i in range(17)]
    for i in range(16):
        d = pts[i + 1] - pts[i]
        o = tn.tru(f'{ten}-d{i}', 0.008, d.length, tuple((pts[i] + pts[i + 1]) / 2), m_day, seg=6)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    huong = math.atan2((c - a).y, (c - a).x)
    mau = MAU_PHE[b.nha]
    for k in range(n):
        t = (k + 0.5) / n
        q = a.lerp(c, t) - Vector((0, 0, 0.45 * 4 * t * (1 - t)))
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in ((-0.14, 0, 0), (0.14, 0, 0), (0, 0, -0.34))]
        bm.faces.new(vs)
        o = tn._obj(f'{ten}-c{k}', bm, tn.toon(mau[k % len(mau)], 'co'), smooth=False)
        o.location, o.rotation_euler.z = q, huong
    for k in range(den if b.dem else 0):
        t = (k + 1) / (den + 1)
        q = a.lerp(c, t) - Vector((0, 0, 0.45 * 4 * t * (1 - t) + 0.28))
        den_long(f'{ten}-l{k}', tuple(q), sang=k % 2 == 0)


def ken(b, goi, ten, dx, dy, s=1.0, them=0.0, r=0.5, nuoc=False, bang=None):
    """A Kenney model on the set, pulled toward the side's palette."""
    p = b.p(dx, dy, nuoc, r * s)
    if p is None:
        return None
    _ghi(p, r * s)
    return tn.kenney(goi, ten, tuple(p), b.rz(them) + b.rng.uniform(-0.3, 0.3), s,
                     bang=bang or ('#E07A3A' if b.nha == 'nam' else '#8A4AC8'), nhuom=0.2)


def vat(b, kieu, dx, dy, s=1.0, them=0.0, r=0.4, the=None):
    """A goha3d hero prop (water can, salt, coconut, rope...) with an optional paper tag in Vietnamese."""
    p = b.p(dx, dy)
    if p is None:
        return None
    o = dao_cu.tao(kieu, tuple(p), b.rz(them), b.nha, 900 + b.n)
    o.name = b.ten('vat-' + kieu)
    o.scale = (s, s, s)
    _ghi(p, r * s)
    if the:
        q = p + Vector((*_quay((0, -0.32 * s), b.az), 0))
        tn.bang_go(b.ten('the'), tuple(q), b.rz(), [the], rong_m=max(0.36, 0.09 * len(the)), co_chu=0.09, cot=False,
                   mau_go='#F0E2C0', mau_chu='#3A2418')
    return o


def leu(b, dx, dy, them=0.0):
    """A canvas tent (Kenney) in the side's colour, a lantern glowing inside at night."""
    p = b.p(dx, dy, r=1.6)
    if p is None:
        return None
    mau = '#E8B070' if b.nha == 'nam' else '#B898E0'  # canvas in the side's family: seams, weave, weather stains
    tn.kenney('survival-kit', 'tent-canvas', tuple(p), b.rz(them), 2.4,
              vl=tn.hoa_van('vai-bat', mau, tn.tron(mau, '#000000', 0.45), '#6A5040', co=3.0))
    _ghi(p, 1.6)
    if b.dem:
        q = p + Vector((0, 0, 0.6))
        o = tn.cau(b.ten('den-leu'), 0.12, tuple(q), tn.phat_sang('#FFC870', 8.0, 'den-leu'), seg=10)
        o.visible_shadow = False
        chung.den('POINT', tuple(q), '#FFB060', 60, 0.2, bong=False).name = b.ten('leu-den')
    return p


def sap_cho(b, dx, dy, dong, mau, hang=('muoi', 'dua', 'can-nuoc'), the=()):
    """A market stall: a plank table, a striped canopy with a scalloped valance, a painted board hanging from it, goods
    on the table with their tags."""
    p = b.p(dx, dy, r=1.6)
    if p is None:
        return None
    ten = b.ten('sap')
    root = tn.rong(ten, tuple(p))
    root.rotation_euler.z = b.rz()
    m_go = tn.hoa_van('van-go', '#A87A4E', '#6A4A2E', co=5)
    m_coc = tn.hoa_van('van-go', '#8A6A4A', '#4A3424', co=3)
    tn.hop(f'{ten}-ban', (2.4, 0.9, 0.08), (0, 0, 0.85), m_go, 0.02, parent=root)
    tn.hop(f'{ten}-vay', (2.4, 0.04, 0.72), (0, -0.45, 0.45), tn.hoa_van('dan', '#C8A46A', '#A8844E', '#6A4A2A', co=6), 0.01,
           parent=root)
    for x in (-1.15, 1.15):
        tn.tru(f'{ten}-cot{x}', 0.045, 2.5, (x, -0.5, 1.25), m_coc, seg=10, parent=root)
        tn.tru(f'{ten}-cotb{x}', 0.045, 2.8, (x, 0.55, 1.4), m_coc, seg=10, parent=root)
    mai = tn.hop(f'{ten}-mai', (2.7, 1.4, 0.04), (0, 0, 2.6), tn.hoa_van('soc-doc', '#F2E4C4', mau, co=2.6), 0.01, parent=root)
    mai.rotation_euler.x = math.radians(-12)
    for k in range(8):
        tn.ban_nguyet(f'{ten}-diem{k}', 2.7 / 16, (-1.35 + (k + 0.5) * 2.7 / 8, -0.72, 2.46),
                      tn.toon(mau if k % 2 else '#F2E4C4', 'diem'), parent=root)
    if dong:
        bg = tn.bang_go(f'{ten}-bang', (0, -0.75, 1.62), 0, list(dong), rong_m=max(1.3, 0.13 * max(len(x) for x in dong)),
                        co_chu=0.24, cot=False, mau_go='#7A4E2E', mau_chu='#FFE9B8', son='#2E2A3A')
        bg.parent = root
    for k, kieu in enumerate(hang):
        o = dao_cu.tao(kieu, (-0.8 + k * 0.8, -0.1, 0.89), 0.3 * k, b.nha, 950 + b.n * 4 + k)
        o.name = b.ten('hang-' + kieu)
        o.parent = root
        if k < len(the) and the[k]:
            t = tn.bang_go(b.ten('the'), (-0.8 + k * 0.8, -0.42, 0.89), 0, [the[k]], rong_m=max(0.36, 0.09 * len(the[k])),
                           co_chu=0.09, cot=False, mau_go='#F0E2C0', mau_chu='#3A2418')
            t.parent = root
    if b.dem:
        den_long(f'{ten}-long', (p.x, p.y, p.z + 2.25), True, 0.13)
    _ghi(p, 1.5)
    return root


def nha_san(b, dx, dy, them=0.0):
    """A stilt house: posts, a plank floor, woven bamboo walls, a steep thatched roof, a lit window and a ladder."""
    p = b.p(dx, dy, nuoc=True, r=3.0)
    if p is None:
        return None
    ten = b.ten('nha')
    root = tn.rong(ten, (p.x, p.y, max(p.z, dao.BIEN_Z)))
    root.rotation_euler.z = b.rz(them)
    rong, sau, cao_san = 4.0, 3.0, 1.5
    m_cot = tn.hoa_van('van-go', '#7A5A3A', '#4A3424', co=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tn.tru(f'{ten}-cot{sx}{sy}', 0.08, cao_san + 0.6, (sx * rong * 0.42, sy * sau * 0.4, cao_san / 2 - 0.2), m_cot,
                   seg=8, parent=root)
    tn.hop(f'{ten}-san', (rong + 0.4, sau + 0.4, 0.12), (0, 0, cao_san), tn.hoa_van('van-go', '#A07A50', '#5A4028', co=5), 0.02,
           parent=root)
    tn.hop(f'{ten}-vach', (rong, sau, 1.7), (0, 0, cao_san + 0.85), tn.hoa_van('dan', '#C8A46A', '#A8844E', '#6A4A2A', co=5),
           0.02, parent=root)
    tn.hop(f'{ten}-cua', (0.8, 0.04, 1.3), (-rong * 0.2, -sau / 2 - 0.01, cao_san + 0.68), tn.toon('#3A2418', 'cua'), 0.01,
           parent=root)
    tn.hop(f'{ten}-so', (0.7, 0.04, 0.55), (rong * 0.22, -sau / 2 - 0.01, cao_san + 1.05),
           tn.phat_sang('#FFC878', 3.0 if b.dem else 0.6, 'cua-so'), 0.01, parent=root)
    ng = math.radians(40)
    dai = (sau / 2 + 0.6) / math.cos(ng)
    for s in (-1, 1):
        o = tn.hop(f'{ten}-mai{s}', (rong + 1.0, dai, 0.14), (0, s * (sau / 4 + 0.15), cao_san + 1.7 + dai * math.sin(ng) / 2 - 0.05),
                   tn.hoa_van('la', '#B8A060', '#6A5A30', co=3.5), 0.04, parent=root)
        o.rotation_euler.x = -s * ng
    _ghi(p, 3.0)
    return root


def lua_trai(b, dx, dy, to=1.0):
    p = b.p(dx, dy)
    if p is None:
        return None
    _ghi(p, 0.9)
    return tn.lua(b.ten('lua') + '-goc', tuple(p), to, seed=b.n, den=True, khoi_cao=2.4, bong=False)


def non_coc(b, dx, dy):
    """A leaf hat hung on a stake: the island's daily life at a glance."""
    p = b.p(dx, dy)
    if p is None:
        return None
    ten = b.ten('noncoc')
    tn.tru(f'{ten}-coc', 0.04, 1.3, (p.x, p.y, p.z + 0.65), tn.hoa_van('van-go', '#8A6A4A', '#4A3424', co=3), seg=8)
    tn.tru(f'{ten}-non', 0.3, 0.2, (p.x, p.y, p.z + 1.38), tn.hoa_van('la', '#E8CE8A', '#B8945A', co=7.0), r2=0.005, seg=24)
    _ghi(p, 0.35)


def dau_chan(nguoi, b, n=9):
    """Footprints in the sand behind each named character who stands: a trail of alternating left and right ovals
    from where they came (behind them, away from their facing)."""
    if b.bo in ('can-vat',):
        return
    m = tn.toon('#9A7A6A' if b.nha == 'nam' else '#9A8090', 'dau-chan')
    for i, (a, c) in enumerate(nguoi):
        if c.get('tu_the') in ('nam', 'ngu'):
            continue
        g = a['j']['root'].matrix_world.translation
        h = a['j']['root'].rotation_euler.z + math.radians(b.rng.uniform(-25, 25))
        fw = Vector((math.sin(h), -math.cos(h)))  # the way the body faces
        ben = Vector((fw.y, -fw.x))
        for k in range(1, n + 1):
            q = g.xy - fw * (0.33 * k + 0.25) + ben * (0.09 if k % 2 else -0.09)
            z = dao.do_cao(q.x, q.y)
            if z < dao.BIEN_Z + 0.05:
                break
            o = tn.cau(f'kho-chan{i}-{k}', 0.07, (q.x, q.y, z + 0.004), m, (0.8, 1.7, 0.03), 10)
            o.rotation_euler.z = h
            o.visible_shadow = False


# ------------------------------------------------------------------ kits per set
def _bai(b, the_hang):
    """A beach camp: the island's board and the day-count post by the path, tents, a boat drawn up the sand, crates
    and a barrel, firewood, water cans, bunting with lanterns, torches; goods with their tags."""
    c = b.chu
    bang(b, -4.6, 3.2, c.get('bang'), them=12)
    vach(b, -3.3, 2.6, c.get('vach'))
    leu(b, 7.5, 3.0, -25)
    leu(b, -9.0, 4.5, 30)
    ken(b, 'pirate-kit', 'boat-row-small', 5.5, 6.5, 1.0, 70, r=1.6, nuoc=True)
    ken(b, 'pirate-kit', 'crate', 3.6, 2.2, 1.0, 20)
    ken(b, 'pirate-kit', 'barrel', 4.4, 2.6, 0.9)
    ken(b, 'survival-kit', 'resource-wood', -6.2, 2.8, 2.0, 40, r=0.6)
    vat(b, 'can-nuoc', 2.6, 1.9, 1.0, 10, the=(c.get('the') or [None])[0])
    vat(b, the_hang, -2.4, 2.4, 1.0, -20, the=(c.get('the') or [None, None])[1] if len(c.get('the') or []) > 1 else None)
    day_co(b, (-8.5, 5.5), (-1.8, 6.0), den=4)
    for dx, dy in ((-5.8, 1.6), (6.0, 1.4)):
        duoc(b, dx, dy)


def bo_bai_nam(b):
    _bai(b, 'ba-lo')
    ken(b, 'survival-kit', 'bedroll', -2.6, 3.6, 1.6, 80, r=0.7)


def bo_bai_nu(b):
    """The north beach: as the south camp, with the cistern and the salt store of the north and a scarf line."""
    _bai(b, 'muoi')
    vat(b, 'be-nuoc', 8.5, 6.0, 1.0, r=1.0)
    non_coc(b, -1.9, 3.8)


def bo_trai(b):
    """The south camp: three tents around a fire, the camp board and the tally post, a fish-drying rack with its tag,
    a kettle on the fire, firewood, a bedroll, crates, bunting with lanterns, torches."""
    c = b.chu
    bang(b, -3.8, 3.4, c.get('bang'), them=10)
    vach(b, -2.6, 2.8, c.get('vach'))
    for dx, dy, h in ((-6.5, 6.0, 15), (5.5, 7.5, -25), (-1.0, 10.5, 5)):
        leu(b, dx, dy, h)
    lua_trai(b, 2.2, 4.0)
    p = b.p(-6.8, 3.4)
    if p is not None:
        ct.gian_ca(b.ten('gianca'), tuple(p), b.rz(10))
        _ghi(p, 1.3)
        the = (c.get('the') or [None])[0]
        if the:
            tn.bang_go(b.ten('the'), tuple(p + Vector((0, 0, 1.75))), b.rz(), [the], rong_m=0.9, co_chu=0.16, cot=False,
                       mau_go='#F0E2C0', mau_chu='#3A2418')
    vat(b, 'am-nhom', 2.9, 3.5, 1.0)
    ken(b, 'survival-kit', 'resource-wood', 4.2, 2.6, 2.0, -30, r=0.6)
    ken(b, 'survival-kit', 'bedroll', -2.4, 5.2, 1.6, 60, r=0.7)
    ken(b, 'pirate-kit', 'crate', 6.4, 3.2, 1.0, 15)
    day_co(b, (-7.5, 8.5), (6.5, 9.5), den=5)
    for dx, dy in ((-4.8, 2.2), (4.9, 2.0)):
        duoc(b, dx, dy)


def bo_doi_cat(b):
    """The sandbar between the islands. Default by night: lamp posts and stones; groups in "kho_canh" add the
    exchange board ('doi'), the market ('cho'), the storm's broken ropes ('bao') or the two end boards ('hai-dau')."""
    c = b.chu
    nhom = b.s.get('kho_canh') or ['dem-trang']
    if 'dem-trang' in nhom or 'bao' in nhom:
        for dx, dy in ((-3.2, 4.0), (3.4, 9.0), (-3.0, 15.0)):
            duoc(b, dx, dy, 1.6)
        for k in range(5):  # small stones on the bar (goha3d rocks: the Kenney rock clusters are metres wide)
            p = b.p(b.rng.uniform(-4, 4), 3 + 3 * k)
            if p is not None:
                dao.da(b.ten('da'), tuple(p - Vector((0, 0, 0.12))), b.rng.uniform(0.2, 0.45))
                _ghi(p, 0.5)
    if 'doi' in nhom:
        bang(b, -2.6, 3.4, c.get('bang'), rong=1.2, co=0.4)
        duoc(b, -1.8, 3.0, 1.7)
        vat(b, 'go', 2.6, 3.0, 1.0, 30)
        vat(b, 'can-nuoc', 2.2, 2.4, 1.0, the=(c.get('the') or [None])[0])
    if 'cho' in nhom:
        the = c.get('the') or []
        sap_cho(b, -3.0, 3.0, c.get('bang'), '#D8503A', ('muoi', 'dua', 'am-nhom'), the[:3])
        sap_cho(b, 3.2, 6.5, c.get('bang2'), '#8A4AC8', ('can-nuoc', 'can-nuoc', 'ca-kho'), the[3:6])
        sap_cho(b, -3.2, 11.0, None, '#3AA0A0', ('dua', 'go', 'muoi'))
        if c.get('gia'):
            p = b.p(-1.9, 2.2)
            if p is not None:
                g = tn.bang_go(b.ten('gia'), tuple(p), b.rz(), list(c['gia']), rong_m=1.3, co_chu=0.15, cot=False,
                               mau_go='#6A4A2E', mau_chu='#FFF2D0', son='#24303A')
                g.rotation_euler.x = math.radians(-12)
        ken(b, 'pirate-kit', 'crate', 1.9, 2.4, 1.0, 20)
        ken(b, 'pirate-kit', 'barrel', -4.6, 4.6, 1.0)
        day_co(b, (-1.9, 3.5), (2.2, 6.0), den=2)
    if 'bao' in nhom:
        vat(b, 'day-thung', 2.0, 2.6, 1.2)
        vat(b, 'can-nuoc', -2.2, 3.4, 1.0, 80)
    if 'hai-dau' in nhom:
        bang(b, -2.4, 4.0, c.get('bang'), them=10)
        bang(b, 2.6, 14.0, c.get('bang2'), them=-10)
        vat(b, 'day-thung', 2.0, 2.4, 1.0)
    vach(b, 2.4, 2.2, c.get('vach'))


def bo_can_vat(b):
    """Close-ups on things: a woven mat and a plank board under the subject (the big textured surfaces of a close
    shot), behind it a crate and a jar, a tent glowing at night and bunting with lanterns melting into bokeh."""
    p = b.neo
    z = dao.do_cao(p.x, p.y)
    ten = b.ten('chieu')
    o = tn.hop(ten, (2.6, 1.8, 0.02), (p.x, p.y + 0.2, z + 0.005), tn.hoa_van('dan', '#D8B87A', '#B8945A', '#7A5A34', co=5),
               0, rot=(0, 0, b.rz()))
    o.visible_shadow = True
    ken(b, 'pirate-kit', 'crate', -1.9, 2.0, 1.0, 20)
    ken(b, 'survival-kit', 'bucket', 1.8, 2.0, 1.6, r=0.3)
    vat(b, 'can-nuoc', 2.5, 2.8, 1.0, the=(b.chu.get('the') or [None])[0])
    leu(b, -1.0, 6.0, 10)
    day_co(b, (-4.0, 4.5), (4.0, 5.0), cao=2.4, den=5)
    duoc(b, 3.6, 3.6)
    bang(b, -3.0, 3.6, b.chu.get('bang'))


def bo_eo_bien(b):
    """The south shore over the strait: the island board, torches, boats, buoys, bunting along the beach."""
    bang(b, -4.0, 3.0, b.chu.get('bang'), co=0.3)
    for dx, dy in ((-6.5, 2.0), (6.2, 2.5), (-12.0, 3.0), (12.0, 3.5)):
        duoc(b, dx, dy)
    ken(b, 'pirate-kit', 'boat-row-small', 7.5, 6.0, 1.0, 60, r=1.6, nuoc=True)
    ken(b, 'pirate-kit', 'boat-row-small', -8.5, 7.0, 1.0, -50, r=1.6, nuoc=True)
    ken(b, 'pirate-kit', 'barrel', 3.8, 2.0, 0.9)
    day_co(b, (-10.0, 4.0), (-3.0, 4.5), den=4)
    vat(b, 'am-nhom', 2.6, 2.2, 1.0)


def bo_troi(b):
    """Shots up at the counter board: the people below stand among torches and side flags."""
    for dx, dy in ((-5.0, 3.0), (5.0, 3.5), (-9.0, 6.0), (9.0, 6.5)):
        duoc(b, dx, dy)
    day_co(b, (-8.0, 7.0), (8.0, 7.5), cao=3.0, den=6, n=14)
    bang(b, -3.6, 4.0, b.chu.get('bang'))


def bo_rung_dua(b):
    """The palm grove: the duty board of the women's camp, water buckets for the carrying pole, firewood, a leaf hat
    on a stake, a fire being watched."""
    bang(b, -3.2, 3.0, b.chu.get('bang'), rong=1.8, co=0.26)
    ken(b, 'survival-kit', 'bucket', 2.4, 2.4, 1.6, r=0.3)
    ken(b, 'survival-kit', 'bucket', 2.9, 2.6, 1.6, r=0.3)
    ken(b, 'survival-kit', 'resource-wood', -4.8, 4.0, 2.0, 30, r=0.6)
    non_coc(b, 1.6, 4.4)
    lua_trai(b, 4.5, 5.5, 0.8)
    leu(b, -7.0, 7.0, 20)


# ------------------------------------------------------------------ the designed background behind the subject
# The benchmark always has a built wall behind its people (a street front, lit windows). Here every set gets a
# storytelling backdrop 9–30 m behind the subject, in the anchor frame (y away from the camera), so it stays behind the
# people from every camera of the scene: the village on stilts with lit windows, drying racks, cooking smoke; on the
# beaches upturned boats, a line of marker posts into the water and the lights of the village on the other island.
def thuyen_up(b, dx, dy, them=0.0):
    """An upturned boat drawn up on the sand: a planked hull dome with a keel, two oars leaning on it."""
    p = b.p(dx, dy, r=1.4)
    if p is None:
        return None
    ten = b.ten('thuyenup')
    root = tn.rong(ten, tuple(p))
    root.rotation_euler.z = b.rz(them)
    m_go = tn.hoa_van('van-go', '#9A6A44' if b.nha == 'nam' else '#7A6A8A', '#4A3020', co=7)
    tn.cau(f'{ten}-vo', 1.0, (0, 0, -0.08), m_go, (0.62, 2.1, 0.5), 18, parent=root)
    tn.hop(f'{ten}-song', (0.08, 3.9, 0.07), (0, 0, 0.42), tn.toon('#3A2418', 'song'), 0.01, parent=root)
    tn.hop(f'{ten}-vien', (1.28, 0.09, 0.1), (0, -1.0, 0.18), tn.toon(MAU_PHE[b.nha][0], 'vien-thuyen'), 0.01, parent=root)
    for k in (-1, 1):
        o = tn.hop(f'{ten}-mai{k}', (0.06, 2.2, 0.04), (k * 0.55, 0.6, 0.55), tn.hoa_van('van-go', '#C8A070', '#7A5A3A', co=3),
                   0.01, parent=root)
        o.rotation_euler.x = math.radians(28)
    _ghi(p, 1.4)
    return root


def coc_moc(b, dx0, dy0, dy1, buoc=2.6):
    """Marker posts from the sand into the water, a sagging rope between them and a red rag on every other one."""
    m_coc = tn.hoa_van('van-go', '#7A5A3A', '#3A2A1E', co=4)
    m_day = tn.toon('#3A2A24', 'day-moc')
    m_gie = tn.toon('#C8442A', 'gie')
    pts = []
    y = dy0
    while y <= dy1:
        p = b.p(dx0 + 0.25 * math.sin(y), y, nuoc=True, r=0.3)
        if p is not None:
            dinh = max(p.z, dao.BIEN_Z) + 1.3
            tn.tru(b.ten('coc'), 0.07, dinh - p.z + 0.3, (p.x, p.y, (dinh + p.z - 0.3) / 2), m_coc, seg=8)
            if len(pts) % 2 == 0:
                tn.hop(b.ten('gie'), (0.04, 0.32, 0.22), (p.x, p.y, dinh - 0.1), m_gie, 0.01, rot=(0, 0, b.rz()))
            pts.append(Vector((p.x, p.y, dinh - 0.05)))
        y += buoc
    for a, c in zip(pts, pts[1:]):
        m = (a + c) / 2 - Vector((0, 0, 0.35))
        for u, v in ((a, m), (m, c)):
            d = v - u
            o = tn.tru(b.ten('daymoc'), 0.01, d.length, tuple((u + v) / 2), m_day, seg=5)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def bep_khoi(b, dx, dy):
    """A cooking fire with a pot in front of a house: its smoke plume rises behind the people."""
    p = b.p(dx, dy, r=0.6)
    if p is None:
        return None
    tn.lua(b.ten('bep') + '-goc', tuple(p), 0.55, seed=b.n, den=b.dem, khoi_cao=4.5, bong=False)
    tn.tru(b.ten('noi'), 0.22, 0.26, (p.x, p.y, p.z + 0.45), tn.toon('#3A3440', 'noi'), r2=0.18, seg=14)
    _ghi(p, 0.6)
    return p


def lang_xa(b):
    """The village on the other island, seen across the water: a row of small houses on its shore with lit windows
    and warm torches (dots of light and bokeh at night, small roofs by day)."""
    if b.bo not in ('bai-nam', 'bai-nu', 'eo-bien', 'doi-cat', 'troi'):
        return
    ben = -1 if b.nha == 'nu' else 1
    y0 = 268.0 if ben == 1 else -2.0  # the far shore's beach in front of the camera's view
    if b.bo == 'doi-cat':
        y0 = 266.0
    m_vach = tn.toon('#5A4A5A' if ben == 1 else '#6A4A3A', 'nha-xa')
    m_mai = tn.toon('#3A2E3A' if ben == 1 else '#4A3428', 'mai-xa')
    m_so = tn.phat_sang('#FFC070', 6.0 if b.dem else 1.0, 'so-xa')
    rng = random.Random(b.s['canh'] * 13)
    for k in range(16):
        x = b.neo.x + (k - 7.5) * 9.0 + rng.uniform(-2.5, 2.5)
        y = y0 + ben * rng.uniform(4, 12)
        z = dao.do_cao(x, y)
        if z < dao.BIEN_Z + 0.2:
            continue
        w, h = rng.uniform(3.5, 5.5), rng.uniform(2.6, 3.6)
        ten = b.ten('nhaxa')
        tn.hop(f'{ten}-v', (w, 3.0, h), (x, y, z + h / 2 + 1.0), m_vach, 0.02)
        o = tn.hop(f'{ten}-m', (w + 0.8, 3.6, 0.3), (x, y, z + h + 1.6), m_mai, 0.02)
        o.rotation_euler.y = math.radians(rng.choice((-14, 14)))
        o = tn.hop(f'{ten}-s', (0.8, 0.1, 0.7), (x + rng.uniform(-1, 1), y - ben * 1.52, z + 1.0 + h * 0.55), m_so, 0.0)
        o.visible_shadow = False
        if b.dem and k % 3 == 0:
            q = (x + 3.0, y - ben * 3.0, z + 2.4)
            o = tn.cau(b.ten('duocxa'), 0.3, q, tn.phat_sang('#FF9A4A', 10.0, 'duoc-xa'), seg=8)
            o.visible_shadow = False


def hau_canh(b):
    """The designed backdrop of the set (see the section note). Pieces that fall on the subject's stage, on a named
    character or in the line of sight are skipped by Bo.p like every prop."""
    bo, rng = b.bo, b.rng
    lang_xa(b)
    if bo in ('trai', 'rung-dua'):  # inland: the village street behind the camp
        for k, (dx, dy, h) in enumerate(((-13, 16, 12), (-5, 20, -6), (5, 21, 8), (14, 17, -14), (22, 22, 10), (-22, 22, -8))):
            nha_san(b, dx + rng.uniform(-1, 1), dy, h)
            if k % 2 == 0:
                bep_khoi(b, dx + 2.8, dy - 3.2)
        p = b.p(9.5, 13.0)
        if p is not None:
            ct.gian_ca(b.ten('giancahc'), tuple(p), b.rz(-10))
            _ghi(p, 1.3)
        p = b.p(-9.5, 12.5)
        if p is not None:
            ct.day_phoi(b.ten('phoi'), tuple(p), b.nha, b.rz(8))
            _ghi(p, 1.7)
        leu(b, 1.0, 14.5, 5)
    elif bo in ('bai-nam', 'bai-nu', 'eo-bien', 'can-vat', 'troi'):  # the shore: stilt houses over the shallows
        for dx, dy, h in ((-17, 11, 14), (-10, 13, -8), (12, 12, 10), (19, 10, -12)):
            nha_san(b, dx, dy, h)
        thuyen_up(b, -6.5, 5.5, 35)
        thuyen_up(b, 7.0, 4.8, -40)
        coc_moc(b, 3.2, 7.0, 26.0)
        bep_khoi(b, -12.0, 5.0)
        p = b.p(13.0, 4.5)
        if p is not None:
            ct.gian_ca(b.ten('giancahc'), tuple(p), b.rz(-15))
            _ghi(p, 1.3)
    elif bo == 'doi-cat':  # the sandbar: fishing huts out on the water both sides, posts along the bar
        for dx, dy, h in ((-11, 14, 20), (12, 22, -16), (-12, 30, 8)):
            nha_san(b, dx, dy, h)
        coc_moc(b, -1.9, 5.0, 30.0, 3.0)
        coc_moc(b, 2.1, 6.5, 30.0, 3.0)


BO = {'bai-nam': bo_bai_nam, 'bai-nu': bo_bai_nu, 'trai': bo_trai, 'doi-cat': bo_doi_cat, 'can-vat': bo_can_vat,
      'eo-bien': bo_eo_bien, 'troi': bo_troi, 'rung-dua': bo_rung_dua}
NHOM = ('dem-trang', 'doi', 'cho', 'bao', 'hai-dau')  # the "kho_canh" groups of the sandbar


def dung(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim):
    """Build the set kit of the scene (after the camera is placed, so nothing blocks the lens), the footprints, and
    clear the crowd members standing inside a prop."""
    if bo not in BO:
        return 0
    DA_DAT.clear()
    b = Bo(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim)
    BO[bo](b)
    hau_canh(b)
    dau_chan(nguoi, b)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith('dd-') and o.instance_type == 'COLLECTION':
            if any((o.location.xy - p).length < r for p, r in DA_DAT):
                bpy.data.objects.remove(o)
    return b.n

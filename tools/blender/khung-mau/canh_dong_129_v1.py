"""Moving shot, 10 s, scene #129 of "Sinh tồn 365": "Tháng thứ mười, chợ đang họp thì mây đen ập tới rất nhanh."
The sandbar market in the khung-mau look. You walk toward us carrying two water cans (#120), smiling; the wind rises,
pennants snap, a leaf hat blows off the stall, the cloud shadow sweeps over the market, you stop and look up, lightning,
then you hurry for the stall as the first raindrops fall. Background people trade, point and look up.

Every frame is posed by Python and rendered on its own (faces swap per frame, no keyframes needed):
    blender -b --factory-startup --python-exit-code 1 -P canh_dong_129.py -- <out_dir> [samples] [res%] [step] [f0] [f1]
writes <out_dir>/f0001.png ... (frame numbers 1..300); existing frames are skipped, so a run can resume.
    ... -- <out.png> [samples] [res%] --tinh <t>     renders one still at time t (the khung-2 sample frame).
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import phong_cach as pc  # noqa: E402
import bo_canh as bc  # noqa: E402
import chung  # noqa: E402
import dao  # noqa: E402
import dao_cu  # noqa: E402
import nhan_vat as nv  # noqa: E402
from nhan_vat import tron  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
TINH = float(args[args.index('--tinh') + 1]) if '--tinh' in args else None
args = [a for i, a in enumerate(args) if a != '--tinh' and (i == 0 or args[i - 1] != '--tinh')]
OUT = Path(args[0]) if args else pc.GOC / 'studio' / 'out' / 'sinh-ton-365' / 'canh-dong' / 'khung'
SAMPLES = int(args[1]) if len(args) > 1 else 48
RES = int(args[2]) if len(args) > 2 else 100
STEP = int(args[3]) if len(args) > 3 else 1
F0 = int(args[4]) if len(args) > 4 else 1
F1 = int(args[5]) if len(args) > 5 else 300
FPS, N = 30, 300

sc = pc.moi()
pc.cau_hinh(bong='#8A7AB8', lo=0.02, hi=0.25, gain=1.05, tint=0.5)
sc = pc.cai_render(SAMPLES)
sc.render.resolution_percentage = RES
rng = random.Random(129)


def z_bar(x, y):
    """The sandbar: a low strip around x = 0, falling into the sea on both sides."""
    return 0.0 - max(0.0, abs(x) - 4.5) * 0.12 + 0.03 * math.sin(y * 0.4 + x)


dao.do_cao = lambda x, y: z_bar(x, y)  # goha3d helpers that look up the ground use this set's sandbar


def em(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ramp(t, a, b):
    return em((t - a) / (b - a))


def gio(t):
    """Wind strength 0..1: a breeze, then the gust front from 4 s."""
    return 0.25 + 0.75 * ramp(t, 3.8, 5.2)


# ================================================================ set
# ground, sea, sky
bc.mat_dat('doi', -14, 14, -12, 140, z_bar, pc.hoa_van('cat', '#DDBE8E', '#EBD2A6', '#B89470', co=1.0, ten='cat-ve'), 0.8)
bc.bien('bien', -0.5, '#1E5A6A')
troi = bc.troi('#3A3466', '#E8B48A', 0.9)
rng_m = random.Random(3)
MAY = []  # (object, base location, drift speed)
for c in range(10):  # the storm bank coming from the right: billowy tops lit by the low sun, flat dark bases
    cx, cy, cz = rng_m.uniform(10, 140), rng_m.uniform(100, 180), rng_m.uniform(10, 24)
    for k in range(12):
        r = rng_m.uniform(5, 11)
        lift = rng_m.uniform(0, 1)
        p = (cx + rng_m.uniform(-22, 22), cy + rng_m.uniform(-8, 8), cz + 2 + lift * 12)
        o = pc.cau(f'may{c}-{k}', r * (1.15 - 0.4 * lift), p, pc.toon(tron('#3A2E5E', '#8A7AB0', lift * 0.55), 'may'), (1.3, 1.0, 1.0), 20)
        MAY.append((o, Vector(p), 2.0 + 0.6 * c / 10))
    o = pc.cau(f'may{c}-day', 26, (cx, cy + 3, cz - 3), pc.toon('#2A2048', 'may-day'), (1.6, 0.6, 0.28), 20)
    MAY.append((o, Vector((cx, cy + 3, cz - 3)), 2.0 + 0.6 * c / 10))
CHOP = []  # lightning glows inside the bank
for k in range(3):
    o = pc.cau(f'chop{k}', 9, (30 + 25 * k, 140, 18), pc.phat_sang('#E8E0FF', 0.0, f'chop{k}'), (1.6, 1, 0.8), 12)
    o.visible_shadow = False
    CHOP.append(o)
for k in range(8):  # thin warm clouds on the clear left
    o = pc.cau(f'mayx{k}', rng_m.uniform(6, 12), (rng_m.uniform(-190, -50), rng_m.uniform(200, 280), rng_m.uniform(30, 55)),
               pc.toon('#F6D2B4', 'may-sang'), (2.4, 1.0, 0.4), 16)
    MAY.append((o, o.location.copy(), 0.8))
# far island with a palm line, and the counter board in the open sky on the left (#128)
pc.cau('dao-xa', 1.0, (-40, 230, -8), pc.toon('#5A6A7A', 'dao-xa'), (120, 40, 16), 32)
for k in range(18):
    bc.dua((rng.uniform(-140, 60), 222 + rng.uniform(0, 20), 3.0), rng.uniform(3.5, 5.0), rng.uniform(0, 6.3), toi='#3E4A5E')
bang = pc.rong('bang-dem', (-5, 60, 18))  # nearer than the storm bank, so the clouds never cover it
bang.scale = (0.3, 0.3, 0.3)
pc.hop('bang-mat', (52, 1.2, 12), (0, 0, 0), pc.toon('#2A1E40', 'bang'), 0.8, parent=bang)
pc.hop('bang-vien', (53.5, 0.8, 13.5), (0, 0.3, 0), pc.phat_sang('#8A5AE0', 1.6, 'bang-vien'), 0.8, parent=bang)
pc.chu('bang-chu', 'NAM 770 · NỮ 780', (0, -0.8, 0), 7.0, pc.phat_sang('#FFE2A0', 2.5, 'bang-chu'), parent=bang)

# designed background: stilt houses over the water on the left, layered palms (near ones sway)
for k, (x, y, rz) in enumerate(((-9.5, 24, 0.5), (-11.5, 38, 0.35), (-10.0, 52, 0.6), (-12.5, 66, 0.4), (9.5, 46, -0.5),
                                 (11.0, 62, -0.4))):
    bc.nha_san(f'nha{k}', (x, y, -0.5), rz, sang=k % 2 == 0)
LA_DUA = []  # palm fronds that rustle: (object, base rotation)
for k, (x, y, h) in enumerate(((-6.8, 9, 7.5), (-7.6, 16, 8.4), (-6.4, 30, 7.0), (6.8, 20, 7.6), (7.4, 34, 8.2),
                                (-8.2, 44, 7.8), (7.0, 52, 7.2))):
    a = rng.uniform(0, 6.3)
    truoc = set(bpy.data.objects)
    bc.dua_goha((x, y, z_bar(x, y) - 0.2), h, (0.14 * math.cos(a), 0.14 * math.sin(a)), ['#3E7A4A', '#4A8A50', '#2E6A44'][k % 3])
    for o in set(bpy.data.objects) - truoc:
        if '-la' in o.name:
            LA_DUA.append((o, o.rotation_euler.copy(), rng.uniform(0, 6.3)))

# handrail posts and rope along the bar (G8), her violet scarf on the first post (G5)
m_coc = pc.hoa_van('van-go', '#8A6A4A', '#4A3424', co=3)
m_day = pc.hoa_van('soc', '#D8B880', '#9A7A4A', co=30)
prev = None
for k in range(16):
    y = -2 + k * 6.5
    top = (3.6, y, z_bar(3.6, y) + 1.05)
    pc.tru(f'coc{k}', 0.07, 1.25, (3.6, y, z_bar(3.6, y) + 0.55), m_coc, seg=10)
    if prev:
        pc.tru(f'day{k}', 0.022, math.dist(prev, top), ((prev[0] + top[0]) / 2, (prev[1] + top[1]) / 2, top[2] - 0.12), m_day,
               rot=(math.radians(90), 0, 0), seg=8)
    prev = top
khan = dao_cu.khan_tim('khan-coc')
khan.location = (3.6, -1.9, z_bar(3.6, -2) + 0.98)
khan.rotation_euler = (math.radians(80), 0, math.radians(90))

# ---------------------------------------------------------------- the main stall (left foreground)
S = (-1.75, -1.3)
m_go = pc.hoa_van('van-go', '#A87A4E', '#6A4A2E', co=5)
pc.hop('ban-mat', (2.6, 1.0, 0.08), (S[0], S[1], 0.85), m_go, 0.02)
pc.hop('ban-vay', (2.6, 0.04, 0.72), (S[0], S[1] - 0.5, 0.45), pc.hoa_van('dan', '#C8A46A', '#A8844E', '#6A4A2A', co=6), 0.01)
for dx in (-1.25, 1.25):
    pc.tru(f'cot-mai{dx}', 0.045, 2.6, (S[0] + dx, S[1] - 0.55, 1.3), m_coc, seg=10)
    pc.tru(f'cot-mai2{dx}', 0.045, 2.9, (S[0] + dx, S[1] + 0.6, 1.45), m_coc, seg=10)
pc.hop('mai', (2.9, 1.5, 0.04), (S[0], S[1], 2.68), pc.hoa_van('soc-doc', '#F2E4C4', '#D8503A', co=2.6), 0.01,
       rot=(math.radians(-12), 0, 0))
DIEM = []
for k in range(9):  # scalloped valance that flaps in the wind
    x = S[0] - 1.45 + (k + 0.5) * 2.9 / 9
    o = pc.ban_nguyet(f'diem{k}', 2.9 / 18, (x, S[1] - 0.78, 2.53), pc.toon('#D8503A' if k % 2 else '#F2E4C4', 'diem'))
    DIEM.append(o)
pc.bang_go('bang-cho', (S[0], S[1] - 0.8, 1.72), 0, ['CHỢ ĐỔI'], rong_m=1.6, co_chu=0.3, cot=False, mau_go='#7A4E2E',
           mau_chu='#FFE9B8', son='#2E4A3A')
bc.vai_mo('muoi', (S[0] - 0.75, S[1] - 0.15, 0.89), 0.2, 1.1)
bc.vai_mo('muoi', (S[0] - 0.25, S[1] + 0.2, 0.89), 0.8, 1.0, i=1)
pc.bang_go('the-muoi', (S[0] - 0.75, S[1] - 0.42, 0.89), 0.1, ['MUỐI'], rong_m=0.42, co_chu=0.1, cot=False, mau_go='#E8D8B0',
           mau_chu='#3A2A20')
bc.vai_mo('dua', (S[0] + 0.25, S[1] - 0.2, 0.89), 0.0, 1.0)
bc.vai_mo('dua', (S[0] + 0.45, S[1] - 0.05, 0.89), 1.0, 1.0, i=1)
bc.nua_dua('dua-nua-ban', (S[0] + 0.15, S[1] + 0.15, 0.89), 1.0)
bc.vai_mo('am-nhom', (S[0] + 0.85, S[1] + 0.15, 0.89), 0.6, 1.0)
pc.kenney('food-kit', 'fish', (S[0] + 0.7, S[1] - 0.3, 0.9), 0.3, 1.4)
pc.kenney('food-kit', 'banana', (S[0] + 1.05, S[1] - 0.3, 0.9), 1.0, 1.4)
pc.kenney('food-kit', 'pineapple', (S[0] - 1.1, S[1] + 0.3, 0.89), 0.0, 1.5)
bc.vai_mo('ca-kho', (S[0] - 0.45, S[1] + 0.5, 0.89), 0.0, 1.2)
gia = pc.bang_go('bang-gia', (S[0] + 0.25, S[1] - 0.72, 0.06), 0, ['1 KHÚC GỖ', '= 2 CAN NƯỚC'], rong_m=1.25, co_chu=0.15,
                 cot=False, mau_go='#6A4A2E', mau_chu='#FFF2D0', son='#24303A')
gia.rotation_euler.x = math.radians(-12)
pc.kenney('pirate-kit', 'crate', (S[0] - 1.9, S[1] - 0.2, 0), 0.4, 1.0)
pc.kenney('pirate-kit', 'barrel', (S[0] - 1.6, S[1] + 0.9, 0), 0.0, 1.0)
for k, (dx, dy) in enumerate(((1.6, -0.7), (1.9, -0.45), (1.75, -0.15))):
    bc.vai_mo('can-nuoc', (S[0] + dx, S[1] + dy, 0), 0.3 * k, 1.0, i=k)
for k in range(3):
    bc.vai_mo('go', (S[0] - 1.55 + k * 0.05, S[1] - 1.3 - k * 0.02, 0.15 * k), 0.5, 1.0, i=k)
NON_BAY = bc.vai_mo('non-la', (S[0] - 1.9, S[1] - 0.2, 0.75), 0.4, 1.0, i=7)  # blown off by the gust at 4.4 s
NON0 = NON_BAY.location.copy()
bc.vai_mo('day-thung', (2.25, -4.9, 0), 0.6, 1.1)
pc.kenney('survival-kit', 'bucket', (3.0, -3.9, 0), 0.3, 1.4)

# ---------------------------------------------------------------- the stalls down the bar (each with its painted board)
S2 = (-1.0, 12.5)
for k, (x, y, chu, mau) in enumerate(((S2[0], S2[1], 'NƯỚC NGỌT', '#8A4AC8'), (-2.8, 22, 'CÁ KHÔ', '#C8442A'),
                                      (1.8, 30, 'DỪA', '#3AA0A0'), (-2.6, 40, 'GỖ', '#8A5A3A'), (1.9, 52, 'MUỐI', '#8A4AC8'))):
    pc.hop(f'ban-x{k}', (2.0, 0.9, 0.08), (x, y, 0.85), m_go, 0.02)
    pc.hop(f'mai-x{k}', (2.3, 1.3, 0.04), (x, y, 2.45), pc.hoa_van('soc-doc', '#F2E4C4', mau, co=2.6), 0.01,
           rot=(math.radians(-10), 0, 0))
    for dx in (-1.0, 1.0):
        pc.tru(f'cot-x{k}{dx}', 0.045, 2.45, (x + dx, y - 0.45, 1.22), m_coc, seg=10)
    pc.bang_go(f'bang-x{k}', (x, y - 0.7, 1.6), 0, [chu], rong_m=1.0 + 0.1 * len(chu), co_chu=0.26, cot=False,
               mau_go='#7A4E2E', mau_chu='#FFE9B8', son='#2E2A3A')
for k in range(4):
    bc.vai_mo('can-nuoc', (S2[0] - 0.8 + k * 0.45, S2[1], 0.89), 0.2 * k, 0.9, i=10 + k)
CO = []  # pennants: (object, base z rotation, phase)
for ten, a_, b_, mau in (('co-cho', (S[0] + 1.25, S[1] - 0.6, 2.75), (3.6, 4.5, 1.6), None),
                         ('co-cho2', (S2[0] - 1.1, S2[1] - 0.5, 2.6), (3.6, 17.5, 1.6), ('#8A4AC8', '#F2E4FF', '#D85AA8', '#FFD23A'))):
    truoc = set(bpy.data.objects)
    kw = {'mau': mau} if mau else {}
    bc.day_co(ten, a_, b_, n=12 if ten == 'co-cho' else 10, vong=0.35, co=0.26, **kw)
    for o in set(bpy.data.objects) - truoc:
        if '-c' in o.name.split(ten)[-1]:
            CO.append((o, o.rotation_euler.z, rng.uniform(0, 6.3)))

# ---------------------------------------------------------------- far crowd (instanced, sways)
XA = []
for k in range(70):
    x, y = rng.uniform(-4.5, 3.2), 16 + 50 * rng.random() ** 1.3
    phe = 'nu' if rng.random() < 0.5 else 'nam'
    col = pc.dam_dong_mau(phe, rng.randrange(8), tu_the=rng.choice([None, None, 'cam-vat', 'chi-tay', 'ngoc-len']))
    e = pc.dat(col, (x, y, z_bar(x, y)), rng.uniform(-math.pi, math.pi))
    XA.append((e, e.rotation_euler.z, rng.uniform(0, 6.3)))
pc.toon_tat_ca()

# ================================================================ actors
DONG = []  # every animated character: dict with 'a' (nhan_vat dict) and 'fn' (t -> pose dict, root xy, heading)


def nguoi(phe, k, loc, huong, bieu='smile'):
    """An animated crowd member (real objects, lod 1, patterned like the instanced crowd)."""
    look = nv.dam_dong_look(phe, k)
    kieu, c1, c2 = (pc.AO_NU if phe == 'nu' else pc.AO_NAM)[k % 8]
    look.update(ao=c1, da=pc.DA[(k * 5) % 6], toc=pc.TOC[k % 5], quan=['#2A3A66', '#3A2A5A', '#2A2A2A', '#4A3A6A'][k % 4],
                giay=['#F6F0E6', '#4A3428', '#E0D8F0'][k % 3], vien='#FFF4DC')
    a = nv.tao(f'n{phe}{k}-{len(DONG)}', loc, huong, look=look, lod=1, mat_png=pc._mat('stranger', bieu))
    if kieu != 'tron':
        m = pc.hoa_van(kieu, c1, c2, None, 7.0)
        for o in a['parts']:
            if '.than' in o.name:
                o.data.materials.clear()
                o.data.materials.append(m)
    for o in a['col'].objects:
        pc.toon_hoa(o.active_material) if o.type == 'MESH' else None
    return a


def buoc(t, A=20.0, T=1.05, pha=0.0):
    """Walk cycle joints at time t: legs swing ±A, the swinging knee bends, arms counter-swing a little, hips bob."""
    w = 2 * math.pi * (t / T) + pha
    s = math.sin(w)
    p = {'dui.L': (-A * s, 0, 0), 'dui.R': (A * s, 0, 0),
         'goi.L': (28 * max(0.0, math.cos(w)), 0, 0), 'goi.R': (28 * max(0.0, -math.cos(w)), 0, 0),
         '_ha': 0.022 * abs(math.cos(w))}
    return p, s


def tron_tu_the(*ds):
    r = {}
    for d in ds:
        for k, v in d.items():
            if k == '_ha':
                r[k] = r.get(k, 0.0) + v
            else:
                r[k] = tuple(a + b for a, b in zip(r.get(k, (0, 0, 0)), v))
    return r


def tron2(p0, p1, u):
    ks = set(p0) | set(p1)
    r = {}
    for k in ks:
        if k == '_ha':
            r[k] = p0.get(k, 0.0) + (p1.get(k, 0.0) - p0.get(k, 0.0)) * u
        else:
            a, b = p0.get(k, (0, 0, 0)), p1.get(k, (0, 0, 0))
            r[k] = tuple(x + (y - x) * u for x, y in zip(a, b))
    return r


TT = nv.TU_THE

# ---- you: walk toward us with two cans, stop and look up, hurry for the stall
P0, P1, P2 = Vector((2.15, 2.6)), Vector((1.42, -2.35)), Vector((-0.2, -2.42))
ban = pc.vai_chinh('ban', (P0.x, P0.y, 0), huong=-8, bieu='smile')
CAN = []
for s_, tay in ((1, 'tay.L'), (-1, 'tay.R')):
    can = dao_cu.can_nuoc(f'can-ban{s_}')
    can.parent = ban['j'][tay]
    can.location = (0, 0, -0.24)
    can.rotation_euler = (0, 0, math.radians(90))
    CAN.append(can)


def _di_ban(t):
    """How much you are walking (0..1): the long walk toward us, then the short hurry for the stall."""
    return ramp(t, 0.0, 0.2) * (1 - ramp(t, 5.95, 6.25)) + ramp(t, 8.55, 8.75) * (1 - ramp(t, 9.6, 9.85))


_QUANG = {}


def _quang(t):
    """Distance walked by time t: the integral of stride speed, so the feet never slide (speed follows the legs)."""
    k = round(t * 240)
    if k in _QUANG:
        return _QUANG[k]
    s, dt = 0.0, 1 / 240
    for i in range(k):
        tau = i * dt
        s += _di_ban(tau) * (0.81 if tau < 7 else 1.2) * dt
    _QUANG[k] = s
    return s


L1 = (P1 - P0).length


def ban_xy(t):
    s = _quang(t)
    if s <= L1:
        return P0.lerp(P1, s / L1)
    return P1.lerp(P2, min(1.0, (s - L1) / (P2 - P1).length))


def ban_fn(t):
    di = _di_ban(t)
    T, A = (1.05, 20.0) if t < 7 else (0.7, 20.0)  # hurrying: quicker steps, the body leans in
    leg, s = buoc(t, A * di, T)
    tay = {'vai.L': (6 * s * di, -8, 0), 'vai.R': (-6 * s * di, 8, 0), 'khuyu.L': (-10, 0, 0), 'khuyu.R': (-10, 0, 0)}
    nhin_len = ramp(t, 4.5, 5.1) * (1 - ramp(t, 5.4, 5.9)) * 0.6 + ramp(t, 6.1, 6.6) * (1 - ramp(t, 8.3, 8.7))
    giat = ramp(t, 7.3, 7.42) * (1 - ramp(t, 7.9, 8.4))  # flinch at the lightning: shoulders up, cans lifted
    than = {'dau': (24 * nhin_len - 4 * giat, 0, 6 * math.sin(t * 0.9) * (1 - nhin_len)), 'lung': (5 * nhin_len, 0, 0),
            'vai.L': (-14 * giat, 0, 0), 'vai.R': (-14 * giat, 0, 0), 'khuyu.L': (-30 * giat, 0, 0), 'khuyu.R': (-30 * giat, 0, 0)}
    lean = {'lung': (-8 * ramp(t, 8.5, 8.8) * (1 - ramp(t, 9.6, 9.9)), 0, 0)}
    tho = {'lung': (1.2 * math.sin(t * 2 * math.pi / 3.2), 0, 0)}
    p = tron_tu_the(leg, tay, than, lean, tho)
    huong = math.radians(-8.4 + (-88 + 8.4) * ramp(t, 8.3, 8.9))
    mat = 'smile' if t < 4.6 else 'worried' if t < 7.32 else 'shock' if t < 8.35 else 'determined'
    nham = any(c <= t < c + 0.1 for c in (1.7, 3.9, 9.3))
    return p, ban_xy(t), huong, mat, nham


DONG.append({'a': ban, 'fn': ban_fn, 'ai': 'you'})


def cu_chi(base, khoa):
    """A pose track from (time, pose dict) keys, eased between keys; base = a TU_THE name for the rest pose."""
    def f(t):
        p = dict(TT[base]) if isinstance(base, str) else dict(base)
        ks = sorted(khoa, key=lambda k: k[0])
        cur = p
        for (t0, pk), nxt in zip(ks, ks[1:] + [(1e9, None)]):
            if t < t0:
                break
            u = ramp(t, t0, t0 + 0.35)
            cur = tron2(cur, pk, u)
        return cur
    return f


def nhan_vat_nen(a, track, loop=None, sway=0.0, huong_fn=None, mat=None):
    j0 = a['j']['root'].location.copy()
    h0 = a['j']['root'].rotation_euler.z

    def fn(t):
        p = track(t)
        if loop:
            for khop, truc, bien, ck, t0, t1 in loop:
                if t0 <= t <= t1:
                    v = bien * math.sin(2 * math.pi * t / ck) * ramp(t, t0, t0 + 0.2) * (1 - ramp(t, t1 - 0.2, t1))
                    e = list(p.get(khop, (0, 0, 0)))
                    e[truc] += v
                    p[khop] = tuple(e)
        if sway:
            p = tron_tu_the(p, {'lung': (0, 0, sway * math.sin(t * 1.3 + j0.x))})
        h = h0 + (huong_fn(t) if huong_fn else 0.0)
        return p, j0.xy, h, mat(t) if mat else None, False
    return fn


NHIN = {'dau': (26, 0, 0), 'lung': (5, 0, 0)}  # looking up at the sky

# the cook at the main stall: arranging goods, hands a coconut across at 3.4 s, covers the salt with a leaf at 7.9 s
bep = pc.vai_chinh('anh-bep', (S[0] + 0.95, S[1] + 0.85, 0), huong=10, bieu='smile', tu_the='cam-vat')
DONG.append({'a': bep, 'ai': 'seller', 'fn': nhan_vat_nen(bep, cu_chi('cam-vat', [
    (3.4, dict(TT['dua-tay'])), (4.6, dict(TT['cam-vat'])), (6.2, tron_tu_the(TT['cam-vat'], NHIN)),
    (7.9, dict(TT['cui'])), (9.2, dict(TT['cam-vat']))]),
    loop=[('khuyu.L', 2, 12, 0.7, 0.0, 3.2), ('khuyu.R', 2, -10, 0.9, 0.3, 3.2)],
    mat=lambda t: 'smile' if t < 6.1 else 'worried')})
# a customer at the stall front, back to us, reaching for the coconut
kh = nguoi('nam', 2, (S[0] + 1.75, S[1] - 0.45, 0), -100, 'smile')
DONG.append({'a': kh, 'fn': nhan_vat_nen(kh, cu_chi('dung', [(3.3, dict(TT['dua-tay'])), (4.7, dict(TT['cam-vat'])),
                                                             (6.0, tron_tu_the(TT['cam-vat'], NHIN))]), sway=2)})
# her: hands a salt bag to a man at 1.0 s, looks up at 5.6 s
co = pc.vai_chinh('co-ay', (-0.3, 4.6, 0), huong=-35, bieu='smile', tu_the='cam-vat')
DONG.append({'a': co, 'ai': 'classmate', 'fn': nhan_vat_nen(co, cu_chi('cam-vat', [
    (1.0, dict(TT['dua-tay'])), (2.4, dict(TT['dung'])), (5.6, tron_tu_the(TT['dung'], NHIN))]),
    huong_fn=lambda t: math.radians(-40) * ramp(t, 0.8, 1.3) * (1 - ramp(t, 2.3, 2.8)),
    mat=lambda t: 'smile' if t < 5.5 else 'worried')})
anh = nguoi('nam', 5, (0.45, 5.4, 0), 150, 'smile')
DONG.append({'a': anh, 'fn': nhan_vat_nen(anh, cu_chi('dung', [(1.1, dict(TT['dua-tay'])), (2.6, dict(TT['cam-vat'])),
                                                               (5.8, tron_tu_the(TT['cam-vat'], NHIN))]))})
# the head of the women's island: turns to the sky and points at 2.0 s, whistles at 6.4 s
truong = pc.vai_chinh('chi-truong', (1.0, 6.8, 0), huong=-20, bieu='smile', tu_the='dung')
DONG.append({'a': truong, 'ai': 'mom', 'fn': nhan_vat_nen(truong, cu_chi('dung', [
    (2.0, tron_tu_the(TT['chi-tay'], {'dau': (16, 0, 0)})), (2.0, {'vai.R': (-150, 10, 0), 'khuyu.R': (-10, 0, 0), 'dau': (20, 0, 0)}),
    (4.0, dict(TT['dung'])), (6.4, {'vai.R': (-60, 8, 0), 'khuyu.R': (-120, 0, 0), 'dau': (4, 0, 0)}),
    (8.0, dict(TT['chi-tay']))]),
    huong_fn=lambda t: math.radians(50) * ramp(t, 1.8, 2.4) * (1 - ramp(t, 3.8, 4.4)),
    mat=lambda t: 'smile' if t < 1.9 else 'determined' if t < 6.3 else 'shock')})
# the builder: hammering a stake (forearm loop), looks up at 6.0 s
tho = pc.vai_chinh('chi-tho', (-3.4, 7.5, 0), huong=30, bieu='smile', tu_the='cam-vat')
DONG.append({'a': tho, 'ai': 'coach', 'fn': nhan_vat_nen(tho, cu_chi('cam-vat', [(6.0, tron_tu_the(TT['dung'], NHIN))]),
                                                        loop=[('vai.R', 0, 35, 0.55, 0.0, 5.7)],
                                                        mat=lambda t: 'smile' if t < 6.0 else 'worried')})
# mid-ground people: talking (arm loops), looking up one after another from 5.3 s
for k, (x, y, h, phe) in enumerate(((-2.2, 9.6, 30, 'nu'), (2.4, 10.5, -40, 'nam'), (-0.6, 14.8, 160, 'nu'),
                                     (1.6, 16.0, 200, 'nam'), (-3.0, 17.5, 60, 'nu'), (2.8, 13.2, -80, 'nu'))):
    a = nguoi(phe, k + 1, (x, y, z_bar(x, y)), h, ['laugh', 'smile', 'smile', 'laugh', 'smile', 'tender'][k])
    t_len = 5.3 + 0.35 * k
    DONG.append({'a': a, 'fn': nhan_vat_nen(a, cu_chi(['chi-tay', 'cam-vat', 'dung', 'chi-tay', 'cam-vat', 'dung'][k],
                                                      [(t_len, tron_tu_the(TT['dung'], NHIN))]),
                                            loop=[('khuyu.R', 0, 22, 0.8 + 0.1 * k, 0.2 * k, t_len - 0.1)], sway=2)})
# two walkers crossing the mid-ground with goods (one carries a log)
DI_QUA = []
for k, (x0, x1, y, phe, tt0) in enumerate(((-4.2, 3.4, 8.6, 'nam', 0.0), (3.6, -3.8, 11.2, 'nu', 1.2))):
    a = nguoi(phe, 6 + k, (x0, y, 0), 90 if x1 > x0 else -90, 'smile')
    DI_QUA.append((a, x0, x1, y, tt0))
    if k == 0:
        g = dao_cu.go('go-vac')
        g.parent = a['j']['lung']
        g.location = (0.0, 0.0, 0.55)
        g.rotation_euler = (0, 0, math.radians(90))
        for o in g.children:
            pc.toon_hoa(o.active_material)

    def di_fn(t, a=a, x0=x0, x1=x1, y=y, tt0=tt0, k=k):
        tt = max(0.0, t - tt0)
        v = 0.8 if k == 0 else 0.9
        x = x0 + math.copysign(min(abs(x1 - x0), v * tt), x1 - x0)
        dang = abs(x - x1) > 0.01 and t >= tt0
        leg, s = buoc(t, 20.0 if dang else 0.0, 1.0, pha=k)
        arm = {'vai.L': (-150, -10, 0), 'vai.R': (-150, 10, 0), 'khuyu.L': (-70, 0, 0), 'khuyu.R': (-70, 0, 0)} if k == 0 else \
            {'vai.L': (14 * s, -6, 0), 'vai.R': (-14 * s, 6, 0)}
        return tron_tu_the(leg, arm), Vector((x, y)), a['j']['root'].rotation_euler.z, None, False
    DONG.append({'a': a, 'fn': di_fn})

# the rooster dashing across the foreground at 2.6–4.1 s
GA = dao_cu.ga('ga-chay')
GA.scale = (1.15, 1.15, 1.15)
for o in GA.children:
    for ms in o.material_slots:
        pc.toon_hoa(ms.material)
pc.toon_tat_ca()

# rain (hidden until 9.0 s): streaks that fall, and splash rings on the sand
MUA = []
m_mua = pc.toon_mo('#C8C8E8', 0.55, 'giot')
for k in range(140):
    o = pc.hop(f'giot{k}', (0.012, 0.012, 0.32), (0, 0, -50), m_mua, 0)
    o.visible_shadow = False
    MUA.append((o, Vector((rng.uniform(-3.5, 4.5), rng.uniform(-4.5, 14), rng.uniform(0, 6))), rng.uniform(0, 1)))
VONG = []
for k in range(40):
    v = pc.tru(f'vong-n{k}', 0.06, 0.004, (0, 0, -50), pc.toon_mo('#F0ECFF', 0.6, 'vong-nuoc'), seg=16)
    v.visible_shadow = False
    VONG.append((v, Vector((rng.uniform(-3.0, 4.0), rng.uniform(-4.2, 8), 0.02)), rng.uniform(9.05, 9.9)))

# ================================================================ camera and light
CAM0, CAM1 = Vector((3.4, -9.6, 1.55)), Vector((0.55, -5.7, 1.15))
AIM0, AIM1 = Vector((-1.6, 12, 2.0)), Vector((-1.0, 12, 1.95))
cam = chung.may(tuple(CAM0), tuple(AIM0), lens=30, fstop=2.2, focus=(2.15, 2.6, 1.5))
sun = chung.den('SUN', (0, 0, 40), '#FFD49A', 3.2, size=3, nhin=(30, 40, 0))
fill = chung.den('AREA', (8, -6, 4), '#8A7AE0', 120, size=8, nhin=(1, -2, 1.2), bong=False)
bg = troi.node_tree.nodes['Background']

pc.hau_ky(sc, ten_vai=['ban', 'co-ay', 'chi-truong', 'chi-tho', 'anh-bep'], vien_mau='#FFF0C8', vien_px=5, vien_manh=0.45,
          bloom=0.35, nguong=1.3, toi_goc=0.3)


# ================================================================ per-frame state
def dat_khung(f):
    t = (f - 1) / FPS
    w = gio(t)
    # camera: a slow push in and truck left, easing, aim drifting to keep you right of centre
    u = em(t / 10.0) * 0.6 + 0.4 * (t / 10.0)  # already moving on the first frame
    p = CAM0.lerp(CAM1, u)
    p += Vector((0.02 * math.sin(t * 1.3), 0.0, 0.018 * math.sin(t * 1.7 + 1)))  # a breath of handheld
    aim = AIM0.lerp(AIM1, u)
    cam.location = p
    cam.rotation_euler = (aim - p).to_track_quat('-Z', 'Y').to_euler()
    bxy = ban_xy(t)
    cam.data.dof.focus_distance = (Vector((bxy.x, bxy.y, 1.5)) - p).length
    # light: the cloud shadow sweeps in from 4.8 s, lightning at 7.3 s
    toi = ramp(t, 4.8, 6.8)
    chop = max(0.0, 1 - abs(t - 7.36) / 0.06) + 0.6 * max(0.0, 1 - abs(t - 7.55) / 0.05)
    sun.data.energy = 3.2 - 1.8 * toi + 1.5 * chop
    sun.data.color = tuple(a + (b - a) * toi for a, b in zip((1.0, 0.83, 0.6), (0.8, 0.78, 0.95)))
    bg.inputs['Strength'].default_value = 0.9 - 0.35 * toi + 0.9 * chop
    for i, o in enumerate(CHOP):
        o.active_material.node_tree.nodes['Emission'].inputs['Strength'].default_value = 25.0 * chop * (1 if i != 1 else 0.6)
    # clouds drift left and the bank closes in
    for o, b, v in MAY:
        o.location = (max(b.x - 0.55 * v * t * (1 + 1.2 * ramp(t, 3.8, 6)), min(b.x, 2.0)), b.y - 1.2 * t, b.z)
    # wind: pennants, valance, palm fronds, far crowd sway
    for o, rz, ph in CO:
        o.rotation_euler = (math.radians((8 + 45 * w) * math.sin(t * (5 + 6 * w) + ph)), 0, rz)
    for k, o in enumerate(DIEM):
        o.rotation_euler.x = math.radians((3 + 22 * w) * math.sin(t * (6 + 5 * w) + k * 0.7))
    for o, r0, ph in LA_DUA:
        o.rotation_euler = (r0.x + math.radians((2 + 7 * w) * math.sin(t * (2.2 + 2 * w) + ph)), r0.y, r0.z)
    for e, rz, ph in XA:
        e.rotation_euler.z = rz + 0.08 * math.sin(t * 1.4 + ph)
    # the leaf hat lifts off the crate at 4.4 s and tumbles away to the right
    uh = ramp(t, 4.4, 6.0)
    if t > 4.4:
        tt = t - 4.4
        te = min(tt, 1.6) + 0.35 * max(0.0, tt - 1.6)  # it slows once it lands and skids
        bay = math.sin(min(tt, 1.6) / 1.6 * math.pi)
        NON_BAY.location = (NON0.x + 2.2 * te, NON0.y + 1.2 * te, max(0.0, NON0.z * (1 - min(tt, 1.6) / 1.6) + 1.4 * bay))
        NON_BAY.rotation_euler = (2.2 * min(tt, 1.6), 1.0 * min(tt, 1.6), 0.4 + 3.0 * te)
    del uh
    # the rooster runs across the foreground
    ug = (t - 2.6) / 1.5
    if 0 <= ug <= 1:
        GA.location = (-0.9 + 3.9 * ug, -3.7 + 0.4 * ug, 0.06 * abs(math.sin(ug * 22)))
        GA.rotation_euler = (0, 0, math.radians(-90))
    else:
        GA.location = (-0.9, -3.7, -5) if ug < 0 else (3.0, -3.3, -5)
    # rain from 9.0 s
    for o, b, ph in MUA:
        if t < 9.0 + ph * 0.5:
            o.location.z = -50
            continue
        z = (b.z - 9.0 * (t - 9.0 + ph)) % 6.5
        o.location = (b.x + 0.25 * (6 - z) * 0.1, b.y, z)
        o.rotation_euler.y = math.radians(8)
    for v, b, t0 in VONG:
        if t0 <= t < t0 + 0.35:
            k = (t - t0) / 0.35
            v.location = (b.x, b.y, z_bar(b.x, b.y) + 0.02)
            v.scale = (0.4 + 2.2 * k, 0.4 + 2.2 * k, 1)
        else:
            v.location.z = -50
    # actors
    for d in DONG:
        pose, xy, huong, mat, nham = d['fn'](t)
        a = d['a']
        z = z_bar(xy.x, xy.y)
        a['j']['root'].location = (xy.x, xy.y, z)
        a['j']['root']['_rz'] = huong
        a['j']['root']['_z'] = z
        nv.tu_the(a, pose)
        if mat and 'ai' in d:
            png = pc._mat(d['ai'], mat)
            if nham:
                q = png.with_name(png.stem + '-chop.png')
                png = q if q.exists() else png
            nv.bieu_cam(a, mat, png)


def render_khung(f, path):
    sc.frame_set(f)
    dat_khung(f)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if TINH is not None:
    render_khung(round(TINH * FPS) + 1, OUT)
else:
    OUT.mkdir(parents=True, exist_ok=True)
    for f in range(F0, F1 + 1, STEP):
        p = OUT / f'f{f:04d}.png'
        if p.exists():
            continue
        render_khung(f, p)

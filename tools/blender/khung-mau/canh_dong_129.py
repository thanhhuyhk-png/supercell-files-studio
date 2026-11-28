"""Moving shot, 10 s, scene #129 of "Sinh tồn 365": "Tháng thứ mười, chợ đang họp thì mây đen ập tới rất nhanh."
Version 2: cut like the benchmark, seven shots of 1.2–1.7 s (wide market, medium walk, close on the leaf hat, medium
looking up, close face to the sky, close face at the lightning, wide in the first rain), whip pans and cuts on action.
Walks lock the standing foot to the sand (distance comes from the stride, the hips sit on the lower foot); the rooster
steps on two hinged legs; every transform is keyed so Eevee can blur motion; each shot has its own camera.

    blender -b --factory-startup --python-exit-code 1 -P canh_dong_129.py -- <out_dir> [samples] [res%] [step] [f0] [f1]
        [--chi f,f,...]       only these frames
    ... -- <out.png> [samples] [res%] --tinh <t>     one still at time t
    ... -- <out.json> 8 25 --kiem-chan              foot-slide check, no render
writes <out_dir>/f0001.png ... (frames 1..300) and shots.txt; existing frames are skipped, so a run can resume.
The comic overlay at the lightning ("ẦM!") is added afterwards by phu_chu.py (dung_video.sh does both).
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
args = [a for a in args if a not in ('--kiem-chan', '--do-may')]
CHI = [int(x) for x in args[args.index('--chi') + 1].split(',')] if '--chi' in args else None  # only these frames
args = [a for i, a in enumerate(args) if a not in ('--tinh', '--chi') and (i == 0 or args[i - 1] not in ('--tinh', '--chi'))]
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
khan.location = (3.6, 4.6, z_bar(3.6, 4.5) + 0.98)  # on the second post: out of the way of the lens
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
pc.kenney('pirate-kit', 'barrel', (S[0] - 2.4, S[1] + 1.6, 0), 0.0, 1.0)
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


LEG = {}  # leg length (hip to ankle) per character, for walk cycles whose stance foot stays on the ground


def _leg(a):
    return 0.40 * a['H'] - 0.075


def buoc(t, A, T, L, pha=0.0, goi=40.0):
    """Walk cycle at time t for a leg of length L: hips swing ±A, the swinging knee folds up to `goi` degrees, the stance
    knee stays a little bent, the hips drop exactly as much as the stance leg is shorter (so that foot touches the sand),
    the body shifts its weight from side to side. Returns (pose, s) with s = sin(phase): s > 0 left leg forward."""
    w = 2 * math.pi * (t / T) + pha
    s, c = math.sin(w), math.cos(w)
    knee_L = 8 + goi * max(0.0, c) ** 1.5 if A else 0.0  # left leg swings forward while c > 0
    knee_R = 8 + goi * max(0.0, -c) ** 1.5 if A else 0.0
    th_L, th_R = math.radians(-A * s), math.radians(A * s)
    l1 = l2 = L / 2
    # the hips sit so that the lower foot just touches the sand (the max of both legs' heights: continuous at the switch)
    cao = max(l1 * math.cos(th_L) + l2 * math.cos(th_L + math.radians(knee_L)),
              l1 * math.cos(th_R) + l2 * math.cos(th_R + math.radians(knee_R)))
    p = {'dui.L': (-A * s, 0, 0), 'dui.R': (A * s, 0, 0), 'goi.L': (knee_L, 0, 0), 'goi.R': (knee_R, 0, 0),
         '_ha': L - cao, 'lung': (0, 3.0 * s * (A > 0), 0), 'dau': (0, -2.0 * s * (A > 0), 0)}
    return p, s


def chan_truoc(t, A, T, L, goi=40.0, pha=0.0):
    """Forward offset (m, along the facing) of the left and right ankle from the hip at time t, with the same angles as
    buoc(); and which foot stands (True = left)."""
    w = 2 * math.pi * (t / T) + pha
    s, c = math.sin(w), math.cos(w)
    kL = 8 + goi * max(0.0, c) ** 1.5 if A else 0.0
    kR = 8 + goi * max(0.0, -c) ** 1.5 if A else 0.0
    out, cao = [], []
    for phi, k in ((math.radians(-A * s), math.radians(kL)), (math.radians(A * s), math.radians(kR))):
        out.append(-(L / 2) * (math.sin(phi) + math.sin(phi + k)))
        cao.append(math.cos(phi) + math.cos(phi + k))
    return out[0], out[1], c < 0  # the left foot stands while the left leg sweeps back


def tich_phan_buoc(A_fn, T_fn, L, goi=40.0, t0=0.0, dt=1 / 240, tmax=10.05):
    """Distance travelled when the stance foot is locked to the ground: each step the body moves exactly as far as the
    standing ankle swings back under the hip. Returns a lookup t -> metres (no foot slide by construction)."""
    n = int(tmax / dt) + 1
    s = [0.0] * n
    for k in range(1, n):
        t, tp = k * dt, (k - 1) * dt
        A, Ap = A_fn(t), A_fn(tp)
        if A == 0 and Ap == 0:
            s[k] = s[k - 1]
            continue
        fl, fr, trai = chan_truoc(t - t0, A, T_fn(t), L, goi)
        pl, pr, _ = chan_truoc(tp - t0, Ap, T_fn(t), L, goi)
        s[k] = s[k - 1] - ((fl - pl) if trai else (fr - pr))

    def tra(t):
        x = max(0.0, min(tmax - dt, t)) / dt
        i = int(x)
        return s[i] + (s[i + 1] - s[i]) * (x - i)
    return tra


def toc_do(A, T, L):
    """Ground speed that matches the stride: two steps of 2 L sin A per cycle."""
    return 4 * L * math.sin(math.radians(A)) / T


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


def lich_chop(seed, t0=0.3):
    r = random.Random(seed)
    t, ra = t0 + r.uniform(0, 1.2), []
    while t < 10:
        ra.append(t)
        t += r.uniform(1.8, 3.6)
    return ra


TT = nv.TU_THE

# ---- you: walk toward us with two heavy cans, stop and look up, jolt back at the lightning, hurry for the stall
P0, P1, P2 = Vector((2.15, 2.6)), Vector((1.42, -2.35)), Vector((-0.2, -2.6))
ban = pc.vai_chinh('ban', (P0.x, P0.y, 0), huong=-8, bieu='smile')
L_BAN = _leg(ban)
CAN = []
for s_, tay in ((1, 'tay.L'), (-1, 'tay.R')):
    can = dao_cu.can_nuoc(f'can-ban{s_}')
    can.parent = ban['j'][tay]
    can.location = (0, 0, -0.24)
    can.rotation_euler = (0, 0, math.radians(90))
    CAN.append(can)
A_DI, T_DI = 22.0, 1.0
A_CHAY, T_CHAY = 24.0, 0.66
V_DI, V_CHAY = toc_do(A_DI, T_DI, L_BAN), toc_do(A_CHAY, T_CHAY, L_BAN)


def _di_ban(t):
    """How much you are walking (0..1): the long walk toward us, then the hurry for the stall."""
    return ramp(t, 0.0, 0.15) * (1 - ramp(t, 5.75, 6.1)) + ramp(t, 8.55, 8.7) * (1 - ramp(t, 9.7, 9.95))


_quang = tich_phan_buoc(lambda t: (A_DI if t < 7 else A_CHAY) * _di_ban(t), lambda t: T_DI if t < 7 else T_CHAY,
                        L_BAN, goi=42.0)


D0 = (P1 - P0).normalized()
S_DUNG = _quang(6.2)  # where the walk stops: P1 is placed there, so the walk never runs on past it
P1 = P0 + D0 * S_DUNG
HUONG_DI = math.atan2(D0.x, -D0.y)
LUI = Vector((-math.sin(HUONG_DI), math.cos(HUONG_DI))) * 0.22  # the jolt back at the lightning, away from the facing
A_LUI = P1 + LUI
D2 = (P2 - A_LUI).normalized()
P2 = A_LUI + D2 * (_quang(10.0) - _quang(8.5))  # the hurry ends where its strides end
HUONG_CHAY = math.atan2(D2.x, -D2.y)


def ban_xy(t):
    s = _quang(t)
    if t < 8.5:
        return P0 + D0 * min(s, S_DUNG) + LUI * ramp(t, 7.3, 7.45)
    return A_LUI + D2 * (s - _quang(8.5))


def ban_fn(t):
    di = _di_ban(t)
    A, T = (A_DI, T_DI) if t < 7 else (A_CHAY, T_CHAY)
    leg, s = buoc(t, A * di, T, L_BAN, goi=42.0)
    # heavy cans: arms held a little out, swinging against the legs, the body bent forward under the weight
    tay = {'vai.L': (12 * s * di, -12, 0), 'vai.R': (-12 * s * di, 12, 0), 'khuyu.L': (-6, 0, 0), 'khuyu.R': (-6, 0, 0),
           'lung': (-5, 0, 0), 'co': (-7, 0, 0)}
    nhin_len = ramp(t, 4.6, 5.1) * (1 - ramp(t, 5.4, 5.8)) * 0.55 + ramp(t, 5.9, 6.4) * (1 - ramp(t, 8.3, 8.7))
    # the jolt: the whole body snaps back and crouches, arms fly up with the cans, then settles (7.3–8.4 s)
    g = ramp(t, 7.3, 7.42) * (1 - ramp(t, 7.95, 8.45))
    nhay = math.sin(math.pi * ramp(t, 7.3, 7.45)) * 0.06  # a little hop back
    giat = {'lung': (20 * g, 0, 0), 'dau': (8 * g, 0, 0), 'vai.L': (-48 * g, -10 * g, 0), 'vai.R': (-48 * g, 10 * g, 0),
            'khuyu.L': (-55 * g, 0, 0), 'khuyu.R': (-55 * g, 0, 0), 'dui.L': (-20 * g, 0, 0), 'dui.R': (-20 * g, 0, 0),
            'goi.L': (36 * g, 0, 0), 'goi.R': (36 * g, 0, 0), '_ha': 0.07 * g - nhay}
    than = {'dau': (26 * nhin_len, 0, 6 * math.sin(t * 0.9) * (1 - nhin_len)), 'lung': (6 * nhin_len, 0, 0)}
    lean = {'lung': (-10 * ramp(t, 8.5, 8.75) * (1 - ramp(t, 9.7, 9.95)), 0, 0)}
    tho = {'lung': (1.2 * math.sin(t * 2 * math.pi / 3.2), 0, 0)}
    p = tron_tu_the(leg, tay, than, giat, lean, tho)
    huong = HUONG_DI + (HUONG_CHAY - HUONG_DI) * ramp(t, 8.3, 8.75)
    mat = 'smile' if t < 4.6 else 'worried' if t < 7.3 else 'shock' if t < 8.35 else 'determined'
    nham = any(c <= t < c + 0.1 for c in (1.4, 3.75, 9.35))
    return p, ban_xy(t), huong, mat, nham


DONG.append({'a': ban, 'fn': ban_fn, 'ai': 'you'})


def cu_chi(base, khoa):
    """A pose track from (time, pose dict) keys, eased between keys; base = a TU_THE name for the rest pose."""
    def f(t):
        cur = dict(TT[base]) if isinstance(base, str) else dict(base)
        for t0, pk in sorted(khoa, key=lambda k: k[0]):
            if t < t0:
                break
            cur = tron2(cur, pk, ramp(t, t0, t0 + 0.3))
        return cur
    return f


def nhan_vat_nen(a, track, loop=None, sway=0.0, huong_fn=None, mat=None, seed=0):
    j0 = a['j']['root'].location.copy()
    h0 = a['j']['root'].rotation_euler.z
    chop = lich_chop(seed)

    def fn(t):
        p = track(t)
        for khop, truc, bien, ck, t0, t1 in loop or []:
            if t0 <= t <= t1:
                v = bien * math.sin(2 * math.pi * t / ck) * ramp(t, t0, t0 + 0.2) * (1 - ramp(t, t1 - 0.2, t1))
                e = list(p.get(khop, (0, 0, 0)))
                e[truc] += v
                p[khop] = tuple(e)
        if sway:
            p = tron_tu_the(p, {'lung': (0, 0, sway * math.sin(t * 1.3 + j0.x))})
        h = h0 + (huong_fn(t) if huong_fn else 0.0)
        return p, j0.xy, h, mat(t) if mat else None, any(c <= t < c + 0.1 for c in chop)
    return fn


NHIN = {'dau': (28, 0, 0), 'lung': (7, 0, 0)}  # looking up at the sky
CHI_TROI = {'vai.R': (-165, 12, 0), 'khuyu.R': (-8, 0, 0), 'dau': (28, 0, 0), 'lung': (8, 0, 0)}  # pointing at it

# the cook at the main stall: arranging goods, hands a coconut across at 3.4 s, covers the salt at 7.9 s
bep = pc.vai_chinh('anh-bep', (S[0] + 0.95, S[1] + 0.85, 0), huong=10, bieu='smile', tu_the='cam-vat')
DONG.append({'a': bep, 'ai': 'seller', 'fn': nhan_vat_nen(bep, cu_chi('cam-vat', [
    (3.4, dict(TT['dua-tay'])), (4.6, dict(TT['cam-vat'])), (6.2, tron_tu_the(TT['cam-vat'], NHIN)),
    (7.9, dict(TT['cui'])), (9.2, dict(TT['cam-vat']))]),
    loop=[('khuyu.L', 2, 20, 0.7, 0.0, 3.2), ('khuyu.R', 2, -18, 0.9, 0.3, 3.2)],
    mat=lambda t: 'smile' if t < 3.0 else 'laugh' if t < 4.6 else 'smile' if t < 6.1 else 'worried', seed=11)})
# a customer at the stall front, reaching for the coconut
kh = nguoi('nam', 2, (S[0] + 1.75, S[1] - 0.45, 0), -100, 'smile')
DONG.append({'a': kh, 'ai': 'stranger', 'fn': nhan_vat_nen(kh, cu_chi('dung', [
    (3.3, dict(TT['dua-tay'])), (4.7, dict(TT['cam-vat'])), (6.0, tron_tu_the(TT['dung'], CHI_TROI))]), sway=2,
    mat=lambda t: 'smile' if t < 3.2 else 'laugh' if t < 5.9 else 'shock', seed=12)})
# her: hands a salt bag to a man at 1.0 s, looks up at 5.6 s
co = pc.vai_chinh('co-ay', (-0.3, 4.6, 0), huong=-35, bieu='smile', tu_the='cam-vat')
DONG.append({'a': co, 'ai': 'classmate', 'fn': nhan_vat_nen(co, cu_chi('cam-vat', [
    (1.0, dict(TT['dua-tay'])), (2.4, dict(TT['dung'])), (5.6, tron_tu_the(TT['dung'], NHIN))]),
    huong_fn=lambda t: math.radians(-40) * ramp(t, 0.8, 1.3) * (1 - ramp(t, 2.3, 2.8)),
    mat=lambda t: 'smile' if t < 1.0 else 'laugh' if t < 2.6 else 'smile' if t < 5.5 else 'worried', seed=13)})
anh = nguoi('nam', 5, (0.45, 5.4, 0), 150, 'smile')
DONG.append({'a': anh, 'ai': 'stranger', 'fn': nhan_vat_nen(anh, cu_chi('dung', [
    (1.1, dict(TT['dua-tay'])), (2.6, dict(TT['cam-vat'])), (5.8, tron_tu_the(TT['dung'], CHI_TROI))]),
    mat=lambda t: 'smile' if t < 1.2 else 'laugh' if t < 5.7 else 'shock', seed=14)})
# the head of the women's island: turns and points at the sky at 2.0 s, whistles at 6.4 s
truong = pc.vai_chinh('chi-truong', (1.0, 6.8, 0), huong=-20, bieu='smile', tu_the='dung')
DONG.append({'a': truong, 'ai': 'mom', 'fn': nhan_vat_nen(truong, cu_chi('dung', [
    (2.0, tron_tu_the(TT['dung'], CHI_TROI)), (4.0, dict(TT['dung'])),
    (6.4, {'vai.R': (-60, 8, 0), 'khuyu.R': (-120, 0, 0), 'dau': (4, 0, 0)}), (8.0, tron_tu_the(TT['dung'], CHI_TROI))]),
    huong_fn=lambda t: math.radians(50) * ramp(t, 1.8, 2.4) * (1 - ramp(t, 3.8, 4.4)),
    mat=lambda t: 'smile' if t < 1.9 else 'determined' if t < 6.3 else 'shock', seed=15)})
# the builder: hammering a stake (big forearm swings), looks up at 6.0 s
tho = pc.vai_chinh('chi-tho', (-3.4, 7.5, 0), huong=30, bieu='smile', tu_the='cam-vat')
DONG.append({'a': tho, 'ai': 'coach', 'fn': nhan_vat_nen(tho, cu_chi('cam-vat', [(6.0, tron_tu_the(TT['dung'], NHIN))]),
                                                        loop=[('vai.R', 0, 55, 0.55, 0.0, 5.7)],
                                                        mat=lambda t: 'smile' if t < 3.0 else 'determined' if t < 6.0 else 'worried', seed=16)})
# mid-ground people: big talking gestures, laughing, then looking up and pointing one after another from 5.3 s
for k, (x, y, h, phe) in enumerate(((-2.2, 9.6, 30, 'nu'), (2.4, 10.5, -40, 'nam'), (-0.6, 14.8, 160, 'nu'),
                                     (1.6, 16.0, 200, 'nam'), (-3.0, 17.5, 60, 'nu'), (2.8, 13.2, -80, 'nu'))):
    a = nguoi(phe, k + 1, (x, y, z_bar(x, y)), h, 'smile')
    t_len = 5.3 + 0.35 * k
    nhin = tron_tu_the(TT['dung'], CHI_TROI if k % 2 == 0 else NHIN)
    DONG.append({'a': a, 'ai': 'stranger', 'fn': nhan_vat_nen(
        a, cu_chi(['chi-tay', 'cam-vat', 'dung', 'chi-tay', 'cam-vat', 'dung'][k], [(t_len, nhin)]),
        loop=[('vai.R', 0, 45, 0.9 + 0.1 * k, 0.2 * k, t_len - 0.1), ('khuyu.R', 0, 30, 0.6 + 0.1 * k, 0.2 * k, t_len - 0.1)],
        sway=3, seed=20 + k,
        mat=lambda t, k=k, t_len=t_len: ('laugh' if int((t + 0.3 * k) / 1.1) % 2 == 0 else 'smile') if t < t_len
        else ('shock' if k % 2 else 'worried'))})
# two walkers crossing the mid-ground (one carries a log on its head); speed follows their stride
for k, (x0, x1, y, phe, tt0) in enumerate(((-4.2, 3.4, 8.6, 'nam', 0.0), (3.6, -3.8, 11.2, 'nu', 1.2))):
    a = nguoi(phe, 6 + k, (x0, y, 0), 90 if x1 > x0 else -90, 'smile')
    if k == 0:
        gv = dao_cu.go('go-vac')
        gv.parent = a['j']['lung']
        gv.location = (0.0, 0.0, 0.55)
        gv.rotation_euler = (0, 0, math.radians(90))
    La, Ta, Aa = _leg(a), 1.0, 22.0
    t_het = tt0 + abs(x1 - x0) / toc_do(Aa, Ta, La)
    qd = tich_phan_buoc(lambda t, tt0=tt0, t_het=t_het: Aa if tt0 <= t <= t_het else 0.0, lambda t: Ta, La, t0=tt0)

    def di_fn(t, a=a, x0=x0, x1=x1, y=y, tt0=tt0, k=k, La=La, qd=qd, t_het=t_het):
        x = x0 + math.copysign(qd(t), x1 - x0)
        dang = tt0 <= t <= t_het
        leg, s = buoc(t - tt0, Aa if dang else 0.0, Ta, La, pha=0.0)
        arm = {'vai.L': (-150, -10, 0), 'vai.R': (-150, 10, 0), 'khuyu.L': (-70, 0, 0), 'khuyu.R': (-70, 0, 0)} if k == 0 else \
            {'vai.L': (18 * s, -6, 0), 'vai.R': (-18 * s, 6, 0)}
        return tron_tu_the(leg, arm), Vector((x, y)), a['j']['root'].rotation_euler.z, 'smile', False
    DONG.append({'a': a, 'fn': di_fn})

# ---- the rooster: real stepping legs (the kit's legs are hidden, two hinged legs replace them)
GA = dao_cu.ga('ga-chay')
GS = 1.15
GA.scale = (GS, GS, GS)
for o in GA.children:
    if '-chan' in o.name or '-ngon' in o.name:
        o.hide_render = True
m_chan = pc.toon('#E8A830', 'chan-ga')
CHAN_GA = []
for s_ in (-1, 1):
    hip = bpy.data.objects.new(f'ga-hong{s_}', None)
    bpy.context.scene.collection.objects.link(hip)
    hip.parent = GA
    hip.location = (s_ * 0.06, 0.02, 0.16)
    pc.tru(f'ga-ong{s_}', 0.013, 0.16, (0, 0, -0.08), m_chan, seg=6, parent=hip)
    pc.hop(f'ga-ban{s_}', (0.05, 0.09, 0.014), (0, -0.02, -0.16), m_chan, 0.004, parent=hip)
    CHAN_GA.append(hip)
L_GA = 0.16 * GS
GA0, GA1, GA_T0, GA_T1 = Vector((-0.9, -1.5)), Vector((3.0, -1.1)), 2.6, 4.1
A_GA = 34.0
V_GA = (GA1 - GA0).length / (GA_T1 - GA_T0)
T_GA = 4 * L_GA * math.sin(math.radians(A_GA)) / V_GA  # cycle time that matches its speed


def _ga_quang():
    dt, n = 1 / 240, int(10.05 * 240) + 1
    s = [0.0] * n

    def ofs(t):
        ph = 2 * math.pi * (t - GA_T0) / T_GA
        A = A_GA if GA_T0 < t < GA_T1 else 0.0
        th = math.radians(A * math.sin(ph))
        return -L_GA * math.sin(th), L_GA * math.sin(th), math.cos(ph) > 0  # leg 0 stands while its angle grows
    for k in range(1, n):
        a0, a1, dung0 = ofs(k * dt)
        b0, b1, _ = ofs((k - 1) * dt)
        s[k] = s[k - 1] - ((a0 - b0) if dung0 else (a1 - b1))
    return lambda t: s[min(n - 1, max(0, round(t / dt)))]


GA_Q = _ga_quang()
GA1 = GA0 + (GA1 - GA0).normalized() * GA_Q(10.0)
pc.toon_tat_ca()

# ---- rain: each drop falls once (no wrap), splash rings grow on the sand near the lens of the last shot
MUA = []
m_mua = pc.toon_mo('#D8D8F0', 0.6, 'giot')
for k in range(160):
    o = pc.hop(f'giot{k}', (0.012, 0.012, 0.3), (0, 0, 0), m_mua, 0)
    o.visible_shadow = False
    MUA.append((o, Vector((rng.uniform(-3.0, 3.5), rng.uniform(-5.0, 9), rng.uniform(4.5, 6.5))), rng.uniform(9.0, 9.75)))
VONG = []
for k in range(46):
    v = pc.tru(f'vong-n{k}', 0.06, 0.004, (0, 0, 0), pc.toon_mo('#F4F0FF', 0.65, 'vong-nuoc'), seg=16)
    v.visible_shadow = False
    near = k < 30
    p = Vector((rng.uniform(-1.6, 1.8), rng.uniform(-4.4, -2.0), 0)) if near else Vector((rng.uniform(-3, 3), rng.uniform(-2, 8), 0))
    p.z = z_bar(p.x, p.y) + 0.02
    VONG.append((v, p, rng.uniform(9.05, 9.9)))


# ================================================================ per-frame transforms (recorded as keyframes for motion blur)
def dat_bien_doi(t):
    w = gio(t)
    for o, b, v in MAY:
        o.location = (max(b.x - 0.55 * v * t * (1 + 1.2 * ramp(t, 3.8, 6)), min(b.x, 2.0)), b.y - 1.2 * t, b.z)
    for o, rz, ph in CO:
        o.rotation_euler = (math.radians((8 + 45 * w) * math.sin(t * (5 + 6 * w) + ph)), 0, rz)
    for k, o in enumerate(DIEM):
        o.rotation_euler.x = math.radians((3 + 22 * w) * math.sin(t * (6 + 5 * w) + k * 0.7))
    for o, r0, ph in LA_DUA:
        o.rotation_euler = (r0.x + math.radians((2 + 7 * w) * math.sin(t * (2.2 + 2 * w) + ph)), r0.y, r0.z)
    for e, rz, ph in XA:
        e.rotation_euler.z = rz + 0.08 * math.sin(t * 1.4 + ph)
    # the leaf hat lifts off the crate at 4.15 s and tumbles away
    tt = max(0.0, t - 4.15)
    te = min(tt, 1.6) + 0.35 * max(0.0, tt - 1.6)
    bay = math.sin(min(tt, 1.6) / 1.6 * math.pi)
    NON_BAY.location = (NON0.x + 2.2 * te, NON0.y + 1.2 * te, max(0.0, NON0.z * (1 - min(tt, 1.6) / 1.6) + 1.4 * bay))
    NON_BAY.rotation_euler = (2.2 * min(tt, 1.6), 1.0 * min(tt, 1.6), 0.4 + 3.0 * te)
    # the rooster: pecking, a dash across with stepping legs, pecking again
    chay = GA_T0 < t < GA_T1
    xy = GA0 + (GA1 - GA0).normalized() * GA_Q(t)
    d = GA1 - GA0
    A = A_GA if chay else 0.0
    ph = 2 * math.pi * (t - GA_T0) / T_GA
    th = [math.radians(A * math.sin(ph)), math.radians(-A * math.sin(ph))]
    st = max(math.cos(th[0]), math.cos(th[1])) if chay else 1.0  # the longer (stance) leg reaches the ground
    GA.location = (xy.x, xy.y, -L_GA * (1 - st))
    mo = 0.0 if chay else max(0.0, math.sin(t * 5.0)) ** 4 * 0.35  # pecking dips
    GA.rotation_euler = (mo, 0, math.atan2(d.x, -d.y))
    for hip, a in zip(CHAN_GA, th):
        hip.rotation_euler = (a, 0, 0)
    # rain
    for o, b, t0 in MUA:
        if t < t0:
            o.location, o.scale = b, (0, 0, 0)
            continue
        z = b.z - 9.0 * (t - t0)
        o.location = (b.x - 0.08 * (t - t0), b.y, max(z, 0.0))
        o.scale = (1, 1, 1) if z > 0 else (0, 0, 0)
        o.rotation_euler.y = math.radians(6)
    for v, p, t0 in VONG:
        k = (t - t0) / 0.35
        v.location = p
        v.scale = (0.4 + 2.2 * k, 0.4 + 2.2 * k, 1) if 0 <= k < 1 else (0, 0, 0)
    # actors
    for dd in DONG:
        pose, xy, huong, _, _ = dd['fn'](t)
        a = dd['a']
        z = z_bar(xy.x, xy.y)
        a['j']['root'].location = (xy.x, xy.y, z)
        a['j']['root']['_rz'] = huong
        a['j']['root']['_z'] = z
        nv.tu_the(a, pose)


KEYED = [o for o, _, _ in MAY] + [o for o, _, _ in CO] + DIEM + [o for o, _, _ in LA_DUA] + [e for e, _, _ in XA] + \
    [NON_BAY, GA] + CHAN_GA + [o for o, _, _ in MUA] + [v for v, _, _ in VONG] + \
    [e for dd in DONG for e in dd['a']['j'].values()]


def ghi_khoa():
    """Pose every frame (one before and one after the range too) and key the transforms, so Eevee can blur motion."""
    for f in range(0, N + 2):
        dat_bien_doi((f - 1) / FPS)
        for o in KEYED:
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
            o.keyframe_insert('scale', frame=f)


# ================================================================ shots (7 cuts in 10 s, sizes alternating, cut on action)
def _ban3(t, z):
    p = ban_xy(t)
    return Vector((p.x, p.y, z))


def _dau(z_bu=0.0):
    """Your head joint in world space (after the pose of the current time was applied), lifted to the face centre."""
    p = ban['j']['dau'].matrix_world.translation.copy()
    return p + Vector((0, 0, ban['R'] * 0.9 + z_bu))


def _hat(t):
    return NON_BAY.location.copy()


def quet(t, t0, t1, goc_vao=0.0, goc_ra=0.0):
    """Whip-pan yaw (deg) for the first / last two frames of a shot: fast, so the motion blur smears it."""
    d = 2.0 / FPS
    v = goc_vao * max(0.0, 1 - (t - t0) / d) ** 2 if goc_vao else 0.0
    r = goc_ra * max(0.0, 1 - (t1 - t) / d) ** 2 if goc_ra else 0.0
    return v + r


SHOTS = [  # (t0, t1, name, lens, fstop, pos(t, u), aim(t, u), focus(t), whip in, whip out)
    (0.0, 1.7, 'A-rong-cho', 26, 4.0, lambda t, u: Vector((3.2, -9.8, 2.7)).lerp(Vector((2.5, -8.6, 2.25)), u),
     lambda t, u: Vector((-0.8, 10, 1.0)).lerp(Vector((-0.2, 10, 1.1)), u), lambda t: _ban3(t, 1.2), 0, 0),
    (1.7, 3.3, 'B-trung-khuan-can', 36, 2.2, lambda t, u: _ban3(t, 0) + Vector((1.1, -2.8, 1.25)).lerp(Vector((1.4, -2.2, 1.18)), u),
     lambda t, u: _ban3(t, 1.05), lambda t: _ban3(t, 1.1), 0, 38),
    (3.3, 4.6, 'C-can-non-gio', 32, 2.4, lambda t, u: Vector((-4.75, -3.05, 1.55)).lerp(Vector((-4.5, -2.8, 1.6)), u),
     lambda t, u: (Vector((-3.65, -1.5, 0.85)) if t < 4.1 else Vector((-3.65, -1.5, 0.85)).lerp(_hat(t), ramp(t, 4.1, 4.45))),
     lambda t: Vector((-3.65, -1.5, 0.85)), -30, -40),
    (4.6, 6.1, 'D-trung-ngoc-len', 40, 2.0, lambda t, u: _ban3(t, 0) + Vector((-0.4, -2.5, 1.45)).lerp(Vector((-0.25, -1.9, 1.5)), u),
     lambda t, u: _dau(-0.1), lambda t: _dau(), 36, 0),
    (6.1, 7.3, 'E-can-mat-troi', 45, 1.8, lambda t, u: _ban3(t, 0) + Vector((0.8, -1.7, 1.12)).lerp(Vector((0.65, -1.45, 1.15)), u),
     lambda t, u: _dau(-0.12), lambda t: _dau(), 0, 0),
    (7.3, 8.5, 'F-can-giat-minh', 42, 2.0, lambda t, u: Vector((P1.x - 0.85, P1.y - 1.7, 1.2)).lerp(Vector((P1.x - 0.7, P1.y - 1.5, 1.18)), u),
     lambda t, u: _dau(-0.2), lambda t: _dau(), 0, 0),
    (8.5, 10.0, 'G-rong-mua', 28, 2.8, lambda t, u: Vector((-1.0, -5.1, 0.55)).lerp(Vector((-1.3, -4.75, 0.62)), u),
     lambda t, u: _ban3(t, 0.95).lerp(Vector((0.2, -2.4, 0.95)), 0.35), lambda t: _ban3(t, 1.0), 0, 0),
]


def shot_cua(t):
    for i, s in enumerate(SHOTS):
        if s[0] <= t < s[1] or (i == len(SHOTS) - 1 and t >= s[0]):
            return i
    return 0


CAMS = []
for i, (t0, t1, ten, lens, fs, pos, aim, foc, wi, wo) in enumerate(SHOTS):
    c = chung.may((0, -8, 1.5), (0, 0, 1.5), lens=lens, fstop=fs, ten=f'cam-{ten}')
    CAMS.append(c)


def dat_may(i, t):
    t0, t1, ten, lens, fs, pos, aim, foc, wi, wo = SHOTS[i]
    u = (t - t0) / (t1 - t0)
    p = pos(t, u)
    p += Vector((0.012 * math.sin(t * 2.1 + i), 0.0, 0.01 * math.sin(t * 2.9 + i)))  # a breath of handheld
    rung = 0.035 * max(0.0, 1 - abs(t - 7.36) / 0.25) * (i == 5)  # the camera jumps with the thunder
    a = aim(t, u)
    yaw = math.radians(quet(t, t0, t1, wi, wo))
    d = a - p
    d = Vector((d.x * math.cos(yaw) - d.y * math.sin(yaw), d.x * math.sin(yaw) + d.y * math.cos(yaw), d.z))
    c = CAMS[i]
    c.location = p
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.rotation_euler.x += rung * math.sin(t * 90)
    c.rotation_euler.z += rung * math.cos(t * 77)
    return c, (foc(t) - p).length


def ghi_may():
    """Key each shot's camera over its own frames plus one frame each side, so the blur at a cut stays in the shot."""
    for i, s in enumerate(SHOTS):
        f0, f1 = round(s[0] * FPS) + 1, round(s[1] * FPS) + 1
        for f in range(f0 - 1, f1 + 1):
            t = (f - 1) / FPS
            sc.frame_set(f)  # evaluate the recorded poses: the head aim must read the keyed pose of this frame
            c, _ = dat_may(i, t)
            c.keyframe_insert('location', frame=f)
            c.keyframe_insert('rotation_euler', frame=f)


sun = chung.den('SUN', (0, 0, 40), '#FFD49A', 3.2, size=3, nhin=(30, 40, 0))
fill = chung.den('AREA', (8, -6, 4), '#8A7AE0', 120, size=8, nhin=(1, -2, 1.2), bong=False)
bg = troi.node_tree.nodes['Background']
pc.hau_ky(sc, ten_vai=['ban', 'co-ay', 'chi-truong', 'chi-tho', 'anh-bep'], vien_mau='#FFF0C8', vien_px=5, vien_manh=0.45,
          bloom=0.35, nguong=1.3, toi_goc=0.3)
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.6
try:
    sc.eevee.motion_blur_steps = 1
except AttributeError:
    pass


HALO = sc.compositing_node_group.nodes.get('halo-manh')


def quet_khung(t):
    """True on the two whip-pan frames each side of a whip cut."""
    for i, s_ in enumerate(SHOTS):
        if s_[9] and s_[1] - t <= 2.01 / FPS and t < s_[1]:
            return True
        if s_[8] and t - s_[0] < 2.01 / FPS and t >= s_[0]:
            return True
    return False


def dat_anh_sang_mat(t):
    """Light, lightning and faces: set per frame (not blurred)."""
    toi = ramp(t, 4.8, 6.8)
    chop = max(0.0, 1 - abs(t - 7.36) / 0.06) + 0.6 * max(0.0, 1 - abs(t - 7.55) / 0.05)
    sun.data.energy = 3.2 - 1.8 * toi + 1.5 * chop
    sun.data.color = tuple(a + (b - a) * toi for a, b in zip((1.0, 0.83, 0.6), (0.8, 0.78, 0.95)))
    bg.inputs['Strength'].default_value = 0.9 - 0.35 * toi + 0.9 * chop
    for i, o in enumerate(CHOP):
        o.active_material.node_tree.nodes['Emission'].inputs['Strength'].default_value = 25.0 * chop * (1 if i != 1 else 0.6)
    for dd in DONG:
        if 'ai' not in dd:
            continue
        _, _, _, mat, nham = dd['fn'](t)
        if not mat:
            continue
        png = pc._mat(dd['ai'], mat)
        if nham:
            q = png.with_name(png.stem + '-chop.png')
            png = q if q.exists() else png
        nv.bieu_cam(dd['a'], mat, png)


ghi_khoa()
ghi_may()


def render_khung(f, path):
    t = (f - 1) / FPS
    sc.frame_set(f)
    i = shot_cua(t)
    sc.camera = CAMS[i]
    foc = SHOTS[i][7](t)
    CAMS[i].data.dof.focus_distance = (foc - CAMS[i].matrix_world.translation).length
    dat_anh_sang_mat(t)
    if HALO:
        HALO.inputs[1].default_value = 0.0 if quet_khung(t) else 0.45
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def kiem_chan(path):
    """Foot-slide check without rendering. For each walker, both ankles (the rooster: both feet) are tracked on every frame;
    while it walks (the faster foot moves more than 5 mm/frame), the slower foot is the stance foot and should be still.
    Reports the stance foot's speed (mm/frame): median and 90th percentile, against the body's own speed."""
    import json
    cap = {}
    for o in bpy.data.objects:
        if '.cochan.' in o.name and not o.name.startswith('dd'):
            cap.setdefault(o.name.split('.cochan.')[0], []).append(o)
        if o.name.startswith('ga-ban'):
            cap.setdefault('ga', []).append(o)
    vt = {k: [[], []] for k in cap}
    for f in range(1, N + 1):
        sc.frame_set(f)
        for k, (a, b) in cap.items():
            vt[k][0].append(a.matrix_world.translation.xy.copy())
            vt[k][1].append(b.matrix_world.translation.xy.copy())
    kq = {}
    for k, (pa, pb) in vt.items():
        va = [1000 * (q - p).length for p, q in zip(pa, pa[1:])]
        vb = [1000 * (q - p).length for p, q in zip(pb, pb[1:])]
        st, than = [], []
        for x, y in zip(va, vb):
            if max(x, y) > 5:
                st.append(min(x, y))
                than.append((x + y) / 2)
        if not st:
            continue
        st.sort()
        than.sort()
        kq[k] = {'so_khung_di': len(st), 'chan_tru_trung_vi_mm': round(st[len(st) // 2], 1),
                 'chan_tru_p90_mm': round(st[int(len(st) * 0.9)], 1), 'toc_do_than_trung_vi_mm': round(than[len(than) // 2], 1)}
    Path(path).write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')


if '--do-may' in sys.argv:  # debug: camera and hero positions around a few frames
    with open(OUT, 'w', encoding='utf-8') as fo:
        for f in list(range(140, 147)) + list(range(156, 162)):
            sc.frame_set(f)
            t = (f - 1) / FPS
            i = shot_cua(t)
            fo.write(f'{f} shot={i} cam={tuple(round(v, 3) for v in CAMS[i].matrix_world.translation)} '
                     f'ban={tuple(round(v, 3) for v in ban_xy(t))} q={_quang(t):.4f} '
                     f'root={tuple(round(v, 3) for v in ban["j"]["root"].matrix_world.translation)} '
                     f'dau={tuple(round(v, 3) for v in _dau())}' + chr(10))
elif '--kiem-chan' in sys.argv:
    kiem_chan(OUT)
elif TINH is not None:
    render_khung(round(TINH * FPS) + 1, OUT)
else:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'shots.txt').write_text('\n'.join(f'{s[2]} {s[0]:.2f}-{s[1]:.2f}s f{round(s[0] * FPS) + 1}-{round(s[1] * FPS)}'
                                             for s in SHOTS), encoding='utf-8')
    for f in CHI or range(F0, F1 + 1, STEP):
        p = OUT / f'f{f:04d}.png'
        if p.exists():
            continue
        render_khung(f, p)

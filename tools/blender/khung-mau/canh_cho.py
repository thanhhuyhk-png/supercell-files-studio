"""Sample frame 2, scene #129 of "Sinh tồn 365": "Tháng thứ mười, chợ đang họp thì mây đen ập tới rất nhanh."
Medium shot on the sandbar market: a striped stall with salt, dried fish, coconuts and water cans, painted boards in
Vietnamese ("CHỢ ĐỔI", the exchange rate, "MUỐI"), the handrail posts with her violet scarf (G5), people of both islands
trading; you carry two water cans (#120) and look up as storm clouds roll in from the right while the low sun still
lights the market from the left.

    blender -b --factory-startup --python-exit-code 1 -P canh_cho.py -- <out.png> [samples]
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import phong_cach as pc  # noqa: E402
import bo_canh as bc  # noqa: E402
import chung  # noqa: E402
import dao_cu  # noqa: E402
from nhan_vat import tron  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else str(pc.GOC / 'studio' / 'out' / 'sinh-ton-365' / 'khung-mau' / 'khung-2-cho.png')
SAMPLES = int(args[1]) if len(args) > 1 else 64

sc = pc.moi()
pc.cau_hinh(bong='#8A7AB8', lo=0.02, hi=0.25, gain=1.05, tint=0.5)
sc = pc.cai_render(SAMPLES)
rng = random.Random(129)
CAM = (0.35, -6.3, 1.18)


def z_bar(x, y):
    """The sandbar: a low strip around x = 0, falling into the sea on both sides."""
    return 0.0 - max(0.0, abs(x) - 4.5) * 0.12 + 0.03 * math.sin(y * 0.4 + x)


# ---------------------------------------------------------------- ground, sea, sky, storm
bc.mat_dat('doi', -14, 14, -12, 140, z_bar, bc.cat('#D9B98A', '#C9A57A'), 0.8)
bc.bien('bien', -0.5, '#1E5A6A')
bc.troi('#3A3466', '#E8B48A', 0.9)
rng_m = random.Random(3)
for c in range(9):  # storm cloud banks rolling in from the right: billowy tops lit by the low sun, dark flat bases
    cx, cy, cz = rng_m.uniform(-5, 120), rng_m.uniform(100, 180), rng_m.uniform(10, 24)
    for k in range(12):
        r = rng_m.uniform(5, 11)
        lift = rng_m.uniform(0, 1)
        p = (cx + rng_m.uniform(-22, 22), cy + rng_m.uniform(-8, 8), cz + 2 + lift * 12)
        mau = tron('#3A2E5E', '#8A7AB0', lift * 0.55)
        pc.cau(f'may{c}-{k}', r * (1.15 - 0.4 * lift), p, pc.toon(mau, 'may'), (1.3, 1.0, 1.0), 20)
    pc.cau(f'may{c}-day', 26, (cx, cy + 3, cz - 3), pc.toon('#2A2048', 'may-day'), (1.6, 0.6, 0.28), 20)
for k in range(8):  # thin warm clouds on the clear left
    pc.cau(f'mayx{k}', rng_m.uniform(6, 12), (rng_m.uniform(-190, -50), rng_m.uniform(200, 280), rng_m.uniform(30, 55)),
           pc.toon('#F6D2B4', 'may-sang'), (2.4, 1.0, 0.4), 16)
# the far island
pc.cau('dao-xa', 1.0, (-40, 230, -8), pc.toon('#5A6A7A', 'dao-xa'), (120, 40, 16), 32)
for k in range(18):
    bc.dua((rng.uniform(-140, 60), 222 + rng.uniform(0, 20), 3.0), rng.uniform(3.5, 5.0), rng.uniform(0, 6.3), toi='#3E4A5E')
# the counter board in the sky (#128), faint by day
bang = pc.rong('bang-dem', (10, 166, 47))
bang.scale = (0.8, 0.8, 0.8)
pc.hop('bang-mat', (52, 1.2, 12), (0, 0, 0), pc.toon('#2A1E40', 'bang'), 0.8, parent=bang)
pc.chu('bang-chu', 'NAM 770 · NỮ 780', (0, -0.8, 0), 7.0, pc.phat_sang('#FFE2A0', 2.5, 'bang-chu'), parent=bang)

# ---------------------------------------------------------------- handrail posts and rope along the bar (G8), her scarf (G5)
m_coc = pc.hoa_van('van-go', '#8A6A4A', '#4A3424', co=3)
m_day = pc.hoa_van('soc', '#D8B880', '#9A7A4A', co=30)
prev = None
for k in range(16):
    y = -2 + k * 6.5
    x = 3.6
    top = (x, y, z_bar(x, y) + 1.05)
    pc.tru(f'coc{k}', 0.07, 1.25, (x, y, z_bar(x, y) + 0.55), m_coc, seg=10)
    if prev:
        mid = ((prev[0] + top[0]) / 2, (prev[1] + top[1]) / 2, top[2] - 0.12)
        L = math.dist(prev, top)
        pc.tru(f'day{k}', 0.022, L, mid, m_day, rot=(math.radians(90), 0, 0), seg=8)
    prev = top
khan = dao_cu.khan_tim('khan-coc')
khan.location = (3.6, -1.9, z_bar(3.6, -2) + 0.98)
khan.rotation_euler = (math.radians(80), 0, math.radians(90))
khan.scale = (1.0, 1.0, 1.0)

# ---------------------------------------------------------------- the stall (left foreground)
S = (-1.75, -1.3)
m_go = pc.hoa_van('van-go', '#A87A4E', '#6A4A2E', co=5)
pc.hop('ban-mat', (2.6, 1.0, 0.08), (S[0], S[1], 0.85), m_go, 0.02)
for dx in (-1.2, 1.2):
    for dy in (-0.45, 0.45):
        pc.hop(f'chan{dx}{dy}', (0.08, 0.08, 0.85), (S[0] + dx, S[1] + dy, 0.42), m_go, 0.01)
for dx in (-1.25, 1.25):  # canopy posts
    pc.tru(f'cot-mai{dx}', 0.045, 2.6, (S[0] + dx, S[1] - 0.55, 1.3), m_coc, seg=10)
    pc.tru(f'cot-mai2{dx}', 0.045, 2.9, (S[0] + dx, S[1] + 0.6, 1.45), m_coc, seg=10)
mai = pc.hop('mai', (2.9, 1.5, 0.04), (S[0], S[1], 2.68), pc.hoa_van('soc-doc', '#F2E4C4', '#D8503A', co=2.6), 0.01,
             rot=(math.radians(-12), 0, 0))
for k in range(9):  # scalloped valance along the front edge, alternating colours
    x = S[0] - 1.45 + (k + 0.5) * 2.9 / 9
    pc.ban_nguyet(f'diem{k}', 2.9 / 18, (x, S[1] - 0.78, 2.53), pc.toon('#D8503A' if k % 2 else '#F2E4C4', 'diem'))
# the stall's painted board hanging from the canopy
pc.bang_go('bang-cho', (S[0], S[1] - 0.8, 1.72), 0, ['CHỢ ĐỔI'], rong_m=1.6, co_chu=0.3, cot=False, cao_cot=0,
           mau_go='#7A4E2E', mau_chu='#FFE9B8', son='#2E4A3A')
# goods on the table
bc.vai_mo('muoi', (S[0] - 0.85, S[1] - 0.15, 0.89), 0.2, 1.1)
bc.vai_mo('muoi', (S[0] - 0.35, S[1] + 0.2, 0.89), 0.8, 1.0, i=1)
pc.bang_go('the-muoi', (S[0] - 0.85, S[1] - 0.42, 0.89), 0.1, ['MUỐI'], rong_m=0.42, co_chu=0.1, cot=False, mau_go='#E8D8B0',
           mau_chu='#3A2A20')
bc.vai_mo('dua', (S[0] + 0.25, S[1] - 0.2, 0.89), 0.0, 1.0)
bc.vai_mo('dua', (S[0] + 0.45, S[1] - 0.05, 0.89), 1.0, 1.0, i=1)
bc.nua_dua('dua-nua-ban', (S[0] + 0.15, S[1] + 0.15, 0.89), 1.0)
bc.vai_mo('am-nhom', (S[0] + 0.85, S[1] + 0.15, 0.89), 0.6, 1.0)
pc.kenney('food-kit', 'fish', (S[0] + 0.7, S[1] - 0.3, 0.9), 0.3, 1.4)
pc.kenney('food-kit', 'banana', (S[0] + 1.05, S[1] - 0.3, 0.9), 1.0, 1.4)
pc.kenney('food-kit', 'pineapple', (S[0] - 1.1, S[1] + 0.3, 0.89), 0.0, 1.5)
ca = bc.vai_mo('ca-kho', (S[0] + 0.1, S[1] + 0.5, 0.89), 0.0, 1.2)  # dried fish rack behind the goods
# the exchange rate on a dark painted board leaning on the table front
pc.bang_go('bang-gia', (S[0] + 0.2, S[1] - 0.68, 0.06), 0, ['1 KHÚC GỖ', '= 2 CAN NƯỚC'], rong_m=1.25, co_chu=0.15, cot=False,
           mau_go='#6A4A2E', mau_chu='#FFF2D0', son='#24303A', nghieng=0.0).rotation_euler.x = math.radians(-12)
# crates, barrel, jerrycans, logs to trade on the sand
pc.kenney('pirate-kit', 'crate', (S[0] - 1.9, S[1] - 0.2, 0), 0.4, 1.0)
pc.kenney('pirate-kit', 'barrel', (S[0] - 1.6, S[1] + 0.9, 0), 0.0, 1.0)
for k, (dx, dy) in enumerate(((1.6, -0.7), (1.9, -0.45), (1.75, -0.15))):
    bc.vai_mo('can-nuoc', (S[0] + dx, S[1] + dy, 0), 0.3 * k, 1.0, i=k)
for k in range(3):
    bc.vai_mo('go', (S[0] - 1.55 + k * 0.05, S[1] - 1.3 - k * 0.02, 0.15 * k), 0.5, 1.0, i=k)
bc.vai_mo('non-la', (S[0] - 1.9, S[1] - 0.2, 0.75), 0.4, 1.0)

# ---------------------------------------------------------------- people
ban = pc.vai_chinh('ban', (1.45, -3.2, 0), huong=-18, bieu='worried', tu_the='ngoc-len')
for s_, tay in ((1, 'tay.L'), (-1, 'tay.R')):
    can = dao_cu.can_nuoc(f'can-ban{s_}')
    can.parent = ban['j'][tay]
    can.location = (0, 0, -0.24)
    can.rotation_euler = (0, 0, math.radians(90))
co = pc.vai_chinh('co-ay', (-0.3, 4.6, 0), huong=-35, bieu='smile', tu_the='dua-tay')
truong = pc.vai_chinh('chi-truong', (1.0, 6.8, 0), huong=-20, bieu='shock', tu_the='chi-tay')
tho = pc.vai_chinh('chi-tho', (-3.4, 7.5, 0), huong=30, bieu='smile', tu_the='cam-vat')
# rope coil (G8) and a bucket in the right foreground, by the first post
bc.vai_mo('day-thung', (2.25, -4.9, 0), 0.6, 1.1)
pc.kenney('survival-kit', 'bucket', (3.0, -3.9, 0), 0.3, 1.4)
bc.vai_mo('ba-lo', (2.1, -4.4, 0), -0.4, 1.0)
# a second stall in the middle distance (the women's island side: violet canopy)
S2 = (-1.0, 12.5)
pc.hop('ban2', (2.2, 0.9, 0.08), (S2[0], S2[1], 0.85), m_go, 0.02)
pc.hop('mai2', (2.5, 1.4, 0.04), (S2[0], S2[1], 2.5), pc.hoa_van('soc-doc', '#F2E4FF', '#8A4AC8', co=2.6), 0.01,
       rot=(math.radians(-10), 0, 0))
for dx in (-1.1, 1.1):
    pc.tru(f'cot2{dx}', 0.045, 2.5, (S2[0] + dx, S2[1] - 0.5, 1.25), m_coc, seg=10)
pc.bang_go('bang-cho2', (S2[0], S2[1] - 0.75, 1.62), 0, ['NƯỚC NGỌT'], rong_m=1.5, co_chu=0.22, cot=False,
           mau_go='#7A4E2E', mau_chu='#FFE9B8', son='#4A2E6A')
for k in range(4):
    bc.vai_mo('can-nuoc', (S2[0] - 0.8 + k * 0.45, S2[1], 0.89), 0.2 * k, 0.9, i=10 + k)
# more stalls down the bar, each with its painted board, and bunting between the canopies
for k, (x, y, chu, mau) in enumerate(((-2.8, 22, 'CÁ KHÔ', '#C8442A'), (1.8, 30, 'DỪA', '#3AA0A0'), (-2.6, 40, 'GỖ', '#8A5A3A'),
                                      (1.9, 52, 'MUỐI', '#8A4AC8'))):
    pc.hop(f'ban-x{k}', (2.0, 0.9, 0.08), (x, y, 0.85), m_go, 0.02)
    pc.hop(f'mai-x{k}', (2.3, 1.3, 0.04), (x, y, 2.45), pc.hoa_van('soc-doc', '#F2E4C4', mau, co=2.6), 0.01,
           rot=(math.radians(-10), 0, 0))
    for dx in (-1.0, 1.0):
        pc.tru(f'cot-x{k}{dx}', 0.045, 2.45, (x + dx, y - 0.45, 1.22), m_coc, seg=10)
    pc.bang_go(f'bang-x{k}', (x, y - 0.7, 1.6), 0, [chu], rong_m=1.2, co_chu=0.26, cot=False, mau_go='#7A4E2E',
               mau_chu='#FFE9B8', son='#2E2A3A')
bc.day_co('co-cho', (S[0] + 1.25, S[1] - 0.6, 2.75), (3.6, 4.5, 1.6), n=12, vong=0.35, co=0.26)
bc.day_co('co-cho2', (S2[0] - 1.1, S2[1] - 0.5, 2.6), (3.6, 17.5, 1.6), n=10, vong=0.3, co=0.26,
          mau=('#8A4AC8', '#F2E4FF', '#D85AA8', '#FFD23A'))
# both islands trading in the background
for k in range(80):
    x, y = rng.uniform(-4.5, 3.2), 8 + 60 * rng.random() ** 1.3
    phe = 'nu' if rng.random() < 0.5 else 'nam'
    col = pc.dam_dong_mau(phe, rng.randrange(8), tu_the=rng.choice([None, None, 'cam-vat', 'chi-tay', 'ngoc-len']))
    pc.dat(col, (x, y, z_bar(x, y)), rng.uniform(-math.pi, math.pi))

pc.toon_tat_ca()

# ---------------------------------------------------------------- camera and light
cam = chung.may(CAM, (-0.35, 12, 1.95), lens=30, fstop=2.0, focus=(1.45, -3.2, 1.5))
chung.den('SUN', (0, 0, 40), '#FFD49A', 3.2, size=3, nhin=(30, 40, 0))  # low sun from the left-front
chung.den('AREA', (8, -6, 4), '#8A7AE0', 120, size=8, nhin=(1, -2, 1.2), bong=False)  # cool storm fill from the right

pc.hau_ky(sc, ten_vai=['ban', 'co-ay', 'chi-truong', 'chi-tho'], vien_mau='#FFF0C8', vien_px=5, vien_manh=0.45,
          bloom=0.35, nguong=1.3, toi_goc=0.3)
pc.render(sc, OUT)

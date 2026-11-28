"""Sample frame 1, scene #15 of "Sinh tồn 365": "Đêm đầu tiên, hai đảo thắp hàng trăm đống lửa."
Wide night shot down the south island's beach: crowds in loose rings around many fires, huts and torches on the left,
the sea with the moon path on the right, the women's island glowing across the strait, the counter board in the sky.
You (marigold hoodie) laugh at the nearest fire while the gym guy hands out coconut halves (#13, #17).

    blender -b --factory-startup --python-exit-code 1 -P canh_dem1.py -- <out.png> [samples]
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

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else str(pc.GOC / 'studio' / 'out' / 'sinh-ton-365' / 'khung-mau' / 'khung-1-dem1.png')
SAMPLES = int(args[1]) if len(args) > 1 else 64

sc = pc.moi()
pc.cau_hinh(bong='#6A5AA8', lo=0.006, hi=0.08, gain=1.25, tint=0.7)
sc = pc.cai_render(SAMPLES)
rng = random.Random(15)

BIEN_Z = -0.45
CAM = (1.4, -15.0, 5.4)


def z_cat(x, y):
    """Beach falling to the sea on the right (x > 7), dunes rising on the left (x < -9)."""
    z = 0.0
    if x > 6:
        z -= (x - 6) * 0.09
    if x < -9:
        z += (-9 - x) * 0.07
    return z + 0.04 * math.sin(x * 0.7) * math.sin(y * 0.35)


# ---------------------------------------------------------------- ground, sea, sky
bc.mat_dat('bai', -40, 16, -24, 150, z_cat, bc.cat('#584870', '#665680'), 1.0)
bc.bien('bien', BIEN_Z, '#1A1C46')
bc.troi('#070518', '#34205E', 0.2)
bc.sao()
bc.trang((260, 620, 150), 16)
bc.duong_trang('trang-nuoc', (60, 260), (12, 4), BIEN_Z, n=110)

# ---------------------------------------------------------------- the far island (women's): violet shore, many fires
pc.cau('dao-nu', 1.0, (-30, 235, -6), pc.toon('#2E2450', 'dao-xa'), (170, 46, 14), 32)
for k in range(46):
    x = rng.uniform(-150, 110)
    y = 205 + rng.uniform(-6, 10)
    pc.lua(f'xa{k}', (x, y, 0.4), rng.uniform(0.8, 1.4), seed=k, den=False, tro=False, nang=1.4)
for k in range(30):
    bc.dua((rng.uniform(-160, 120), 215 + rng.uniform(0, 25), 1.0), rng.uniform(3.5, 5.5), rng.uniform(0, 6.3),
           toi='#1A1430')
for k in range(16):  # violet lanterns of the north island
    o = pc.cau(f'den-tim{k}', 0.6, (rng.uniform(-140, 100), 208 + rng.uniform(0, 8), 2.5 + rng.uniform(0, 2)),
               pc.phat_sang('#C08AFF', 7.0, 'den-tim'), seg=10)
    o.visible_shadow = False

# ---------------------------------------------------------------- the counter board in the sky (G3)
bang = pc.rong('bang-dem', (-6, 250, 44))
pc.hop('bang-mat', (66, 1.2, 15), (0, 0, 0), pc.toon('#1A1030', 'bang'), 0.8, parent=bang)
pc.hop('bang-vien', (67.5, 0.8, 16.5), (0, 0.3, 0), pc.phat_sang('#8A5AE0', 2.2, 'bang-vien'), 0.8, parent=bang)
pc.chu('bang-chu', 'NAM 1000 · NỮ 1000', (0, -0.8, 0), 8.6, pc.phat_sang('#FFE2A0', 5.0, 'bang-chu'), parent=bang)

# ---------------------------------------------------------------- fires and the crowd along the beach
F0 = (0.5, -4.2, z_cat(0.5, -4.2))
LUA = [F0[:2]]
y = 3.0
while y < 118:
    LUA.append((rng.uniform(-6.5, 4.5), y))
    y += rng.uniform(5.0, 7.5) * (1 + y / 140)
for i, (x, y) in enumerate(LUA):
    z = z_cat(x, y)
    near = y < 40
    pc.lua(f'lua{i}', (x, y, z), 1.1 if i == 0 else 1.0, seed=i, den=near or i % 3 == 0, khoi_cao=2.4 if i < 5 else 0,
           nang=1.0 if near else 1.3, bong=i < 3)
    if i:
        bc.vong_lua((x, y, z), 'nam', rng.randint(10, 16), seed=100 + i, ban_kinh=(1.5, 2.6), ngoi=0.45)
# the hero fire's ring: people with their backs to the lens, sitting, rim-lit by the fire
for k, (dx, dy, tt) in enumerate(((-1.6, -1.7, 'ngoi'), (-0.6, -2.0, 'ngoi'), (1.5, -1.5, 'ngoi'), (2.4, -0.4, None),
                                   (-2.5, -0.2, None), (-2.0, 1.1, 'ngoi'))):
    p = (F0[0] + dx, F0[1] + dy, F0[2])
    pc.dat(pc.dam_dong_mau('nam', (k * 3) % 8, tu_the=tt), p, bc.ngo_mat(p, F0) + rng.uniform(-0.2, 0.2))
# standing people between the fires: denser near the lens, thinning out along the beach
for k in range(620):
    x, y = rng.uniform(-8.8, 6.5), 1 + 119 * rng.random() ** 1.4
    if any((x - fx) ** 2 + (y - fy) ** 2 < 2.4 ** 2 for fx, fy in LUA):
        continue
    col = pc.dam_dong_mau('nam', rng.randrange(8))
    rz = bc.ngo_mat((x, y), CAM) + rng.uniform(-1.1, 1.1) if rng.random() < 0.65 else rng.uniform(-math.pi, math.pi)
    pc.dat(col, (x, y, z_cat(x, y)), rz)

# ---------------------------------------------------------------- the hero fire: you behind the flames, facing us
ban = pc.vai_chinh('ban', (F0[0] - 1.05, F0[1] + 1.1, F0[2]), huong=18, bieu='laugh', tu_the='cuoi')
gym = pc.vai_chinh('anh-gym', (F0[0] + 1.35, F0[1] + 0.9, F0[2]), huong=-55, bieu='smile', tu_the='dua-tay')
bep = pc.vai_chinh('anh-bep', (F0[0] - 2.0, F0[1] + 0.35, F0[2]), huong=-75, bieu='smile', tu_the='ngoi')
bc.nua_dua('dua-tay', (0, 0, -0.05), 1.3).parent = gym['j']['tay.R']
for k, (dx, dy) in enumerate(((2.2, 1.6), (2.5, 1.3), (2.1, 1.2), (2.45, 1.75))):  # coconut halves to hand out (#17)
    bc.nua_dua(f'dua-dong{k}', (F0[0] + dx, F0[1] + dy, F0[2]), 1.15)
bc.vai_mo('am-nhom', (F0[0], F0[1], F0[2] + 0.62), 0.4, 1.0)
m_k = pc.toon('#3A2A24', 'kieng')
for s_ in (-1, 1):  # a tripod over the fire for the kettle
    pc.tru(f'kieng{s_}', 0.025, 1.35, (F0[0] + s_ * 0.42, F0[1], F0[2] + 0.62), m_k, rot=(0, math.radians(-s_ * 22), 0), seg=8)
pc.tru('kieng-ngang', 0.02, 1.0, (F0[0], F0[1], F0[2] + 1.24), m_k, rot=(0, math.radians(90), 0), seg=8)
for k, (dx, dy, rz) in enumerate(((-1.6, 1.9, 0.4), (-1.15, 2.2, -0.3), (-2.9, 1.4, 1.2))):  # identical backpacks (G9)
    bc.vai_mo('ba-lo', (F0[0] + dx, F0[1] + dy, F0[2]), rz, 1.0, i=k)
bc.vai_mo('can-nuoc', (F0[0] + 3.0, F0[1] + 0.3, F0[2]), 0.5, 1.0)
bc.vai_mo('non-la', (F0[0] - 2.7, F0[1] - 0.9, F0[2] + 0.02), 0.2, 1.0)
pc.kenney('survival-kit', 'resource-wood', (F0[0] + 0.9, F0[1] - 1.1, F0[2]), 0.6, 1.6)
pc.kenney('survival-kit', 'box', (F0[0] + 3.2, F0[1] + 2.2, F0[2]), 0.3, 1.5)
ga = bc.vai_mo('ga', (F0[0] + 3.2, F0[1] + 2.2, F0[2] + 0.75), -0.9, 1.3)

# ---------------------------------------------------------------- left: dunes with palms, tents, torches, hammock
for k in range(9):
    y = -2 + k * 10 + rng.uniform(-2, 2)
    x = -11.5 - rng.uniform(0, 3)
    bc.leu(f'leu{k}', (x, y, z_cat(x, y)), math.radians(70 + rng.uniform(-20, 20)), sang=k < 6)
for k in range(16):
    y = 2 + k * 8 + rng.uniform(-2, 2)
    x = -15 - rng.uniform(0, 9)
    a = rng.uniform(0, 6.3)
    bc.dua_goha((x, y, z_cat(x, y)), rng.uniform(6.0, 8.5), (0.14 * math.cos(a), 0.14 * math.sin(a)),
                ['#2E5A50', '#3A6A4A', '#24484A'][k % 3])
for k in range(8):
    y = -3 + k * 8
    bc.duoc(f'duoc{k}', (-8.4, y, z_cat(-8.4, y)), seed=k + 40, den=k < 5)
# camp life on the left foreground: tents, bedrolls, a wood pile, crates, a drying rack, torches
for k, (x, y, rz) in enumerate(((-6.8, -6.5, 1.2), (-7.4, -2.0, 1.4), (-6.2, 4.0, 1.0))):
    bc.leu(f'leu-g{k}', (x, y, z_cat(x, y)), rz, sang=True)
for k, (x, y) in enumerate(((-4.8, -7.6), (-5.4, -4.4), (-4.4, -1.8))):
    pc.kenney('survival-kit', ['bedroll', 'bedroll-packed', 'resource-wood'][k], (x, y, z_cat(x, y)), 0.4 + k, 1.7)
pc.kenney('survival-kit', 'barrel', (-3.6, -8.4, z_cat(-3.6, -8.4)), 0.0, 1.6)
pc.kenney('survival-kit', 'campfire-fishing-stand', (-5.8, 1.0, z_cat(-5.8, 1.0)), 0.6, 2.0)
for k, (x, y) in enumerate(((-3.2, -9.0), (4.4, -8.0), (5.6, -2.0))):
    bc.duoc(f'duoc-g{k}', (x, y, z_cat(x, y)), seed=70 + k, den=True)
for k in range(40):  # more people on the near left, between tents and fires
    x, y = rng.uniform(-8.0, -3.4), rng.uniform(-9, 3)
    if (x - F0[0]) ** 2 + (y - F0[1]) ** 2 < 3.2 ** 2:
        continue
    pc.dat(pc.dam_dong_mau('nam', rng.randrange(8)), (x, y, z_cat(x, y)), bc.ngo_mat((x, y), CAM) + rng.uniform(-1, 1))
# bunting with paper lanterns strung from the dunes over the beach (the festival of the first night)
for k in range(3):
    y = 4 + k * 16
    bc.day_co(f'co{k}', (-8.4, y, z_cat(-8.4, y) + 3.2), (4.5 + k * 0.4, y + 6, z_cat(5, y + 6) + 3.4), n=10, vong=0.8, co=0.55,
              den_long=4, sang=k < 3)
# a lantern on a pole by the hero fire: a second warm source on your face
pc.tru('cot-long', 0.035, 2.4, (F0[0] - 2.3, F0[1] + 0.2, F0[2] + 1.2), pc.toon('#5A3A2A', 'cot'), seg=8)
bc.den_long_('long-ban', (F0[0] - 2.05, F0[1] + 0.2, F0[2] + 2.1), sang=False, r=0.2)
chung.den('POINT', (F0[0] - 2.0, F0[1] - 0.2, F0[2] + 2.0), '#FFB060', 160, 0.2, bong=False)
import dao  # noqa: E402
dao.vong('vong0', (-9.6, 1.5, z_cat(-9.6, 1.5)), (-9.2, 6.0, z_cat(-9.2, 6.0)), col='#D8584A')

# signs: the island name, and day 1 on a tally post
p = (-6.6, 1.0)
pc.bang_go('bien-dao', (*p, z_cat(*p)), bc.ngo_mat(p, CAM) + 0.25, ['ĐẢO NAM'], rong_m=2.4, co_chu=0.5,
           cao_cot=1.1, mau_go='#B07A48')
p = (F0[0] - 3.3, F0[1] + 0.9)
pc.bang_go('bien-ngay', (*p, z_cat(*p)), bc.ngo_mat(p, CAM), ['NGÀY 1'], rong_m=1.15, co_chu=0.28,
           cao_cot=0.45, mau_go='#9A6A42', mau_chu='#FFE7B0')
pc.vach_dem('vach', (p[0] + 0.85, p[1] + 0.2, z_cat(*p)), bc.ngo_mat(p, CAM), so=1, cao=0.3)
# boats pulled up at the waterline
pc.kenney('pirate-kit', 'boat-row-small', (8.2, 12, z_cat(8.2, 12) + 0.05), 1.0, 1.4, mau='#7A5A4A')
pc.kenney('pirate-kit', 'boat-row-small', (8.8, 30, z_cat(8.8, 30) + 0.05), 2.2, 1.4, mau='#5A6A8A')

pc.toon_tat_ca()

# ---------------------------------------------------------------- camera and light
cam = chung.may(CAM, (-0.8, 30, -0.5), lens=28, fstop=3.2, focus=(F0[0] - 1.05, F0[1] + 1.1, 1.2))
chung.den('SUN', (0, 0, 50), '#8A7CF0', 0.15, size=2, nhin=(-30, -120, 0))  # moon rim from behind
chung.den('AREA', (0, -12, 8), '#6A5AD0', 25, size=10, nhin=(0, 0, 0), bong=False)  # soft night fill toward the lens side

pc.hau_ky(sc, ten_vai=['ban', 'anh-gym', 'anh-bep'], vien_mau='#FFC27A', vien_px=5, vien_manh=0.55, bloom=0.5,
          nguong=1.2, toi_goc=0.4)
pc.render(sc, OUT)

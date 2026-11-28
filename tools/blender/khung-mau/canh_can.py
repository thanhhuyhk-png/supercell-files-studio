"""Sample frame 3, scene #100 of "Sinh tồn 365": "Rồi bạn rụt tay lại." (after #99: at night, alone on the sand spit,
your hand rests on the red flare for a second). Medium close-up: you pull your hands back to your chest, eyes shut, a
tear; an oil lamp on a crate lights your face, the red flare lies beside it; behind you the hammock, the leaf hat on a
post, and across the water the south island's camp you were sent away from, its fires blurred into bokeh.

    blender -b --factory-startup --python-exit-code 1 -P canh_can.py -- <out.png> [samples]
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

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else str(pc.GOC / 'studio' / 'out' / 'sinh-ton-365' / 'khung-mau' / 'khung-3-can.png')
SAMPLES = int(args[1]) if len(args) > 1 else 64

sc = pc.moi()
pc.cau_hinh(bong='#5A4A98', lo=0.004, hi=0.06, gain=1.2, tint=0.7)
sc = pc.cai_render(SAMPLES)
rng = random.Random(100)
BIEN_Z = -0.4


def z_mui(x, y):
    """The sand spit: a narrow tongue of sand, water beyond y > 4."""
    return -max(0.0, y - 3.0) * 0.12 + 0.03 * math.sin(x * 1.3)


bc.mat_dat('mui', -12, 12, -6, 9, z_mui, bc.cat('#6A5A80', '#7A6890'), 0.5)
bc.bien('bien', BIEN_Z, '#1A1C46')
bc.troi('#070518', '#2E1E54', 0.2)
bc.sao(n=160)
bc.duong_trang('trang-nuoc', (40, 160), (2, 6), BIEN_Z, n=60, rong=0.6)

# ---------------------------------------------------------------- you, hands pulled back to the chest, eyes shut
RUT = {'vai.L': (-34, 6, 8), 'vai.R': (-34, -6, -8), 'khuyu.L': (-118, 0, -48), 'khuyu.R': (-118, 0, 48),
       'dau': (-14, 6, 0), 'lung': (-6, 0, 0), 'co': (-4, 0, 0)}
ban = pc.vai_chinh('ban', (0, 0, z_mui(0, 0)), huong=14, bieu='nham-khoc', tu_the=RUT)

# ---------------------------------------------------------------- the lamp and the flare on a crate (screen left)
HOP = (-0.42, -0.72, z_mui(-0.42, -0.72))
m_hop = pc.hoa_van('van-go', '#9A6A42', '#5A3A22', co=6)
pc.hop('hop', (0.55, 0.45, 1.12), (HOP[0], HOP[1], HOP[2] + 0.56), m_hop, 0.02, rot=(0, 0, 0.35))
top = HOP[2] + 1.12
den = pc.rong('den-dau', (HOP[0] + 0.05, HOP[1] - 0.05, top))
m_kim = pc.toon('#7A8A9A', 'kim')
pc.tru('den-de', 0.08, 0.05, (0, 0, 0.025), m_kim, r2=0.06, seg=20, parent=den)
pc.cau('den-bau', 0.075, (0, 0, 0.09), pc.toon('#B8C8D0', 'bau'), (1, 1, 0.65), 20, parent=den)
pc.cau('den-kinh', 0.055, (0, 0, 0.2), pc.phat_sang('#FFE2A8', 3.0, 'kinh'), (1, 1, 1.6), 20, parent=den).visible_shadow = False
pc.tru('den-mieng', 0.03, 0.05, (0, 0, 0.3), m_kim, seg=16, parent=den)
pc.lua('den-lua', (den.location.x, den.location.y, top + 0.13), 0.09, seed=3, den=False, tro=False, nang=1.6)
chung.den('POINT', (den.location.x + 0.05, den.location.y - 0.05, top + 0.22), '#FFA850', 45, 0.05)
phao = dao_cu.phao_do('phao')
phao.location = (HOP[0] + 0.2, HOP[1] - 0.12, top + 0.04)
phao.rotation_euler = (0, math.radians(90), math.radians(30))
phao.scale = (1.3, 1.3, 1.3)

# ---------------------------------------------------------------- behind you: hammock, the leaf hat on a post, the rain leaf
m_coc = pc.hoa_van('van-go', '#8A6A4A', '#4A3424', co=3)
for p in ((0.9, 3.2), (3.6, 2.4)):
    pc.tru(f'coc{p[0]}', 0.06, 1.9, (p[0], p[1], z_mui(*p) + 0.95), m_coc, seg=10)
import dao  # noqa: E402
dao.vong('vong', (0.9, 3.2, z_mui(0.9, 3.2)), (3.6, 2.4, z_mui(3.6, 2.4)), col='#D8584A')
non = dao_cu.non_la('non-coc')
non.location = (0.9, 3.2, z_mui(0.9, 3.2) + 1.86)
non.rotation_euler = (math.radians(12), 0, 0)
la = dao_cu.la_che_mua('la')
la.location = (-1.3, 1.0, z_mui(-1.3, 1.0))
la.rotation_euler = (math.radians(-70), 0, math.radians(30))
la.scale = (1.6, 1.6, 1.6)
bc.vai_mo('ba-lo', (0.9, 0.55, z_mui(0.9, 0.55)), -0.5, 1.0)
nua = bc.nua_dua('dua-sang', (0.45, -0.85, z_mui(0.45, -0.85)), 1.0)  # the half coconut left for you each morning (#104)

# a lean-to behind on the left with a warm glow inside, a string of small lanterns, the spit's name board
m_la = pc.hoa_van('la', '#4A5A3A', '#2E3A26', co=5.0)
pc.hop('mai-la', (2.4, 0.08, 1.9), (-3.0, 5.2, 1.05), m_la, 0.02, rot=(math.radians(-35), 0, math.radians(15)))
for p in ((-4.1, 5.1), (-1.9, 5.6)):
    pc.tru(f'cot-la{p[0]}', 0.05, 1.7, (p[0], p[1], 0.85), m_coc, seg=8)
pc.cau('lua-leu', 0.18, (-3.0, 5.7, 0.25), pc.phat_sang('#FF9A40', 6.0, 'lua-leu'), seg=10).visible_shadow = False
chung.den('POINT', (-3.0, 5.6, 0.6), '#FF9A40', 120, 0.2, bong=False)
bc.day_co('day-long', (-3.6, 2.6, 2.1), (1.0, 3.3, 2.0), n=10, vong=0.35, co=0.18, den_long=5, sang=False)
pc.bang_go('bien-mui', (-0.9, 4.2, z_mui(-0.9, 4.2)), 0.15, ['MŨI CÁT'], rong_m=1.1, co_chu=0.22, cao_cot=0.6, mau_go='#9A6A42')

# ---------------------------------------------------------------- across the water: the south island's camp, blurred
for k in range(10):
    o = pc.cau(f'den-leu{k}', 0.25, (rng.uniform(-28, 20), rng.uniform(30, 36), rng.uniform(0.8, 1.6)),
               pc.phat_sang('#FFC870', 6.0, 'den-leu'), seg=10)
    o.visible_shadow = False
pc.cau('dao-nam', 1.0, (-4, 44, -3), pc.toon('#241C3E', 'dao-xa'), (60, 14, 5), 32)
for k in range(14):
    bc.dua((rng.uniform(-34, 26), 38 + rng.uniform(0, 8), 1.0), rng.uniform(2.0, 3.0), rng.uniform(0, 6.3), toi='#1A1430')
bc.trang((-120, 400, 120), 10)

pc.toon_tat_ca()

# ---------------------------------------------------------------- camera and light
cam = chung.may((0.62, -3.15, 1.42), (-0.06, 0.3, 1.3), lens=58, fstop=1.8, focus=(0.0, -0.05, 1.45))
chung.den('AREA', (0.6, -3.0, 1.6), '#FFC8A0', 6, size=1.0, nhin=(0, 0, 1.4), bong=False)  # faint warm fill from the lens side
chung.den('SUN', (0, 0, 30), '#9C8CFF', 0.25, size=2, nhin=(-40, -60, -10))  # cool moon rim from behind-left
chung.den('AREA', (1.8, 1.5, 2.0), '#8A7AF0', 40, size=1.5, nhin=(0, 0, 1.4))  # rim on the right shoulder
pc.hau_ky(sc, ten_vai=['ban'], vien_mau='#FFB890', vien_px=6, vien_manh=0.6, bloom=0.6, nguong=1.0, toi_goc=0.45)
pc.render(sc, OUT)

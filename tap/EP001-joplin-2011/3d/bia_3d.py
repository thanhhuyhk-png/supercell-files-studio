"""EP001 ảnh bìa 3D (0 credit): mặt cắt sa bàn kiểu "soi xuyên tường" của kênh.
Ngôi nhà gỗ bị lốc giật mái, mặt đất cắt ngang lộ tầng hầm còn nguyên, ánh sáng ấm và bóng người không mặt bên trong;
phía sau là phễu lốc EF5 bị mưa bọc [#11, #28, #54]. Không chữ (chữ ghép sau bằng PIL), không người thật.

Chạy (từ gốc dự án), GOHA_LOOK=toon:
  blender -b --factory-startup --python-exit-code 1 -P tap/EP001-joplin-2011/3d/bia_3d.py -- <ảnh ra.png> [--res 100]
Dùng lại vật liệu phễu/mưa/nhà của lo_o1i.py (chỉ phần hàm, không chạy cảnh O1i).
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_src = (HERE / 'lo_o1i.py').read_text(encoding='utf-8')
_argv = sys.argv
sys.argv = [a for a in sys.argv if a != '--'] + ['--']  # lo_o1i chỉ đọc tham số; phần hàm không render
exec(compile(_src.split('# ------------------------------------------------------------------ dựng cảnh')[0], 'lo_o1i', 'exec'))
sys.argv = _argv

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RA = Path(arg[0]) if arg else dc.GOC / '_tam' / 'b8' / 'bia-3d.png'
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100

sc = toon.cai_render(samples=64, w=1920, h=1080)
sc.render.resolution_percentage = RES
sc.eevee.volumetric_end = 700
chung.bau_troi(P['toi'], '#2C4650', cuong_do=1.0)
rng = random.Random(11)

# ------------------------------------------------------------------ đất cắt ngang (mặt cắt ở y = 0, phía máy quay)
DAT, CO = toon.toon('#3A2E26', 'dat-cat'), toon.toon(P['dat'], 'co')
DAT2 = toon.toon('#2E241E', 'dat-sau')
HX, HY, HZ = 4.6, 10.0, 3.6  # nửa rộng, sâu, độ sâu tầng hầm


def khoi(ten, x0, x1, y0, y1, z0, z1, m):
    return toon.hop(ten, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=0.0)


khoi('dat-trai', -260, -HX, 0, HY + 0.3, -8, -0.3, DAT)
khoi('dat-phai', HX, 260, 0, HY + 0.3, -8, -0.3, DAT)
khoi('dat-duoi', -HX, HX, 0, HY + 0.3, -8, -HZ - 0.3, DAT)
khoi('co-trai', -260, -HX, 0, HY + 0.3, -0.3, 0, CO)
khoi('co-phai', HX, 260, 0, HY + 0.3, -0.3, 0, CO)
khoi('dat-sau', -260, 260, HY + 0.3, 500, -8, 0, CO)
# vân lớp đất trên mặt cắt
for k, z in enumerate((-1.6, -3.1, -5.2, -6.6)):  # không đi qua lòng tầng hầm
    for s_ in (-1, 1):
        toon.hop(f'van{k}{s_}', (255, 0.05, 0.18), (s_ * (HX + 0.1 + 127.5), -0.03, z), DAT2, bevel=0.0)
    if z < -HZ - 0.3:
        toon.hop(f'van{k}g', (2 * HX + 0.2, 0.05, 0.18), (0, -0.03, z), DAT2, bevel=0.0)

# tầng hầm: tường bê tông, trong ấm
BT = toon.toon('#3E464A', 'be-tong')
khoi('ham-sau', -HX, HX, HY, HY + 0.3, -HZ - 0.3, 0, toon.toon('#5E4632', 'ham-am'))
toon.cau('bong-den', 0.22, (-1.0, HY - 0.6, -0.75), toon.phat_sang('#FFC870', 12.0, 'bong-den'), seg=12)
khoi('ham-trai', -HX, -HX + 0.3, 0, HY, -HZ - 0.3, 0, BT)
khoi('ham-phai', HX - 0.3, HX, 0, HY, -HZ - 0.3, 0, BT)
khoi('ham-nen', -HX, HX, 0, HY, -HZ - 0.3, -HZ, toon.toon('#3A2E26', 'nen-ham'))
khoi('ham-tran', -HX, HX, 0, HY, -0.3, 0.0, toon.toon('#6E7478', 'san'))
# viền teal dọc mép cắt (chữ ký "soi xuyên tường")
VT = toon.phat_sang('#3FD1C7', 6.0, 'vien')
for ten, a, b in (('v-trai', (-HX, -HZ - 0.3), (-HX, 0)), ('v-phai', (HX, -HZ - 0.3), (HX, 0)),
                  ('v-day', (-HX, -HZ - 0.3), (HX, -HZ - 0.3)), ('v-tren', (-HX, 0), (HX, 0))):
    (x0, z0), (x1, z1) = a, b
    toon.hop(ten, (abs(x1 - x0) + 0.12, 0.06, abs(z1 - z0) + 0.12), ((x0 + x1) / 2, -0.05, (z0 + z1) / 2), VT, bevel=0.0)
# bóng người không mặt ngồi thu mình ở góc trong
NG = toon.phat_sang('#E6EEF0', 1.4, 'bong-nguoi')
ng = toon.rong('nguoi', (1.2, 5.5, -HZ))
toon.cau('ng-dau', 0.32, (0, 0, 1.55), NG, seg=16, parent=ng)
toon.tru('ng-than', 0.42, 1.05, (0, 0, 0.75), NG, r2=0.3, seg=16, parent=ng)
toon.hop('ng-chan', (0.9, 0.7, 0.4), (0.35, -0.1, 0.2), NG, bevel=0.1, parent=ng)
chung.den('POINT', (-1.5, 6.5, -1.0), '#F2A93B', 1400, size=1.2)
chung.den('POINT', (2.5, 3.0, -2.2), '#F2C27A', 120, size=1.0, bong=False)

# ------------------------------------------------------------------ nhà gỗ phía trên: tường bị lột, mái đang bay
GO, TUONG = toon.toon(P['go'], 'go'), toon.toon('#8FA7AE', 'tuong-nha')
TRONG = toon.toon('#1A262B', 'trong-nha')
khoi('nha-san', -HX - 0.3, HX + 0.3, -0.2, HY + 0.3, 0, 0.35, GO)
khoi('nha-sau', -HX, HX, HY - 0.2, HY + 0.1, 0.35, 3.3, TRONG)
khoi('nha-trai', -HX, -HX + 0.25, 1.5, HY, 0.35, 3.3, TUONG)
for x in (-HX, -1.5, 1.5, HX - 0.2):  # khung cột lộ ở mặt cắt
    khoi(f'cot{x}', x, x + 0.22, -0.1, 0.15, 0.35, 3.3 if x < 3 else 2.2, GO)
khoi('dam-tren', -HX, 1.7, -0.1, 0.15, 3.1, 3.35, GO)
for k, (x, y) in enumerate(((-3.2, HY - 0.25), (0.4, HY - 0.25))):
    toon.hop(f'cs{k}', (1.3, 0.05, 1.0), (x, y, 1.9), toon.toon('#2C3E44', 'kinh'), bevel=0.0)
# mái tách khỏi tường, nghiêng và nâng lên
mai = toon.rong('mai', (3.0, 6.0, 8.0))
mai.scale = (0.78, 0.78, 0.78)
mai.rotation_euler = (math.radians(-8), math.radians(14), math.radians(6))
MAI = toon.toon('#4A3C38', 'mai')
for s in (-1, 1):
    o = toon.hop(f'mai{s}', (5.6, 11.4, 0.28), (s * 2.6, 0, 0), MAI, bevel=0.0, parent=mai)
    o.rotation_euler.y = -s * math.radians(24)
# ván và ngói bay
for k in range(38):
    r = rng.uniform(3, 16)
    a = rng.uniform(-0.6, 2.6)
    toon.hop(f'van-bay{k}', (rng.uniform(0.4, 1.6), rng.uniform(0.15, 0.3), 0.05),
             (-2 + r * math.cos(a) * 0.9, rng.uniform(2, 30), rng.uniform(4, 16)),
             GO if k % 3 else MAI, bevel=0.0, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))

# hàng xóm, cây, cột điện nghiêng
nha('nha-x1', (-24, 26, 0), 0.15, '#7E8E90')
nha('nha-x2', (22, 34, 0), -0.2, '#B9A88E', mai='#4A3C38')
cay_la('cay1', (-13, 14, 0), 1.1, 2)
cay_la('cay2', (14, 18, 0), 0.9, 3)
cot = toon.tru('cot-dien', 0.17, 10, (-9.5, 6, 4.8), toon.toon('#3B3029', 'cot'), seg=8)
cot.rotation_euler = (math.radians(-6), math.radians(-14), 0)
for k in range(12):
    toon.cau(f'hang-cay{k}', rng.uniform(3, 6), (rng.uniform(-150, 150), rng.uniform(140, 190), 1.5),
             toon.toon('#22342C', 'hang-cay'), scale=(1.6, 1, 0.7), seg=10)

# ------------------------------------------------------------------ lốc lớn phía sau bên trái
LO2, S2 = Vector((-24, 120, 0)), 2.7
may_toi, may_vua = toon.toon('#16262D', 'chan-may'), toon.toon('#1E3A44', 'may')
for k in range(24):
    toon.cau(f'chan-may{k}', rng.uniform(40, 80), (rng.uniform(-380, 380), rng.uniform(150, 480), CAO * S2 + rng.uniform(2, 26)),
             may_toi if k % 3 else may_vua, scale=(1.6, 1.2, 0.3), seg=16)
toon.cau('may-tuong', 22 * S2, (LO2.x, LO2.y + 6, (CAO - 3) * S2), may_toi, scale=(1.15, 1.0, 0.3), seg=24)
lo = toon.rong('lo', tuple(LO2))
lo.scale = (S2, S2, S2)
lo.rotation_euler.z = 1.3
prof_ngoai = [(7.5 + (z / CAO) ** 1.7 * 15, z) for z in [0, 2, 5, 9, 14, 20, 27, 34, 40, CAO - 2]]
prof_trong = [(5.0 + (z / CAO) ** 1.9 * 10, z) for z in [0, 3, 8, 15, 23, 31, 38, CAO - 4]]
for o in (tien('pheu-ngoai', prof_ngoai, vl_mo('pheu-ngoai', '#7A8E93', 0.88, sang=1.0, bang=5, nhieu=3, sau_chan=0.3)),
          tien('pheu-trong', prof_trong, vl_mo('pheu-trong', '#55666C', 0.95, bang=0, nhieu=4))):
    o.parent = lo
    o.visible_shadow = False
for ten, co, loc, m in (('bui', (14, 14, 6), (0, 0, 3.5), vl_khoi('bui', '#5C4A3A', 0.5, nhieu=0.35)),
                        ('mua', (30, 20, 26), (5, -2, 20), vl_khoi('mua', '#8FA7AE', 0.07, nhieu=0.09, tuong_phan=1.4))):
    o = toon.cau(ten, 1, loc, m, scale=co, seg=16)
    o.parent = lo
    o.visible_shadow = False
for k in range(60):
    r, z, a = rng.uniform(6, 18), rng.uniform(0.5, 20), rng.uniform(0, 6.28)
    b = toon.hop(f'manh{k}', (rng.uniform(0.3, 1.1), rng.uniform(0.1, 0.4), 0.06), (r * math.cos(a), r * math.sin(a), z),
                 toon.toon(P['go'], 'manh'), bevel=0.0, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
    b.parent = lo
chung.khoi_suong(0.0018, '#2C4650', tam=(0, 300, 0), co=(1200, 600, 220))

# ------------------------------------------------------------------ ánh sáng, máy quay, hậu kỳ
chung.den('SUN', (0, 200, 60), '#9FC7C9', 1.6, size=10, nhin=(0, 0, 0))
chung.den('SUN', (-40, -60, 50), '#7E929A', 0.8, size=20, nhin=(0, 30, 0), bong=False)
chung.may((-4.5, -19, 0.5), (-2.5, 60, 9.5), lens=22, fstop=None)
try:
    toon.hau_ky(sc, (), bloom=0.8, nguong=1.0, toi_goc=0.4)
except Exception as e:  # hậu kỳ chỉ là bloom/vignette, thiếu thì vẫn render
    print('hau_ky bo qua:', e)
RA.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(RA)
bpy.ops.render.render(write_still=True)
print('RESULT', RA, flush=True)

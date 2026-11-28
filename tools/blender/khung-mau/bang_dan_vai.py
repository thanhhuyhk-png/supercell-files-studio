"""Cast line-up for the look review: the six named roles of "Sinh tồn 365" (+ the runaway rooster) side by side on a
dark set, each with a wooden name plate, toon materials, rim halo, bloom.

    blender -b --factory-startup --python-exit-code 1 -P bang_dan_vai.py -- <out.png> [samples]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import phong_cach as pc  # noqa: E402
import bo_canh as bc  # noqa: E402
import chung  # noqa: E402
import dao_cu  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else str(pc.GOC / 'studio' / 'out' / 'sinh-ton-365' / 'khung-mau' / 'khung-4-dan-vai.png')
SAMPLES = int(args[1]) if len(args) > 1 else 64

sc = pc.moi()
pc.cau_hinh(bong='#6A5AA8', lo=0.02, hi=0.16, gain=1.1)
sc = pc.cai_render(SAMPLES)

THU_TU = [('anh-gym', 'determined', 'dung'), ('anh-bep', 'smile', 'dung'), ('ban', 'smile', 'vay'),
          ('co-ay', 'tender', 'dung'), ('chi-truong', 'determined', 'dung'), ('chi-tho', 'laugh', 'dung')]
GIAN = 1.2
x0 = -GIAN * len(THU_TU) / 2
for i, (ten, bieu, tt) in enumerate(THU_TU):
    x = x0 + i * GIAN
    pc.vai_chinh(ten, (x, 0, 0), huong=0, bieu=bieu, tu_the=tt)
    chung.den('SPOT', (x, -1.2, 4.2), '#FFE2B8', 260, size=0.3, nhin=(x, 0, 0.8), spot=26)  # a pool of light each
    nhan = pc.TEN_VAI[ten]
    co = 0.12 if len(nhan) < 9 else 0.085
    pc.bang_go(f'bien-{ten}', (x, -0.75, 0), 0, [nhan], rong_m=max(0.7, len(nhan) * co * 0.72 + 0.2), co_chu=co,
               cao_cot=0.12, mau_go='#B07A48')

# the rooster at the end of the row, on a crate
ga = dao_cu.tao('ga', (x0 + len(THU_TU) * GIAN - 0.3, 0.1, 0), rz=math.radians(-20))
ga.scale = (1.7, 1.7, 1.7)
pc.bang_go('bien-ga', (x0 + len(THU_TU) * GIAN - 0.3, -0.75, 0), 0, ['GÀ TRỐNG'], rong_m=0.9, co_chu=0.1, cao_cot=0.12,
           mau_go='#B07A48')

# floor and backdrop: a dark violet stage, warm painted floor boards
pc.hop('san', (60, 40, 0.1), (0, 10, -0.05), pc.toon('#2E2238', 'san'), 0)
pc.hop('phong', (60, 0.1, 20), (0, 18, 10), pc.toon('#16102A', 'phong'), 0)
bc.troi('#0A0714', '#141026', 0.12)
pc.toon_tat_ca()

cam = chung.may((-0.15, -11.5, 1.45), (-0.15, 0, 1.05), lens=48, fstop=None)
bc.day_co('co-sau', (-6, 3.5, 3.6), (6, 3.5, 3.6), n=22, vong=0.6, co=0.4, den_long=6, sang=True)
chung.den('SPOT', (-4, -7, 7), '#FFE6C8', 5000, size=1.0, nhin=(0, 0, 1), spot=55)
chung.den('AREA', (6, -5, 2), '#8A7AE0', 120, size=4, nhin=(0, 0, 1))
chung.den('AREA', (0, 3, 3.5), '#C8A0FF', 500, size=8, nhin=(0, 0, 1.4))  # back light on heads and shoulders

pc.hau_ky(sc, ten_vai=[t for t, _, _ in THU_TU], vien_mau='#FFC880', vien_px=5, vien_manh=0.5, bloom=0.4)
pc.render(sc, OUT)

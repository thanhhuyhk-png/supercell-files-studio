"""EP002 cảnh C3 (thử 3D): phễu lốc EF5 rộng ở ngoại ô phía tây Moore, nhìn từ con phố.
Dạng `nem` (nêm rộng) theo thư viện cho Moore 2013, nhưng ít mưa bọc hơn Joplin (lốc Moore nhìn thấy rõ, nhiều mảnh vụn).
Không người, không chữ, không logo, không tên. 0 credit.
  blender -b --factory-startup --python-exit-code 1 -P tap/EP002-moore-2013/3d/c3_lo.py -- <thư mục ra> [--res 100] [--n 90]
"""
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / 'tools' / 'blender' / 'thu-vien-bao'))
import nen  # noqa: E402
import loc  # noqa: E402
import nha  # noqa: E402
import pho  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:]
RA = Path(arg[0])
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100
N = int(arg[arg.index('--n') + 1]) if '--n' in arg else 90

sc = nen.khoi_tao(samples=32, res=RES, gio='bao')
sc.frame_start, sc.frame_end = 1, N
nen.anh_sang('bao_chieu')
pho.nen_dat()
pho.duong(y=9)
pho.hang_cay(y0=110, y1=150)
pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5, nghieng={5: (8, 0), 6: (14, 4)})
# dãy nhà ranch hai bên đường (Moore: khu dân cư một tầng)
N1 = nha.nha_go((9, 24, 0), rz=-8, mau='#A99C86', mai='#3E3634')
nha.nha_go((-15, 27, 0), rz=10, mau='#8FA7AE')
nha.nha_go((30, 34, 0), rz=-4, mau='#B9A88E', hu=1, seed=3)
nha.nha_go((-36, 40, 0), rz=6, mau='#9AA4A6', seed=4)
nha.nha_go((52, 48, 0), rz=-10, mau='#A99C86', hu=1, seed=5)
pho.cay_la('cay-a', (-5, 20, 0), 1.0, 1)
pho.cay_la('cay-b', (20, 22, 0), 1.1, 2)
pho.xe('xe', pho.VO_XE[2], (-8.5, 12.6, 0), rz=2)
pho.vun(tam=(40, 60), rong=40, sau=20, n=40, seed=9)
# lốc: nêm rộng, ít mưa, nhiều bụi và mảnh vụn; trôi chậm về phía máy quay
L = loc.loc('nem', (25, 230, 0), ti_le=3.0, mua=0.05, bui=0.85, manh=170, seed=7)
loc.may_bao((25, 230, 0), cao=L['cao_may'], ti_le_tuong=22 * 3.0)
loc.quay(L, n=N, vong=0.55, troi=(-8, -36))
nha.mai_bay(N1, n=N, len_=5.0, nghieng=22, troi=(-2, 3))
nen.chop([28, 71], loc=(60, 260, 150))
nen.may_quay('day_vao', N, (0, -8, 1.7), (18, 200, 40), lens=24, quang=5, rung=0.07)
nen.render_khung(sc, RA, 1, N)
print('RESULT', RA, N, flush=True)

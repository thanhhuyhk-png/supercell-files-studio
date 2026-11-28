"""EP002 cảnh F6 (thử 3D): sáng hôm sau, một phòng an toàn bê tông trên mặt đất còn nguyên giữa căn nhà đã đổ hết
(FEMA P-1020: phòng an toàn xây và lắp đúng chuẩn bảo vệ người bên trong, kể cả trên mặt đất). Không mặt cắt tường kiểu EP001.
Không người, không chữ, không logo, không tên. 0 credit.
  blender -b --factory-startup --python-exit-code 1 -P tap/EP002-moore-2013/3d/f6_ham.py -- <thư mục ra> [--res 100] [--n 90]
"""
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / 'tools' / 'blender' / 'thu-vien-bao'))
import nen  # noqa: E402
import nha  # noqa: E402
import pho  # noqa: E402
from nen import P, toon  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:]
RA = Path(arg[0])
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100
N = int(arg[arg.index('--n') + 1]) if '--n' in arg else 90

sc = nen.khoi_tao(samples=32, res=RES, gio='ngay')
sc.frame_start, sc.frame_end = 1, N
nen.anh_sang('sau_bao')
pho.nen_dat(mau='#3A3A30')
pho.duong(y=-2)
# căn nhà chính đã đổ hết (còn sàn + vài cột + vụn) và phòng an toàn giữa sàn
nha.nha_go((0, 20, 0), rz=0, hu=2, seed=11, w=12, d=14)
bt = toon.toon(P['betong'], 'be-tong-ham')
thep = toon.toon('#5E6A6E', 'cua-thep')
vien = toon.toon(P['teal'], 'vien-ham')
nen.khoi('ham', -1.3, 1.3, 18.8, 21.4, 0.3, 2.9, bt)
nen.khoi('ham-mai', -1.45, 1.45, 18.65, 21.55, 2.9, 3.1, bt)
nen.khoi('ham-cua', -0.45, 0.45, 18.74, 18.8, 0.35, 2.4, thep)
nen.khoi('ham-vien', -1.46, 1.46, 18.64, 18.7, 3.06, 3.12, vien)
# hàng xóm cũng đổ / mất mái, cây trơ vỏ, cột điện xô, xe lật
nha.nha_go((-20, 24, 0), rz=8, hu=2, seed=12)
nha.nha_go((19, 26, 0), rz=-6, hu=2, seed=13)
nha.nha_go((-36, 38, 0), rz=4, hu=1, seed=14)
nha.nha_go((34, 40, 0), rz=-8, hu=1, seed=15)
pho.vun(tam=(0, 16), rong=26, sau=18, n=70, seed=21)
pho.vun(tam=(-14, 30), rong=30, sau=20, n=50, seed=22)
pho.cay_tro('tro-a', (-8, 12, 0), seed=3)
pho.cay_tro('tro-b', (10, 30, 0), seed=4, cao=5.0)
pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=42, nghieng={3: (22, 0), 4: (35, 6), 6: (12, -4)})
pho.xe('xe-lat', pho.VO_XE[1], (7.5, 13, 0), rz=40, lat=True)
nen.may_quay('quay_quanh', N, (-11, 2, 3.4), (0, 20, 1.5), lens=34, goc=22)
nen.render_khung(sc, RA, 1, N)
print('RESULT', RA, N, flush=True)

"""Cảnh mẫu (khuôn để chép cho từng tập): ghép thư viện thành một cảnh động.
Hoàng hôn dưới chân mây, lốc nêm bị mưa bọc trôi về phía phố, mái nhà gần máy quay bị giật lên, máy quay đẩy vào có rung.
  blender -b --factory-startup --python-exit-code 1 -P tools/blender/thu-vien-bao/canh_mau.py -- <thư mục ra> [--res 50] [--n 72]
Ra <thư mục>/####.png; ghép mp4 bằng ffmpeg (-framerate 30). Ghép vào Remotion như cảnh O1i của EP001
(studio/public/<tập>/3d/<cảnh>/####.jpg + <Img> trong shots.tsx)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nen  # noqa: E402
import loc  # noqa: E402
import nha  # noqa: E402
import pho  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:]
RA = Path(arg[0])
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 50
N = int(arg[arg.index('--n') + 1]) if '--n' in arg else 72

sc = nen.khoi_tao(samples=32, res=RES, gio='hoang-hon')
sc.frame_start, sc.frame_end = 1, N
nen.anh_sang('hoang_hon')
pho.nen_dat()
pho.duong(y=9)
pho.hang_cay()
pho.cot_dien([k * 22 - 6 for k in range(-4, 6)], y=14.5)
N1 = nha.nha_go((9, 24, 0), rz=-8, mau='#B9A88E', mai='#4A3C38')
nha.nha_go((-16, 28, 0), rz=10)
nha.nha_di_dong((-40, 40, 0), rz=80)
pho.cay_la('cay-a', (-5, 21, 0), 1.0, 1)
pho.xe('xe', pho.VO_XE[2], (-8.5, 12.6, 0), rz=2)
L = loc.loc('nem', (10, 200, 0), ti_le=2.6)
loc.may_bao((10, 200, 0), cao=L['cao_may'], ti_le_tuong=22 * 2.6)
loc.quay(L, n=N, vong=0.5, troi=(-6, -30))
nha.mai_bay(N1, n=N, len_=4.5, nghieng=18, troi=(-1.5, 2))
nen.may_quay('day_vao', N, (0, -6, 1.8), (6, 160, 34), lens=26, quang=4, rung=0.05)
nen.render_khung(sc, RA, 1, N)
print('RESULT', RA, N, flush=True)

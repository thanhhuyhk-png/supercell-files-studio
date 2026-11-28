"""Render bảng mẫu của thư viện 3D bão để xem nhanh/kiểm sau mỗi lần sửa.
  blender -b --factory-startup --python-exit-code 1 -P tools/blender/thu-vien-bao/bang_mau.py -- <nhóm> <thư mục ra> [--res 50]
nhóm: loc | nha0 | nha1 | nha2 | dao_cu | sa_ban_tang_ham | sa_ban_phong_an_toan | sa_ban_khong
      | sang_bao_chieu | sang_hoang_hon | sang_dem_set | sang_sau_bao
Ghi <thư mục>/<nhóm>.png, in RESULT."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nen  # noqa: E402
import loc as L_  # noqa: E402
import nha  # noqa: E402
import pho  # noqa: E402
import sa_ban  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:]
NHOM, RA = arg[0], Path(arg[1])
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 50
t0 = time.time()
sc = nen.khoi_tao(samples=32, res=RES)

if NHOM == 'loc':
    nen.anh_sang('bao_chieu')
    pho.nen_dat()
    pho.hang_cay(y0=170, y1=200, rong=300)
    for x, k in zip((-150, -50, 50, 150), ('nem', 'non', 'day', 'nhieu_xoay')):
        L_.loc(k, (x, 200, 0), ti_le=1.4, ten=f'lo-{k}')
    L_.may_bao((0, 200, 0), cao=L_.CAO * 1.4, rong=400, tuong=False)
    nen.chung.may((0, 20, 4), (0, 200, 32), lens=24, fstop=None)
elif NHOM.startswith('nha'):
    hu = int(NHOM[-1])
    nen.anh_sang('bao_chieu' if hu == 0 else 'sau_bao')
    pho.nen_dat()
    nha.cua_hang_hop((-62, 120, 0), rz=8, hu=hu)
    nha.truong_hoc((22, 135, 0), rz=-6, hu=hu, w=50)
    nha.benh_vien((95, 175, 0), rz=-14, hu=hu)
    nha.nha_go((-22, 40, 0), rz=18, hu=hu)
    nha.nha_di_dong((10, 45, 0), rz=-70, hu=hu)
    nen.chung.may((-6, -8, 18), (8, 110, 6), lens=24, fstop=None)
elif NHOM == 'dao_cu':
    nen.anh_sang('sau_bao')
    pho.nen_dat()
    pho.duong(y=2.5, dai=120, rong=7)
    pho.xe('xe1', pho.VO_XE[1], (-6, 2.0, 0), rz=-10)
    pho.xe('xe2', pho.VO_XE[0], (-1, 9, 0), rz=35, lat=True)
    pho.cay_la('cay1', (6, 12, 0), 1.0, 2)
    pho.cay_tro('cay2', (12, 9, 0), seed=11, cao=5)
    pho.cot_dien([-30, -10, 10, 30], y=16)
    pho.vun((2, 6), rong=16, sau=6, n=30)
    nen.chung.may((-4, -14, 3.0), (2, 10, 2.5), lens=24, fstop=None)
elif NHOM.startswith('sa_ban_'):
    nen.anh_sang('bao_chieu')
    sa_ban.mat_cat(NHOM[len('sa_ban_'):])
    L = L_.loc('nem', (-24, 120, 0), ti_le=2.4)
    L_.may_bao((-24, 120, 0), cao=L['cao_may'], tuong=False)
    nen.chung.may((-4.5, -19, 0.5), (-2.5, 60, 9.5), lens=22, fstop=None)
elif NHOM.startswith('sang_'):
    nen.anh_sang(NHOM[len('sang_'):])
    pho.nen_dat()
    pho.duong()
    pho.hang_cay()
    nha.nha_go((-14, 28, 0), rz=8)
    nha.nha_go((16, 32, 0), rz=-12, mau='#B9A88E', mai='#4A3C38')
    pho.cay_la('cay-a', (-4, 22, 0), 1.0, 1)
    pho.cot_dien([k * 22 - 6 for k in range(-4, 6)])
    L = L_.loc('non', (20, 230, 0), ti_le=2.8)
    L_.may_bao((20, 230, 0), cao=L['cao_may'])
    if NHOM == 'sang_dem_set':
        nen.chop([1])
    nen.chung.may((0, -4, 1.9), (10, 220, 48), lens=26, fstop=None)
else:
    raise SystemExit(f'nhóm lạ: {NHOM}')

out = nen.render_anh(sc, RA / f'{NHOM}.png')
print('RESULT', NHOM, out, round(time.time() - t0, 1), 's', flush=True)

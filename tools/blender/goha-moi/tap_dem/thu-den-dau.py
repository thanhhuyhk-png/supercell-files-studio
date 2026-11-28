"""Thử nhanh sáu nấc đèn đầu cột dầu cạnh nhau (một ảnh), để soát mực đọc được bằng mắt.

    blender -b --factory-startup --python-exit-code 1 -P thu-den-dau.py -- [--bac nhap]
Ra: studio/out/goha-moi/tap-dem/thu/den-dau-6-nac.png
"""
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import anh_sang as AS  # noqa: E402
import nhan_vat as NV  # noqa: E402
from the_gioi import loi  # noqa: E402
import den_dau  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BAC = argv[argv.index('--bac') + 1] if '--bac' in argv else 'nhap'

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
AS.cai_render(sc, BAC)
loi.mat_phang('san', (12, 6), (0, 1, 0), loi.vl('#1A1420', 0.8))
loi.hop('tuong', (12, 0.1, 4), (0, 2.5, 2), loi.vl('#211A2A', 0.9), bo=0)
for i, nac in enumerate(den_dau.NAC):
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(-3.0 + 1.2 * i, 0, 0), xoay_z=0)
    NV.dat_tu_the(r, 'dung', 1, dai=0)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False)
    den_dau.dat_muc(r, nac, 1)
    loi.chu(f'nhan-{i}', nac, (-3.0 + 1.2 * i, -0.3, 0.05), 0.12, loi.sang('#FFFFFF', 2.0), xoay=(0, 0, 0))
cam = loi.may((0, -7.5, 1.1), (0, 0, 0.9), 40, None)
AS.ap_preset(sc, 'dem-mot-den', tam=(0, 0, 1.0), cam=cam, muc=float(argv[argv.index('--muc') + 1]) if '--muc' in argv else -1.5)
if '--key' in argv:
    AS.den(sc, 'key', 'AREA', (2.0, -2.5, 2.6), '#A8B8D8', 900, size=2.0, nhin=(0, 0, 1.2))
sc.frame_set(1)
ra = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'thu'
ra.mkdir(parents=True, exist_ok=True)
t = AS.render_khung(sc, ra / 'den-dau-6-nac.png', 1)
print(f'THOI-GIAN thu-den-dau {t:.1f}s', flush=True)

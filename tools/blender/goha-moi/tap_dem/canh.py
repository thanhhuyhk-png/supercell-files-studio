"""Tập "Thức trắng đêm trước ngày lớn" (EN): render MỘT cảnh chuyển động S01..S27 ra chuỗi PNG.

    blender -b --factory-startup --python-exit-code 1 -P canh.py -- --shot S08 [--bac nhap|thu|chot] [--res 40] [--samples 16]
        [--tu 0 --den 62] [--buoc 1] (dải khung cục bộ, bước nhảy để thử nhanh) [--out <thư mục>]

Số khung và mốc lời của mỗi cảnh lấy từ studio/out/goha-moi/tap-dem/nhip.json (do nhip.py sinh từ giọng đã đọc).
Khung cục bộ 0..n-1 render từ khung Blender 1..n. Mỗi nhóm bối cảnh là một module riêng, có bảng SHOTS {id: hàm}:
    canh_phong_dem.py (S01–S07) · canh_phong_sang.py (S10, S18, S21, S22) · canh_so_do.py (S08, S09, S19, S20)
    canh_tong_dai.py (S11, S12) · canh_bep.py (S13–S17) · canh_hop.py (S23–S27)
Hàm cảnh: fn(sc, c) -> camera. `c` là dict của cảnh trong nhip.json, có thêm c['n'] (số khung), c['loi_khung'] = [đầu, cuối]
khung cục bộ của lời (hoặc None), c['k'] = hàm đổi khung cục bộ -> khung Blender. Hàm cảnh tự đặt keyframe cho máy, người, đèn,
đèn đầu, màn hình suốt 1..n (mọi cảnh có chuyển động liên tục). Ra: <out>/<id>/f_NNNN.png (NNNN = khung cục bộ).
"""
import importlib
import json
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import anh_sang as AS  # noqa: E402
from the_gioi import loi  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


TAP = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
NHOM = ('canh_phong_dem', 'canh_phong_sang', 'canh_so_do', 'canh_tong_dai', 'canh_bep', 'canh_hop')


def tim_ham(shot):
    for ten in NHOM:  # chỉ nạp module có nhắc tên cảnh: module của nhóm khác đang sửa dở không làm hỏng lượt render này
        p = HERE / f'{ten}.py'
        if not p.exists() or f"'{shot}'" not in p.read_text(encoding='utf-8'):
            continue
        m = importlib.import_module(ten)
        if shot in getattr(m, 'SHOTS', {}):
            return m.SHOTS[shot]
    raise SystemExit(f'Không module nào trong {NHOM} có cảnh {shot}')


def main():
    shot = arg('--shot')
    bac = arg('--bac', 'nhap')
    nhip = json.loads((TAP / 'nhip.json').read_text(encoding='utf-8'))
    c = dict(next(x for x in nhip['canh'] if x['id'] == shot))
    c['k'] = lambda i: i + 1
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    kw = dict(res=arg('--res', 40 if bac == 'nhap' else None, int), samples=arg('--samples', None, int))
    AS.cai_render(sc, bac, **{k: v for k, v in kw.items() if v})
    loi.NGON_NGU = 'en'
    sc.frame_start, sc.frame_end = 1, c['n']
    cam = tim_ham(shot)(sc, c)
    sc.camera = cam
    d = Path(arg('--out', str(TAP / 'canh' / bac))) / shot
    d.mkdir(parents=True, exist_ok=True)
    i0, i1, buoc = arg('--tu', 0, int), arg('--den', c['n'] - 1, int), arg('--buoc', 1, int)
    t0, dem = time.perf_counter(), 0
    for i in range(i0, i1 + 1, buoc):
        sc.frame_set(c['k'](i))
        AS.dat_khung_hat(sc, c['k'](i))
        AS.render_khung(sc, d / f'f_{i:04d}.png', c['k'](i))
        dem += 1
        if dem % 10 == 1:
            print(f'KHUNG {shot} {i}/{c["n"]}', flush=True)
    tg = time.perf_counter() - t0
    print(f'THOI-GIAN {shot}: {tg / max(dem, 1):.2f}s mỗi khung, {dem} khung, tổng {tg:.0f}s '
          f'({sc.render.resolution_percentage}%, {sc.eevee.taa_render_samples} mẫu)', flush=True)


main()

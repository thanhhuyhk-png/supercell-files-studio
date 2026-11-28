"""Đo thời gian render mỗi khung (100 %, FHD) theo preset và theo từng tính năng, và quét số mẫu (samples) kèm độ nhiễu.

  python -I do_thoi_gian.py [--preset a,b] [--khung-sau 3]      # bảng: đầy đủ / không sương / không DOF / trần
  python -I do_thoi_gian.py --quet-mau phong-lon-suong          # nhiễu và giây theo số mẫu 8..128 so với bản 256 mẫu
Ghi studio/out/goha-moi/anh-sang/thoi-gian/*.json. Số giây là khung SAU khung đầu (khung đầu thêm ~1 s biên dịch shader).
Mỗi lần chỉ MỘT tiến trình Blender. Số đo phụ thuộc máy đang rảnh hay bận (ghi nvidia-smi + số tiến trình Blender kèm theo).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import do_anh  # noqa: E402
import so_anh  # noqa: E402

OUT = Path(__file__).resolve().parents[4] / 'studio' / 'out' / 'goha-moi' / 'anh-sang' / 'thoi-gian'


def lay(ten, mac_dinh=None):
    a = sys.argv
    return a[a.index(ten) + 1] if ten in a else mac_dinh


def chay(ten, them, tag, khung_sau=0):
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = ['<THU_MUC_TOOLS>/Blender/blender.exe', '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(HERE / 'thu_anh_sang.py'), '--',
           '--preset', ten, '--out', str(OUT), '--tag', tag, '--bac', 'chot', '--thoi-gian', str(khung_sau), *them]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit(r.stdout[-1500:] + r.stderr[-1500:])
    return json.loads((OUT / f'{tag}-{ten}.json').read_text(encoding='utf-8'))


def may_ban():
    n = subprocess.run('tasklist', capture_output=True, text=True).stdout.lower().count('blender.exe')
    g = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,memory.used', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()
    return dict(tien_trinh_blender_khac=n, gpu=g)


def bang(ds, khung_sau):
    kq = {}
    for ten in ds:
        d = {}
        for nhan, them in (('day_du', []), ('khong_suong', ['--khong-suong']), ('khong_dof', ['--khong-dof']),
                           ('tran', ['--khong-suong', '--khong-dof'])):
            j = chay(ten, them, f'tg-{nhan}', khung_sau)
            d[nhan] = dict(khung_dau=j['giay_khung_dau'], khung_sau=j.get('giay_tb_khung_sau'))
            print(f'{ten:16s} {nhan:12s} khung đầu {j["giay_khung_dau"]:5.2f}s  khung sau {j.get("giay_tb_khung_sau")}s', flush=True)
        kq[ten] = d
    return kq


def quet_mau(ten):
    ref = None
    kq = []
    for n in (256, 8, 16, 32, 64, 128):
        j = chay(ten, ['--mau', str(n)], f'mau{n}', 2)
        png = OUT / f'mau{n}-{ten}.png'
        a = do_anh.doc(png)
        if n == 256:
            ref = a
        mse = float(((a - ref) ** 2).mean()) if ref is not None else 0.0
        psnr = 99.0 if mse == 0 else float(10 * np.log10(1 / mse))
        kq.append(dict(mau=n, khung_sau=j.get('giay_tb_khung_sau'), khung_dau=j['giay_khung_dau'], psnr_db=round(psnr, 1)))
        print(f'{ten} {n:4d} mẫu: khung sau {j.get("giay_tb_khung_sau")}s  PSNR so với 256 mẫu {psnr:.1f} dB', flush=True)
    return kq


if __name__ == '__main__':
    mb = may_ban()
    print('máy:', mb)
    if '--quet-mau' in sys.argv:
        kq = {lay('--quet-mau'): quet_mau(lay('--quet-mau'))}
        ra = OUT / f'quet-mau-{lay("--quet-mau")}.json'
    else:
        kq = bang(lay('--preset', ','.join(so_anh.DICH)).split(','), int(lay('--khung-sau', '3')))
        ra = OUT / 'bang-thoi-gian.json'
    ra.write_text(json.dumps(dict(may=mb, kq=kq), ensure_ascii=False, indent=1), encoding='utf-8')

"""Chạy một vòng thử: render các preset bằng cảnh thử (mỗi lần MỘT tiến trình Blender), đo, dựng ảnh so + bảng JSON.

  python -I chay_vong.py --tag vong1 [--preset a,b] [--bac thu|chot] [--thoi-gian 3] [-- <tham số thêm cho thu_anh_sang.py>]
Ghi vào studio/out/goha-moi/anh-sang/<tag>/: <preset>.png, so-<preset>.jpg, <preset>.json, tong-<tag>.json.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import do_anh  # noqa: E402,F401
import so_anh  # noqa: E402

BLENDER = '<THU_MUC_TOOLS>/Blender/blender.exe'
OUT = Path(__file__).resolve().parents[4] / 'studio' / 'out' / 'goha-moi' / 'anh-sang'


def lay(ten, mac_dinh=None):
    a = sys.argv
    return a[a.index(ten) + 1] if ten in a else mac_dinh


def main():
    tag = lay('--tag', 'vong1')
    ds = lay('--preset', ','.join(so_anh.DICH)).split(',')
    bac = lay('--bac', 'thu')
    tg = lay('--thoi-gian', '0')
    them = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = OUT / tag
    out.mkdir(parents=True, exist_ok=True)
    tong = {}
    for ten in ds:
        t0 = time.perf_counter()
        cmd = [BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(HERE / 'thu_anh_sang.py'), '--',
               '--preset', ten, '--out', str(out), '--tag', 'r', '--bac', bac, '--thoi-gian', tg, *them]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            raise SystemExit(f'{ten}: Blender lỗi')
        png = out / f'{ten}.png'
        (out / f'r-{ten}.png').replace(png)
        j = json.loads((out / f'r-{ten}.json').read_text(encoding='utf-8'))
        (out / f'r-{ten}.json').unlink()
        kq, ok, d = so_anh.so(ten, png, out / f'so-{ten}.jpg', nhan=tag)
        tong[ten] = dict(do=d, so=kq, dat=ok, render=j)
        print(f"{ten:16s} Y {d['y']:.3f} ({kq['y']['lech_pct']:+.0f}%)  đen {d['gan_den']:.1f} ({kq['gan_den']['lech_pct']:+.0f}%)  "
              f"đậm {d['dam']:.1f} ({kq['dam']['lech_pct']:+.0f}%)  {'ĐẠT' if ok else 'chưa'}  khung đầu {j['giay_khung_dau']}s"
              f"{'  khung sau ' + str(j.get('giay_tb_khung_sau')) + 's' if j.get('giay_tb_khung_sau') else ''}  [{time.perf_counter() - t0:.0f}s cả tiến trình]")
    (out / f'tong-{tag}.json').write_text(json.dumps(tong, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()

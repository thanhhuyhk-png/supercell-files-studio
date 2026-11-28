"""Tự chỉnh 3 núm cho một preset bằng số đo thật: muc (độ sáng đèn, stop), toe (ép đen sâu), bao_hoa (độ đậm màu), sao cho
Y, % gần đen, % màu đậm đều nằm trong ±20 % đích của loại cảnh (so_anh.DICH). Dò từng núm (coordinate search), mỗi lần
render cảnh thử ở 50 %. In ra bộ núm tốt nhất để ghi vào PRESETS (muc ở cấp preset, toe + bao_hoa trong 'hau_ky').

  python -I tu_chinh.py <preset> [--vong 4] [--muc 0 --toe 0.02 --bao-hoa 1.0]   (giá trị khởi đầu)
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import do_anh  # noqa: E402
import so_anh  # noqa: E402

OUT = Path(__file__).resolve().parents[4] / 'studio' / 'out' / 'goha-moi' / 'anh-sang' / '_tuchinh'


def lay(ten, mac_dinh):
    a = sys.argv
    return type(mac_dinh)(a[a.index(ten) + 1]) if ten in a else mac_dinh


def render(ten, muc, toe, bh, tuy_them):
    OUT.mkdir(parents=True, exist_ok=True)
    tuy = {'muc': muc, 'hau_ky': {'toe': toe, 'bao_hoa': bh}} | tuy_them
    cmd = ['<THU_MUC_TOOLS>/Blender/blender.exe', '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(HERE / 'thu_anh_sang.py'),
           '--', '--preset', ten, '--out', str(OUT), '--tag', 'tc', '--tuy', json.dumps(tuy)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit(r.stdout[-1500:] + r.stderr[-1500:])
    return OUT / f'tc-{ten}.png'


def loi(ten, d):
    kq, _ = so_anh.dat(ten, d)
    return [(kq[k]['mine'] - kq[k]['dich']) / so_anh.tol(k, kq[k]['dich']) for k in ('y', 'gan_den', 'dam')]


def main():
    ten = sys.argv[1]
    muc, toe, bh = lay('--muc', 0.0), lay('--toe', 0.02), lay('--bao-hoa', 1.0)
    tuy_them = json.loads(lay('--tuy', '{}'))
    gioi = dict(muc=(-2.0, 2.5), toe=(0.0, 0.07), bh=(0.7, 1.6))
    buoc = dict(muc=0.4, toe=0.02, bh=0.12)

    def danh_gia(m, t, b):
        d = do_anh.do(render(ten, m, t, b, tuy_them))
        e = loi(ten, d)
        return sum(x * x for x in e), e, d
    best = danh_gia(muc, toe, bh)
    print(f'  khởi đầu muc={muc} toe={toe} bh={bh}: lỗi {best[0]:.2f} {[round(x, 2) for x in best[1]]}', flush=True)
    for vong in range(lay('--vong', 5)):
        doi = False
        for k in (('muc', 'toe') if '--co-dinh-bh' in sys.argv else ('muc', 'toe', 'bh')):
            for hs in (+1, -1):
                cur = dict(muc=muc, toe=toe, bh=bh)
                cur[k] = min(max(cur[k] + hs * buoc[k], gioi[k][0]), gioi[k][1])
                if cur[k] == dict(muc=muc, toe=toe, bh=bh)[k]:
                    continue
                kq = danh_gia(cur['muc'], cur['toe'], cur['bh'])
                if kq[0] < best[0] - 1e-3:
                    best, muc, toe, bh, doi = kq, cur['muc'], cur['toe'], cur['bh'], True
                    print(f'  vòng {vong + 1}: muc={muc:.2f} toe={toe:.3f} bh={bh:.2f}: lỗi {best[0]:.2f} {[round(x, 2) for x in best[1]]}', flush=True)
                    break
        if max(abs(x) for x in best[1]) < 0.75:
            break
        if not doi:
            for k in buoc:
                buoc[k] /= 2
    d = best[2]
    print(f'KẾT QUẢ {ten}: muc={muc:.2f} toe={toe:.3f} bao_hoa={bh:.2f} | Y {d["y"]:.3f} đen {d["gan_den"]:.1f} đậm {d["dam"]:.1f} | '
          f'sai số chuẩn hoá (|x|<=1 là đạt) {[round(x, 2) for x in best[1]]}')


if __name__ == '__main__':
    main()

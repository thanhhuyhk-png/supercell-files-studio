"""Tổng hợp số đo từng cảnh của một lần dựng animatic.py --chay (look toon): cổng sáng vai chính, trượt chân,
nhấp nháy, cú máy.

  python -X utf8 -I tools/kiem/tong-hop-canh.py <thư mục chay (c###/, c###.json…)> [<ra.json>]

Cổng sáng: mỗi khung đầu cú máy có ####.png.json (hộp màn hình của vai, toon.khung_vai): độ sáng trung bình phần lõi
60 % của đầu so với vòng nền quanh cả người (cách của so_khung.py sang-vai); đạt khi đầu ≥ nền + 10. Một cảnh đạt khi
mọi vai có tên đủ lớn (hộp ≥ 6 px) ở mọi khung đo đều đạt.
Trượt chân: c###-chan.json (tốc độ chân trụ mm/khung); in trung vị và p90 của các trung vị/p90 từng người đi.
Nhấp nháy: độ sáng trung bình mỗi khung (ảnh thu 96×54); khung nhấp nháy khi nó vọt lên rồi về ngay (hai bước liền
nhau ngược dấu, mỗi bước > 3 lần trung vị và > 2), và không nằm trong ±2 khung quanh chỗ cắt (c###-shot.json; cú quét nhoè). Người rơi (roi*) không tính
trượt chân.
"""
import json
import statistics
import sys
from pathlib import Path

from PIL import Image, ImageStat


def sang_vai(png: Path) -> dict:
    hop = json.loads(Path(str(png) + '.json').read_text(encoding='utf-8'))
    im = Image.open(png).convert('L')
    ra = {}

    def tb(b, co=0.6):
        x0, y0, x1, y1 = b
        if x1 - x0 < 4 or y1 - y0 < 4:  # the head is (almost) off the frame
            return float('nan')
        dx, dy = (x1 - x0) * (1 - co) / 2, (y1 - y0) * (1 - co) / 2
        k = im.crop((round(x0 + dx), round(y0 + dy), round(x1 - dx), round(y1 - dy)))
        return ImageStat.Stat(k).mean[0] if k.width and k.height else float('nan')

    for ten, b in hop.items():
        if '/' in ten or b[2] - b[0] < 6 or b[3] - b[1] < 6 or ten + '/dau' not in hop:
            continue
        x0, y0, x1, y1 = b
        pad = max(16, (x1 - x0) // 2)
        v = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
        k = im.crop((x0, y0, x1, y1))
        sv, sk = ImageStat.Stat(v), ImageStat.Stat(k)
        nv, nk = v.width * v.height, k.width * k.height
        if nv - nk <= 0:
            continue
        quanh = (sv.sum[0] - sk.sum[0]) / (nv - nk)
        v_dau = tb(hop[ten + '/dau'])
        if v_dau == v_dau:  # not NaN
            ra[ten] = round(v_dau - quanh, 1)
    return ra


def main() -> None:
    goc = Path(sys.argv[1])
    kq = {'canh': {}}
    sang_dat = sang_co = 0
    chan_tv, chan_p90 = [], []
    nhay_tong = 0
    for j in sorted(goc.glob('c[0-9][0-9][0-9].json')):
        k = j.stem
        d = goc / k
        if not d.is_dir():
            continue
        c = {}
        sang = {}
        for p in sorted(d.glob('*.png.json')):
            for ten, v in sang_vai(d / p.name[:-5]).items():
                sang.setdefault(ten, []).append(v)
        if sang:
            sang_co += 1
            c['sang'] = {t: min(v) for t, v in sang.items()}
            c['sang_dat'] = all(min(v) >= 10 for v in sang.values())
            sang_dat += c['sang_dat']
        ch = goc / f'{k}-chan.json'
        if ch.exists():
            cj = json.loads(ch.read_text(encoding='utf-8'))
            c['chan'] = cj
            for ten_, v in cj.items():
                if ten_.startswith('roi'):  # people falling from the sky: not walking, no stance foot
                    continue
                chan_tv.append(v['chan_tru_trung_vi_mm'])
                chan_p90.append(v['chan_tru_p90_mm'])
        sh = goc / f'{k}-shot.json'
        dau = {s[0] for s in json.loads(sh.read_text(encoding='utf-8'))['shot']} if sh.exists() else {1}
        c['so_cu_may'] = len(dau)
        lum = [ImageStat.Stat(Image.open(p).convert('L').resize((96, 54))).mean[0] for p in sorted(d.glob('[0-9][0-9][0-9][0-9].png'))]
        ds_ = [b - a for a, b in zip(lum, lum[1:])]
        dl = [abs(v) for v in ds_]
        if dl:
            tv = statistics.median(dl)
            ng = max(2.0, 3 * tv)
            gan_cat = {f + k for f in dau if f > 1 for k in range(-2, 3)}  # a cut and its whip-pan frames
            # a flash: a jump out and straight back (a one-frame spike), not a steady change such as a hand passing
            nhay = [i + 2 for i in range(len(ds_) - 1) if abs(ds_[i]) > ng and abs(ds_[i + 1]) > ng
                    and ds_[i] * ds_[i + 1] < 0 and (i + 2) not in gan_cat]
            c['nhay'] = nhay
            nhay_tong += len(nhay)
        c['so_khung'] = len(lum)
        kq['canh'][k] = c
    q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(len(xs) * p))] if xs else None  # noqa: E731
    kq['tong'] = {'so_canh': len(kq['canh']), 'cong_sang': f'{sang_dat}/{sang_co}',
                  'truot_chan_trung_vi_cua_trung_vi_mm': q(chan_tv, 0.5), 'truot_chan_p90_cua_p90_mm': q(chan_p90, 0.9),
                  'so_nguoi_di_do': len(chan_tv), 'khung_nhap_nhay': nhay_tong,
                  'so_cu_may': sum(c['so_cu_may'] for c in kq['canh'].values())}
    print(json.dumps(kq['tong'], ensure_ascii=False))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')


main()

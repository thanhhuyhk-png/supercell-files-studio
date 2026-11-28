"""Đo cuộn bằng ĐÚNG hàm đo của skill QC (qc_lib.metrics) trên file mp4 đã ghép, theo cắt cảnh; vẽ độ sáng từng khung trước/sau.
    python do-so-v10.py <video.mp4> [<video-truoc.mp4>]  -> so-do-qc-<bản>.json, do-sang-tung-khung-<bản>.png (cạnh file video)
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path.home() / '.reelcrew' / 'my-skills' / 'visual-qc-vs-reference' / 'scripts'))
from qc_lib import metrics  # noqa: E402

CAT = [('s1', 0, 54), ('s1b', 54, 72), ('s2', 72, 102), ('s3a', 102, 140), ('s3b', 140, 162), ('s4', 162, 228), ('s5', 228, 264),
       ('s6', 264, 318), ('s7', 318, 360)]


def PHIEN(video):
    import re
    return re.search(r'-(v\d+)\.mp4$', video.name).group(1)


def doc(video):
    # đúng đường của QC: khung JPG do sample_frames.py băm (30 khung/giây) rồi qc_lib.image_metrics
    # (thư mục khung nằm cạnh file video: v9/tmp-khung-<v9|v8>)
    from qc_lib import image_metrics
    ver = PHIEN(video)
    d = video.parent / ver / f'tmp-khung-{ver}'
    return [image_metrics(d / f'f_{k:06d}.jpg') for k in range(360)]


def tong(ms):
    return {k: round(float(np.mean([m[k] for m in ms])), 4 if k in ('luma', 'center', 'edge') else 2) for k in ('luma', 'near_black', 'saturated', 'center', 'edge')}


def dao_dong(y):
    y = np.asarray(y, dtype=np.float64)
    if len(y) < 7:
        return None
    ma = np.convolve(y, np.ones(5) / 5, mode='valid')
    d = y[2:-2] - ma
    return round(float(np.std(d) / y.mean() * 100), 3)


def main():
    video = Path(sys.argv[1])
    truoc = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    ms = doc(video)
    out = dict(file=video.name, so_khung=len(ms), ca_cuon=tong(ms), canh={n: tong(ms[a:b]) for n, a, b in CAT},
               cung_12_giay_k0_k30_k330=tong([ms[k] for k in range(0, 360, 30)]),
               dao_dong_sang_phan_tram={n: dao_dong([m['luma'] for m in ms[a:b]]) for n, a, b in CAT})
    ys = [m['luma'] for m in ms]
    series = {'sau': ys}
    if truoc:
        mt = doc(truoc)
        series['truoc'] = [m['luma'] for m in mt]
        out['dao_dong_sang_phan_tram_truoc'] = {n: dao_dong(series['truoc'][a:b]) for n, a, b in CAT}
        out['canh_truoc'] = {n: tong(mt[a:b]) for n, a, b in CAT}
    json.dump(out, open(video.parent / f'so-do-qc-{PHIEN(video)}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(14, 7))
    for k, v in series.items():
        ax[0].plot(v, label=k, lw=1)
        ax[1].plot(range(54, 72), v[54:72], marker='o', label=k, lw=1)
    for _, a, _b in CAT:
        ax[0].axvline(a, color='gray', lw=0.4)
    ax[0].set_title('Độ sáng trung bình từng khung (toàn cuộn)')
    ax[1].set_title('Cận đồng hồ s1b k54-71')
    ax[0].legend()
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(video.parent / f'do-sang-tung-khung-{PHIEN(video)}.png', dpi=90)
    print(json.dumps(out, ensure_ascii=False))


main()

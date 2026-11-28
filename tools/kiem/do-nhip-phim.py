"""Đo nhịp đổi hình của cả phim theo hai thước đã dùng để so Goha với kênh mẫu, có tách phần 3D và từng cảnh.

  python -X utf8 -I tools/kiem/do-nhip-phim.py <video> <cat.json> <animatic-canh.json> [<ra.json>]

<cat.json>: chỗ cắt của chính video này (tools/kiem/dem-cat-canh.py). Bảng cảnh chỉ dùng để chia giây theo cảnh (giờ
phim cùng giờ với mẫu, nên đặt được lên cả hai bên) và để biết cảnh nào là đồ hoạ.
Thước, đều trên khung 320×180 xám, độ lệch = trung bình |điểm ảnh| (0..255):
  1 s     : khung giữa mỗi giây so với giây trước; giây "ít đổi" khi < 5 (thước của do-lech-1s.py)
  0,25 s  : 4 khung/giây, bước "ít đổi" khi < 3; bản "trong cú máy" bỏ các bước vắt qua một chỗ cắt
Mỗi thước in cho cả phim và cho phần cảnh 3D (bỏ cảnh đồ hoạ); 0,25 s còn in trung vị từng cảnh (để tìm cảnh yếu).
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H = 320, 180


def khung(video: str, fps: float) -> np.ndarray:
    cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)


def tom(xs: list[float], nguong: float) -> dict:
    if not xs:
        return {'so_buoc': 0}
    return {'so_buoc': len(xs), 'ti_le_it_doi': round(sum(v < nguong for v in xs) / len(xs), 3),
            'trung_vi': round(statistics.median(xs), 2)}


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    video, cat_p, bang_p = sys.argv[1:4]
    cat = json.loads(Path(cat_p).read_text(encoding='utf-8'))['giay_cat']
    bang = json.loads(Path(bang_p).read_text(encoding='utf-8'))
    canh_tai = lambda t: next((c for c in bang if c['bat_dau'] <= t < c['bat_dau'] + c['dai']), bang[-1])  # noqa: E731
    la_3d = lambda t: canh_tai(t)['bo_canh'] != 'do-hoa'  # noqa: E731
    # 1 s: fps=1 picks the frame at the middle of each second
    f1 = khung(video, 1)
    d1 = [(i, float(np.abs(f1[i] - f1[i - 1]).mean())) for i in range(1, len(f1))]
    ra = {'video': video, '1s': {'ca_phim': tom([v for _, v in d1], 5.0),
                                'phan_3d': tom([v for i, v in d1 if la_3d(i - 0.5) and la_3d(i + 0.5)], 5.0)}}
    f4 = khung(video, 4)
    buoc = []  # (t0, t1, diff, crosses a cut)
    for i in range(1, len(f4)):
        t0, t1 = (i - 1) / 4 + 0.125, i / 4 + 0.125
        qua_cat = any(t0 - 1 / 30 < g <= t1 + 1 / 30 for g in cat)
        buoc.append((t0, t1, float(np.abs(f4[i] - f4[i - 1]).mean()), qua_cat))
    ra['0.25s'] = {
        'ca_phim_co_cat': tom([d for *_, d, _ in buoc], 3.0),
        'ca_phim_trong_cu_may': tom([d for *_, d, c in buoc if not c], 3.0),
        'phan_3d_co_cat': tom([d for t0, t1, d, _ in buoc if la_3d(t0) and la_3d(t1)], 3.0),
        'phan_3d_trong_cu_may': tom([d for t0, t1, d, c in buoc if not c and la_3d(t0) and la_3d(t1)], 3.0),
    }
    tung = {}
    for t0, t1, d, c in buoc:
        k = canh_tai(t0)
        if c or k is not canh_tai(t1):
            continue
        tung.setdefault(k['canh'], []).append(d)
    ra['tung_canh_0.25s'] = {str(k): {'trung_vi': round(statistics.median(v), 2), 'it_doi': round(sum(x < 3 for x in v) / len(v), 3)}
                             for k, v in tung.items()}
    print(json.dumps({k: v for k, v in ra.items() if k != 'tung_canh_0.25s'}, ensure_ascii=False, indent=1))
    if len(sys.argv) > 4:
        Path(sys.argv[4]).write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding='utf-8')


main()

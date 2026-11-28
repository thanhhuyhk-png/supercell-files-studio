"""Đếm chỗ chuyển cảnh (cắt) của một video và số lần cắt mỗi 10 s, cùng một thước cho Goha và kênh mẫu.

  python -X utf8 -I tools/kiem/dem-cat-canh.py <video> [<ra.json>] [--moc <animatic-canh.json>] [--tu 0] [--den 9999]

Giải mã cả video ở 30 khung/giây, thu 160×90 xám. Độ lệch khung = trung bình |điểm ảnh khung i − khung i−1| (0..255).
Một khung là chỗ cắt khi độ lệch ≥ 9 và ≥ 3,2 lần trung vị độ lệch của 7 khung mỗi bên (không tính chính nó); hai chỗ
cắt cách nhau dưới 4 khung tính là một (cú quét nhoè 2 khung chỉ là một lần cắt).
--moc: đối chiếu với mốc cảnh thật trong bảng cảnh (bat_dau), in độ nhạy (bao nhiêu mốc bắt được, lệch ≤ 2 khung) để
hiệu chỉnh ngưỡng; chỉ dùng cho bản Goha, nơi biết đúng chỗ cắt.
In và ghi: tổng số cắt, số cắt mỗi cửa sổ 10 s (trung vị, trung bình, nhỏ nhất, lớn nhất), danh sách giây có cắt.
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H, FPS = 160, 90, 30
NGUONG, BOI, CUA_SO, GOP = 9.0, 3.2, 7, 4


def doc(video: str, tu: float, den: float) -> np.ndarray:
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(tu), '-to', str(den), '-i', video, '-vf', f'fps={FPS},scale={W}:{H},format=gray',
           '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)


def cat(f: np.ndarray) -> tuple[list[int], np.ndarray]:
    d = np.concatenate([[0.0], np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))])
    ra = []
    for i in range(1, len(d)):
        quanh = np.concatenate([d[max(1, i - CUA_SO):i], d[i + 1:i + 1 + CUA_SO]])
        nen = float(np.median(quanh)) if len(quanh) else 0.0
        if d[i] >= NGUONG and d[i] >= BOI * max(nen, 0.5):
            if ra and i - ra[-1] < GOP:
                if d[i] > d[ra[-1]]:
                    ra[-1] = i
                continue
            ra.append(i)
    return ra, d


def main() -> None:
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    lay = lambda k, mac: type(mac)(a[a.index(k) + 1]) if k in a else mac  # noqa: E731
    tu, den = lay('--tu', 0.0), lay('--den', 99999.0)
    moc = lay('--moc', '')
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i - 1].startswith('--'))]
    f = doc(pos[0], tu, den)
    ds, d = cat(f)
    dai = len(f) / FPS
    giay = [round(tu + i / FPS, 2) for i in ds]
    cua = [sum(1 for g in giay if k <= g - tu < k + 10) for k in range(0, int(dai // 10) * 10, 10)]
    kq = {'video': pos[0], 'dai_s': round(dai, 1), 'so_cat': len(ds), 'cat_moi_10s': round(len(ds) / dai * 10, 2),
          'cua_10s': {'trung_vi': statistics.median(cua) if cua else 0, 'trung_binh': round(statistics.mean(cua), 2) if cua else 0,
                      'nho_nhat': min(cua, default=0), 'lon_nhat': max(cua, default=0), 'tung_cua': cua},
          'giay_cat': giay}
    if moc:
        bang = json.loads(Path(moc).read_text(encoding='utf-8'))
        that = [round((c['bat_dau'] - tu) * FPS) for c in bang if tu < c['bat_dau'] < den]
        bat = sum(1 for m in that if any(abs(m - i) <= 2 for i in ds))
        kq['doi_chieu_moc'] = {'so_moc': len(that), 'bat_duoc': bat, 'do_nhay': round(bat / max(1, len(that)), 3)}
    print(json.dumps({k: v for k, v in kq.items() if k != 'giay_cat'}, ensure_ascii=False))
    if len(pos) > 1:
        Path(pos[1]).parent.mkdir(parents=True, exist_ok=True)
        Path(pos[1]).write_text(json.dumps(kq, ensure_ascii=False), encoding='utf-8')


main()

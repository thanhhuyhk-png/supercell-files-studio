"""B5: đo chuyển động từng cảnh trên bản render (không tốn phí).

python tools/kiem/do-chuyen-dong.py <slug> <thu-muc-parts> [--chunk 2000]
Đọc các file pNN.mp4 (phần NN bắt đầu ở khung NN*chunk), giải mã 160x90 xám, tính độ lệch trung bình giữa hai khung
liền nhau (0..255). Gộp theo cảnh trong timeline.json. Báo:
  - TINH: cảnh có đoạn > 3 s mà độ lệch < 0,15 (gần như đứng hình)
  - GIAT: khung giữa cảnh (không phải nhát cắt) lệch > 5 lần trung vị cảnh và > 12 (nhảy hình, nháy)
  - DEN: khung gần như đen toàn phần (trung bình < 4) ngoài đầu/cuối phim
Ghi <thu-muc-parts>/chuyen-dong.json và in bảng tóm tắt.
"""
import json, pathlib, subprocess, sys

import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

slug, parts = sys.argv[1], pathlib.Path(sys.argv[2])
chunk = int(sys.argv[sys.argv.index('--chunk') + 1]) if '--chunk' in sys.argv else 2000
root = pathlib.Path(__file__).resolve().parents[2]
tl = json.loads((root / 'studio/src/episodes' / slug / 'timeline.json').read_text(encoding='utf-8'))
FPS, TOTAL = tl['fps'], tl['total']
w, h = 160, 90

diff = np.full(TOTAL, np.nan)
mean = np.full(TOTAL, np.nan)
for p in sorted(parts.glob('p[0-9][0-9].mp4')):
    start = int(p.stem[1:]) * chunk
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
    n = min(len(fr), TOTAL - start)
    mean[start:start + n] = fr[:n].mean(axis=(1, 2))
    d = np.abs(np.diff(fr[:n], axis=0)).mean(axis=(1, 2))
    diff[start + 1:start + n] = d  # diff[f] = |f - (f-1)|

cuts = set()
for g in tl['segments']:
    cuts.add(g['a'])
rows, flags = [], []
for s in tl['shots']:
    segs = [(g['a'], g['b']) for g in tl['segments'] if g['shot'] == s['id']]
    for a, b in segs:
        d = diff[a + 1:b]
        d = d[~np.isnan(d)]
        if len(d) == 0:
            continue
        med = float(np.median(d))
        # longest run (frames) of near-still
        still = d < 0.15
        run = best = 0
        for x in still:
            run = run + 1 if x else 0
            best = max(best, run)
        jumps = [int(a + 1 + i) for i, x in enumerate(d) if x > max(12, 5 * med) and (a + 1 + i) not in cuts]
        dark = int(np.sum(mean[a:b] < 4))
        r = dict(shot=s['id'], a=a, b=b, s=round((b - a) / FPS, 2), med=round(med, 3), still_s=round(best / FPS, 2), jumps=jumps, dark=dark)
        rows.append(r)
        why = []
        if best / FPS > 3:
            why.append(f'TINH {best / FPS:.1f}s')
        if jumps:
            why.append(f'GIAT {len(jumps)} khung')
        if dark > 0 and a > FPS and b < TOTAL - FPS:
            why.append(f'DEN {dark} khung')
        if why:
            flags.append((s['id'], a, b, ', '.join(why)))

done = int(np.sum(~np.isnan(mean)))
out = parts / 'chuyen-dong.json'
out.write_text(json.dumps(dict(frames_measured=done, total=TOTAL, rows=rows, flags=flags), ensure_ascii=False, indent=1), encoding='utf-8')
meds = [r['med'] for r in rows]
print(f'Đã đo {done}/{TOTAL} khung, {len(rows)} đoạn cảnh. Trung vị độ lệch/khung {np.median(meds):.3f}')
print(f'Đoạn có chuyển động thấp nhất: ' + ', '.join(f"{r['shot']}={r['med']}" for r in sorted(rows, key=lambda r: r['med'])[:8]))
print(f'{len(flags)} cờ:')
for f in flags:
    print('  ', *f)

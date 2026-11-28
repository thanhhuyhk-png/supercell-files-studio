"""Lật sách cho P5: render đúng đoạn khung của vài cảnh, dựng lưới khung, in mốc chữ của từng cảnh theo t cục bộ.

python -I ../tools/luoi-canh.py <slug> S12 S13 [--step 2] [--scale 0.5] [--no-render] [--chu]   (chạy từ studio/)

- Render các khung từ đầu cảnh nhỏ nhất tới cuối cảnh lớn nhất (một lần bundle) vào out/<slug>/p5/<S-dau>-<S-cuoi>.mp4,
  tắt tiếng, cỡ --scale (mặc định 0.5). Rồi gọi motiongrid.py với --offset để ra out/<slug>/motion/<shot>.jpg.
- --no-render: dùng lại video đã render lần trước (cùng danh sách cảnh).
- --chu: chỉ in mốc chữ, không render.
Mốc chữ: khung toàn phim = round(s * fps) (giọng bắt đầu ở khung 0); t cục bộ = t0 của đoạn + (khung - a).
"""
import json, os, pathlib, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')
args = sys.argv[1:]
slug = args[0]


def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default


step, scale = opt('--step', '2'), opt('--scale', '0.5')
skip = {opt('--step'), opt('--scale')}
want = [a for a in args[1:] if not a.startswith('--') and a not in skip]
studio = pathlib.Path.cwd()
ep_dir = studio / 'src' / 'episodes' / slug
if not ep_dir.exists():
    raise SystemExit('Chạy từ thư mục studio/ (có src/episodes/<slug>).')
ep = json.loads((ep_dir / 'episode.json').read_text(encoding='utf-8'))
tl = json.loads((ep_dir / 'timeline.json').read_text(encoding='utf-8'))
words = json.loads((ep_dir / 'words.json').read_text(encoding='utf-8'))
fps = tl['fps']
segs = [g for g in tl['segments'] if g['shot'] in want]
missing = [s for s in want if not any(g['shot'] == s for g in segs)]
if not want or missing:
    raise SystemExit(f'Không thấy cảnh trong timeline: {missing or "(chưa gọi cảnh nào)"}')

for s in want:
    info = next(x for x in tl['shots'] if x['id'] == s)
    print(f"{s}  len {info['len']}  key {info['key']}  first {info['first']}")
    for g in (g for g in segs if g['shot'] == s):
        for w in words:
            f = round(w['s'] * fps)
            if g['a'] <= f < g['b']:
                print(f"    t={g['t0'] + f - g['a']:>4}  (khung {f})  {w['w']}")
if '--chu' in args:
    raise SystemExit(0)

a, b = min(g['a'] for g in segs), max(g['b'] for g in segs) - 1
out = studio / 'out' / slug / 'p5'
out.mkdir(parents=True, exist_ok=True)
video = out / f'{want[0]}-{want[-1]}.mp4'
npx = 'npx.cmd' if os.name == 'nt' else 'npx'
if '--no-render' not in args:
    subprocess.run([npx, 'remotion', 'render', 'src/index.ts', ep['id'], str(video), f'--frames={a}-{b}', '--muted',
                    f'--scale={scale}', '--log=error'], check=True)
here = pathlib.Path(__file__).resolve().parent
subprocess.run([sys.executable, str(here / 'kelano' / 'motiongrid.py'), slug, *want, '--video', str(video),
                '--offset', str(a), '--step', step], check=True)

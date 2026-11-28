"""Motion gate: no shot may stand still. Reads a draft render and flags every stretch where nothing on screen moves.

python ../tools/kiem/kiem-chuyen-dong.py <slug> [--video out/<slug>/<slug>-draft.mp4] [--still 1.0] [--min 2.5]
(from studio/). Exit 0 when every shot keeps moving, 1 when a shot holds still longer than --still seconds.

How: the video is decoded at 160 x 96, grey, and averaged into 8 x 8 blocks (20 x 12), which cancels film grain (the
episode's grain changes every 2 frames and would otherwise read as motion). A frame "moves" when some block differs
by at least --min levels (0..255) from the same block LAG frames earlier (half a second), so a slow push-in counts too.
A picture unchanged for longer than --still seconds inside one segment fails the gate. Each segment is measured on its
own frames only, so a cut never counts as motion. The genre rule (look.md, motion check): nothing static for more
than about a second. Writes out/<slug>/kiem-chuyen-dong.json with every segment's longest still stretch.
"""
import json
import pathlib
import subprocess
import sys

import numpy as np

W, H, BLOCK = 160, 96, 8


def still_runs(move: np.ndarray, threshold: float) -> list[tuple[int, int]]:
    """[start, end) index runs where move < threshold."""
    runs, start = [], None
    for i, m in enumerate(move):
        if m < threshold and start is None:
            start = i
        elif m >= threshold and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(move)))
    return runs


def motion_curve(frames: np.ndarray, lag: int) -> np.ndarray:
    """move[i] = the largest 8 x 8 block change between frame i and frame i - lag (0 for the first lag frames)."""
    n = len(frames)
    blocks = frames.reshape(n, H // BLOCK, BLOCK, W // BLOCK, BLOCK).mean(axis=(2, 4))
    move = np.zeros(n)
    if n > lag:
        move[lag:] = np.abs(blocks[lag:] - blocks[:-lag]).reshape(n - lag, -1).max(axis=1)
    return move


def segment_report(move: np.ndarray, a: int, b: int, fps: int, lag: int, still_s: float, threshold: float) -> dict:
    """Longest unchanged stretch inside [a, b). move[j] < threshold means frame j matches frame j - lag, so a run of r
    such frames is a picture unchanged for r + lag frames, starting lag frames before the run."""
    seg = move[a + lag:b]  # frames whose lag partner lies inside this segment
    runs = still_runs(seg, threshold)
    worst = max(runs, key=lambda r: r[1] - r[0], default=None)
    longest = (worst[1] - worst[0] + lag) if worst else 0
    return {
        'longest_still_s': round(longest / fps, 2),
        'still_from_frame': (a + worst[0]) if worst else None,
        'mean_motion': round(float(seg.mean()) if len(seg) else 0.0, 2),
        'fail': longest / fps > still_s,
    }


def decode(video: pathlib.Path) -> np.ndarray:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)


def main() -> int:
    args = sys.argv[1:]
    slug = args[0]

    def opt(name: str, default: str) -> str:
        return args[args.index(name) + 1] if name in args else default

    video = pathlib.Path(opt('--video', f'out/{slug}/{slug}-draft.mp4'))
    still_s, threshold = float(opt('--still', '1.0')), float(opt('--min', '2.5'))
    tl = json.loads(pathlib.Path(f'src/episodes/{slug}/timeline.json').read_text(encoding='utf-8'))
    fps = tl['fps']
    lag = fps // 2
    frames = decode(video)
    if abs(len(frames) - tl['total']) > 2:
        print(f'video has {len(frames)} frames, timeline {tl["total"]}: render the whole episode first')
        return 1
    move = motion_curve(frames, lag)
    report = {s['shot']: segment_report(move, s['a'], min(s['b'], len(move)), fps, lag, still_s, threshold) for s in tl['segments']}
    out = pathlib.Path(f'out/{slug}/kiem-chuyen-dong.json')
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
    bad = {k: v for k, v in report.items() if v['fail']}
    for k, v in report.items():
        flag = 'STILL' if v['fail'] else 'ok'
        at = f' from frame {v["still_from_frame"]}' if v['fail'] else ''
        print(f'{k:>4} {flag:5} longest still {v["longest_still_s"]:.2f} s{at}, mean motion {v["mean_motion"]:.1f}')
    print(f'{len(bad)} of {len(report)} shots hold still longer than {still_s} s' if bad else f'all {len(report)} shots keep moving')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

"""Free self-test of kiem-chuyen-dong.py on synthetic frames (no render, no credits): python tools/kiem/test-kiem-chuyen-dong.py"""
import importlib.util
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location('kcd', pathlib.Path(__file__).with_name('kiem-chuyen-dong.py'))
kcd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kcd)

FPS, LAG, STILL, MIN = 30, 15, 1.0, 2.5
rng = np.random.default_rng(7)


def grain_on_twos(n: int, sigma: float = 3.0) -> np.ndarray:
    """A static picture with strong film grain that changes every 2 frames (harsher than the episode's Grade)."""
    f = np.full((n, kcd.H, kcd.W), 90.0)
    for i in range(0, n, 2):
        g = rng.normal(0, sigma, (kcd.H, kcd.W))
        f[i] += g
        if i + 1 < n:
            f[i + 1] += g
    return f


def sliding(n: int, speed: float = 1.0) -> np.ndarray:
    """A bright square sliding `speed` px a frame over the grain."""
    f = grain_on_twos(n)
    for i in range(n):
        x = 10 + int(i * speed) % 110
        f[i, 30:60, x:x + 30] = 220
    return f


def frozen(n: int) -> np.ndarray:
    """One frame of the sliding square held for n frames, grain still running."""
    return np.repeat(sliding(1), n, axis=0) + grain_on_twos(n) - 90


def report(frames: np.ndarray) -> dict:
    return kcd.segment_report(kcd.motion_curve(frames, LAG), 0, len(frames), FPS, LAG, STILL, MIN)


# 1. still runs are found with exact bounds
assert kcd.still_runs(np.array([1, 0, 0, 0, 1, 0, 0]), 0.5) == [(1, 4), (5, 7)]

# 2. grain alone is NOT motion: a static 2 s shot with grain fails
r = report(grain_on_twos(60))
assert r['fail'] and r['longest_still_s'] >= 1.9, r

# 3. a subject sliding 1 px a frame passes
r = report(sliding(60))
assert not r['fail'] and r['longest_still_s'] == 0, r

# 4. a slow push (0.2 px a frame, ~one block per 40 frames) still counts as motion
r = report(sliding(90, speed=0.2))
assert not r['fail'], r

# 5. a 1.5 s freeze inside a moving shot is caught and located at its first frozen frame
r = report(np.concatenate([sliding(30), frozen(45), sliding(30)]))
assert r['fail'] and 29 <= r['still_from_frame'] <= 31 and 1.4 <= r['longest_still_s'] <= 1.6, r

# 6. a 0.8 s hold passes (the genre allows about a second)
r = report(np.concatenate([sliding(30), frozen(24), sliding(30)]))
assert not r['fail'], r

# 7. a segment's first frames never compare across the cut into the previous shot
move = kcd.motion_curve(np.concatenate([sliding(40), grain_on_twos(60)]), LAG)
r = kcd.segment_report(move, 40, 100, FPS, LAG, STILL, MIN)
assert r['fail'] and r['still_from_frame'] == 40, r

print('kiem-chuyen-dong: 7 checks passed')

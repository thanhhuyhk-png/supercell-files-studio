"""Free self-test of kiem-do-hoa.py on synthetic data (no render, no credits): python tools/kiem/test-kiem-do-hoa.py"""
import importlib.util
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location('kdh', pathlib.Path(__file__).with_name('kiem-do-hoa.py'))
kdh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kdh)

FPS = 30


def test_coverage_counts_overlaps_once_and_finds_the_gap() -> None:
    """Two overlapping spans and a 7 s hole: the hole is the longest gap and the minute shows it."""
    total = 60 * FPS
    r = kdh.coverage([(0, 900), (600, 1200), (1410, 1800)], total, FPS)
    assert r['longest_gap_s'] == 7.0, r
    assert r['covered_pct'] == round(100 * (1200 + 390) / 1800, 1), r
    assert r['empty_pct_by_minute'] == [round(100 * 210 / 1800, 1)], r


def test_short_last_minute_is_a_rate() -> None:
    """2 labels in a last minute of 30 s read as 4 a minute, not 2."""
    total = 90 * FPS
    r = kdh.rate_by_minute([100, 400, 700, 1000, 1900, 2500], total, FPS)
    assert r == [4.0, 4.0], r


def test_label_off_its_word_fails() -> None:
    """A label 3 frames early passes; 6 frames late fails; one with no keyword fails."""
    r = kdh.label_sync([{'text': 'A', 'at': 97, 'key_frame': 100}, {'text': 'B', 'at': 206, 'key_frame': 200}, {'text': 'C', 'at': 300, 'key_frame': None}])
    assert [x['ok'] for x in r] == [True, False, False], r
    assert r[1]['offset'] == 6


def test_cut_share_uses_the_tolerance() -> None:
    """Cuts at 100, 200, 300; sounds at 101 and 297: one inside 2 frames, one 3 frames off, one missing."""
    assert abs(kdh.cuts_with_sound([100, 200, 300], [101, 297]) - 1 / 3) < 1e-9
    assert kdh.cuts_with_sound([100], []) == 0.0


def test_quiet_run_is_measured_in_seconds() -> None:
    """A tone with a 0.5 s hole of near silence reports a 0.5 s quiet run."""
    sr = 44100
    x = 0.3 * np.sin(np.arange(sr * 2) / sr * 2 * np.pi * 220)
    x[sr // 2: sr] = 1e-5
    q = kdh.longest_quiet(x, sr)
    assert 0.46 <= q <= 0.52, q


def test_repeats_expand_to_every_hit() -> None:
    """A repeat of 3 hits every 4 frames adds 3 sound frames after its cue."""
    cue = {'a': 10, 'b': 50}.__getitem__
    fr = kdh.sound_frames({'events': [['a', 'pop', 1]], 'repeats': [{'at': 'b', 'clip': 'tick', 'n': 3, 'every': 4}]}, cue)
    assert fr == [10, 50, 54, 58], fr
    assert kdh.sound_frames({'events': [['a', 'pop', 1]], 'repeats': [{'at': 'b', 'clip': 'tick', 'n': 3, 'every': 4}]}, cue, hits=False) == [10, 50]


if __name__ == '__main__':
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            fn()
            n += 1
            print('ok', name)
    print(f'{n} tests passed')

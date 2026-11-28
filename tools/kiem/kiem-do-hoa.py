"""Graphics and sound density gate: is there something to read and something to hear, everywhere, on the word?

python ../tools/kiem/kiem-do-hoa.py <slug> [--mix out/<slug>/<slug>-final.mp4]       (from studio/)

Reads src/episodes/<slug>/graphics.json (the graphics layer, plus "inshot" spans for what the shots draw themselves:
height tags, 3D callouts, in-world cards), timeline.json, words.json and the "sound" section of episode.json.
Checks, with the targets measured on the genre (plans/reports/do-hoa-am-thanh-261105-whatiffy.md section 8):
  coverage    >= 85 % of frames show at least one element; no minute more than 25 % empty; no gap over 6 s
  labels      3-6 keyword labels a minute in every minute (the last, shorter minute as a rate)
  sync        every label starts within 4 frames of its keyword ("key": the cue of the word it echoes)
  cuts        >= 60 % of cuts have a sound event within 2 frames
  sfx         >= 10 sound events a minute (a repeat counts once: rain or a run of ticks is one texture). The genre's
              10-15 is a lower bound measured on mixes where sounds under the voice hide; clutter is mixcheck's job
  silence     with --mix: no stretch quieter than -55 dBFS longer than 0.3 s
Exit 0 when all pass, 1 otherwise. Writes out/<slug>/kiem-do-hoa.json.
"""
import json
import pathlib
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kelano'))

SYNC_TOL = 4
CUT_TOL = 2
SILENCE_DB = -55.0
SILENCE_S = 0.3


def coverage(spans: list[tuple[int, int]], total: int, fps: int) -> dict:
    """Share of frames covered by any span, the emptiest minute and the longest uncovered run."""
    on = np.zeros(total, dtype=bool)
    for a, b in spans:
        on[max(0, a):min(total, b)] = True
    per_min = []
    for m0 in range(0, total, 60 * fps):
        part = on[m0:m0 + 60 * fps]
        per_min.append(round(float(100 * (1 - part.mean())), 1))
    gap = cur = 0
    for v in on:
        cur = 0 if v else cur + 1
        gap = max(gap, cur)
    return {'covered_pct': round(float(100 * on.mean()), 1), 'empty_pct_by_minute': per_min, 'longest_gap_s': round(gap / fps, 2)}


def rate_by_minute(frames: list[int], total: int, fps: int) -> list[float]:
    """Events a minute in each minute; a last minute shorter than 60 s counts as a rate over its own length."""
    out = []
    for m0 in range(0, total, 60 * fps):
        m1 = min(total, m0 + 60 * fps)
        n = sum(1 for f in frames if m0 <= f < m1)
        out.append(round(n * 60 * fps / max(1, m1 - m0), 2))
    return out


def label_sync(labels: list[dict]) -> list[dict]:
    """Each label's start minus its keyword's frame; a label with no key is an error."""
    res = []
    for it in labels:
        if it.get('key_frame') is None:
            res.append({'text': it.get('text'), 'at': it['at'], 'offset': None, 'ok': False})
            continue
        off = it['at'] - it['key_frame']
        res.append({'text': it.get('text'), 'at': it['at'], 'offset': off, 'ok': abs(off) <= SYNC_TOL})
    return res


def cuts_with_sound(cuts: list[int], events: list[int], tol: int = CUT_TOL) -> float:
    """Share of cut frames that have a sound event within `tol` frames."""
    if not cuts:
        return 1.0
    ev = np.array(sorted(events)) if events else np.array([10 ** 9])
    hit = sum(1 for c in cuts if np.min(np.abs(ev - c)) <= tol)
    return hit / len(cuts)


def longest_quiet(x: np.ndarray, sr: int, db: float = SILENCE_DB, hop_s: float = 0.02) -> float:
    """Longest run (seconds) of 20 ms windows whose RMS is under `db` dBFS."""
    hop = int(sr * hop_s)
    n = len(x) // hop
    if n == 0:
        return 0.0
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < db
    best = cur = 0
    for q in quiet:
        cur = cur + 1 if q else 0
        best = max(best, cur)
    return round(best * hop_s, 2)


def sound_frames(sound: dict, cue, hits: bool = True) -> list[int]:
    """The frame of every sound event, plus every repeat hit (hits=True, for cuts) or each repeat's start (hits=False, for
    the rate). Music beds are not events."""
    fr = [cue(e[0]) for e in sound.get('events', [])]
    for r in sound.get('repeats', []):
        a = cue(r['at'])
        fr += [a + i * r.get('every', 1) for i in range(r.get('n', 1))] if hits else [a]
    return fr


def main() -> int:
    from wi import ep_dir, load_episode, load_json, out_dir, resolve  # noqa: E402 (the studio's own helpers)

    slug = sys.argv[1]
    mix = sys.argv[sys.argv.index('--mix') + 1] if '--mix' in sys.argv else None
    ep = load_episode(slug)
    d = ep_dir(slug)
    tl = load_json(d / 'timeline.json')
    words = load_json(d / 'words.json', [])
    gfx = load_json(d / 'graphics.json', {'items': []})
    fps, total = tl['fps'], tl['total']
    ids = [s['id'] for s in tl['shots']]
    cue = lambda c: resolve(c, words, fps, tl['segments'], ids)

    items = [dict(it, at=cue(it['at']), until=cue(it['until'])) for it in gfx['items']]
    labels = [dict(it, key_frame=cue(it['key']) if it.get('key') else None) for it in items if it['kind'] == 'label']
    cov = coverage([(it['at'], it['until']) for it in items], total, fps)
    lab_rate = rate_by_minute([it['at'] for it in labels], total, fps)
    sync = label_sync(labels)
    cuts = [s['a'] for s in tl['segments'][1:]]
    snd = sound_frames(ep.get('sound', {}), cue)
    cut_share = cuts_with_sound(cuts, snd)
    sfx_rate = rate_by_minute(sound_frames(ep.get('sound', {}), cue, hits=False), total, fps)

    checks = {
        'coverage': cov['covered_pct'] >= 85 and max(cov['empty_pct_by_minute']) <= 25 and cov['longest_gap_s'] <= 6,
        'labels': all(3 <= r <= 6 for r in lab_rate),
        'sync': all(s['ok'] for s in sync) and bool(sync),
        'cuts': cut_share >= 0.6,
        'sfx': all(r >= 10 for r in sfx_rate),
    }
    report = {'coverage': cov, 'labels_by_minute': lab_rate, 'sync': sync, 'cuts_with_sound': round(cut_share, 3), 'sfx_by_minute': sfx_rate}
    if mix:
        from wi import SR, decode  # noqa: E402

        q = longest_quiet(decode(mix), SR)
        report['longest_quiet_s'] = q
        checks['silence'] = q <= SILENCE_S
    checks = {k: bool(v) for k, v in checks.items()}
    report['checks'] = checks
    out = out_dir(slug) / 'kiem-do-hoa.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f"coverage {cov['covered_pct']}% (empty by minute {cov['empty_pct_by_minute']}, longest gap {cov['longest_gap_s']} s)")
    print(f"labels a minute {lab_rate}; sync: " + ', '.join(f"{s['text']} {s['offset']:+d}" if s['offset'] is not None else f"{s['text']} NO KEY" for s in sync))
    print(f"cuts with sound {cut_share:.0%} of {len(cuts)}; sound events a minute {sfx_rate}")
    if mix:
        print(f"longest quiet stretch {report['longest_quiet_s']} s")
    bad = [k for k, v in checks.items() if not v]
    print('PASS' if not bad else 'FAIL: ' + ', '.join(bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())

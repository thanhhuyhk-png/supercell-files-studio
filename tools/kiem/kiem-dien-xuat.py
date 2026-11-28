"""Acting gate: no shot may hold its actors still. Reads the pose dump (trich-tu-the.mjs), not the picture, so a moving
camera, dust or a lamp can no longer pass a shot whose people stand like mannequins.

node ../tools/kiem/trich-tu-the.mjs <slug>                                       (from studio/: writes out/<slug>/tu-the.json)
python ../tools/kiem/kiem-dien-xuat.py <slug> [--still 1.5] [--min 3] [--allow S28,S41]

Exit 0 when every shot has an actor (a person, or an insert's hand) who changes pose, gaze or face at least every
--still seconds; 1 otherwise. A frame "acts" when some actor's pose differs from the same actor at some frame of the last
half second by at least --min (degrees; positions count in cm; a face change counts 10). Breathing and the resting
blink are not acting and are left out of the dump. A deliberate hold (8 to 15 frames) reads as a short still run and
passes; a hold past --still is a statue. --allow lists shots that may have no actor or a long hold on purpose (say
why in the QC report). Writes out/<slug>/kiem-dien-xuat.json with each shot's longest still run.

Samples tagged "role": "chinh" (the shot's named characters; the Blender dump tags background people "nen") are also
measured on their own, so a shot carried by its background while the lead stands like a mannequin is reported
(MAIN line). --main-strict makes that a failure too.
"""
import argparse
import json
import pathlib
import sys

LAG_S = 0.5
FACE_STEP = 10.0


def _diff(a: dict, b: dict) -> float:
    """Pose distance between two samples of one actor (same kind and order)."""
    n = min(len(a['v']), len(b['v']))
    d = sum(abs(a['v'][i] - b['v'][i]) for i in range(n))
    if a.get('face') != b.get('face'):
        d += FACE_STEP
    return d


def _still_runs(acts: list[bool]) -> int:
    """Longest run of frames that do not act."""
    best = cur = 0
    for a in acts:
        cur = 0 if a else cur + 1
        best = max(best, cur)
    return best


def measure(shot: dict, fps: int, lag: int, min_move: float) -> dict:
    """Longest stretch (seconds) in one shot where no actor changes by min_move against itself lag frames earlier."""
    frames = shot['frames']
    keyed = []
    for f in frames:
        seen: dict[str, int] = {}
        row = {}
        for s in f:
            k = s.get('kind', 'person')
            seen[k] = seen.get(k, 0) + 1
            row[f'{k}{seen[k]}'] = s
        keyed.append(row)
    actors = max((len(r) for r in keyed), default=0)
    acts = []
    for i, row in enumerate(keyed):
        # against every frame of the last half second, not only the one lag frames back: a stroke that repeats
        # about every lag frames (a ladle scraping) would otherwise look still
        move = 0.0
        for j in range(max(0, i - lag), i):
            prev = keyed[j]
            move = max(move, max((_diff(s, prev[k]) for k, s in row.items() if k in prev), default=0.0))
            if move >= min_move:
                break
        acts.append(move >= min_move)
    longest = _still_runs(acts) if actors else len(frames)
    return {'actors': actors, 'frames': len(frames), 'longest_still_f': longest, 'longest_still_s': round(longest / fps, 2)}


def chi_vai(shot: dict, role: str) -> dict:
    """The same shot with only the samples of one role (untagged samples belong to no role)."""
    return {**shot, 'frames': [[x for x in f if x.get('role') == role] for f in shot['frames']]}


def gate(dump: dict, lag: int, min_move: float, still_s: float, allow: set[str], main_strict: bool = False) -> list[dict]:
    """One verdict row per shot; main_* fields measure the named characters alone."""
    rows = []
    for name, shot in dump['shots'].items():
        fps = dump.get('fps', 30)
        r = measure(shot, fps, lag, min_move)
        m = measure(chi_vai(shot, 'chinh'), fps, lag, min_move)
        main = {'main_actors': m['actors'], 'main_still_s': m['longest_still_s'] if m['actors'] else None}
        main['main_statue'] = bool(m['actors']) and m['longest_still_s'] > still_s
        why = 'no actor' if r['actors'] == 0 else ('statue' if r['longest_still_s'] > still_s else '')
        if not why and main_strict and main['main_statue']:
            why = 'lead statue'
        rows.append({'shot': name, **r, **main, 'ok': not why or name in allow, 'why': why,
                     'allowed': bool(why) and name in allow})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('slug')
    ap.add_argument('--still', type=float, default=1.5, help='longest hold allowed, seconds')
    ap.add_argument('--min', type=float, default=3.0, help='pose change that counts as acting')
    ap.add_argument('--allow', default='', help='comma list of shots exempt on purpose')
    ap.add_argument('--main-strict', action='store_true', help='fail a shot whose named characters alone are a statue')
    a = ap.parse_args()
    src = pathlib.Path('out') / a.slug / 'tu-the.json'
    if not src.exists():
        print(f'missing {src}: run node ../tools/kiem/trich-tu-the.mjs {a.slug} from studio/ first', file=sys.stderr)
        return 2
    dump = json.loads(src.read_text(encoding='utf-8'))
    lag = round(dump.get('fps', 30) * LAG_S)
    allow = {s.strip() for s in a.allow.split(',') if s.strip()}
    rows = gate(dump, lag, a.min, a.still, allow, a.main_strict)
    (pathlib.Path('out') / a.slug / 'kiem-dien-xuat.json').write_text(json.dumps(rows, indent=1), encoding='utf-8')
    bad = [r for r in rows if not r['ok']]
    for r in rows:
        mark = 'OK ' if r['ok'] and not r['allowed'] else ('ALW' if r['allowed'] else 'BAD')
        lead = f"  lead {r['main_actors']} still {r['main_still_s']:.2f} s" if r['main_actors'] else ''
        print(f"{mark} {r['shot']:>4}  actors {r['actors']:>2}  longest still {r['longest_still_s']:>5.2f} s{lead}  {r['why']}")
    tuong = [r['shot'] for r in rows if r['main_statue']]
    co_vai = sum(1 for r in rows if r['main_actors'])
    print(f"{len(rows) - len(bad)}/{len(rows)} shots act (still <= {a.still} s, move >= {a.min})")
    print(f"MAIN {co_vai - len(tuong)}/{co_vai} shots with named characters keep the lead acting"
          + (f"; lead still too long: {', '.join(tuong)}" if tuong else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

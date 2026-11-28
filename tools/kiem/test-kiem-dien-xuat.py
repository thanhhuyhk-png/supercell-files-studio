"""Free self-test of kiem-dien-xuat.py on synthetic pose dumps (no render, no credits): python tools/kiem/test-kiem-dien-xuat.py"""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location('kdx', pathlib.Path(__file__).with_name('kiem-dien-xuat.py'))
kdx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kdx)

FPS, LAG = 30, 15
N = 40  # pose numbers per person, like the dump


def person(v0: float = 0.0, face: str = 'open/line/flat', kind: str = 'person') -> dict:
    v = [0.0] * N
    v[0] = v0
    return {'kind': kind, 'v': v, 'face': face, 'blink': 0}


def shot(frames: list[list[dict]]) -> dict:
    return {'a': 0, 'b': len(frames), 'frames': frames}


def test_statue_fails() -> None:
    """A character who never changes pose for 3 s is a statue, even if the camera moves."""
    s = shot([[person()] for _ in range(90)])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['actors'] == 1
    assert r['longest_still_s'] >= 2.9, r


def test_steady_acting_passes() -> None:
    """A head turning a degree a frame (15 degrees per half second) is acting all the way."""
    s = shot([[person(i * 1.0)] for i in range(90)])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['longest_still_s'] <= LAG / FPS + 0.01, r


def test_hold_inside_acting_is_short() -> None:
    """Move, hold 12 frames on purpose, move again: the hold reads as a short still run, not a statue."""
    vals = [i * 1.0 for i in range(30)] + [29.0] * 12 + [29.0 + i for i in range(1, 49)]
    s = shot([[person(v)] for v in vals])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['longest_still_s'] < 1.0, r


def test_periodic_motion_at_lag_counts() -> None:
    """A scraping hand whose stroke repeats every 15 frames (the lag) is moving, not a statue."""
    import math
    s = shot([[person(6.0 * math.sin(i / 15 * 2 * math.pi), face='', kind='hand')] for i in range(60)])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['longest_still_s'] < 0.5, r


def test_face_change_counts() -> None:
    """A still body whose expression changes every 20 frames is still acting."""
    faces = ['open/line/flat', 'half/line/flat', 'open/smile/flat']
    s = shot([[person(face=faces[(i // 20) % 3])] for i in range(90)])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['longest_still_s'] < 1.0, r


def test_any_actor_moving_is_enough() -> None:
    """Two people, one frozen and one acting: the shot is alive (the frozen one may be listening)."""
    s = shot([[person(), person(i * 1.0)] for i in range(90)])
    r = kdx.measure(s, FPS, LAG, 3.0)
    assert r['actors'] == 2 and r['longest_still_s'] <= LAG / FPS + 0.01, r


def test_hand_counts_as_actor() -> None:
    """An insert with only a hand moving is acted; with nothing it has no actor at all."""
    s = shot([[person(i * 2.0, face='', kind='hand')] for i in range(60)])
    assert kdx.measure(s, FPS, LAG, 3.0)['actors'] == 1
    empty = kdx.measure(shot([[] for _ in range(60)]), FPS, LAG, 3.0)
    assert empty['actors'] == 0


def test_lead_statue_reported_apart() -> None:
    """A shot carried by a waving background person while the named lead stands still passes the gate but is
    reported as a lead statue; --main-strict fails it. Untagged dumps (the 2D pipeline) have no lead to report."""
    lead = person()
    frames = [[{**lead, 'role': 'chinh'}, {**person(i * 1.0), 'role': 'nen'}] for i in range(90)]
    shots = {'S1': shot(frames), 'S2': shot([[person(i * 1.0)] for i in range(60)])}
    rows = {r['shot']: r for r in kdx.gate({'fps': FPS, 'shots': shots}, LAG, 3.0, 1.5, allow=set())}
    assert rows['S1']['ok'] and rows['S1']['main_statue'] and rows['S1']['main_actors'] == 1, rows['S1']
    assert rows['S2']['main_actors'] == 0 and not rows['S2']['main_statue'], rows['S2']
    rows = {r['shot']: r for r in kdx.gate({'fps': FPS, 'shots': shots}, LAG, 3.0, 1.5, allow=set(), main_strict=True)}
    assert not rows['S1']['ok'] and rows['S1']['why'] == 'lead statue', rows['S1']


def test_verdict() -> None:
    """The gate fails a statue and a shot without an actor, passes acting, and honours an allow-list."""
    shots = {
        'S1': shot([[person(i * 1.0)] for i in range(60)]),
        'S2': shot([[person()] for _ in range(90)]),
        'S3': shot([[] for _ in range(40)]),
    }
    rows = kdx.gate({'fps': FPS, 'shots': shots}, LAG, 3.0, 1.5, allow=set())
    v = {r['shot']: r['ok'] for r in rows}
    assert v == {'S1': True, 'S2': False, 'S3': False}, rows
    rows = kdx.gate({'fps': FPS, 'shots': shots}, LAG, 3.0, 1.5, allow={'S3'})
    assert {r['shot']: r['ok'] for r in rows}['S3'] is True


if __name__ == '__main__':
    tests = [v for k, v in dict(globals()).items() if k.startswith('test_')]
    for t in tests:
        t()
        print('ok', t.__name__)
    print(f'{len(tests)}/{len(tests)} passed')

"""Tự kiểm không tốn credit của kiem-may-25d.py trên video tổng hợp: python -X utf8 tools/kiem/test-kiem-may-25d.py

Dựng cảnh nhiều vật (numpy + cv2) ở 15 fps: cảnh 1 (0–12 s) đứng yên tuyệt đối 4 s, phóng 2 lần trong 2 s, giữ, rồi một lưới 8x8
hiện ra ở 8 s; nhát cắt ở 12 s; cảnh 2 (12–24 s) đứng yên 3 s, lia 40 % trong 1,5 s, giữ, rồi trôi chậm liên tục (1,3 lần trong
6 s, không được tính là cú dứt khoát). Mỗi số đo phải ra đúng kỳ vọng, cả khi qua đường mp4 -> ffmpeg.
"""
import importlib.util
import pathlib
import sys
import tempfile

import cv2
import numpy as np

spec = importlib.util.spec_from_file_location('kmh', pathlib.Path(__file__).with_name('kiem-may-25d.py'))
kmh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kmh)

FPS, W, H = kmh.SAMP_FPS, kmh.SAMP_W, 270
fails: list[str] = []


def check(name: str, ok: bool, detail: str = '') -> None:
    print(('ok   ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok:
        fails.append(name)


def make_canvas(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    c = np.full((810, 1440), 120, np.uint8)
    for _ in range(500):
        col = int(rng.integers(30, 225))
        x, y = int(rng.integers(0, 1440)), int(rng.integers(0, 810))
        if rng.random() < 0.5:
            cv2.rectangle(c, (x, y), (x + int(rng.integers(8, 70)), y + int(rng.integers(8, 70))), col, -1)
        else:
            cv2.circle(c, (x, y), int(rng.integers(5, 40)), col, -1)
    for _ in range(80):
        cv2.line(c, (int(rng.integers(0, 1440)), int(rng.integers(0, 810))), (int(rng.integers(0, 1440)), int(rng.integers(0, 810))), int(rng.integers(30, 225)), 2)
    return c


def view(canvas: np.ndarray, s: float, cx: float, cy: float) -> np.ndarray:
    k = s * W / 720
    m = np.array([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]], np.float32)
    return cv2.warpAffine(canvas, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def ease(t: float) -> float:
    return 0.5 - 0.5 * np.cos(np.pi * min(1.0, max(0.0, t)))


def build() -> np.ndarray:
    rng = np.random.default_rng(3)
    c1, c2 = make_canvas(1), make_canvas(2)
    frames = []
    for i in range(24 * FPS):
        t = i / FPS
        if t < 12:
            s = 1 + ease((t - 4) / 2)
            f = view(c1, s, 720, 405)
            if t >= 8:
                for gx in range(8):
                    for gy in range(8):
                        v = 20 if (gx + gy) % 2 else 235
                        cv2.rectangle(f, (300 + gx * 18, 60 + gy * 18), (313 + gx * 18, 73 + gy * 18), v, -1)
        else:
            u = t - 12
            cx = 576 + 288 * ease((u - 3) / 1.5)
            s = 1 + 0.3 * min(1.0, max(0.0, (u - 6) / 6))
            f = view(c2, s, cx, 405)
        f = f.astype(np.float32)
        if (i // 20) % 2:
            f[100:104, 200:204] += 40  # cái chớp mắt nhỏ
        frames.append(np.clip(f + rng.normal(0, 1.5, f.shape), 0, 255).astype(np.uint8))
    return np.stack(frames)


def expect(frames: np.ndarray, tag: str) -> None:
    r = kmh.measure(frames, 0.0)
    cut_t = [e['t'] for e in r['cai_moi']['events'] if e['kind'] == 'cat']
    check(f'{tag}: một nhát cắt ở 12 s', len(cut_t) == 1 and abs(cut_t[0] - 12) <= 0.15, str(cut_t))
    mv = r['cu_may']['moves']
    check(f'{tag}: đúng 2 cú máy (phóng + lia), trôi chậm không tính', len(mv) == 2, str([(m['start_s'], m['zoom'], m['pan_x_pct']) for m in mv]))
    if len(mv) == 2:
        z, p = mv
        check(f'{tag}: phóng 2 lần quanh 4–6 s', 1.8 <= z['zoom'] <= 2.2 and 3.5 <= z['start_s'] <= 5.0 and z['length_s'] <= 2.5, str(z))
        check(f'{tag}: lia ~40 % quanh 15–16,5 s', 33 <= abs(p['pan_x_pct']) <= 47 and 14.5 <= p['start_s'] <= 16.2 and abs(p['zoom'] - 1) < 0.08, str(p))
    still = r['dung_yen']['pct']
    check(f'{tag}: tỉ lệ đứng yên 50–68 % (kỳ vọng ~59)', 50 <= still <= 68, f'{still}')
    pops = [e['t'] for e in r['cai_moi']['events'] if e['kind'] == 'vung']
    check(f'{tag}: lưới 8x8 hiện ở 8 s là cái mới, không có vùng giả nào khác', len(pops) == 1 and 7.9 <= pops[0] <= 8.5, str(pops))
    check(f'{tag}: khoảng trống không-cú-máy dài nhất 15–24 s thì trượt cú máy chỉ khi > 15', r['cu_may']['longest_gap_s'] <= 15, str(r['cu_may']['longest_gap_s']))
    check(f'{tag}: cú máy ghi trong checks', r['checks']['cu_may'] is True)


def test_still_and_drift_alone(frames: np.ndarray) -> None:
    r = kmh.measure(frames[:4 * FPS], 0.0)
    check('đoạn đứng yên tuyệt đối: 100 % cặp yên, không cú máy, không vùng mới', r['dung_yen']['pct'] >= 99 and r['cu_may']['count'] == 0 and r['cai_moi']['by_kind']['vung'] == 0, str(r['dung_yen']))
    r = kmh.measure(frames[18 * FPS:], 18.0)
    check('đoạn trôi chậm: không đứng yên, không cú máy, không vùng mới giả',
          r['dung_yen']['pct'] < 10 and r['cu_may']['count'] == 0 and r['cai_moi']['by_kind']['vung'] == 0, str((r['dung_yen']['pct'], r['cu_may']['count'], r['cai_moi']['by_kind'])))
    check('đoạn trôi chậm: tiêu chí cú máy trượt (khoảng trống = cả đoạn 6 s thì vẫn <= 15 s)', r['checks']['cu_may'] is True)


def test_pure_functions() -> None:
    n = 120
    ls = np.zeros(n)
    ls[20:50] = np.log(1.6) / 30  # 1,6 lần trong 2 s
    mv = kmh.detect_moves(ls, np.zeros(n), np.zeros(n), np.zeros(n, dtype=bool))
    check('detect_moves: phóng 1,6 lần trong 2 s là 1 cú', len(mv) == 1 and 1.45 <= mv[0]['zoom'] <= 1.7, str(mv))
    ls = np.zeros(n)
    ls[10:100] = np.log(1.6) / 90  # 1,6 lần trong 6 s
    check('detect_moves: 1,6 lần trong 6 s không tính', kmh.detect_moves(ls, np.zeros(n), np.zeros(n), np.zeros(n, dtype=bool)) == [])
    ls = np.zeros(n)
    ls[20:50] = np.log(1.6) / 30
    cut = np.zeros(n, dtype=bool)
    cut[35] = True
    check('detect_moves: không vắt qua nhát cắt', kmh.detect_moves(ls, np.zeros(n), np.zeros(n), cut) == [])
    px = np.zeros(n)
    px[10:30] = -0.02
    mv = kmh.detect_moves(np.zeros(n), px, np.zeros(n), np.zeros(n, dtype=bool))
    check('detect_moves: lia 40 % trong 1,3 s', len(mv) == 1 and abs(mv[0]['pan_x'] + 0.4) < 0.03, str(mv))
    check('longest_gap: tính cả đầu và cuối đoạn', abs(kmh.longest_gap([(10, 12)], 0, 40) - 28) < 1e-9)
    check('merge_events: gộp sự kiện cách nhau < 0,3 s', [t for t, _ in kmh.merge_events([(1.0, 'a'), (1.2, 'b'), (1.6, 'c')])] == [1.0, 1.6])
    items = [{'kind': 'label', 'at': 0, 'until': 90, 'text': 'A'}, {'kind': 'speech', 'at': 30, 'until': 90, 'text': 'B'},
             {'kind': 'chapter', 'at': 45, 'until': 75, 'text': 'C'}, {'kind': 'card', 'at': 60, 'until': 90, 'title': 'D', 'rows': []},
             {'kind': 'rays', 'at': 0, 'until': 90}, {'kind': 'inshot', 'what': 'height tags', 'at': 0, 'until': 90}]
    o = kmh.text_overlap(items, 30, 0, 3, False)
    check('text_overlap: 4 phần tử chữ chồng, rays không tính, đoạn vượt 2–2,5 s', o['max'] == 4 and len(o['over']) == 1 and o['over'][0]['from_s'] == 2.0 and o['over'][0]['to_s'] == 2.5, str(o))
    check('text_overlap: --tinh-inshot thêm một', kmh.text_overlap(items, 30, 0, 3, True)['max'] == 5)
    check('text_overlap: cắt đoạn đo theo --from/--to', kmh.text_overlap(items, 30, 0, 1, False)['max'] == 1)


def test_mp4_roundtrip(frames: np.ndarray) -> None:
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / 'synth.mp4'
        wr = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*'mp4v'), 30, (W, H))
        for f in frames:
            bgr = cv2.cvtColor(f, cv2.COLOR_GRAY2BGR)
            wr.write(bgr)
            wr.write(bgr)
        wr.release()
        expect(kmh.decode(p, 0, None), 'mp4')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    fr = build()
    test_pure_functions()
    expect(fr, 'khung thô')
    test_still_and_drift_alone(fr)
    test_mp4_roundtrip(fr)
    print('PASS' if not fails else 'FAIL: ' + '; '.join(fails))
    sys.exit(1 if fails else 0)

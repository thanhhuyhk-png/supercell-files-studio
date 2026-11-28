"""Máy đo 2.5D: «cặp khung đứng yên», «cú máy dứt khoát», «chữ phủ cùng lúc», «khoảng giữa hai cái mới» của một video.

python ../tools/kiem/kiem-may-25d.py <video.mp4> [--slug lie-shrink --gfx graphics25d.json] [--from s --to s] [--json out.json] [--cua-so 2.5] [--moi 15]
(chạy từ studio/). Thoát 0 khi đạt hết các tiêu chí đã đo (tiêu chí không đo thì không tính), 1 khi trượt.

Video giải mã ra 15 fps, ngang 480 px, xám, làm mờ Gauss (5x5, sigma 1,5) để triệt nhiễu nén và hạt phim. «Cặp khung» là hai
khung liền nhau ở 15 fps (1/15 s). Chuẩn của thể loại (plans/reports/khoang-cach-awaken-261106-lie-shrink.md): awaken đổi
trung vị 0,7 % điểm ảnh, Goha 2D 2,9 %, cú máy phóng 1,6–2,3 lần trong 1,7–2,2 s.

1. ĐỨNG YÊN (35–60 %). Cặp khung đứng yên = phần điểm ảnh đổi hơn DIFF_PIX (10 mức xám) ít hơn STILL_FRAC (0,15 % khung).
   Nhiễu nén sau khi làm mờ không vượt 3–4 mức; một cái chớp mắt hay con chim nhỏ chiếm dưới 0,1 % nên vẫn tính là yên; một nhân
   vật cử động chiếm từ 1 % trở lên nên không yên. Cặp khung dứt cảnh (cắt) không tính vào cả tử số lẫn mẫu số.
2. CÚ MÁY DỨT KHOÁT. Mỗi cặp khung không yên, không phải cắt: ước lượng chuyển động toàn khung bằng điểm goodFeaturesToTrack +
   optical flow Lucas-Kanade -> cv2.estimateAffinePartial2D (RANSAC) ra phóng s, xoay, dịch; dịch quy về tâm khung. Cộng dồn ln s
   và dịch (chia cho ngang/dọc). Một cú = trong cửa sổ <= 2,5 s, KHÔNG vắt qua nhát cắt, tổng phóng |ln s| >= ln 1,5 hoặc tổng
   dịch >= 30 % (ngang theo bề ngang, dọc theo bề cao). Cú kết thúc khi phóng/dịch hết tăng. Trôi chậm liên tục (vd 1,08 lần
   trong 2,5 s) không đủ nên không tính. Đạt khi khoảng trống dài nhất không có cú máy (kể cả đầu/cuối đoạn) <= 15 s, tức mọi
   cửa sổ trượt 15 s đều chạm một cú. Liệt kê từng cú: giây bắt đầu, độ dài, hệ số phóng, % lia.
3. CHỮ PHỦ CÙNG LÚC (<= 3). Chỉ khi có --slug: đọc graphics json của tập (--gfx, mặc định graphics.json), timeline.json,
   words.json, đưa cue về khung bằng wi.resolve như kiem-do-hoa. Phần tử có chữ = label, speech, chapter, card, hud (lớp đồ hoạ;
   «inshot» là chữ vẽ trong cảnh, báo riêng, chỉ tính vào kết quả khi thêm --tinh-inshot). Đếm số phần tử cùng hiện ở mỗi khung,
   báo khung cao nhất và các đoạn vượt 3. Không có --slug thì ghi «không đo».
4. KHOẢNG GIỮA HAI «CÁI MỚI» (trung bình <= 2 s). «Cái mới» = (a) nhát cắt, (b) đầu một cú máy, (c) phần tử đồ hoạ mới hiện ra
   (có slug), (d) một vùng mới đổi lớn khi máy đứng: các khối 16 px (sau khi bù chuyển động máy) đang đổi mà 1 s trước đó (trừ
   0,2 s gần nhất) khối và vùng quanh nó (giãn 2 khối) hoàn toàn yên, tạo thành mảng liên thông >= NEW_BLOCKS khối, như lưới
   8x8 hiện ra hay vật mới nhảy vào. Nhân vật đang đi không tính vì mép đi chậm hơn 160 px/s ở 480 px; trong lúc máy đang lia
   nhanh thì bỏ qua. Gộp các sự kiện cách nhau < 0,3 s. Khoảng trung bình = độ dài đoạn / (số cái mới + 1), tức tính cả hai
   đầu đoạn. Chưa có cái mới nào thì trượt.
Tuỳ chọn --cua-so <giây> đổi cửa sổ cú máy (mặc định 2,5; dùng 5 để thấy cả cú chậm, chỉ để tham khảo) và --moi <giây> đổi khoảng trống tối đa giữa hai cú (mặc định 15).
Ghi JSON (mặc định cùng thư mục video, <tên>-may-25d.json, hoặc --json).
"""
import json
import pathlib
import subprocess
import sys
import time

import cv2
import numpy as np

# ---- thông số (lý do ở docstring)
SAMP_FPS = 15
SAMP_W = 480
DIFF_PIX = 10.0          # mức xám (0..255) trên ảnh đã làm mờ
STILL_FRAC = 0.0015      # phần khung đổi < giá trị này = cặp khung đứng yên
CUT_PIX = 25.0
CUT_FRAC = 0.35          # nhát cắt: hơn 35 % khung đổi hơn CUT_PIX giữa hai khung liền nhau
MOVE_WIN_S = 2.5
MOVE_ZOOM = 1.5
MOVE_PAN = 0.30
MOVE_EVERY_S = 15.0
STILL_LO, STILL_HI = 35.0, 60.0
TEXT_MAX = 3
NEW_MAX_GAP_MEAN = 2.0
MERGE_S = 0.3
BLOCK = 16
BLOCK_ACT = 0.06         # khối «đang đổi» khi >= 6 % điểm ảnh trong khối đổi hơn DIFF_PIX
NEW_BLOCKS = 4
PRIOR_PAIRS = 15         # 1 s
RECENT_PAIRS = 3         # 0,2 s
TEXT_KINDS = ('label', 'speech', 'chapter', 'card', 'hud')


# ------------------------------------------------------------------ giải mã
def probe_size(video: pathlib.Path) -> tuple[int, int]:
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', str(video)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = (int(v) for v in out.split(',')[:2])
    return w, h


def decode(video: pathlib.Path, t0: float, t1: float | None) -> np.ndarray:
    """Khung xám uint8 (n, H, SAMP_W) ở SAMP_FPS, từ giây t0 đến t1."""
    w, h = probe_size(video)
    hh = int(round(SAMP_W * h / w / 2)) * 2
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0}']
    if t1 is not None:
        cmd += ['-t', f'{t1 - t0}']
    cmd += ['-i', str(video), '-vf', f'fps={SAMP_FPS},scale={SAMP_W}:{hh}:flags=area,format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, hh, SAMP_W)


def blur(f: np.ndarray) -> np.ndarray:
    return cv2.GaussianBlur(f.astype(np.float32), (5, 5), 1.5)


# ------------------------------------------------------------------ chuyển động toàn khung
def estimate_camera(prev: np.ndarray, cur: np.ndarray):
    """(ma trận 2x3, ln s, dịch x, dịch y) của phép phóng+xoay+dịch đưa prev về cur; dịch tính quanh tâm khung, chia cho
    ngang/dọc. None khi không đủ điểm tin cậy (coi như máy không động)."""
    h, w = prev.shape
    pts = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=7)
    if pts is None or len(pts) < 12:
        return None
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, pts, None, winSize=(21, 21), maxLevel=3)
    ok = st.ravel() == 1
    if ok.sum() < 12:
        return None
    m, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0, maxIters=1500, confidence=0.99)
    if m is None or inl is None or inl.sum() < 12 or inl.sum() < 0.3 * ok.sum():
        return None
    s = float(np.hypot(m[0, 0], m[1, 0]))
    c = np.array([w / 2, h / 2])
    tc = m[:, :2] @ c + m[:, 2] - c
    return m, float(np.log(s)), float(tc[0] / w), float(tc[1] / h)


def analyse_pairs(frames: np.ndarray) -> dict:
    """Một lượt qua các cặp khung: tỉ lệ điểm ảnh đổi, cắt, chuyển động máy, mặt nạ khối đang đổi (đã bù máy)."""
    n, h, w = frames.shape
    bl = [blur(f) for f in frames]
    gh, gw = h // BLOCK, w // BLOCK
    frac = np.zeros(n)
    cut = np.zeros(n, dtype=bool)
    ls = np.zeros(n)
    px = np.zeros(n)
    py = np.zeros(n)
    act = np.zeros((n, gh, gw), dtype=bool)
    ones = np.ones((h, w), np.float32)
    for i in range(1, n):
        d = np.abs(bl[i] - bl[i - 1])
        frac[i] = float((d > DIFF_PIX).mean())
        big = float((d > CUT_PIX).mean()) > CUT_FRAC
        dm = d
        if frac[i] >= STILL_FRAC:
            est = estimate_camera(frames[i - 1], frames[i])
            if est is not None:
                m, ls_i, px_i, py_i = est
                warped = cv2.warpAffine(bl[i - 1], m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                inside = cv2.warpAffine(ones, m, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)  # phần khung nhìn thấy cả hai khung
                dm = np.abs(bl[i] - warped) * cv2.erode(inside, np.ones((9, 9), np.uint8))
                if big and float((dm > CUT_PIX).mean()) <= CUT_FRAC:  # cú máy nhanh, không phải cắt
                    big = False
                if not big:
                    ls[i], px[i], py[i] = ls_i, px_i, py_i
        if big:
            cut[i] = True
            continue
        blk = (dm[:gh * BLOCK, :gw * BLOCK] > DIFF_PIX).reshape(gh, BLOCK, gw, BLOCK).mean(axis=(1, 3))
        act[i] = blk >= BLOCK_ACT
    return {'frac': frac, 'cut': cut, 'ls': ls, 'px': px, 'py': py, 'act': act}


# ------------------------------------------------------------------ cú máy
def detect_moves(ls: np.ndarray, px: np.ndarray, py: np.ndarray, cut: np.ndarray) -> list[dict]:
    """Các cú máy: cửa sổ <= MOVE_WIN_S trong một cảnh, tổng phóng >= MOVE_ZOOM hoặc tổng dịch >= MOVE_PAN.
    Quét sang phải, tìm khung j sớm nhất đạt ngưỡng, chọn đầu i muộn nhất còn đạt, kéo dài khi còn tăng."""
    n = len(ls)
    win = int(MOVE_WIN_S * SAMP_FPS)
    cl, cx, cy = (np.concatenate([[0.0], np.cumsum(a)]) for a in (ls, px, py))  # c[k] = tổng các cặp < k
    zl = np.log(MOVE_ZOOM)
    shot_start = np.zeros(n, dtype=int)
    cur = 0
    for i in range(n):
        if cut[i]:
            cur = i
        shot_start[i] = cur

    def amount(i: int, j: int) -> tuple[float, float]:
        """(|tổng ln s|, |dịch| lớn nhất) của các cặp i+1..j (chỉ số = khung cuối của cặp)."""
        return abs(cl[j + 1] - cl[i + 1]), max(abs(cx[j + 1] - cx[i + 1]), abs(cy[j + 1] - cy[i + 1]))

    def hit(i: int, j: int) -> bool:
        a, b = amount(i, j)
        return a >= zl or b >= MOVE_PAN

    moves, j, floor = [], 1, 0
    while j < n:
        lo = max(shot_start[j], j - win, floor)
        i = next((k for k in range(j - 1, lo - 1, -1) if hit(k, j)), None)
        if i is None:
            j += 1
            continue
        end = j
        while end + 1 < n and not cut[end + 1] and end + 1 - i <= win:
            a0, b0 = amount(i, end)
            a1, b1 = amount(i, end + 1)
            if a1 > a0 + 1e-4 or b1 > b0 + 1e-4:
                end += 1
            else:
                break
        moves.append({'i0': i, 'i1': end, 'zoom': float(np.exp(cl[end + 1] - cl[i + 1])),
                      'pan_x': float(cx[end + 1] - cx[i + 1]), 'pan_y': float(cy[end + 1] - cy[i + 1])})
        j = floor = end + 1
    return moves


def longest_gap(spans: list[tuple[float, float]], t0: float, t1: float) -> float:
    """Khoảng trống dài nhất (giây) không chạm cú máy nào, kể cả đầu và cuối đoạn."""
    cur, best = t0, 0.0
    for a, b in sorted(spans):
        best = max(best, a - cur)
        cur = max(cur, b)
    return max(best, t1 - cur)


# ------------------------------------------------------------------ cái mới
def detect_new_regions(act: np.ndarray, cut: np.ndarray, in_move: np.ndarray) -> list[int]:
    """Chỉ số cặp khung có một vùng mới đổi lớn khi máy đứng (xem docstring mục 4)."""
    n = act.shape[0]
    events = []
    k = np.ones((5, 5), np.uint8)
    for i in range(PRIOR_PAIRS + RECENT_PAIRS, n):
        window = slice(i - RECENT_PAIRS + 1, i + 1)
        pr = slice(i - RECENT_PAIRS - PRIOR_PAIRS + 1, i - RECENT_PAIRS + 1)
        if cut[pr].any() or cut[window].any() or in_move[pr].any() or in_move[window].any():
            continue
        recent = act[window].any(axis=0)
        if recent.sum() < NEW_BLOCKS:
            continue
        prior = act[pr].any(axis=0).astype(np.uint8)
        new = recent & ~(cv2.dilate(prior, k) > 0)
        if new.sum() < NEW_BLOCKS:
            continue
        cnt, _, stats, _ = cv2.connectedComponentsWithStats(new.astype(np.uint8), connectivity=8)
        if cnt > 1 and stats[1:, cv2.CC_STAT_AREA].max() >= NEW_BLOCKS:
            events.append(i)
    return events


def merge_events(times: list[tuple[float, str]]) -> list[tuple[float, str]]:
    out: list[tuple[float, str]] = []
    for t, kind in sorted(times):
        if out and t - out[-1][0] < MERGE_S:
            continue
        out.append((t, kind))
    return out


# ------------------------------------------------------------------ đồ hoạ
def load_gfx(slug: str, gfx_name: str, studio: pathlib.Path):
    """(các mục đã giải cue ra khung, fps) từ graphics json + timeline + words của tập."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kelano'))
    from wi import resolve  # noqa: E402 (cùng cách cue với kiem-do-hoa)

    d = studio / 'src' / 'episodes' / slug
    tl = json.loads((d / 'timeline.json').read_text(encoding='utf-8'))
    words = json.loads((d / 'words.json').read_text(encoding='utf-8'))
    gfx = json.loads((d / gfx_name).read_text(encoding='utf-8'))
    fps = tl['fps']
    ids = [s['id'] for s in tl['shots']]
    items = [dict(it, at=resolve(it['at'], words, fps, tl['segments'], ids), until=resolve(it['until'], words, fps, tl['segments'], ids))
             for it in gfx['items']]
    return items, fps


def text_overlap(items: list[dict], fps: int, t0: float, t1: float, with_inshot: bool) -> dict:
    """Số phần tử chữ cùng hiện theo khung trong [t0, t1); các đoạn vượt TEXT_MAX."""
    kinds = TEXT_KINDS + (('inshot',) if with_inshot else ())
    sel = [it for it in items if it['kind'] in kinds]
    f0, f1 = int(round(t0 * fps)), int(round(t1 * fps))
    cnt = np.zeros(max(0, f1 - f0), dtype=int)
    for it in sel:
        a, b = max(f0, it['at']) - f0, min(f1, it['until']) - f0
        if b > a:
            cnt[a:b] += 1
    over, start = [], None
    for k, c in enumerate(cnt):
        if c > TEXT_MAX and start is None:
            start = k
        elif c <= TEXT_MAX and start is not None:
            over.append((start, k))
            start = None
    if start is not None:
        over.append((start, len(cnt)))
    runs = []
    for a, b in over:
        live = [it.get('text') or it.get('title') or it.get('label') or it.get('what') for it in sel if it['at'] < f0 + b and it['until'] > f0 + a]
        runs.append({'from_s': round((f0 + a) / fps, 2), 'to_s': round((f0 + b) / fps, 2), 'max': int(cnt[a:b].max()), 'items': live})
    return {'max': int(cnt.max()) if len(cnt) else 0, 'max_at_s': round((f0 + int(cnt.argmax())) / fps, 2) if len(cnt) else None, 'over': runs}


# ------------------------------------------------------------------ chạy
def measure(frames: np.ndarray, t0: float, gfx: tuple | None = None, with_inshot: bool = False) -> dict:
    """Tính cả bốn tiêu chí trên khung đã giải mã (frames[0] là giây t0). gfx = (items, fps) hoặc None."""
    n = len(frames)
    dur = n / SAMP_FPS
    pa = analyse_pairs(frames)
    cut, frac = pa['cut'], pa['frac']
    moves = detect_moves(pa['ls'], pa['px'], pa['py'], cut)
    in_move = np.zeros(n, dtype=bool)
    for m in moves:
        in_move[m['i0'] + 1:m['i1'] + 1] = True

    valid = ~cut
    valid[0] = False
    still = valid & (frac < STILL_FRAC)
    still_pct = float(100 * still.sum() / max(1, valid.sum()))

    mv_out = []
    for m in moves:
        a, b = t0 + m['i0'] / SAMP_FPS, t0 + (m['i1'] + 1) / SAMP_FPS
        mv_out.append({'start_s': round(a, 2), 'length_s': round(b - a, 2), 'zoom': round(m['zoom'], 2),
                       'pan_x_pct': round(100 * m['pan_x'], 1), 'pan_y_pct': round(100 * m['pan_y'], 1)})
    gap = longest_gap([(m['start_s'], m['start_s'] + m['length_s']) for m in mv_out], t0, t0 + dur)

    if gfx is None:
        text = None
    else:
        text = text_overlap(gfx[0], gfx[1], t0, t0 + dur, with_inshot)
        text['inshot_included'] = with_inshot
        text['max_with_inshot'] = text_overlap(gfx[0], gfx[1], t0, t0 + dur, True)['max']

    ev: list[tuple[float, str]] = [(t0 + int(i) / SAMP_FPS, 'cat') for i in np.flatnonzero(cut)]
    ev += [(m['start_s'], 'may') for m in mv_out]
    ev += [(t0 + i / SAMP_FPS, 'vung') for i in detect_new_regions(pa['act'], cut, in_move)]
    if gfx is not None:
        ev += [(it['at'] / gfx[1], 'do hoa') for it in gfx[0] if it['kind'] != 'inshot' and t0 <= it['at'] / gfx[1] < t0 + dur]
    ev = merge_events(ev)
    times = [t for t, _ in ev]
    gaps = np.diff([t0] + times + [t0 + dur])
    mean_gap = float(dur / (len(times) + 1))

    checks = {
        'dung_yen': STILL_LO <= still_pct <= STILL_HI,
        'cu_may': gap <= MOVE_EVERY_S,
        'chu_phu': None if text is None else text['max'] <= TEXT_MAX,
        'cai_moi': len(times) >= 1 and mean_gap <= NEW_MAX_GAP_MEAN,
    }
    return {
        'range_s': [round(t0, 2), round(t0 + dur, 2)],
        'dung_yen': {'pct': round(still_pct, 1), 'target': [STILL_LO, STILL_HI],
                     'median_changed_pct': round(float(100 * np.median(frac[valid])), 2) if valid.any() else None},
        'cu_may': {'count': len(mv_out), 'longest_gap_s': round(gap, 1), 'target_gap_s': MOVE_EVERY_S, 'moves': mv_out},
        'chu_phu': text,
        'cai_moi': {'count': len(times), 'mean_gap_s': round(mean_gap, 2), 'max_gap_s': round(float(gaps.max()), 2), 'target_mean_s': NEW_MAX_GAP_MEAN,
                    'by_kind': {k: sum(1 for _, kk in ev if kk == k) for k in ('cat', 'may', 'vung', 'do hoa')},
                    'events': [{'t': round(t, 2), 'kind': k} for t, k in ev]},
        'checks': checks,
    }


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    if not args or args[0].startswith('--'):
        print(__doc__)
        return 1

    def opt(name: str, default=None):
        return args[args.index(name) + 1] if name in args else default

    global MOVE_WIN_S, MOVE_EVERY_S
    MOVE_WIN_S = float(opt('--cua-so', MOVE_WIN_S))
    MOVE_EVERY_S = float(opt('--moi', MOVE_EVERY_S))
    video = pathlib.Path(args[0])
    t0 = float(opt('--from', 0))
    t1 = float(opt('--to')) if opt('--to') is not None else None
    slug, gfx_name = opt('--slug'), opt('--gfx', 'graphics.json')
    started = time.time()
    studio = pathlib.Path.cwd()
    if slug and not (studio / 'src' / 'episodes' / slug).exists():
        studio = pathlib.Path(__file__).resolve().parents[2] / 'studio'
    gfx = load_gfx(slug, gfx_name, studio) if slug else None
    frames = decode(video, t0, t1)
    r = measure(frames, t0, gfx, '--tinh-inshot' in args)
    r['video'] = str(video)
    r['elapsed_s'] = round(time.time() - started, 1)
    out = pathlib.Path(opt('--json') or video.with_name(video.stem + '-may-25d.json'))
    out.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')

    ck = r['checks']
    mark = lambda v: 'không đo' if v is None else ('ĐẠT' if v else 'TRƯỢT')
    d, m, c, nw = r['dung_yen'], r['cu_may'], r['chu_phu'], r['cai_moi']
    print(f"đoạn {r['range_s'][0]}–{r['range_s'][1]} s, chạy {r['elapsed_s']} s")
    print(f"1 đứng yên   {mark(ck['dung_yen']):8} {d['pct']} % cặp khung (đích {STILL_LO:g}–{STILL_HI:g} %), trung vị điểm ảnh đổi {d['median_changed_pct']} %")
    print(f"2 cú máy     {mark(ck['cu_may']):8} {m['count']} cú, khoảng trống dài nhất {m['longest_gap_s']} s (<= {MOVE_EVERY_S:g} s)")
    for x in m['moves']:
        print(f"    {x['start_s']:7.2f} s  dài {x['length_s']:.2f} s  phóng x{x['zoom']:.2f}  lia {x['pan_x_pct']:+.0f} %/{x['pan_y_pct']:+.0f} %")
    if c is None:
        print('3 chữ phủ    không đo (không có --slug)')
    else:
        print(f"3 chữ phủ    {mark(ck['chu_phu']):8} cao nhất {c['max']} phần tử lúc {c['max_at_s']} s (<= {TEXT_MAX}); kể cả inshot {c['max_with_inshot']}")
        for x in c['over']:
            print(f"    {x['from_s']}–{x['to_s']} s: {x['max']} phần tử: {', '.join(str(i) for i in x['items'])}")
    print(f"4 cái mới    {mark(ck['cai_moi']):8} {nw['count']} cái, trung bình {nw['mean_gap_s']} s (<= {NEW_MAX_GAP_MEAN:g} s), dài nhất {nw['max_gap_s']} s; {nw['by_kind']}")
    bad = [k for k, v in ck.items() if v is False]
    print('PASS' if not bad else 'FAIL: ' + ', '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

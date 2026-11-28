"""Âm thanh tập "Thức trắng đêm trước ngày lớn" (EN, 69,84 s): giọng Brian + nhạc nền tổng hợp + không khí + tiếng động, trộn và master.

    python -I am-thanh.py [--video <mp4 hình>] [--ra <mp4>]

Giấy phép sạch cho gói dữ liệu: chỉ dùng Earshot (MIT), Freesound CC0 trong studio/library, và âm tổng hợp bằng numpy
(nhạc, tủ lạnh, rung điện thoại, chuông báo thức, chuông tổng đài, điều hoà, tiếng nói mờ, nhịp tim, chim). Không dùng 5 file
sfx chưa rõ nguồn, không file ElevenLabs SFX, không Suno.
Mốc lấy từ studio/out/goha-moi/tap-dem/nhip.json (khung đầu cảnh + mốc từng chữ). Mức: nhạc đặt thấp hơn giọng khoảng NHAC_DUOI LU
(đo stems, theo chuẩn đã đo ở kênh mẫu), không khí + tiếng động thấp hơn giọng; master -14 LUFS, đỉnh <= -1,5 dBTP (loudnorm 2 lượt).
Ra: tap-dem/am-thanh/{giong,nhac,nen-sfx,master}.wav, tap-dem/am-thanh.json (số đo), và nếu có --video thì ghép ra --ra.
"""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parents[4]
LIB = GOC / 'studio' / 'library'
TAP = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
RA = TAP / 'am-thanh'
SR = 48000
NHAC_DUOI = 9.5
NEN_DUOI = 16.0  # không khí + tiếng động (tổng) thấp hơn giọng
rng = np.random.default_rng(7)


def arg(ten, mac_dinh=None):
    return sys.argv[sys.argv.index(ten) + 1] if ten in sys.argv else mac_dinh


NHIP = json.loads((TAP / 'nhip.json').read_text(encoding='utf-8'))
FPS = NHIP['fps']
DAI = NHIP['tong_khung'] / FPS
N = int(round(DAI * SR))
CANH = {c['id']: c for c in NHIP['canh']}


def t0(s):
    return CANH[s]['f0'] / FPS


def tcuoi(s):
    return (CANH[s]['f0'] + CANH[s]['n']) / FPS


def tu(s, chu):
    """Giây trên phim khi chữ `chu` (khớp đầu chữ, không phân biệt hoa thường) trong cảnh s bắt đầu."""
    for w, a, _ in CANH[s]['tu']:
        if w.lower().strip('.,').startswith(chu.lower()):
            return (CANH[s]['f0'] + a) / FPS
    raise KeyError(f'{s}: không có chữ {chu}')


# ----------------------------------------------------------------------------- đọc, ghi
def doc(p, kenh=2):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', str(kenh), '-ar', str(SR), '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, kenh).astype(np.float64)


def ghi(p, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype('<i2').tobytes())


def lufs(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])


def dat(dst, src, giay, db=0.0, fade=0.0):
    """Cộng src (mono hoặc stereo) vào dst từ giây `giay`, đổi độ lớn db, fade ra cuối (giây)."""
    if src.ndim == 1:
        src = np.stack([src, src], 1)
    src = src * 10 ** (db / 20)
    if fade:
        k = min(len(src), int(fade * SR))
        src = src.copy()
        src[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(round(giay * SR))
    j = min(len(dst), i + len(src))
    if j > i:
        dst[i:j] += src[:j - i]


def tt_(dai):
    return np.arange(int(dai * SR)) / SR


def bao(n, vao, ra):
    e = np.ones(n)
    a, b = int(vao * SR), int(ra * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


def on_hong(dai, cat=800.0):
    """Ồn nâu lọc thấp (không khí phòng)."""
    x = np.cumsum(rng.standard_normal(int(dai * SR)))
    x -= np.convolve(x, np.ones(4801) / 4801, 'same')
    k = max(1, int(SR / cat))
    x = np.convolve(x, np.ones(k) / k, 'same')
    return x / (np.abs(x).max() + 1e-9)


# ----------------------------------------------------------------------------- âm tổng hợp
def tu_lanh(dai):
    t = tt_(dai)
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((50, 0.6), (100, 0.35), (150, 0.12), (300, 0.05)))
    x = x * (1 + 0.05 * np.sin(2 * np.pi * 0.3 * t)) + 0.25 * on_hong(dai, 300)
    return x / np.abs(x).max() * bao(len(t), 0.4, 0.15)


def rung(dai, nhip=((0.0, 0.55), (0.75, 0.55)), chu_ky=1.6, go=False):
    """Điện thoại rung: tiếng ù 160 Hz đập theo nhịp; go=True thêm tiếng lạch cạch trên mặt gỗ."""
    t = tt_(dai)
    x = np.sin(2 * np.pi * 160 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) + 0.3 * np.sin(2 * np.pi * 320 * t)
    if go:
        x += 0.5 * np.sign(np.sin(2 * np.pi * 80 * t)) * 0.3
    m = np.zeros_like(t)
    for a, d in nhip:
        m += ((t % chu_ky) >= a) & ((t % chu_ky) < a + d)
    m = np.convolve(m, np.ones(240) / 240, 'same')
    return x * m


def bip_bao_thuc(dai):
    t = tt_(dai)
    x = np.sin(2 * np.pi * 2000 * t) * (np.sin(2 * np.pi * 4000 * t) * 0.2 + 1)
    m = ((t % 0.5) < 0.09) | (((t % 0.5) > 0.14) & ((t % 0.5) < 0.23))
    return x * np.convolve(m.astype(float), np.ones(48) / 48, 'same') * 0.5


def chuong_tong_dai(dai, so=9):
    """Nhiều chuông điện thoại bàn cũ chồng lấp (tổng đài trong đầu)."""
    t = tt_(dai)
    x = np.zeros_like(t)
    for k in range(so):
        f = 420 + 37 * k
        pha = rng.uniform(0, 1.2)
        m = (((t + pha) % 1.2) < 0.45) & (t > k * 0.09)
        x += (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 1.5 * f * t)) * np.sin(2 * np.pi * 20 * t) ** 2 * m
    return x / (np.abs(x).max() + 1e-9)


def nhip_tim(dai, bpm=62, tang=0.0):
    t = tt_(dai)
    x = np.zeros_like(t)
    g = 0.0
    while g < dai:
        for d, a in ((0.0, 1.0), (0.24, 0.7)):
            u = t - (g + d)
            x += (u >= 0) * np.sin(2 * np.pi * 52 * u) * np.exp(-np.clip(u, 0, None) * 16) * a
        g += 60 / (bpm + tang * g)
    return x / (np.abs(x).max() + 1e-9)


def dieu_hoa(dai):
    x = on_hong(dai, 1800) * 0.7 + 0.15 * np.sin(2 * np.pi * 120 * tt_(dai))
    return x * bao(len(x), 0.3, 0.3)


def noi_mo(dai):
    """Tiếng người nói mờ như dưới nước: ồn lọc thấp, điều biên theo âm tiết."""
    t = tt_(dai)
    x = on_hong(dai, 500)
    env = np.clip(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t + 1), 0, None)
    return x * (0.3 + env) * bao(len(t), 0.2, 0.3)


def chim(dai, so=5):
    t = tt_(dai)
    x = np.zeros_like(t)
    for _ in range(so):
        a = rng.uniform(0.2, dai - 0.5)
        for k in range(rng.integers(2, 4)):
            u = t - (a + k * 0.13)
            f = 3200 + 900 * np.clip(u, 0, 0.08) / 0.08
            x += (u >= 0) * (u < 0.08) * np.sin(2 * np.pi * f * u) * np.hanning(1)[0]
    return x / (np.abs(x).max() + 1e-9)


# ----------------------------------------------------------------------------- nhạc
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pad(dai, nots, sang=0.2):
    t = tt_(dai)
    x = np.zeros_like(t)
    for m in nots:
        for det in (-0.1, 0.1):
            f = hz(m + det)
            x += (np.sin(2 * np.pi * f * t) + sang * np.sin(4 * np.pi * f * t)) * (0.5 if m < 50 else 0.22)
    return x * bao(len(t), 1.0, 1.0)


def phim(m, dai=2.5):
    u = tt_(dai)
    f = hz(m)
    env = np.exp(-u * 2.4) * (1 - np.exp(-u * 300))
    return env * (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u) + 0.12 * np.sin(6 * np.pi * f * u))


def tao_nhac():
    """Cung cảm xúc theo giờ: đêm (Am–F) → lo (Dm, nhịp đập) → bếp lạnh (Em, mỏng) → lặng 4 AM (một nốt giữ) → bình minh (C–G/B–Am)
    → văn phòng (F mỏng) → tắt trước khung đen. Mọi lớp tự sinh, không mẫu thu."""
    x = np.zeros((N, 2))
    doan = [  # (từ, tới, hợp âm, mức dB, nốt phím [(giây tương đối, nốt)])
        (0.0, t0('S06') + 0.8, (45, 57, 60, 64, 71), -2, [(2.0, 76), (4.4, 74), (7.0, 72)]),
        (t0('S06'), t0('S10') + 0.8, (41, 57, 60, 64, 65), -3, [(2.0, 72), (5.0, 69)]),
        (t0('S10'), t0('S13') + 0.8, (38, 50, 57, 62, 65), -6, [(0.5, 74), (1.3, 74), (3.2, 77), (4.0, 76), (5.8, 74)]),
        (t0('S13'), t0('S16') + 0.6, (40, 52, 59, 66, 71), -4, [(1.0, 83), (4.0, 79)]),
        (t0('S16'), t0('S17') + 1.0, (52, 64), -14, []),
        (t0('S17'), t0('S23') + 0.8, (48, 55, 60, 64, 67), -3, [(3.0, 72), (5.5, 71), (8.0, 69), (11.5, 67)]),
        (t0('S23'), t0('S27') + 1.4, (41, 53, 60, 64), -7, [(2.0, 69)]),
    ]
    for a, b, hop, db, nots in doan:
        p = pad(b - a, hop) * 10 ** (db / 20)
        dat(x, p, a)
        for g, m in nots:
            dat(x, phim(m) * 0.45 * 10 ** (db / 20), a + g)
    # nhịp đập nhẹ ở đoạn lo (2:47 AM, tổng đài)
    a, b = t0('S10'), t0('S13')
    dat(x, nhip_tim(b - a, 66, 0.5) * 0.18 * bao(int((b - a) * SR), 1.0, 0.8), a)
    x[int((t0('S27') + 1.6) * SR):] *= 0.0
    k = int(1.4 * SR)
    i = int((t0('S27') + 1.6) * SR)
    x[i - k:i] *= np.linspace(1, 0, k)[:, None]
    tho = RA / 'nhac-kho.wav'
    ghi(tho, x / (np.abs(x).max() + 1e-9) * 0.7)
    out = RA / 'nhac-am.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(tho), '-af', 'lowpass=f=3400,aecho=0.8:0.6:140|290:0.32|0.2', str(out)],
                   check=True)
    return doc(out)[:N]


# ----------------------------------------------------------------------------- không khí + tiếng động
def tao_nen_sfx():
    x = np.zeros((N, 2))
    L = lambda f: doc(LIB / f)  # noqa: E731
    # phòng ngủ đêm: không khí + quạt trần (CC0) 0 → hết S10; tích tắc đồng hồ
    dat(x, on_hong(tcuoi('S10')) * 0.25, 0.0)
    q = L('cc0/quat_tran_cc0.mp3')
    dat(x, q[20 * SR:20 * SR + int(tcuoi('S10') * SR)] * bao(int(tcuoi('S10') * SR), 0.5, 0.6)[:, None], 0.0, -10)
    tick = L('earshot/b_tick_mat.wav')
    for g in np.arange(0.3, tcuoi('S07'), 1.0):
        dat(x, tick, g, -26)
    # S02: rung cuộc gọi, vuốt tắt, máy úp lên chăn
    dat(x, rung(1.6), t0('S02') + 0.1, -14)
    dat(x, L('earshot/b_swipe_flick.wav'), tu('S02', 'silence'), -8)
    dat(x, L('earshot/b2_vai.wav'), tu('S02', 'silence') + 0.6, -6)
    # S03: công tắc đèn ngủ
    dat(x, L('earshot/a_cong_tac.wav'), t0('S03') + CANH['S03']['n'] / FPS * 0.55, -6)
    # S07: nốt trầm khi đèn đầu chớp
    dat(x, L('earshot/b_sub_soft.wav'), t0('S07') + 0.2, -13)
    # S08–S09: thanh tụt, bấm trượt nút
    dat(x, L('earshot/b_swipe_glide.wav'), t0('S08') + 0.4, -12)
    dat(x, L('earshot/c_click_soft.wav'), tu('S09', 'point'), -12)
    dat(x, L('earshot/b_sub_soft.wav'), tu('S09', 'point') + 0.05, -14)
    # S11–S12: chuông tổng đài đồng loạt, dịu xuống
    d = tcuoi('S12') - t0('S11')
    ch = chuong_tong_dai(d) * np.interp(tt_(d), [0, 0.3, 2.2, d], [0, 1, 0.8, 0.1])
    dat(x, ch, t0('S11'), -18)
    # bếp: tủ lạnh ù S13 → tắt cuối S17; giọt nước rót; nhịp tim S14; gõ/xoá S16; khoá màn hình S17
    d = tcuoi('S17') - t0('S13') - 0.6
    dat(x, tu_lanh(d), t0('S13'), -20)
    dat(x, on_hong(tcuoi('S17') - t0('S13'), 1200) * 0.2, t0('S13'))
    dat(x, L('cc0/giot_dot_cc0.mp3')[:int(1.2 * SR)], tu('S13', 'glass'), -14, fade=0.3)
    d = tcuoi('S14') - t0('S14')
    dat(x, nhip_tim(d, 60, 2.0), t0('S14'), -12)
    tap = L('earshot/c_pro_tap_soft.wav')
    a = t0('S16') + 0.4
    for k in range(6):  # gõ H i _ M o m
        dat(x, tap, a + k * 0.17, -14)
    for k in range(6):  # xoá từng chữ
        dat(x, tap, a + 1.6 + k * 0.22, -16)
    dat(x, nhip_tim(1.2, 54), t0('S16') + 2.8, -14)
    dat(x, L('earshot/c_click_tink.wav'), t0('S17') + 0.5, -10)
    # bình minh: chim, phố xa S18 → S22
    d = tcuoi('S22') - t0('S18')
    dat(x, chim(d, 7), t0('S18'), -24)
    dat(x, on_hong(d, 400) * 0.35, t0('S18'))
    dat(x, L('earshot/b_swipe_giay.wav'), tu('S21', 'today'), -8)
    # S22: chuông báo thức tới khi găng tắt (khoảng 60 % cảnh), rồi im
    d = CANH['S22']['n'] / FPS * 0.6
    dat(x, bip_bao_thuc(d), t0('S22'), -16)
    dat(x, L('earshot/a_cong_tac.wav'), t0('S22') + d, -8)
    # văn phòng: điều hoà S23 → hết; bút gõ; tiếng nói mờ S24
    d = DAI - t0('S23')
    dat(x, dieu_hoa(d), t0('S23'), -20)
    for g in (1.0, 1.6, 2.1):
        dat(x, L('earshot/b_tap_table.wav'), t0('S23') + g, -18)
    dat(x, noi_mo(tcuoi('S24') - t0('S24') + 0.3), t0('S24'), -14)
    # S25 → hết: điện thoại rung trên bàn gỗ, kéo dài qua khung đen rồi tắt
    d = DAI - t0('S25') - 0.25
    r_ = rung(d, go=True)
    het_loi = (CANH['S27']['f0'] + CANH['S27']['tu'][-1][2]) / FPS - t0('S25')  # chữ "back." dứt
    r_ *= np.interp(tt_(d), [0, het_loi, het_loi + 0.3, d], [1.0, 1.0, 2.2, 2.2])  # dưới lời nhỏ, khung đen thì rõ
    dat(x, r_, t0('S25'), -16, fade=0.08)
    return x


def main():
    RA.mkdir(parents=True, exist_ok=True)
    giong = doc(TAP / NHIP['giong'])[:N]
    giong = np.pad(giong, ((0, N - len(giong)), (0, 0)))
    nhac = tao_nhac()
    nen = tao_nen_sfx()
    for ten, a in (('giong', giong), ('nhac', nhac), ('nen-sfx', nen)):
        ghi(RA / f'{ten}-tho.wav', a / max(1.0, np.abs(a).max()))
    lg, ln_, ls = lufs(RA / 'giong-tho.wav'), lufs(RA / 'nhac-tho.wav'), lufs(RA / 'nen-sfx-tho.wav')
    gn = 10 ** (((lg - NHAC_DUOI) - ln_) / 20)
    gs = 10 ** (((lg - NEN_DUOI) - ls) / 20)
    nhac_m, nen_m = nhac / max(1.0, np.abs(nhac).max()) * gn, nen / max(1.0, np.abs(nen).max()) * gs
    gi = giong / max(1.0, np.abs(giong).max())
    ghi(RA / 'nhac.wav', nhac_m)
    ghi(RA / 'nen-sfx.wav', nen_m)
    ghi(RA / 'giong.wav', gi)
    tron = gi + nhac_m + nen_m
    sc = max(1.0, np.abs(tron).max() / 0.95)
    ghi(RA / 'tron-tho.wav', tron / sc)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(RA / 'tron-tho.wav'), '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, check=True)
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    master = RA / 'master.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(RA / 'tron-tho.wav'), '-af', ln + ',aformat=sample_rates=48000',
                    str(master)], check=True)
    so = dict(lufs_giong=lg, lufs_nhac_sau=round(lufs(RA / 'nhac.wav'), 2), lufs_nen_sfx_sau=round(lufs(RA / 'nen-sfx.wav'), 2),
              lufs_giong_sau=round(lufs(RA / 'giong.wav'), 2), lufs_master=round(lufs(master), 2), do_lan_1=m)
    so['nhac_duoi_giong_lu'] = round(so['lufs_giong_sau'] - so['lufs_nhac_sau'], 2)
    so['nen_duoi_giong_lu'] = round(so['lufs_giong_sau'] - so['lufs_nen_sfx_sau'], 2)
    vid = arg('--video')
    if vid:
        ra = Path(arg('--ra', str(TAP / 'final.mp4')))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', str(master), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(ra)], check=True)
        so['ra'] = str(ra)
    (TAP / 'am-thanh.json').write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in so.items() if k != 'do_lan_1'}, ensure_ascii=False))


main()

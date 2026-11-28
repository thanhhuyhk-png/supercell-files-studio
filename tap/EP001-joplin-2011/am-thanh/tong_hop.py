"""B6 EP001 — âm tự tổng hợp bằng numpy (0 credit, không mẫu thu, giấy phép sạch): 5 bản nhạc nền không lời theo mạch phim,
còi báo động ngoài trời, bíp đài thời tiết, tiếng mất điện. Ghi vào studio/library/sfx/tong-hop/*.wav (sfx.py đọc qua "file:").

python -I tap/EP001-joplin-2011/am-thanh/tong_hop.py      (từ gốc dự án)

Độ dài nhạc theo mốc phần phim (timeline.json): mở O–Q 0–99,2 s · căng W–E 99,2–237,6 · cú đánh S 237,6–469 · con người A 469–604,5 ·
bài học + tưởng niệm L–K 604,5–683,2 (mỗi bản dư 3 s để nối chéo).
Còi: kiểu còi xoay ngoài trời (rên lên-xuống ~450–620 Hz, biên độ lên xuống theo vòng quay ~7 s), không trùng tần số EAS
(853/960/1050 Hz): kiểm bằng FFT, in ra năng lượng tương đối ở ±15 Hz quanh 3 tần số đó.
Bíp đài thời tiết: 3 nhịp 1080 Hz (giọng điệu chung, không phải tông cảnh báo thật).
"""
import json
import pathlib
import subprocess

import numpy as np
import soundfile as sf

SR = 44100
GOC = pathlib.Path(__file__).resolve().parents[3]
RA = GOC / 'studio' / 'library' / 'sfx' / 'tong-hop'
RA.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(22)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x, fc):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, fc, 'low', fs=SR, output='sos'), x)


def env(n, a, r):
    e = np.ones(n)
    a, r = min(n // 2, int(a * SR)), min(n // 2, int(r * SR))
    if a:
        e[:a] = np.linspace(0, 1, a) ** 2
    if r:
        e[-r:] = np.linspace(1, 0, r) ** 2
    return e


def pad(dur, notes, sang=1400, a=2.5, r=3.0):
    """Pad dây mềm: mỗi nốt 3 sóng tam giác lệch nhẹ, lọc thấp, rung chậm."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for m in notes:
        for d in (-0.07, 0.0, 0.06):
            f = hz(m) * 2 ** (d / 12)
            ph = rng.uniform(0, 1)
            x += (2 * np.abs(2 * ((f * t + ph) % 1) - 1) - 1) * (1.0 if m < 60 else 0.6)
    x *= 1 + 0.15 * np.sin(2 * np.pi * 0.11 * t + rng.uniform(0, 6))
    return lowpass(x, sang) * env(n, a, r) / max(1, len(notes))


def phim(m, dur=4.0, to=0.5):
    """Nốt đàn phím mềm: hài âm tắt dần."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) * (0.5 ** (k - 1)) * np.exp(-t * (1.2 + 0.8 * k)) for k in (1, 2, 3, 4))
    return x * to * env(n, 0.004, 0.3)


def thump(dur=0.6, f0=70, f1=42):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 9)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)


def dat(x, y, s):
    i = int(s * SR)
    j = min(len(x), i + len(y))
    if j > i:
        x[i:j] += y[: j - i]


def chuoi(dur, hop_am, moi, sang=1400, muc=1.0):
    """Chuỗi hợp âm, mỗi hợp âm `moi` giây, nối chéo 2 s."""
    x = np.zeros(int(dur * SR))
    s, k = 0.0, 0
    while s < dur:
        dat(x, pad(moi + 2.0, hop_am[k % len(hop_am)], sang) * muc, s)
        s += moi
        k += 1
    return x


def ghi(ten, x, vang=True):
    x = x / (np.abs(x).max() + 1e-9) * 0.7
    kho = RA / f'_{ten}-kho.wav'
    sf.write(kho, x.astype(np.float32), SR)
    out = RA / f'{ten}.wav'
    af = 'aecho=0.8:0.55:180|370:0.3|0.18,lowpass=f=6000' if vang else 'anull'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(kho), '-af', af, '-ar', str(SR), str(out)], check=True)
    kho.unlink()
    return out


Dm, Bb, Gm, A_, F, C_E, Eb, Dsus = ((38, 50, 57, 62, 65), (34, 46, 53, 62, 65), (31, 43, 55, 58, 62), (33, 45, 52, 61, 64),
                                    (41, 53, 57, 60, 65), (40, 52, 55, 60, 64), (39, 51, 55, 58, 63), (38, 50, 57, 62, 64))
out = {}

# 1) mở lạnh: yên, hơi bất an — Dm(add9) treo, vài nốt phím thưa
d = 102.2
x = chuoi(d, [Dsus, Dm, Bb, Dm], 12, sang=1100)
for s, m in [(4, 74), (10, 69), (17, 72), (26, 74), (33, 77), (41, 76), (52, 74), (60, 69), (71, 72), (80, 70), (90, 69)]:
    dat(x, phim(m, 5, 0.35), s)
out['bed_open'] = ghi('bed_open', x)

# 2) căng dần: i–VI–iv–V, nhịp trầm 66 → 84 bpm dày dần
d = 121.4
x = chuoi(d, [Dm, Bb, Gm, A_], 8, sang=1500)
t = 6.0
while t < d - 2:
    p = t / d
    dat(x, thump() * (0.25 + 0.55 * p), t)
    t += 60 / (66 + 18 * p)
for s in np.arange(16, d - 4, 4.0):
    dat(x, phim(81 if int(s) % 8 else 79, 2.5, 0.18 + 0.12 * s / d), s)
out['bed_tension'] = ghi('bed_tension', x)

# 3) cú đánh: nền trầm nặng, chừa khoảng trung cho giọng và tiếng lốc (không tắt nhạc ở cao trào)
d = 234.4
n = int(d * SR)
tt = np.arange(n) / SR
x = (np.sin(2 * np.pi * hz(26) * tt) + 0.6 * np.sin(2 * np.pi * hz(33) * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * tt))
x = x * 0.6 + chuoi(d, [(38, 39, 50), (38, 45, 51), (36, 43, 50), (38, 41, 50)], 14, sang=700, muc=1.4)
for s in np.arange(10, d - 3, 9.5):
    dat(x, thump(1.2, 60, 36) * 0.5, s)
out['bed_hit'] = ghi('bed_hit', lowpass(x, 900))

# 4) con người & cứu hộ: ấm, F – C/E – Dm – Bb, phím rải chậm
d = 138.5
x = chuoi(d, [F, C_E, Dm, Bb], 8, sang=1800, muc=0.9)
rai = {0: (65, 69, 72), 1: (64, 67, 72), 2: (62, 65, 69), 3: (62, 65, 70)}
for k, s in enumerate(np.arange(2, d - 4, 8.0)):
    for j, m in enumerate(rai[k % 4]):
        dat(x, phim(m, 3.5, 0.3), s + j * 0.9)
out['bed_human'] = ghi('bed_human', x)

# 5) bài học & tưởng niệm: lắng, Bb – F – Gm – Eb … kết F, tắt dần
d = 81.7
x = chuoi(d, [Bb, F, Gm, Eb, Bb, F], 10, sang=1300, muc=0.85)
for s, m in [(3, 74), (13, 72), (23, 70), (33, 75), (43, 74), (53, 72), (63, 77), (72, 77)]:
    dat(x, phim(m, 6, 0.28), s)
x *= env(len(x), 1.0, 9.0)
out['bed_memorial'] = ghi('bed_memorial', x)

# còi xoay ngoài trời (25 s): rên lên ~3 s, giữ, lắc theo vòng quay, rơi; hài 1–4
d = 25.0
n = int(d * SR)
t = np.arange(n) / SR
f = 450 + 170 * np.clip(t / 3.0, 0, 1) - 170 * np.clip((t - 21) / 4, 0, 1) + 6 * np.sin(2 * np.pi * 0.3 * t)
ph = 2 * np.pi * np.cumsum(f) / SR
x = sum(np.sin(k * ph) * a for k, a in ((1, 1), (2, 0.35), (3, 0.2), (4, 0.08)))
x *= 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 7.0 - np.pi / 2)) ** 1.5  # vòng quay: xa ↔ gần
x = lowpass(x, 3000) * env(n, 0.5, 2.5)
out['siren'] = ghi('siren', x)

# bíp đài thời tiết: 3 nhịp 1080 Hz, 0,5 s mỗi nhịp, nghỉ 0,35 s
d = 3.0
x = np.zeros(int(d * SR))
for k in range(3):
    m = int(0.5 * SR)
    tt = np.arange(m) / SR
    dat(x, np.sin(2 * np.pi * 1080 * tt) * env(m, 0.01, 0.02), 0.1 + k * 0.85)
out['wx_beep'] = ghi('wx_beep', x, vang=False)

# mất điện: tiếng ù 60 Hz + hài tụt tần rồi tắt, một tiếng tách
d = 3.5
n = int(d * SR)
t = np.arange(n) / SR
k = np.clip((t - 0.8) / 0.6, 0, 1)
f = 60 * (1 - 0.35 * k)
ph = 2 * np.pi * np.cumsum(f) / SR
x = sum(np.sin(h * ph) / h for h in (1, 2, 3, 5, 7)) * (1 - k) ** 2 * 0.6
dat(x, rng.standard_normal(int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / 80) * 0.9, 1.4)
out['power_out_tong'] = ghi('power_out_tong', x, vang=False)


# kiểm tần số EAS trên còi và bíp
def eas(p):
    y, sr = sf.read(p)
    y = y if y.ndim == 1 else y.mean(1)
    S = np.abs(np.fft.rfft(y)) ** 2
    fr = np.fft.rfftfreq(len(y), 1 / sr)
    tot = S.sum()
    return {f0: round(10 * np.log10(S[(fr > f0 - 15) & (fr < f0 + 15)].sum() / tot + 1e-12), 1) for f0 in (853, 960, 1050)}


print(json.dumps({'ra': str(RA), 'tep': {k: round(sf.info(v).duration, 1) for k, v in out.items()},
                  'eas_dB_tuong_doi': {k: eas(out[k]) for k in ('siren', 'wx_beep')}}, ensure_ascii=False))

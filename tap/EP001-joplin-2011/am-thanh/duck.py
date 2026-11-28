"""B6 EP001 — ducking: hạ nhạc và tiếng động dưới giọng đọc (kit không có bước này; sfx.py chỉ đặt mức cả stem).
Chạy SAU mỗi lần sfx.py (sfx.py ghi đè sfx.wav/music.wav).

python -I tap/EP001-joplin-2011/am-thanh/duck.py [--music 7] [--sfx 5] [--giu 0.25] [--nha 0.45]
B8 (phản biện Gemini: tiếng bão "thở" giữa các cụm câu): chạy --giu 0.45 --nha 1.0      (từ gốc dự án)

Đường bao giọng: RMS cửa sổ 50 ms của voice.wav; "đang nói" khi trên ngưỡng (phân vị 70 của các cửa sổ có tiếng − 14 dB).
Mức hạ đi mượt: vào 120 ms, nhả 450 ms, giữ 250 ms sau chữ cuối để không "bơm" giữa các từ.
Ghi đè studio/public/EP001-joplin-2011/{music,sfx}.wav (giữ nguyên tần số lấy mẫu), in mức hạ trung bình khi đang nói.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

GOC = Path(__file__).resolve().parents[3]
PUB = GOC / 'studio' / 'public' / 'EP001-joplin-2011'
a = sys.argv[1:]
DB = {'music': float(a[a.index('--music') + 1]) if '--music' in a else 7.0,
      'sfx': float(a[a.index('--sfx') + 1]) if '--sfx' in a else 5.0}
GIU = float(a[a.index('--giu') + 1]) if '--giu' in a else 0.25   # giữ sau chữ (s)
NHA = float(a[a.index('--nha') + 1]) if '--nha' in a else 0.45   # thời gian nhả (s)

v, sr = sf.read(PUB / 'voice.wav')
v = v if v.ndim == 1 else v.mean(1)
W = int(0.05 * sr)
nW = len(v) // W
rms = np.sqrt(np.mean(v[: nW * W].reshape(nW, W) ** 2, axis=1) + 1e-12)
db = 20 * np.log10(rms)
nguong = np.percentile(db[db > -60], 70) - 14
noi = (db > nguong).astype(float)
giu = int(GIU / 0.05)
for i in np.where(noi > 0)[0]:  # giữ sau chữ
    noi[i: i + giu + 1] = 1
# làm mượt vào/nhả theo từng cửa sổ 50 ms
g = np.zeros(nW)
av, rl = 1 - np.exp(-0.05 / 0.12), 1 - np.exp(-0.05 / NHA)
for i in range(nW):
    k = av if noi[i] > g[i - 1 if i else 0] else rl
    g[i] = (g[i - 1] if i else 0) + k * (noi[i] - (g[i - 1] if i else 0))
out = {}
for ten, d in DB.items():
    p = PUB / f'{ten}.wav'
    x, sr2 = sf.read(p, always_2d=True)
    t = np.arange(len(x)) / sr2
    gg = np.interp(t, (np.arange(nW) + 0.5) * 0.05, g)
    x *= (10 ** (-d * gg / 20))[:, None]
    sf.write(p, x, sr2, subtype='PCM_24' if sf.info(p).subtype == 'PCM_24' else sf.info(p).subtype)
    out[ten] = {'ha_dB_khi_noi': d, 'ty_le_thoi_gian_noi': round(float(noi.mean()), 3)}
print(json.dumps(out, ensure_ascii=False))

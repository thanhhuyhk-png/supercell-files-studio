"""Nhịp cắt của tập "Thức trắng đêm trước ngày lớn" theo giọng đã đọc (Brian, một lần cả bài).

    python -I nhip.py

Đọc tap/dem-truoc-ngay-lon/giong/giong-canh.json (mốc lời từng dòng trong brian-ca-bai.wav), chèn khoảng lặng:
  - THO giây trước mỗi dòng mở một mốc giờ (DONG_THO), để người xem kịp đổi giờ;
  - LANG_16 giây cho dòng 16 (không lời, 4 AM), chèn giữa dòng 15 và 17;
  - GIU_CUOI giây sau dòng 27 (giữ rung rồi cắt đen).
Ghi:
  - studio/out/goha-moi/tap-dem/nhip.json: mỗi cảnh S01..S27 có khung đầu (toàn cục, 30 fps), số khung, mốc lời trong cảnh,
    mốc từng chữ `tu` ([chữ, khung đầu, khung cuối], khung cục bộ 0 = khung đầu cảnh);
  - studio/out/goha-moi/tap-dem/giong-dung.wav: giọng đã chèn khoảng lặng, dài đúng bằng phim.
Mốc cắt: CAT_TRUOC giây trước khi lời của cảnh bắt đầu (cảnh 1 bắt đầu ở 0).
"""
import json
import wave
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parents[4]
GIONG = GOC / 'tap' / 'dem-truoc-ngay-lon' / 'giong'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
FPS = 30
THO = 0.4
DONG_THO = (6, 10, 13, 18, 22, 23)  # One AM · Two forty-seven · Four AM · Six AM · 7 AM báo thức · Eight AM
LANG_16 = 4.0
GIU_CUOI = 1.2
CAT_TRUOC = 0.15
VAO_16 = 0.3  # cảnh 16 bắt đầu sau khi lời dòng 15 dứt


def main():
    gc = json.loads((GIONG / 'giong-canh.json').read_text(encoding='utf-8'))
    dong = gc['dong']
    with wave.open(str(GIONG / gc['file'])) as f:
        sr, ch, sw = f.getframerate(), f.getnchannels(), f.getsampwidth()
        a = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).reshape(-1, ch)
    co_loi = [d for d in dong if d['start'] is not None]
    # điểm chèn (giây, trong file gốc) -> độ dài khoảng lặng
    chen = {}
    for i, d in enumerate(co_loi[1:], 1):
        truoc = co_loi[i - 1]
        giua = (truoc['end'] + d['start']) / 2
        if d['stt'] in DONG_THO:
            chen[giua] = chen.get(giua, 0) + THO
        if d['stt'] == 17:
            chen[giua] = chen.get(giua, 0) + LANG_16

    def doi(t):  # giây gốc -> giây trên phim
        return t + sum(g for x, g in chen.items() if x <= t)

    # giọng đã chèn
    phan, dau = [], 0
    for x in sorted(chen):
        k = int(round(x * sr))
        phan += [a[dau:k], np.zeros((int(round(chen[x] * sr)), ch), dtype=np.int16)]
        dau = k
    phan.append(a[dau:])
    tong = doi(co_loi[-1]['end']) + GIU_CUOI
    out = np.concatenate(phan)
    n_can = int(round(tong * sr))
    out = np.concatenate([out, np.zeros((max(0, n_can - len(out)), ch), dtype=np.int16)])[:n_can]
    RA.mkdir(parents=True, exist_ok=True)
    with wave.open(str(RA / 'giong-dung.wav'), 'wb') as f:
        f.setnchannels(ch)
        f.setsampwidth(sw)
        f.setframerate(sr)
        f.writeframes(out.tobytes())

    # mốc cắt
    cat = []
    for d in dong:
        if d['stt'] == 1:
            cat.append(0.0)
        elif d['start'] is None:  # dòng 16
            truoc = next(x for x in dong if x['stt'] == d['stt'] - 1)
            cat.append(doi(truoc['end']) + VAO_16)
        else:
            cat.append(doi(d['start']) - CAT_TRUOC)
    cat.append(tong)
    tu_goc = [w for w in json.loads((GIONG / 'brian-ca-bai.rc.json').read_text(encoding='utf-8'))['results'][0]['words']
              if not w['text'].startswith('[')]
    canh, k_tu = [], 0
    for i, d in enumerate(dong):
        f0 = int(round(cat[i] * FPS))
        f1 = int(round(cat[i + 1] * FPS))
        lc = None
        if d['start'] is not None:  # mốc lời trong cảnh, tính bằng khung cục bộ (0 = khung đầu cảnh)
            lc = [int(round(doi(d['start']) * FPS)) - f0, int(round(doi(d['end']) * FPS)) - f0]
        tu = []  # [chữ, khung đầu, khung cuối] cục bộ: khớp động tác vào đúng chữ
        for w in tu_goc[k_tu:k_tu + len(d['loi'].split())]:
            tu.append([w['text'], int(round(doi(w['start_ms'] / 1000) * FPS)) - f0, int(round(doi(w['end_ms'] / 1000) * FPS)) - f0])
        k_tu += len(d['loi'].split())
        canh.append(dict(id=f"S{d['stt']:02d}", stt=d['stt'], loi=d['loi'], f0=f0, n=f1 - f0, giay=round((f1 - f0) / FPS, 2), loi_khung=lc,
                         tu=tu))
    kq = dict(fps=FPS, tong_khung=int(round(tong * FPS)), tong_giay=round(tong, 2), giong='giong-dung.wav', canh=canh)
    (RA / 'nhip.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')
    for c in canh:
        print(f"{c['id']} f0 {c['f0']:5d} n {c['n']:4d} ({c['giay']:5.2f}s) loi {c['loi_khung']}")
    print(f"TONG {kq['tong_giay']}s, {kq['tong_khung']} khung")


main()

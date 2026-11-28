"""Đo khung theo loại (B4 Tham Hoa US): sáng TB, điểm gần đen, điểm sáng nhấn, tương phản cục bộ, màu rực, số nguồn sáng.

  python -X utf8 -I tools/kiem/do-khung-loai.py <nhan.json> [--json out.json]

nhan.json: {"<loai>": ["đường/ảnh.jpg", ...], ...}. Mọi ảnh thu về 320x180.
- Y: độ sáng 0..1 (Rec.709). Gần đen: Y < 0,10. Sáng nhấn: Y > 0,80.
- Tương phản cục bộ: trung bình độ lệch chuẩn Y trong ô 20x20 (cùng thước cho ta và mẫu, chỉ so tương đối).
- Màu rực: S > 0,5 và V > 0,4.
- Nguồn sáng: số cụm liền Y > 0,80 rộng ≥ 12 điểm ảnh (≈0,02 % khung).
"""
import json, sys, statistics
import numpy as np
from PIL import Image


def cum(mask):
    h, w = mask.shape; seen = np.zeros_like(mask); n = 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = 1; c = 0
                while st:
                    a, b = st.pop(); c += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = a + dy, b + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                            seen[yy, xx] = 1; st.append((yy, xx))
                if c >= 12: n += 1
    return n


def do(p):
    im = Image.open(p).convert('RGB').resize((320, 180))
    a = np.asarray(im, dtype=np.float32) / 255
    Y = a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
    hsv = np.asarray(im.convert('HSV'), dtype=np.float32) / 255
    blocks = Y.reshape(9, 20, 16, 20).std(axis=(1, 3))
    return dict(sang=float(Y.mean()), den=float((Y < .10).mean()), nhan=float((Y > .8).mean()),
                tpcb=float(blocks.mean()), ruc=float(((hsv[..., 1] > .5) & (hsv[..., 2] > .4)).mean()),
                nguon=cum(Y > .8))


def main():
    nhan = json.load(open(sys.argv[1], encoding='utf-8'))
    out = {}
    print(f"{'loai':<14}{'n':>4}{'sang':>7}{'den%':>7}{'nhan%':>7}{'tpcb':>7}{'ruc%':>7}{'nguon':>7}")
    for k, fs in nhan.items():
        rs = [do(f) for f in fs]
        m = {key: statistics.median(r[key] for r in rs) for key in rs[0]}
        out[k] = dict(n=len(rs), **m)
        print(f"{k:<14}{len(rs):>4}{m['sang']:>7.3f}{m['den']*100:>7.1f}{m['nhan']*100:>7.2f}{m['tpcb']:>7.3f}{m['ruc']*100:>7.1f}{m['nguon']:>7.1f}")
    if '--json' in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

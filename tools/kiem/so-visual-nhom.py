"""So visual storyboard của ta với Model Link và top view bằng chỉ số ảnh đo được (cùng thước).

  python -X utf8 -I tools/kiem/so-visual-nhom.py <nhom.json> <out.json>

nhom.json: {"<nhom>": ["thu_muc_hoac_anh", ...]}. Ảnh thu về 640x360.
Chỉ số mỗi khung:
- sang: độ sáng TB (Y Rec.709)          - tpcb: tương phản cục bộ (std Y ô 20x20 ở 320x180)
- dai: dải sáng p95-p5                    - mau: colorfulness Hasler-Süsstrunk
- canh: mật độ cạnh (Sobel > ngưỡng)      - chi_tiet: entropy hướng gradient-độ lớn (độ "đầy" chi tiết)
- sau: độ chênh nét giữa vùng nét nhất và mờ nhất (p90/p10 năng lượng Laplacian theo ô) -> chiều sâu/tiền cảnh mờ
- so_mau: số màu khác nhau sau lượng tử 4 bit/kênh (đa dạng bảng màu)
- nhan: % điểm sáng nhấn Y>0.8
"""
import json, sys, glob, os, statistics
import numpy as np
from PIL import Image


def files(x):
    if os.path.isdir(x):
        return sorted(glob.glob(os.path.join(x, '*.jpg')) + glob.glob(os.path.join(x, '*.png')))
    return [x]


def do(p):
    im = Image.open(p).convert('RGB').resize((640, 360))
    a = np.asarray(im, dtype=np.float32) / 255
    Y = a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
    ys = np.asarray(im.resize((320, 180)).convert('L'), dtype=np.float32) / 255
    tpcb = ys.reshape(9, 20, 16, 20).std(axis=(1, 3)).mean()
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    rg, yb = R - G, .5 * (R + G) - B
    mau = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + .3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    gx = np.zeros_like(Y); gy = np.zeros_like(Y)
    gx[:, 1:-1] = Y[:, 2:] - Y[:, :-2]; gy[1:-1] = Y[2:] - Y[:-2]
    mag = np.hypot(gx, gy)
    canh = (mag > .08).mean()
    h, _ = np.histogram(mag[mag > .02], bins=32, range=(0, 1))
    pr = h / max(h.sum(), 1); pr = pr[pr > 0]
    chi_tiet = float(-(pr * np.log2(pr)).sum()) * (mag > .02).mean()
    lap = np.abs(4 * Y[1:-1, 1:-1] - Y[:-2, 1:-1] - Y[2:, 1:-1] - Y[1:-1, :-2] - Y[1:-1, 2:])
    lap = lap[:358 - 358 % 18, :638 - 638 % 22]
    e = lap.reshape(lap.shape[0] // 18, 18, lap.shape[1] // 22, 22).mean(axis=(1, 3)).ravel()
    sau = float(np.log10((np.percentile(e, 90) + 1e-3) / (np.percentile(e, 10) + 1e-3)))
    q = (np.asarray(im.resize((320, 180)), dtype=np.uint16) >> 4)
    so_mau = len(np.unique(q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]))
    return dict(sang=float(Y.mean()), tpcb=float(tpcb), dai=float(np.percentile(Y, 95) - np.percentile(Y, 5)),
                mau=float(mau), canh=float(canh), chi_tiet=chi_tiet, sau=sau, so_mau=so_mau,
                nhan=float((Y > .8).mean()))


def main():
    nhom = json.load(open(sys.argv[1], encoding='utf-8'))
    out = {}
    for k, srcs in nhom.items():
        fs = [f for s in srcs for f in files(s)]
        rs = [do(f) for f in fs]
        out[k] = dict(n=len(rs), **{key: statistics.median(r[key] for r in rs) for key in rs[0]})
        print(k, out[k], flush=True)
    json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

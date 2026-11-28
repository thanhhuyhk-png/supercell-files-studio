"""Đo ánh sáng của một ảnh (numpy + Pillow, không cần Blender).

Số đo theo brief chung:
  Y  = 0,2126 R + 0,7152 G + 0,0722 B  (sRGB 0–1, không đổi sang tuyến tính)
  gan_den = % điểm ảnh có Y < 0,08
  dam     = % điểm ảnh có S > 0,35 và max(R,G,B) > 0,25
  vung    = Y trung bình theo 5 vùng: tam (40 % giữa), tren, duoi, trai, phai (dải viền 30 %)
  hist    = % điểm ảnh theo 5 bậc Y: <0,08 | 0,08–0,2 | 0,2–0,4 | 0,4–0,7 | ≥0,7
  max_y   = Y phân vị 99,5 (độ sáng điểm nhấn), dung de biet "nguon sang"

Dùng: python -I do_anh.py anh1.png [anh2.jpg ...]   (in một dòng/ảnh, thêm --json để ra JSON)
"""
import io
import json
import sys

import numpy as np
from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BAC = (0.0, 0.08, 0.2, 0.4, 0.7, 1.01)


def doc(path_or_img):
    im = path_or_img if isinstance(path_or_img, Image.Image) else Image.open(path_or_img)
    return np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0


def do(path_or_img):
    a = doc(path_or_img)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    h, w = y.shape
    t0, t1 = int(h * 0.3), int(h * 0.7)
    c0, c1 = int(w * 0.3), int(w * 0.7)
    vung = {
        'tam': float(y[t0:t1, c0:c1].mean()),
        'tren': float(y[:t0].mean()),
        'duoi': float(y[t1:].mean()),
        'trai': float(y[:, :c0].mean()),
        'phai': float(y[:, c1:].mean()),
    }
    hist = [float(((y >= BAC[i]) & (y < BAC[i + 1])).mean() * 100) for i in range(5)]
    return {
        'y': float(y.mean()),
        'gan_den': float((y < 0.08).mean() * 100),
        'dam': float(((s > 0.35) & (mx > 0.25)).mean() * 100),
        'vung': vung,
        'hist': hist,
        'p995': float(np.percentile(y, 99.5)),
        'size': [w, h],
    }


def dong(ten, d):
    v = d['vung']
    return (f"{ten}: Y={d['y']:.3f}  đen={d['gan_den']:.1f}%  đậm={d['dam']:.1f}%  "
            f"vùng[tâm {v['tam']:.2f} trên {v['tren']:.2f} dưới {v['duoi']:.2f} trái {v['trai']:.2f} phải {v['phai']:.2f}]  "
            f"hist[{' '.join(f'{x:.0f}' for x in d['hist'])}]  p99.5={d['p995']:.2f}")


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    kq = {p: do(p) for p in args}
    if '--json' in sys.argv:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    else:
        for p, d in kq.items():
            print(dong(p.replace('\\', '/').split('/')[-1], d))


# ---- đo DOF và quang sai (phiên mẹ yêu cầu: DOF phải thấy rõ, quang sai 1–2 px) ----
def do_net(path_or_img, vung):
    """Độ nét = phương sai Laplacian của Y trong vùng vung=(x0,y0,x1,y1 theo tỉ lệ). Lớn = nét, nhỏ = nhoè."""
    a = doc(path_or_img)
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    h, w = y.shape
    c = y[int(vung[1] * h):int(vung[3] * h), int(vung[0] * w):int(vung[2] * w)]
    lap = c[1:-1, 1:-1] * 4 - c[:-2, 1:-1] - c[2:, 1:-1] - c[1:-1, :-2] - c[1:-1, 2:]
    # chuẩn hoá theo độ sáng vùng để vùng tối không bị coi là "nhoè"
    return float(lap.var() / max(c.mean() ** 2, 1e-6))


def lech_rb(path_or_img, vung=(0.0, 0.0, 1.0, 1.0)):
    """Độ lệch ngang giữa kênh R và B (pixel, dưới-pixel) bằng tương quan pha; dấu dương = R lệch sang phải so với B."""
    a = doc(path_or_img)
    h, w = a.shape[:2]
    c = a[int(vung[1] * h):int(vung[3] * h), int(vung[0] * w):int(vung[2] * w)]
    r, b = c[..., 0].mean(0), c[..., 2].mean(0)
    r, b = r - r.mean(), b - b.mean()
    best, bs = 0.0, -1e9
    for s in np.arange(-4, 4.01, 0.25):
        xs = np.arange(len(r))
        v = float((np.interp(xs - s, xs, r) * b).sum())
        if v > bs:
            best, bs = float(s), v
    return best

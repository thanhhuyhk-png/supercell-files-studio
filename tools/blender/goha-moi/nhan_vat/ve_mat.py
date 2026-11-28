"""Vẽ nét mặt nhân vật thành atlas 4×4 ô bằng numpy (khoảng cách có dấu, khử răng cưa), không cần Blender.

Mỗi ô là một biểu cảm; 8 ô đầu mắt mở, 8 ô sau cùng biểu cảm nhưng mắt nhắm (chớp mắt).
    BIEU_CAM = ['binh-thuong', 'vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong', 'noi']
    o = BIEU_CAM.index(ten) + 8 * nham
Toạ độ mặt: x, y trong [-1, 1] (x trái→phải như người xem nhìn, y dưới→lên). Ô số i nằm ở cột i % 4, hàng i // 4 tính
từ đáy ảnh (đúng thứ tự điểm ảnh của Blender). Trả về hai mảng (H, W, 4): `mau` (RGBA thẳng, không nhân trước alpha)
và `sang` (RGB phát sáng: đốm sáng mắt, nước mắt, má ửng; alpha bỏ qua).
"""
import math

import numpy as np

BIEU_CAM = ['binh-thuong', 'vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong', 'noi']
BUON_GIOT = True  # False: nét 'buon' không có giọt nước mắt (mệt, buồn lặng; dùng cho cảnh mở trước lúc khóc)


def hex3(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


class Vai:
    """Một ô vẽ N×N: lớp màu RGBA và lớp phát sáng RGB, toạ độ mặt [-1, 1]."""

    def __init__(self, n):
        self.n = n
        self.mau = np.zeros((n, n, 4), np.float32)
        self.sang = np.zeros((n, n, 3), np.float32)
        self.px = 2.0 / n  # một điểm ảnh tính theo đơn vị mặt

    def _cua_so(self, x0, y0, x1, y1):
        n = self.n
        c0 = max(0, int((x0 + 1) / 2 * n) - 2)
        c1 = min(n, int((x1 + 1) / 2 * n) + 3)
        r0 = max(0, int((y0 + 1) / 2 * n) - 2)
        r1 = min(n, int((y1 + 1) / 2 * n) + 3)
        if c1 <= c0 or r1 <= r0:
            return None
        xs = (np.arange(c0, c1, dtype=np.float32) + 0.5) / n * 2 - 1
        ys = (np.arange(r0, r1, dtype=np.float32) + 0.5) / n * 2 - 1
        X, Y = np.meshgrid(xs, ys)
        return (slice(r0, r1), slice(c0, c1)), X, Y

    def to(self, sdf, bbox, mau, a=1.0, sang=None, k_sang=1.0, mo=1.0):
        """Tô vùng sdf(X, Y) <= 0. mau hex; sang: hex màu phát sáng (None = không phát); mo: độ nhoè mép (px)."""
        w = self._cua_so(*bbox)
        if w is None:
            return
        sl, X, Y = w
        d = sdf(X, Y)
        cov = np.clip(0.5 - d / (self.px * mo), 0.0, 1.0) * a
        c = hex3(mau)
        M = self.mau[sl]
        M[..., :3] = M[..., :3] * (1 - cov[..., None]) + c * cov[..., None]
        M[..., 3] = M[..., 3] + cov * (1 - M[..., 3])
        S = self.sang[sl]
        if sang is None:
            S *= (1 - cov[..., None])
        else:
            S[:] = S * (1 - cov[..., None]) + hex3(sang) * k_sang * cov[..., None]


# ------------------------------------------------------------------ hình cơ bản (khoảng cách có dấu)
def sd_elip(cx, cy, a, b, quay=0.0):
    ca, sa = math.cos(quay), math.sin(quay)

    def f(X, Y):
        x = (X - cx) * ca + (Y - cy) * sa
        y = -(X - cx) * sa + (Y - cy) * ca
        k0 = np.sqrt((x / a) ** 2 + (y / b) ** 2)
        k1 = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2) + 1e-9
        return k0 * (k0 - 1.0) / k1
    return f, (cx - max(a, b), cy - max(a, b), cx + max(a, b), cy + max(a, b))


def sd_duong(pts, r0, r1=None):
    """Nét dày theo đường gấp khúc pts; độ dày thuôn từ r0 (đầu) tới r1 (cuối)."""
    r1 = r0 if r1 is None else r1
    P = np.asarray(pts, np.float32)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    tong = max(L[-1], 1e-6)

    def f(X, Y):
        d = np.full(X.shape, 1e9, np.float32)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            ba = b - a
            h = np.clip(((X - a[0]) * ba[0] + (Y - a[1]) * ba[1]) / max(ba @ ba, 1e-12), 0, 1)
            dd = np.hypot(X - a[0] - ba[0] * h, Y - a[1] - ba[1] * h)
            t = (L[i] + h * (L[i + 1] - L[i])) / tong
            # đầu nét tròn, thân thuôn: bán kính lớn nhất ở giữa nếu r0 == r1 thì đều
            r = r0 + (r1 - r0) * t
            d = np.minimum(d, dd - r)
        return d
    m = max(r0, r1)
    return f, (P[:, 0].min() - m, P[:, 1].min() - m, P[:, 0].max() + m, P[:, 1].max() + m)


def bez(p0, p1, p2, n=20):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.asarray(p, np.float32) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def sd_bez(p0, p1, p2, r0, r1=None, n=20):
    return sd_duong(bez(p0, p1, p2, n), r0, r1)


def sd_nhon(p0, p1, p2, r, n=24):
    """Nét cọ: mảnh hai đầu, dày ở giữa."""
    P = bez(p0, p1, p2, n)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    tong = max(L[-1], 1e-6)

    def f(X, Y):
        d = np.full(X.shape, 1e9, np.float32)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            ba = b - a
            h = np.clip(((X - a[0]) * ba[0] + (Y - a[1]) * ba[1]) / max(ba @ ba, 1e-12), 0, 1)
            dd = np.hypot(X - a[0] - ba[0] * h, Y - a[1] - ba[1] * h)
            t = (L[i] + h * (L[i + 1] - L[i])) / tong
            rr = r * (0.35 + 0.65 * np.sin(np.pi * np.clip(t, 0, 1)))
            d = np.minimum(d, dd - rr)
        return d
    return f, (P[:, 0].min() - r, P[:, 1].min() - r, P[:, 0].max() + r, P[:, 1].max() + r)


def giao(A, B):
    fa, ba = A
    fb, _ = B
    return (lambda X, Y: np.maximum(fa(X, Y), fb(X, Y))), ba


def tru(A, B):
    fa, ba = A
    fb, _ = B
    return (lambda X, Y: np.maximum(fa(X, Y), -fb(X, Y))), ba


def nua(nx, ny, c):
    """Nửa mặt phẳng nx*x + ny*y <= c."""
    return (lambda X, Y: X * nx + Y * ny - c), (-1, -1, 1, 1)


def nap_mi(cx, cy, b, k, h, s):
    """Mí trên cắt mắt: giữ phần y <= cy + b*h + k*(u - cx_abs) với u = s*x (dương hướng ra ngoài)."""
    ex = abs(cx)
    return (lambda X, Y: (Y - (cy + b * h + k * (s * X - ex))) / math.sqrt(1 + k * k)), (-1, -1, 1, 1)


# ------------------------------------------------------------------ phong cách từng hướng
KIEU = {
    # Bánh Bao: mắt bầu dục đen to, đốm sáng kép, mày khối ngắn, miệng đổi hình, má hồng
    'banh-bao': dict(ex=0.36, ey=-0.02, ea=0.15, eb=0.205, mat='oval', mau_mat='#22161C', may='#3B2620', may_r=0.042,
                     may_y=0.34, may_dai=0.13, mieng='#4A1E26', trong='#6A1F30', luoi='#E8707C', mieng_r=0.026,
                     my=-0.38, ma='#F2877F', ma_a=0.55, ma_x=0.56, ma_y=-0.2, ma_a_r=0.13, ma_b_r=0.075,
                     sang='#FFFFFF', long_mi='#22161C'),
    # Lật Đật: mắt viên thuốc dọc khít nhau, mày gạch nổi, miệng nhỏ, má tròn đậm
    'lat-dat': dict(ex=0.27, ey=0.0, ea=0.105, eb=0.2, mat='pill', mau_mat='#1E1418', may='#2E1E1A', may_r=0.036,
                    may_y=0.36, may_dai=0.1, mieng='#4A1E26', trong='#6A1F30', luoi='#E8707C', mieng_r=0.024,
                    my=-0.4, ma='#FF7E8A', ma_a=0.7, ma_x=0.52, ma_y=-0.24, ma_a_r=0.1, ma_b_r=0.1,
                    sang='#FFFFFF', long_mi='#1E1418'),
    # Đèn Lồng: nét mực trên giấy sáng, mày nét cọ, má ửng đỏ phát sáng
    'den-long': dict(ex=0.34, ey=0.02, ea=0.115, eb=0.155, mat='oval', mau_mat='#2A160E', may='#2A160E', may_r=0.04,
                     may_y=0.32, may_dai=0.14, mieng='#2A160E', trong='#5A1A12', luoi='#D8604A', mieng_r=0.03,
                     my=-0.34, ma='#FF5A3C', ma_a=0.45, ma_x=0.55, ma_y=-0.18, ma_a_r=0.12, ma_b_r=0.07,
                     sang='#FFF4DC', long_mi='#2A160E', ma_sang=True, cu='mực'),
}


def _mat_mo(v, S, s, cx, cy, a, b, mi=None, sang=True, kich_sang=1.0, lech=(0.0, 0.0)):
    """Một mắt mở. mi=(k, h): cắt mí trên. lech: con ngươi/đốm sáng nhìn lệch."""
    if S['mat'] == 'pill':
        hinh = sd_duong([(cx, cy - b + a), (cx, cy + b - a)], a)
    else:
        hinh = sd_elip(cx, cy, a, b)
    if mi:
        hinh = giao(hinh, nap_mi(cx, cy, b, mi[0], mi[1], s))
    v.to(*hinh, S['mau_mat'])
    if sang:
        hx, hy = cx + a * 0.32 + lech[0], cy + b * 0.38 + lech[1]
        r = a * 0.42 * kich_sang
        dom = sd_elip(hx, hy, r, r * 1.1)
        if mi:
            dom = giao(dom, nap_mi(cx, cy, b, mi[0], mi[1] - 0.12, s))
        v.to(*dom, S['sang'], sang=S['sang'], k_sang=1.0)
        dom2 = sd_elip(cx - a * 0.3 + lech[0] * 0.5, cy - b * 0.42 + lech[1] * 0.5, r * 0.42, r * 0.42)
        v.to(*dom2, S['sang'], a=0.9, sang=S['sang'], k_sang=0.7)


def _long_mi(v, S, s, cx, cy, a, b, nham=False):
    """Hai sợi mi ở góc ngoài trên (nữ)."""
    if nham:
        goc = [(cx + s * a * 1.0, cy + 0.0)]
        for i, (dx, dy) in enumerate(((0.07, -0.02), (0.06, -0.06))):
            x0, y0 = cx + s * (a * 0.95 - 0.01 * i), cy - 0.01 - 0.025 * i
            v.to(*sd_nhon((x0, y0), (x0 + s * dx * 0.6, y0 + dy * 0.3), (x0 + s * dx, y0 + dy), 0.016),
                 S['long_mi'])
        return goc
    for th, dai in ((25, 0.085), (52, 0.075)):
        t = math.radians(th)
        x0, y0 = cx + s * a * math.cos(t) * 0.97, cy + b * math.sin(t) * 0.97
        dx, dy = s * math.cos(t + 0.25) * dai, math.sin(t + 0.25) * dai
        v.to(*sd_nhon((x0, y0), (x0 + dx * 0.55, y0 + dy * 0.45), (x0 + dx, y0 + dy), 0.017), S['long_mi'])


def _mat_nham(v, S, s, cx, cy, a, nu, cong=-0.09, day=None):
    """Mắt nhắm: cung võng xuống (cong < 0) hoặc cung vồng lên (cong > 0, mắt cười)."""
    day = day or S['may_r'] * 0.95
    v.to(*sd_bez((cx - a * 1.05, cy + 0.01), (cx, cy + cong * 2), (cx + a * 1.05, cy + 0.01), day), S['mau_mat'])
    if nu:
        y_ngoai = cy + 0.01
        for i, (dx, dy) in enumerate(((0.06, 0.03 if cong > 0 else -0.03), (0.05, 0.065 if cong > 0 else -0.06))):
            x0 = cx + s * a * 1.0
            v.to(*sd_nhon((x0, y_ngoai), (x0 + s * dx * 0.6, y_ngoai + dy * 0.4), (x0 + s * dx, y_ngoai + dy),
                          0.015), S['long_mi'])


def _may(v, S, s, cx, y, trong, ngoai, cong=0.03, day=1.0):
    """Lông mày: trong/ngoài = độ cao đầu trong/đầu ngoài so với y; cong = độ vồng giữa."""
    d = S['may_dai']
    p0 = (cx - s * d, y + trong)
    p2 = (cx + s * d, y + ngoai)
    p1 = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2 + cong)
    if S.get('cu') == 'mực':
        v.to(*sd_nhon(p0, p1, p2, S['may_r'] * 1.15 * day), S['may'])
    else:
        v.to(*sd_bez(p0, p1, p2, S['may_r'] * day, S['may_r'] * 0.8 * day), S['may'])


def _ma(v, S, k=1.0, gach=False):
    for s in (-1, 1):
        cx = s * S['ma_x']
        f = sd_elip(cx, S['ma_y'], S['ma_a_r'] * (1 + 0.15 * (k - 1)), S['ma_b_r'])
        sang = S['ma'] if S.get('ma_sang') else None
        v.to(*f, S['ma'], a=min(1.0, S['ma_a'] * k), sang=sang, k_sang=0.55 * k, mo=6.0)
        if gach:
            for i in range(3):
                x = cx - 0.07 + 0.07 * i
                v.to(*sd_duong([(x - 0.025, S['ma_y'] - 0.04), (x + 0.025, S['ma_y'] + 0.04)], 0.011), '#D8505E',
                     a=0.85)


def _mieng_cuoi(v, S, rong=0.11, sau=0.06, y=None):
    y = S['my'] if y is None else y
    v.to(*sd_bez((-rong, y + 0.02), (0, y - sau * 2 + 0.02), (rong, y + 0.02), S['mieng_r']), S['mieng'])


def _mieng_ha(v, S, rong=0.15, cao=0.15, y=None, luoi=True):
    """Miệng cười há (chữ D úp): mép trên phẳng, đáy tròn."""
    y = S['my'] if y is None else y
    vung = giao(sd_elip(0, y, rong, cao), nua(0, 1, y + 0.025))
    vien = giao(sd_elip(0, y, rong + S['mieng_r'] * 0.6, cao + S['mieng_r'] * 0.6), nua(0, 1, y + 0.025 + 0.02))
    v.to(*vien, S['mieng'])
    v.to(*vung, S['trong'])
    if luoi:
        v.to(*giao(sd_elip(0, y - cao * 0.78, rong * 0.6, cao * 0.42), vung), S['luoi'])


def _mieng_tron(v, S, a, b, y=None, luoi=False):
    y = S['my'] if y is None else y
    v.to(*sd_elip(0, y, a + S['mieng_r'] * 0.6, b + S['mieng_r'] * 0.6), S['mieng'])
    v.to(*sd_elip(0, y, a, b), S['trong'])
    if luoi:
        v.to(*giao(sd_elip(0, y - b * 0.75, a * 0.7, b * 0.45), sd_elip(0, y, a, b)), S['luoi'])


def _giot(v, cx, cy, r, mau='#9ED8FF'):
    """Giọt nước (nước mắt, mồ hôi) phát sáng nhẹ."""
    tron = sd_elip(cx, cy, r, r)
    nhon = sd_duong([(cx, cy + r * 2.2), (cx, cy + r * 0.2)], r * 0.25, r * 0.95)
    f = (lambda X, Y: np.minimum(tron[0](X, Y), nhon[0](X, Y))), (cx - r, cy - r, cx + r, cy + r * 2.4)
    v.to(*f, mau, sang=mau, k_sang=0.8)
    v.to(*sd_elip(cx - r * 0.35, cy + r * 0.1, r * 0.25, r * 0.35), '#FFFFFF', a=0.9, sang='#FFFFFF', k_sang=0.6)


def ve_o(huong, gioi, ten, nham, n=512):
    """Vẽ một ô biểu cảm; trả về Vai."""
    S = KIEU[huong]
    nu = gioi == 'nu'
    v = Vai(n)
    ex, ey, a, b = S['ex'], S['ey'], S['ea'], S['eb']
    if nu:
        a, b = a * 1.06, b * 1.06
    my_y = S['may_y']

    # má hồng nền trước (nằm dưới nét)
    k_ma = {'vui': 1.35, 'nguong': 1.8, 'gian': 0.5, 'so': 0.4, 'buon': 0.8}.get(ten, 1.0)
    _ma(v, S, k_ma, gach=(ten == 'nguong'))

    for s in (-1, 1):
        cx = s * ex
        if ten == 'vui':
            _may(v, S, s, cx, my_y + 0.07, -0.01, -0.02, cong=0.06)
            _mat_nham(v, S, s, cx, ey - 0.02, a, nu, cong=0.1, day=S['may_r'] * 1.1)
            continue
        if ten == 'buon':
            _may(v, S, s, cx, my_y + 0.02, 0.08, -0.05, cong=0.0)
        elif ten == 'so':
            _may(v, S, s, cx, my_y + 0.08, 0.07, -0.02, cong=-0.01)
        elif ten == 'ngac-nhien':
            _may(v, S, s, cx, my_y + 0.13, 0.0, -0.02, cong=0.06)
        elif ten == 'gian':
            _may(v, S, s, cx, my_y - 0.02, -0.09, 0.05, cong=-0.015, day=1.25)
        elif ten == 'nguong':
            _may(v, S, s, cx, my_y + 0.03, 0.05, -0.02, cong=0.01)
        else:
            _may(v, S, s, cx, my_y, -0.005, 0.0, cong=0.035)

        if nham:
            _mat_nham(v, S, s, cx, ey - 0.03, a, nu, cong=-0.075)
            continue
        if ten == 'buon':
            _mat_mo(v, S, s, cx, ey - 0.02, a, b * 0.95, mi=(-0.45, 0.55))
        elif ten == 'so':
            # lòng trắng to, con ngươi nhỏ run
            v.to(*sd_elip(cx, ey + 0.01, a * 1.15, b * 1.12), '#F6EFE8', sang='#F6EFE8', k_sang=0.35)
            v.to(*sd_elip(cx + s * -0.01, ey - 0.01, a * 0.5, a * 0.56), S['mau_mat'])
            v.to(*sd_elip(cx + s * -0.01 + a * 0.15, ey + a * 0.18, a * 0.15, a * 0.15), S['sang'],
                 sang=S['sang'])
            v.to(*tru(sd_elip(cx, ey + 0.01, a * 1.15 + S['may_r'] * 0.5, b * 1.12 + S['may_r'] * 0.5),
                      sd_elip(cx, ey + 0.01, a * 1.15, b * 1.12)), S['mau_mat'])
        elif ten == 'ngac-nhien':
            _mat_mo(v, S, s, cx, ey + 0.03, a * 1.18, b * 1.12, kich_sang=1.15)
        elif ten == 'gian':
            _mat_mo(v, S, s, cx, ey - 0.02, a, b * 0.95, mi=(0.75, 0.32))
        elif ten == 'nguong':
            _mat_mo(v, S, s, cx - 0.05, ey - 0.03, a * 0.95, b * 0.9, mi=(0.0, 0.42), lech=(-0.03, -0.02))
        else:
            _mat_mo(v, S, s, cx, ey, a, b)
        if nu and ten not in ('so',):
            _long_mi(v, S, s, cx if ten != 'nguong' else cx - 0.05, ey, a, b)

    # miệng
    if ten == 'vui':
        _mieng_ha(v, S, 0.16, 0.15)
    elif ten == 'buon':
        my = S['my']
        v.to(*sd_bez((-0.1, my - 0.05), (0, my + 0.06), (0.1, my - 0.05), S['mieng_r']), S['mieng'])
        if not nham and BUON_GIOT:
            _giot(v, ex + 0.02, ey - b - 0.1, 0.045)
    elif ten == 'so':
        my = S['my']
        pts = [(-0.14 + 0.035 * i, my + (0.022 if i % 2 else -0.022)) for i in range(9)]
        v.to(*sd_duong(pts, S['mieng_r'] * 0.9), S['mieng'])
        _giot(v, -0.66, 0.4, 0.05)
    elif ten == 'ngac-nhien':
        _mieng_tron(v, S, 0.07, 0.095, y=S['my'] - 0.02)
    elif ten == 'gian':
        my = S['my'] - 0.02
        v.to(*sd_duong([(-0.13, my), (0.13, my)], 0.06), S['mieng'])
        v.to(*sd_duong([(-0.125, my + 0.004), (0.125, my + 0.004)], 0.04), '#F4ECE4')
        v.to(*sd_duong([(-0.12, my + 0.004), (0.12, my + 0.004)], 0.007), S['mieng'])
        for x in (-0.06, 0.0, 0.06):
            v.to(*sd_duong([(x, my - 0.03), (x, my + 0.035)], 0.006), S['mieng'], a=0.8)
    elif ten == 'nguong':
        my = S['my'] + 0.01
        pts = [(-0.09 + 0.0225 * i, my + 0.018 * math.sin(i * math.pi / 2)) for i in range(9)]
        v.to(*sd_duong(pts, S['mieng_r'] * 0.85), S['mieng'])
    elif ten == 'noi':
        _mieng_tron(v, S, 0.1, 0.075, y=S['my'] - 0.01, luoi=True)
    else:
        _mieng_cuoi(v, S)
    return v


def atlas(huong, gioi, n=512):
    """Atlas 4×4 ô (4n × 4n): (mau RGBA, sang RGB) theo thứ tự điểm ảnh của Blender (hàng 0 = đáy)."""
    N = 4 * n
    mau = np.zeros((N, N, 4), np.float32)
    sang = np.zeros((N, N, 3), np.float32)
    for i in range(16):
        ten, nham = BIEU_CAM[i % 8], i // 8
        v = ve_o(huong, gioi, ten, nham, n)
        r, c = i // 4, i % 4
        mau[r * n:(r + 1) * n, c * n:(c + 1) * n] = v.mau
        sang[r * n:(r + 1) * n, c * n:(c + 1) * n] = v.sang
    return mau, sang


def o_so(ten, nham=False):
    return BIEU_CAM.index(ten) + 8 * int(bool(nham))


if __name__ == '__main__':  # xem thử atlas bằng PIL: python ve_mat.py <huong> <gioi> <ra.png>
    import sys
    from PIL import Image
    h, g, ra = sys.argv[1], sys.argv[2], sys.argv[3]
    m, s = atlas(h, g, 256)
    nen = np.ones_like(m[..., :3]) * hex3('#E8B48C')
    anh = nen * (1 - m[..., 3:]) + m[..., :3] * m[..., 3:]
    Image.fromarray((np.clip(anh[::-1], 0, 1) * 255).astype(np.uint8)).save(ra)

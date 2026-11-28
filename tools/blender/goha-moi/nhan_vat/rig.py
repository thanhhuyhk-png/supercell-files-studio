"""Rig khối cứng cho nhân vật Goha mới và API chuyển động (mọi chuyển động là hàm của số khung, nhiễu có seed).

Cây trục (empty): goc → hong → (chan_T, chan_P) và than → co → dau → dau_bc (đầu theo biểu cảm), than → vai_T/P →
khuyu_T/P → tay_T/P. T = tay trái nhân vật (+X), P = tay phải (−X); nhân vật nhìn về −Y.
Biểu cảm là số ô atlas khoá kiểu hằng trên nút 'bc' của vật liệu mặt; đổi biểu cảm đi qua một cái chớp mắt.
"""
import math
import random

import bpy

from . import ve_mat

FPS = 30


def _fcurves(id_data):
    """Các F-curve của action đang gắn vào id_data (Blender 5: action nhiều lớp, lấy qua channelbag của slot)."""
    ad = id_data.animation_data
    if not ad or not ad.action:
        return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except (ImportError, AttributeError):
        return list(getattr(ad.action, 'fcurves', []))


def dat_noi_suy(id_data, path, idx, f, kieu):
    """Đặt kiểu nội suy cho khoá ở khung f của kênh path[idx] (idx None = mọi chỉ số)."""
    for fc in _fcurves(id_data):
        if fc.data_path == path and (idx is None or fc.array_index == idx):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.5:
                    kp.interpolation = kieu


def khoa(o, path, idx, f, val, kieu='BEZIER'):
    """Đặt giá trị rồi đặt khoá ở khung f với kiểu nội suy `kieu` (BEZIER, LINEAR, CONSTANT)."""
    if idx is None:
        setattr(o, path, val)
        o.keyframe_insert(path, frame=f)
    else:
        getattr(o, path)[idx] = val
        o.keyframe_insert(path, index=idx, frame=f)
    if kieu != 'BEZIER':
        dat_noi_suy(o, path, idx, f, kieu)


def khoa_o(socket, f, val, kieu='BEZIER'):
    """Khoá giá trị một ổ nút (node socket) của vật liệu/cây nút."""
    socket.default_value = val
    socket.keyframe_insert('default_value', frame=f)
    if kieu != 'BEZIER':
        dat_noi_suy(socket.id_data, socket.path_from_id('default_value'), None, f, kieu)


class Rig:
    """Một nhân vật. Thuộc tính: ten, huong, gioi, look, x (dict trục), mats (vai trò → [vật liệu]),
    mat_mat (vật liệu mặt), cao (chiều cao m), den (đèn trong đầu của hướng đèn lồng hoặc None)."""

    def __init__(self, ten, huong, gioi):
        self.ten, self.huong, self.gioi = ten, huong, gioi
        self.look = None
        self.x = {}
        self.nghi = {}  # góc nghỉ (độ) của từng trục: (rx, ry, rz)
        self.nghi_loc = {}
        self.mats = {}
        self.mat_mat = []
        self.cao = 1.0
        self.den = None
        self.den_manh = 0.0
        self.bc_moc = [(0, 'binh-thuong')]
        self.chop = []
        self._khoa_bc = set()

    # ---------------------------------------------------------- tiện ích nội bộ
    def goc(self):
        return self.x['goc']

    def dat_nghi(self, ten, rot=(0, 0, 0)):
        self.nghi[ten] = rot
        o = self.x[ten]
        o.rotation_euler = tuple(math.radians(a) for a in rot)
        self.nghi_loc[ten] = tuple(o.location)

    def xoay(self, ten, f, rx=0.0, ry=0.0, rz=0.0, kieu='BEZIER'):
        """Khoá góc (độ) cộng vào góc nghỉ của trục `ten` tại khung f."""
        o = self.x[ten]
        n = self.nghi.get(ten, (0, 0, 0))
        for i, v in enumerate((rx, ry, rz)):
            khoa(o, 'rotation_euler', i, f, math.radians(n[i] + v), kieu)

    def doi(self, ten, f, dx=0.0, dy=0.0, dz=0.0, kieu='BEZIER'):
        o = self.x[ten]
        n = self.nghi_loc.get(ten, tuple(o.location))
        for i, v in enumerate((dx, dy, dz)):
            khoa(o, 'location', i, f, n[i] + v, kieu)

    def tay(self, ben, f, truoc=0.0, ngoai=0.0, xoan=0.0, khuyu_truoc=0.0, khuyu_ngoai=0.0, kieu='BEZIER'):
        """Tư thế một tay (độ): truoc = giơ ra trước, ngoai = dang sang bên, khuyu_* = gập khuỷu."""
        s = 1 if ben == 'T' else -1
        self.xoay('vai_' + ben, f, -truoc, -s * ngoai, s * xoan, kieu)
        self.xoay('khuyu_' + ben, f, -khuyu_truoc, -s * khuyu_ngoai, 0.0, kieu)

    def ten_bc(self, f):
        ten = 'binh-thuong'
        for g, t in sorted(self.bc_moc):
            if g <= f:
                ten = t
        return ten

    def ghi_mat(self):
        """Ghi lại khoá ô biểu cảm từ mốc biểu cảm + chớp mắt (gọi sau mỗi lần thêm)."""
        for m in self.mat_mat:
            s = m.node_tree.nodes['bc'].outputs[0]
            for f in self._khoa_bc:
                try:
                    s.keyframe_delete('default_value', frame=f)
                except RuntimeError:
                    pass
        bang = {}
        for f, t in sorted(self.bc_moc):
            bang[f] = ve_mat.o_so(t)
        for f, d in self.chop:
            bang[f] = ve_mat.o_so(self.ten_bc(f), True)
            if f + d not in bang or bang[f + d] >= 8:
                bang[f + d] = ve_mat.o_so(self.ten_bc(f + d))
        self._khoa_bc = set(bang)
        for m in self.mat_mat:
            s = m.node_tree.nodes['bc'].outputs[0]
            for f in sorted(bang):
                khoa_o(s, f, float(bang[f]), 'CONSTANT')


# ------------------------------------------------------------------ biểu cảm
# (độ sáng, màu ánh lõi, mức phủ): lụa giữ màu phe; cảm xúc chỉ đổi độ sáng, ánh lõi bên trong, sắc phủ nhẹ và màu ánh
# hắt ra cảnh (đèn thật trong đầu). Vui ấm sáng, buồn mờ lạnh, giận lõi đỏ cam, sợ chập chờn.
DO_SANG_DEN = {'binh-thuong': (1.0, '#FFFFFF', 0.0), 'vui': (1.35, '#FFB040', 0.14), 'buon': (0.42, '#6C8CE0', 0.16),
               'so': (0.75, '#C8D8FF', 0.1), 'ngac-nhien': (1.8, '#FFF6E0', 0.1), 'gian': (1.45, '#FF4A1E', 0.3),
               'nguong': (1.2, '#FF7FA8', 0.18), 'noi': (1.05, '#FFFFFF', 0.0)}

# tư thế đầu theo biểu cảm (độ): (cúi, nghiêng, quay)
DAU_BC = {'binh-thuong': (0, 0, 0), 'vui': (-6, 4, 0), 'buon': (3, -9, 0), 'so': (6, 0, 0), 'ngac-nhien': (-9, 0, 0),
          'gian': (5, 0, 0), 'nguong': (10, 9, -10), 'noi': (0, 2, 0)}


def dat_bieu_cam(rig, ten, khung, chop=True, dau=True):
    """Đổi biểu cảm ở khung `khung` (qua một cái chớp mắt nếu chop). ten ∈ ve_mat.BIEU_CAM.
    dau=True: đầu nghiêng/cúi nhẹ theo biểu cảm (trục dau_bc, không đụng quay_dau). Đèn lồng: đổi độ sáng, màu đèn."""
    if ten not in ve_mat.BIEU_CAM:
        raise ValueError(f'biểu cảm lạ: {ten}; có {ve_mat.BIEU_CAM}')
    cu = rig.ten_bc(khung - 1)
    rig.bc_moc = [m for m in rig.bc_moc if m[0] != khung] + [(khung, ten)]
    if chop and khung > 0:
        rig.chop = [c for c in rig.chop if c[0] != khung] + [(khung, 2)]
    rig.ghi_mat()
    if dau and 'dau_bc' in rig.x:
        a0, a1 = DAU_BC.get(cu, (0, 0, 0)), DAU_BC.get(ten, (0, 0, 0))
        f0 = max(0, khung - 1)
        rig.xoay('dau_bc', f0, a0[0], a0[2], a0[1])
        rig.xoay('dau_bc', khung + 6, a1[0], a1[2], a1[1])
    if rig.huong == 'den-long':
        _den_moc(rig, khung, *DO_SANG_DEN[ten])


DEN_CHUYEN = 12  # số khung chuyển ánh đèn khi đổi cảm xúc (ease in-out, không vượt)


def _den_moc(rig, khung, k, mau, tron):
    """Thêm mốc ánh đèn (độ sáng, màu lõi, mức phủ) ở `khung` rồi ghi lại toàn bộ khoá đèn từ dòng thời gian mốc.
    Chớp mắt không đụng tới đèn; mỗi lần đổi chuyển mượt DEN_CHUYEN khung từ trạng thái trước, không chập chờn."""
    moc = [m for m in getattr(rig, '_den_moc', []) if m[0] != khung] + [(khung, k, mau, tron)]
    rig._den_moc = sorted(moc)
    _ghi_den(rig)


def _xoa_khoa_den(rig):
    for m in rig.mat_mat:
        N = m.node_tree.nodes
        for ten in ('den', 'tint', 'tron'):
            if ten in N:
                for f in getattr(rig, '_khoa_den', ()):
                    try:
                        N[ten].outputs[0].keyframe_delete('default_value', frame=f)
                    except RuntimeError:
                        pass
    if rig.den is not None:
        for f in getattr(rig, '_khoa_den', ()):
            for p in ('energy', 'color'):
                try:
                    rig.den.data.keyframe_delete(p, frame=f)
                except RuntimeError:
                    pass


def _ghi_den(rig):
    _xoa_khoa_den(rig)
    truoc = (1.0, '#FFFFFF', 0.0)
    moc = rig._den_moc
    khoa_f = set()
    for i, (f, k, mau, tron) in enumerate(moc):
        het = f + DEN_CHUYEN
        if i + 1 < len(moc):
            het = min(het, moc[i + 1][0] - 1)
        if het <= f:
            het = f + 1
        if f <= 1 and i == 0:  # trạng thái đầu cảnh: đặt ngay, không chuyển
            _den_khoa(rig, f, k, mau, tron)
            khoa_f.add(f)
            truoc = (k, mau, tron)
            continue
        _den_khoa(rig, f, *truoc)
        _den_khoa(rig, het, k, mau, tron)
        khoa_f.update((f, het))
        truoc = (k, mau, tron)
    rig._khoa_den = khoa_f


def _den_khoa(rig, f, k, mau, tron=None):
    from .khoi import rgb
    for m in rig.mat_mat:
        N = m.node_tree.nodes
        if 'den' not in N:
            continue
        s = N['den'].outputs[0]
        s.default_value = k
        s.keyframe_insert('default_value', frame=f)
        c = N['tint'].outputs[0]
        c.default_value = rgb(mau)
        c.keyframe_insert('default_value', frame=f)
        if tron is not None and 'tron' in N:
            t = N['tron'].outputs[0]
            t.default_value = tron
            t.keyframe_insert('default_value', frame=f)
    if rig.den is not None:  # đèn thật trong đầu: dao động hẹp để cả phòng không «thở» theo cảm xúc
        d = rig.den.data
        d.energy = rig.den_manh * (0.75 + 0.25 * k)
        d.keyframe_insert('energy', frame=f)
        lua, t, w = rgb(getattr(rig, 'lua', '#FFB45E')), rgb(mau), min(1.0, 2.6 * (tron or 0.0))  # ánh hắt đổi rõ
        d.color = tuple(min(1.0, 0.35 + 0.65 * lua[i]) * (1 - w) + t[i] * w for i in range(3))
        d.keyframe_insert('color', frame=f)


def chop_mat(rig, khung, dai=3):
    """Một cái chớp mắt bắt đầu ở khung `khung`, nhắm `dai` khung."""
    rig.chop = [c for c in rig.chop if c[0] != khung] + [(khung, dai)]
    rig.ghi_mat()


def tu_chop(rig, f0, f1, seed=1, khoang=(2.2, 4.5)):
    """Chớp mắt tự nhiên trong [f0, f1]: khoảng cách ngẫu nhiên có seed, đôi khi chớp đúp."""
    r = random.Random(seed)
    f = f0 + int(r.uniform(0.4, 1.4) * FPS)
    while f < f1:
        rig.chop.append((f, 3))
        if r.random() < 0.18 and f + 7 < f1:
            rig.chop.append((f + 6, 2))
        f += int(r.uniform(*khoang) * FPS)
    rig.ghi_mat()


# ------------------------------------------------------------------ chuyển động
def tho(rig, f0, f1, chu_ky=3.2, bien=1.0, pha=0.0):
    """Thở: ngực nở theo chiều cao, vai và đầu nhấp nhẹ (khoá từng khung, nội suy thẳng)."""
    than, dau = rig.x['than'], rig.x['dau']
    z0 = rig.nghi_loc.get('dau', tuple(dau.location))[2]
    for f in range(f0, f1 + 1):
        s = math.sin(2 * math.pi * (f - f0) / (chu_ky * FPS) + pha)
        khoa(than, 'scale', 2, f, 1 + 0.018 * bien * s, 'LINEAR')
        khoa(than, 'scale', 0, f, 1 - 0.006 * bien * s, 'LINEAR')
        khoa(dau, 'location', 2, f, z0 + rig.cao * 0.004 * bien * s, 'LINEAR')


def quay_dau(rig, khung, ngang=0.0, cui=0.0, nghieng=0.0):
    """Khoá hướng đầu (độ) ở khung: ngang = quay trái(+)/phải(−), cui = cúi(+)/ngửa(−), nghieng = nghiêng đầu."""
    rig.xoay('dau', khung, cui, nghieng, ngang)


def vay_tay(rig, f0, f1, ben='P', tan_so=2.2, len_khung=8):
    """Vẫy tay từ f0 tới f1: giơ lên trong len_khung khung, cẳng tay lắc quanh khuỷu, hạ xuống ở cuối."""
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS
        vao = min(1.0, (f - f0) / len_khung)
        ra = min(1.0, (f1 - f) / len_khung)
        k = _em(min(vao, ra))
        lac = math.sin(2 * math.pi * tan_so * t) * 22 * min(1.0, (f - f0) / (len_khung + 4))
        rig.tay(ben, f, truoc=12 * k, ngoai=rig.vay_vai * k, khuyu_ngoai=(rig.vay_khuyu + lac) * k,
                kieu='LINEAR')
        if 'than' in rig.x:
            s = 1 if ben == 'T' else -1
            rig.xoay('than', f, 0, s * 3 * k, 0, kieu='LINEAR')


def di_tai_cho(rig, f0, f1, nhip=1.8, bien=1.0):
    """Đi bộ tại chỗ: chân đá trước sau, hông nhún hai lần mỗi chu kỳ, tay đánh ngược chân, thân lắc nhẹ."""
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS
        vao = _em(min(1.0, (f - f0) / 6, (f1 - f) / 6))
        p = 2 * math.pi * nhip * t
        a = math.sin(p) * rig.di_chan * bien * vao
        rig.xoay('chan_T', f, a, 0, 0, 'LINEAR')
        rig.xoay('chan_P', f, -a, 0, 0, 'LINEAR')
        rig.doi('hong', f, 0, 0, abs(math.sin(p)) * rig.cao * 0.016 * bien * vao, 'LINEAR')
        rig.xoay('hong', f, 0, math.sin(p) * 2.5 * vao, math.sin(p) * 3 * vao, 'LINEAR')
        rig.tay('T', f, truoc=-a * 0.8, kieu='LINEAR')
        rig.tay('P', f, truoc=a * 0.8, kieu='LINEAR')


def _em(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# tư thế đặt sẵn: tay T/P = (truoc, ngoai, xoan, khuyu_truoc, khuyu_ngoai); than = (cúi, nghiêng, quay); dau; hong dz
TU_THE = {
    'dung': dict(),
    'vui': dict(T=(12, 100, 0, 0, 38), P=(12, 100, 0, 0, 38), than=(-6, 0, 0), dau=(-10, 0, 0), hong=0.02),
    'buon': dict(T=(14, -8, 0, 12, 0), P=(14, -8, 0, 12, 0), than=(14, 0, 0), dau=(2, -8, 0), hong=-0.015),
    'so': dict(T=(35, 58, 0, 115, -20), P=(35, 58, 0, 115, -20), than=(-8, 0, 0), dau=(8, 0, 0), hong=-0.03),
    'gian': dict(T=(-8, 48, 0, 0, -105), P=(-8, 48, 0, 0, -105), than=(4, 0, 0), dau=(6, 0, 0)),
    'cam-dt': dict(T=(20, -8, 0, 88, -28), P=(20, -8, 0, 88, -28), dau=(16, 0, 0)),
    'nguong': dict(T=(0, 0, 0, 0, 0), P=(30, 125, 0, 0, 105), than=(0, -4, 0), dau=(8, 10, -8)),
    'vay': dict(P=(12, 80, 0, 0, 75)),
}


def tu_the(rig, ten, khung, kieu='BEZIER'):
    """Khoá một tư thế đặt sẵn (TU_THE) ở khung."""
    t = TU_THE[ten]
    for ben in ('T', 'P'):
        v = t.get(ben, (0, 0, 0, 0, 0))
        rig.tay(ben, khung, truoc=v[0], ngoai=v[1], xoan=v[2], khuyu_truoc=v[3], khuyu_ngoai=v[4], kieu=kieu)
    th = t.get('than', (0, 0, 0))
    rig.xoay('than', khung, th[0], th[1], th[2], kieu)
    d = t.get('dau', (0, 0, 0))
    rig.xoay('dau', khung, d[0], d[1], d[2], kieu)
    rig.doi('hong', khung, 0, 0, t.get('hong', 0.0) * rig.cao, kieu)

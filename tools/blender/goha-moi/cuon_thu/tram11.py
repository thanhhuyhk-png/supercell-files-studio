"""Người gạt cho tổng đài của cuộn v10 (từ tram9, sửa theo QC vòng 13: ngón ôm trước núm thay vì núm nằm trong lòng găng, rút tay có giảm tốc;
nhân viên trực có động tác xem đồng hồ rồi quay sang cầu dao).
Bản v9: bàn tay găng (giống Đèn Lồng) thò vào nắm núm đỏ cầu dao lớn và kéo, và một nhân viên trực đêm nhỏ
(cùng ngôn ngữ người phụ) đứng cạnh bàn trực ở s3a. Cần gạt chỉ chạy khi có tay: tay bám theo núm mỗi khung."""
import math

import bpy
from mathutils import Vector

from the_gioi import loi, nguoi_phu


def _cau(ten, kt, vt, mat, cha=None):
    me = bpy.data.meshes.new(ten)
    import bmesh
    bm = bmesh.new()
    r = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    bmesh.ops.scale(bm, vec=kt, verts=r['verts'])
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.materials.append(mat)
    o = bpy.data.objects.new(ten, me)
    o.location = vt
    loi.link(o)
    if cha is not None:
        o.parent = cha
    return o


def _ong(ten, a, b, r, mat, cha=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm_ = bpy.data.meshes.new(ten)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=d.length)
    bm.to_mesh(bm_)
    bm.free()
    bm_.shade_smooth()
    bm_.materials.append(mat)
    o = bpy.data.objects.new(ten, bm_)
    o.location = (a + b) / 2
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    loi.link(o)
    if cha is not None:
        o.parent = cha
    return o


class TayCauDao:
    """Tay trần (da) + ống tay cam của nhân viên trực nắm núm cầu dao. `huong` = hướng cẳng tay ra khỏi khung (từ núm tới vai)."""

    LUI = 0.09  # tâm lòng găng cách tâm núm (m), dọc theo cẳng tay

    def __init__(self, nut, f0, den_nam=5, vao=7, ra_tu=15, n=22, huong=(0.55, 0.35, 0.75)):
        self.nut, self.f0, self.vao, self.ra_tu, self.n = nut, f0, vao, ra_tu, n
        self.huong = Vector(huong).normalized()
        # tay trần của nhân viên trực s3a (da kieu=1 của nguoi_phu, ống tay cam đúng màu áo) — người xem biết ai gạt
        gang = loi.vl('#E4C4A4', 0.6, ten='da-tay-truc')
        co = loi.vl('#E4C4A4', 0.6, ten='co-tay-truc')
        ao = loi.vl('#D9A441', 0.65, ten='ao-tay-truc')
        self.goc = loi.rong('tay-cau-dao')
        # núm nằm ở (0, -LUI, 0) cục bộ: lòng găng úp lên phía sau núm, ba ngón cụp vòng ra trước núm (che núm với máy quay)
        L = self.LUI
        _cau('tay-long', (0.075, 0.062, 0.058), (0, 0, 0), gang, self.goc)
        for i, s in enumerate((-1, 0, 1)):
            _cau(f'tay-ngon{i}', (0.027, 0.034, 0.05), (s * 0.04, -L - 0.078, -0.01 + 0.008 * abs(s)), gang, self.goc)
        _cau('tay-cai', (0.026, 0.05, 0.026), (0.078, -L - 0.04, 0.02), gang, self.goc)  # ngón cái ôm mép núm
        _ong('tay-co-gang', (0, 0, 0), tuple(self.huong * 0.2), 0.052, co, self.goc)
        _ong('tay-ao', tuple(self.huong * 0.2), tuple(self.huong * 2.2), 0.062, ao, self.goc)

    def dat(self, i):
        # đi vào trong `vao` khung từ xa (dọc theo cẳng tay), nắm suốt lúc gạt, rút ra từ khung `ra_tu`
        t_vao = max(0.0, min(1.0, i / self.vao))
        t_ra = max(0.0, min(1.0, (i - self.ra_tu) / (self.n - self.ra_tu)))
        e = lambda t: t * t * (3 - 2 * t)  # noqa: E731
        xa = (1 - e(t_vao)) * 0.9 + e(t_ra) * 0.8
        self.goc.location = self.nut.matrix_world.translation + self.huong * (xa + self.LUI)
        # lòng bàn tay quay mặt về núm: trục -Y cục bộ hướng về phía núm
        self.goc.rotation_mode = 'QUATERNION'
        self.goc.rotation_quaternion = (-self.huong).to_track_quat('-Y', 'Z')
        ra = xa > 0.95 and i > self.ra_tu
        for o in self.goc.children_recursive:
            o.hide_render = ra


class TrucDem:
    """Nhân viên trực đêm đứng cạnh bàn trực ở s3a: ngước nhìn bảng điện, rồi quay đầu sang tủ cầu dao; hai tay cầm máy bộ đàm trước ngực."""

    def __init__(self, vt=(1.25, 0.8, 0.0), yaw=-112.0):
        self.n = nguoi_phu.tao('truc-dem', vt, yaw, 1.45, '#D9A441', kieu=1, co_dt=False, bieu_cam='met')
        self.yaw = yaw
        self.vt = Vector(vt)

    def dat(self, f):
        # ngước nhìn bảng điện -> giơ tay xem đồng hồ (cúi nhìn, khung 4–28) -> quay đầu sang tủ cầu dao (từ khung 26)
        ph = f * 0.09
        ngam = 0.5 + 0.5 * math.sin(f * 0.08)
        e = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))  # noqa: E731
        dh = e((f - 4) / 7.0) * (1 - e((f - 22) / 7.0))
        d = dict(cui=(-16 * ngam + 3) * (1 - dh) + 20 * dh, ngang=-10 + 26 * e((f - 26) / 10.0), nghieng=2.5 * math.sin(ph), tay_dt=0.0,
                 tay_dh=dh, may=6 * dh, nhay=1.0 if 17 <= f <= 18 else 0.0)
        self.n['than'].rotation_euler = (0.015 * math.sin(ph * 1.3), 0.02 * math.sin(ph), math.radians(self.yaw + 6 * math.sin(ph * 0.5)))
        self.n['than'].scale = (1.45, 1.45, 1.45 * (1 + 0.012 * math.sin(ph * 1.6)))
        nguoi_phu.dat_dang(self.n, **d)

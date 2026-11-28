"""Độ sâu trường ảnh (DOF) của Eevee và kéo nét theo khung. Mọi thứ là hàm của số khung, không ngẫu nhiên."""
import bpy
from mathutils import Vector

from .nen import vec


def fstop_cho_nhoe(cam, khoang_net, nhoe_px, he_so_xa=1.6, w=1920):
    """f-stop cho vật nằm xa gấp `he_so_xa` lần khoảng nét có đường kính nhoè `nhoe_px` pixel (ở bề ngang w).
    Công thức vòng nhoè: c = f²/(N (s−f)) · (k−1)/k, đổi ra pixel theo cảm biến. Ống kính rộng ở 5–8 m cần f/0,1–0,4 mới thấy nhoè."""
    f = cam.data.lens / 1000.0
    c = nhoe_px / w * (cam.data.sensor_width / 1000.0)
    return max(0.05, f * f * (he_so_xa - 1.0) / (he_so_xa * max(khoang_net - f, 0.05) * c))


def dof(cam, doi_tuong_net, fstop=None, canh=7, tieu_cu=None, nhoe_px=None):
    """Bật DOF cho máy quay `cam`, lấy nét vào `doi_tuong_net` (đối tượng Blender hoặc điểm (x,y,z)).
    CÁCH DÙNG KHUYẾN NGHỊ: nhoe_px = đường kính vòng nhoè (pixel ở 1920 rộng) của vật xa gấp 1,6 lần khoảng nét: 8 nhẹ, 14 rõ,
    24 rất mạnh (kiểu awaken). Hàm tự tính f-stop theo tiêu cự và khoảng cách, nên cùng một số cho cùng một cảm giác ở mọi cảnh.
    Hoặc đặt thẳng fstop (f/5.6 với ống rộng gần như KHÔNG thấy nhoè; thấy rõ cần f/0,1–0,4). Trả về cam để nối chuỗi."""
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_blades = canh
    if tieu_cu:
        cd.lens = tieu_cu
    if hasattr(doi_tuong_net, 'matrix_world'):
        cd.dof.focus_object = doi_tuong_net
    else:
        cd.dof.focus_object = None
        cd.dof.focus_distance = (Vector(doi_tuong_net) - cam.matrix_world.translation).length
    if nhoe_px is not None:
        fstop = fstop_cho_nhoe(cam, khoang_cach(cam, doi_tuong_net), nhoe_px)
    cd.dof.aperture_fstop = fstop if fstop is not None else 2.0
    return cam


def khoang_cach(cam, vat) -> float:
    return (vec(vat) - cam.matrix_world.translation).length


def _muot(t: float) -> float:
    """Nội suy mượt 0..1 (smootherstep), không giật ở hai đầu."""
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def net_tai_khung(cam, khung, vat_a, vat_b, khung_a, khung_b):
    """Đặt nét của máy tại một khung cụ thể: nét ở vat_a trước khung_a, ở vat_b sau khung_b, mượt ở giữa.
    Dùng khi dựng cảnh từng khung (hàm của số khung). Trả về khoảng cách nét vừa đặt."""
    da, db = khoang_cach(cam, vat_a), khoang_cach(cam, vat_b)
    t = _muot((khung - khung_a) / max(1, khung_b - khung_a))
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = da + (db - da) * t
    return cam.data.dof.focus_distance


def keo_net(cam, khung_a, khung_b, vat_a, vat_b, buoc=2):
    """Kéo nét (rack focus) từ vat_a sang vat_b giữa hai khung, ghi sẵn khoá `focus_distance` mỗi `buoc` khung.
    Khoảng cách tính theo vị trí máy và vật tại thời điểm gọi hàm; nếu máy hoặc vật chuyển động thì gọi
    `net_tai_khung` từng khung thay thế."""
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = None
    sc = bpy.context.scene
    f0 = sc.frame_current
    k = khung_a
    while True:
        k = min(k, khung_b)
        net_tai_khung(cam, k, vat_a, vat_b, khung_a, khung_b)
        cam.data.dof.keyframe_insert('focus_distance', frame=k)
        if k >= khung_b:
            break
        k += buoc
    ad = cam.data.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if fc.data_path.endswith('focus_distance'):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    sc.frame_set(f0)
    return cam


def _fcurves(action):
    """fcurve của action, chạy được cả Blender 4.x (action.fcurves) lẫn 5.x (layers/strips/channelbags)."""
    if hasattr(action, 'fcurves'):
        yield from action.fcurves
        return
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield from cb.fcurves

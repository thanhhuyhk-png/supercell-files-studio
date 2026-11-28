"""Sơ đồ khoa học dựng 3D trong phòng ngủ, tập "Thức trắng đêm trước ngày lớn" (gọi qua canh.py): S08, S09, S19, S20.

S08  bảng REACTION TEST hắt trên tường phải trước giường: bóng tròn trượt qua ô đích, thanh phản ứng tụt dần về vạch 0.05% BAC;
     bóng Lantern (đèn đầu 3/4) nhoè ở tiền cảnh trái. Tím trăng + hổ phách.
S09  INSERT thấp 3/4 vào hộp nút thử phản xạ đặt trên giường (màn nhỏ trên hộp lặp lại thanh + vạch 0.05% BAC): găng tím bên phải
     khung bấm trượt khỏi nút đúng lúc thanh chạm vạch, đúng chữ `point-oh-five`. Ánh hổ phách xiên từ dây đèn tường trái.
S19  6 AM, màn HAND-EYE TEST treo tường phải: chấm trắng chạy theo đường cong, chấm xanh ngọc của Lantern bám theo rồi trôi lệch;
     bóng đầu Lantern (đốm ở cổ) ở tiền cảnh phải. Bình minh xám xanh lọt qua rèm.
S20  INSERT ống dài từ cạnh vai Lantern vào đoạn cong cuối: chấm đã lệch xa, vạch 0.10% BAC hiện ra đúng chữ `point-one`;
     găng tím giơ ở mép khung run nhẹ.
Bố cục ảnh và đường cong lấy từ man_so_do.py (ảnh: `python -I man_so_do.py`).
"""
import json
import math
import random

import bpy
from mathutils import Vector

import anh_sang as AS
import den_dau
import khung as K
import man_so_do as M
import nhan_vat as NV
from nhan_vat import dien as NVD
from the_gioi import loi

TEX = K.TEX
X_TUONG = 1.695  # mặt tường phải phòng ngủ (tường dày 0,1 ở x = 1,75)
BANG = dict(tam=Vector((X_TUONG - 0.004, 4.02, 1.2)), w=1.2, h=0.675)   # bảng REACTION TEST (hắt lên tường)
MAN = dict(tam=Vector((X_TUONG - 0.035, 3.35, 1.16)), w=0.96, h=0.54)   # màn HAND-EYE TEST (màn phẳng treo tường)


# ----------------------------------------------------------------------------- tiện ích
def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _khoa(o, path, f, idx=None):
    if idx is None:
        o.keyframe_insert(path, frame=f)
    else:
        o.keyframe_insert(path, index=idx, frame=f)


def _tuyen_tinh(o):
    ad = o.animation_data
    act = ad.action if ad else None
    fcs = getattr(act, 'fcurves', None) if act else None
    if fcs is None and act is not None:  # Blender 5: action phân lớp
        fcs = [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs or ():
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


def diem_tuong(b, u, v, noi=0.0):
    """Điểm (u, v) trên tấm treo tường phải (mặt nhìn −X, u tăng về −Y), lồi ra `noi` m."""
    return b['tam'] + Vector((-noi, -(u - 0.5) * b['w'], (v - 0.5) * b['h']))


def tam_tuong(ten, b, anh, phat):
    return loi.tam_dung(ten, (b['w'], b['h']), tuple(b['tam']), loi.vl_anh(TEX / anh, phat, ten=ten), huong_z=math.radians(-90))


def vl_phat(ten, mau, manh):
    m = loi.vl('#000000', 1.0, phat=mau, cuong_do=manh, ten=ten)
    return m


def thanh_dung(ten, goc, rong, m, truc_u=Vector((0, -1, 0)), cha=None):
    """Thanh phát sáng mọc từ `goc` lên +Z (cao = scale.z, m), rộng `rong` theo `truc_u`. Gốc đối tượng ở đáy."""
    import bmesh
    bm = bmesh.new()
    a = [Vector((0, 0, 0)), truc_u * rong, truc_u * rong + Vector((0, 0, 1)), Vector((0, 0, 1))]
    vs = [bm.verts.new(tuple(p)) for p in a]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(ten, me)
    o.location = tuple(goc)
    loi.link(o, cha)
    return o


def thay_anh(ten_vl, anh):
    """Đổi ảnh của mọi vật liệu tên bắt đầu bằng ten_vl (màn hình của thế giới có chữ tiếng Việt) sang ảnh không chữ của tập."""
    img = bpy.data.images.load(str(TEX / anh), check_existing=True)
    for m in bpy.data.materials:
        if m.name.startswith(ten_vl) and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    nd.image = img


def _con(o, cha):
    """Gắn con vào cha, toạ độ của con hiểu là toạ độ cục bộ của cha."""
    o.parent = cha
    o.matrix_parent_inverse.identity()
    return o


def nv_ngoi(nac, bc, n, seed, dau=(0, 0, 0), than=(4, 0, 0)):
    """Lantern ngồi trên giường (chỗ ngồi của storyboard), nhìn +X về tường phải; thở, chớp mắt suốt cảnh, đèn đầu theo nấc."""
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=K.CHO_NGOI, xoay_z=K.XOAY_NGOI)
    NV.dat_tu_the(r, dict(ngoi=True, T=(22, 4, 0, 30, -10), P=(22, 4, 0, 30, -10), than=than, dau=dau), 1, dai=0)
    NV.dat_bieu_cam(r, bc, 1, chop=False, dau=False)
    NV.tho(r, 1, n + 4, chu_ky=3.4)
    NV.tu_chop(r, 1, n, seed=seed)
    for f in (1, n):
        den_dau.dat_muc(r, nac, f)
    return r


def day_may(cam, n, dich, nhin_dich=None):
    """Máy trôi chậm suốt cảnh (vị trí + hướng), nội suy mượt từng khung, không khung nào đứng yên."""
    p0 = cam.location.copy()
    fw0 = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    for f in range(1, n + 1):
        t = _ease((f - 1) / max(1, n - 1)) * 0.7 + 0.3 * (f - 1) / max(1, n - 1)
        cam.location = p0 + Vector(dich) * t
        if nhin_dich is not None:
            cam.rotation_euler = fw0.lerp(Vector(nhin_dich), t).to_track_quat('-Z', 'Y').to_euler()
            _khoa(cam, 'rotation_euler', f)
        _khoa(cam, 'location', f)
    _tuyen_tinh(cam)


# ----------------------------------------------------------------------------- bảng REACTION TEST
def bang_phan_xa(n, v_cao):
    """Dựng bảng hắt trên tường + thanh phản ứng (đỉnh thanh theo v_cao(f)) + bóng trượt qua ô đích. Trả đối tượng thanh."""
    b = BANG
    tam_tuong('bang-phan-xa', b, 'man-so-do-phan-xa.png', 1.15)
    g0, g1, gv0, gv1 = M.RX_GAUGE
    rong = (g1 - g0 - 0.016) * b['w']
    thanh = thanh_dung('bang-thanh', diem_tuong(b, g0 + 0.008, gv0 + 0.006, 0.002), rong, vl_phat('thanh-phan-xa', '#9C7CFF', 2.6))
    u0, u1, vm, _ = M.RX_TRACK
    bong = loi.cau('bang-bong', 0.026, tuple(diem_tuong(b, u0, vm, 0.012)), vl_phat('bong-phan-xa', '#F2ECFF', 3.2), ti_le=(0.4, 1, 1))
    chu_ky = 34
    for f in range(1, n + 1):
        thanh.scale.z = max(0.002, (v_cao(f) - gv0 - 0.006) * b['h'])
        _khoa(thanh, 'scale', f, 2)
        t = ((f - 1) % chu_ky) / (chu_ky - 1)
        bong.location = diem_tuong(b, u0 + 0.03 + (u1 - u0 - 0.06) * t, vm, 0.012)
        bong.scale = (0.4, 1, 1) if 0.03 < t < 0.97 else (0.4, 0.2, 0.2)
        _khoa(bong, 'location', f)
        _khoa(bong, 'scale', f)
    for o in (thanh, bong):
        _tuyen_tinh(o)
    return thanh


def s08(sc, c):
    """STT 8 · 'On some tests, you'd score like someone' · DIAGRAM: bảng hắt trên tường, bóng Lantern tiền cảnh trái."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    thay_anh('man-hinh-ban', 'man-so-do-ngu-7-ngay.png')
    K.dong_ho_chu('1:00')
    r = nv_ngoi('ba_tu', 'buon', n, seed=8, dau=(-8, 0, 0))
    NV.quay_dau(r, 1, ngang=0, cui=-6)
    NV.quay_dau(r, 30, ngang=2, cui=-9)  # ngó lên khi thanh tụt ("someone")
    NV.quay_dau(r, n, ngang=3, cui=-10)
    _, _, gv0, gv1 = M.RX_GAUGE
    # thanh tụt từ gần đỉnh về sát vạch (chạm vạch ở S09)
    bang_phan_xa(n, lambda f: 0.76 - (0.76 - 0.345) * _ease((f - 4) / (n - 8)))
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = K.dau_cua(r)
    nhin = diem_tuong(BANG, 0.75, 0.45)
    vi = H + Vector((-0.48, -0.32, 0.34))
    cam = K.may_nhin(vi, nhin, 27, ten='cam-S08')
    for f in range(1, n + 1):  # nửa sau cảnh thu ống vào bảng để 0.05% BAC đọc được ở cỡ điện thoại
        cam.data.lens = 27 + 11 * _ease((f - n * 0.4) / (n * 0.6))
        cam.data.keyframe_insert('lens', frame=f)
    K.preset_rong(sc, 'dem-mot-den', cam, nhin, the_gioi_=dict(mau='#2A2050', do=0.006))
    AS.den(sc, 'trang-cua-so', 'AREA', (0.75, 5.6, 1.7), '#6A66D0', 70, size=1.4, nhin=(-0.9, 3.9, 0.6))
    # ánh bảng hắt ngược vào phòng (tím lạnh), viền đầu Lantern
    AS.den(sc, 'bang-hat', 'AREA', tuple(BANG['tam'] + Vector((-0.15, 0, 0))), '#8E7CFF', 60, size=1.0, nhin=tuple(H), vol=0.0)
    # máy chiếu nhỏ trên tủ đầu giường hắt bảng lên tường: nón sáng tím nhạt loang quanh bảng
    loi.hop('may-chieu', (0.12, 0.1, 0.05), (0.36, 4.33, 0.525), loi.vl('#D8D2E6', 0.4), bo=0.012)
    loi.tru('may-chieu-kinh', 0.02, 0.012, (0.42, 4.33, 0.53), vl_phat('may-chieu-kinh', '#CFC4FF', 6.0), xoay=(0, math.radians(90), 0))
    AS.den(sc, 'may-chieu-non', 'SPOT', (0.45, 4.33, 0.53), '#B8A8FF', 90, size=0.02, nhin=tuple(BANG['tam']), spot=34, blend=0.5,
           vol=0.0)
    AS.dof(cam, tuple(nhin), nhoe_px=10)
    day_may(cam, n, (nhin - vi).normalized() * 0.07 + Vector((0, 0.03, 0.02)))
    return cam


# ----------------------------------------------------------------------------- S09: hộp nút thử phản xạ trên giường
HOP_NUT = Vector((-0.84, 3.68, 0.51))   # đáy hộp, trên ga giường, trước đùi phải Lantern
HOP_YAW = math.radians(74)            # mặt trước hộp quay về máy quay
G_CAI = (60.0, 0.0, 0.0)              # khớp ngón cái tay phải (độ) ở S09: gập vào lòng găng
G_NGON = (0.0, 0.0, 0.0)              # khớp ba ngón tay phải (độ) ở S09


def hop_nut(n, v_cao):
    """Hộp nút: thân tím than, nút tròn lớn phát sáng, màn nhỏ (khung thanh + vạch 0.05% BAC) và nhãn REACTION TEST.
    Trả (gốc hộp, tâm nút thế giới)."""
    g = loi.rong('hop-nut', tuple(HOP_NUT), (0, 0, HOP_YAW))
    vo = loi.vl('#2A2140', 0.45, phu=0.3, ten='hop-nut-vo')
    _con(loi.hop('hop-nut-than', (0.26, 0.15, 0.09), (0, 0, 0.045), vo, bo=0.012), g)
    nhan = loi.vl_anh(TEX / 'man-so-do-nut.png', 0.9, ten='hop-nut-nhan')
    _con(loi.tam_dung('hop-nut-nhan', (0.2, 0.055), (0.0, -0.0765, 0.045), nhan), g)
    _con(loi.tru('hop-nut-de', 0.042, 0.012, (0.07, -0.005, 0.096), loi.vl('#16121F', 0.4, kim=0.5)), g)
    nut = _con(loi.tru('hop-nut-nut', 0.034, 0.022, (0.07, -0.005, 0.11), loi.vl('#5A2A8A', 0.3, phat='#C080FF', cuong_do=2.2)), g)
    # màn nhỏ dựng sau lưng hộp, nghiêng ra sau 15°
    mg = _con(loi.rong('hop-man', (-0.115, 0.05, 0.09), (math.radians(-10), 0, math.radians(-12))), g)
    _con(loi.hop('hop-man-vien', (0.238, 0.012, 0.168), (0, 0.007, 0.095), vo, bo=0.006), mg)
    _con(loi.hop('hop-man-chan', (0.06, 0.05, 0.03), (0, 0.01, 0.01), vo, bo=0.006), mg)  # chân đế màn (màn chìa ra mép trái hộp)
    b = dict(w=0.22, h=0.15)
    m_ = loi.vl_anh(TEX / 'man-so-do-phan-xa.png', 1.2, ten='hop-man-anh')
    _con(loi.mat_phang('hop-man-anh', (b['w'], b['h']), (0, 0.0, 0.095), m_, xoay=(math.radians(90), 0, 0)), mg)
    g0, g1, gv0, _ = M.RX_GAUGE
    rong = (g1 - g0 - 0.016) * b['w']
    goc = Vector(((g0 + 0.008 - 0.5) * b['w'], -0.0006, 0.095 + (gv0 + 0.006 - 0.5) * b['h']))
    th = thanh_dung('hop-man-thanh', goc, rong, vl_phat('thanh-phan-xa', '#9C7CFF', 2.6), truc_u=Vector((1, 0, 0)), cha=mg)
    th.matrix_parent_inverse.identity()
    th.location = goc
    for f in range(1, n + 1):
        th.scale.z = max(0.0005, (v_cao(f) - gv0 - 0.006) * b['h'])
        _khoa(th, 'scale', f, 2)
    _tuyen_tinh(th)
    bpy.context.view_layer.update()
    return g, nut.matrix_world.translation.copy()


def s09(sc, c):
    """STT 9 · 'at point-oh-five percent blood alcohol.' · INSERT: găng bấm trượt nút đúng lúc thanh chạm vạch 0.05% BAC."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    thay_anh('man-hinh-ban', 'man-so-do-ngu-7-ngay.png')
    K.dong_ho_chu('1:00')
    t0, t1 = next((a, b) for w, a, b in c['tu'] if w.startswith('point'))
    f_cham = c['k'](t0 + 8)  # thanh chạm vạch và găng trượt khỏi nút giữa chữ point-oh-five
    _, _, gv0, _ = M.RX_GAUGE
    v_cao = lambda f: (0.345 - (0.345 - M.RX_BAC) * _ease((f - 1) / (f_cham - 1)) if f <= f_cham  # noqa: E731
                       else M.RX_BAC - 0.012 * math.sin((f - f_cham) * 0.5) * math.exp(-(f - f_cham) / 18))
    g, P_nut = hop_nut(n, v_cao)
    for o in bpy.data.objects:  # chăn trùm chân giường che hộp nút ở góc máy thấp: cất khỏi cảnh chèn
        if o.name.startswith(('chan', 'gau')):
            o.hide_render = True
    r = nv_ngoi('ba_tu', 'buon', n, seed=9, dau=(18, 0, 0), than=(30, 0, 0))
    sc.frame_set(1)
    bpy.context.view_layer.update()
    T = r.x['than'].matrix_world.inverted()
    yv = Vector((math.cos(HOP_YAW), math.sin(HOP_YAW), 0))  # trục ngang của hộp
    ct = (-55.0, 0.0, 0.0)  # cổ tay gập xuống, lòng găng úp, không xoắn (xoắn làm ngón cái dựng lên như dáng 'like')

    def ik(P):
        return NVD._ik_tay(r, 'P', T @ P, dau=(40.0, -20.0, 0.0, 40.0, -30.0), co_tay=ct)

    base = dict(ngoi=True, T=(22, 4, 0, 30, -10), than=(30, 0, 0), dau=(18, 0, 0), co_tay_P=ct)
    tren = P_nut + Vector((0, 0, 0.11))
    truot = P_nut + yv * 0.035 + Vector((0, 0, 0.04))  # chạm mép nút rồi trượt ra mép hộp (bấm hụt)
    lan = P_nut + yv * 0.058 + Vector((0, 0, 0.016))
    NV.dat_tu_the(r, dict(base, P=ik(tren + yv * 0.05 + Vector((0, 0, 0.04)))), 1, dai=0)
    NV.dat_tu_the(r, dict(base, P=ik(tren)), 2, dai=f_cham - 9, da=0.0, vuot=0.0)
    NV.dat_tu_the(r, dict(base, P=ik(truot)), f_cham - 4, dai=4, da=0.0, vuot=0.0)
    NV.dat_tu_the(r, dict(base, P=ik(lan)), f_cham, dai=7, da=0.0, vuot=0.05)
    NV.dat_tu_the(r, dict(base, P=ik(lan + Vector((0, 0, 0.05)))), f_cham + 22, dai=20, da=0.0, vuot=0.0)
    NV.dat_tu_the(r, dict(base, P=ik(tren + yv * 0.06 + Vector((0, 0, 0.03)))), min(n - 4, f_cham + 46), dai=max(4, n - f_cham - 50), da=0.0, vuot=0.0)
    for f in (1, f_cham - 1, f_cham + 2, n):
        den_dau.dat_muc(r, 'ba_tu', f)
    for f in (1, n):  # ngón cái ép sát lòng găng, ba ngón hơi gập như đang ấn
        r.xoay('cai_P', f, *json.loads(K.arg('--g-cai', json.dumps(G_CAI))))
        r.xoay('ngon_P', f, *json.loads(K.arg('--g-ngon', json.dumps(G_NGON))))
    # nút sáng loé khi bị chạm hụt (rung nhẹ), máy quay
    vi = HOP_NUT + Vector((0.58, -0.17, 0.3))
    nhin = HOP_NUT + Vector((-0.04, 0.08, 0.16))
    cam = K.may_nhin(vi, nhin, 35, ten='cam-S09')
    K.preset_rong(sc, 'dem-mot-den', cam, nhin, the_gioi_=dict(mau='#2A2050', do=0.006))
    # hổ phách xiên từ dây đèn trên tường trái; tím màn hình hộp
    AS.den(sc, 'ho-phach-trai', 'SPOT', (-1.55, 3.2, 1.6), '#FFB060', 160, size=0.25, nhin=tuple(HOP_NUT), spot=40, blend=0.8, vol=0.0)
    AS.den(sc, 'man-hop', 'POINT', tuple(HOP_NUT + Vector((0.05, -0.05, 0.12))), '#9C7CFF', 1.2, size=0.04, vol=0.0)
    AS.den(sc, 'trang-cua-so', 'AREA', (0.75, 5.6, 1.7), '#6A66D0', 50, size=1.4, nhin=(-0.9, 3.9, 0.6))
    AS.dof(cam, tuple(nhin), nhoe_px=20)
    cam.data.dof.focus_object = loi.rong('net-S09', tuple(nhin))  # nét bám màn hộp khi máy đẩy vào
    day_may(cam, n, (nhin - vi).normalized() * 0.12)  # đẩy vào màn hộp: thanh + vạch to dần tới lúc bấm trượt
    return cam


# ----------------------------------------------------------------------------- màn HAND-EYE TEST
def _diem_cham(t):
    """(u của chấm đích, u và v của chấm Lantern) theo thời gian liên tục t (khung, S19 nối S20). Trôi tăng dần, cuối chạm vạch."""
    u0, u1, _, _ = M.HE_VUNG
    ud = u0 + 0.04 + 0.0046 * t
    ul = ud - 0.012 - 0.00012 * t
    v_dung = M.he_cong(ul)
    s = 0.34 * _ease(t / 77) ** 1.3 if t < 77 else 0.34 + 0.66 * _ease((t - 77) / 36)  # 77 = số khung S19; chạm vạch ở khung 36 của S20
    v = v_dung + (M.HE_BAC + 0.02 - v_dung) * s + 0.006 * math.sin(t * 0.9)
    return ud, ul, v


def man_tay_mat(n, t0, hien_vach=None):
    """Màn phẳng có viền treo tường + hai chấm chạy (đích trắng, Lantern xanh ngọc). hien_vach = (khung đầu, khung cuối) để vạch
    0.10% BAC hiện dần. t0 = thời gian liên tục ở khung 1."""
    b = MAN
    loi.hop('man-vien', (0.05, b['w'] + 0.05, b['h'] + 0.05), tuple(b['tam'] + Vector((0.03, 0, 0))), loi.vl('#0E0C14', 0.35, phu=0.4), bo=0.012)
    tam_tuong('man-tay-mat', b, 'man-so-do-tay-mat.png', 1.1)
    dich = loi.cau('cham-dich', 0.016, (0, 0, 0), vl_phat('cham-dich', '#FFFFFF', 4.0))
    ln = loi.cau('cham-lantern', 0.019, (0, 0, 0), vl_phat('cham-lantern', '#3FF0D0', 4.5))
    vet = [loi.cau(f'cham-vet{i}', 0.012 - 0.002 * i, (0, 0, 0), vl_phat('cham-vet', '#3FF0D0', 1.6)) for i in range(4)]
    for f in range(1, n + 1):
        t = t0 + f - 1
        ud, ul, v = _diem_cham(t)
        dich.location = diem_tuong(b, ud, M.he_cong(ud), 0.01)
        ln.location = diem_tuong(b, ul, v, 0.013)
        for o in (dich, ln):
            _khoa(o, 'location', f)
        for i, o in enumerate(vet):
            a = _diem_cham(max(0, t - 3 * (i + 1)))
            o.location = diem_tuong(b, a[1], a[2], 0.011)
            _khoa(o, 'location', f)
    for o in [dich, ln] + vet:
        _tuyen_tinh(o)
    if hien_vach:
        m = bpy.data.materials.new('vach-010')
        nt = m.node_tree if m.use_nodes else None
        m.use_nodes = True
        nt = m.node_tree
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        ra = nt.nodes.new('ShaderNodeOutputMaterial')
        tx = nt.nodes.new('ShaderNodeTexImage')
        tx.image = bpy.data.images.load(str(TEX / 'man-so-do-bac-010.png'), check_existing=True)
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Strength'].default_value = 1.6
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        hs = nt.nodes.new('ShaderNodeMath')
        hs.operation = 'MULTIPLY'
        hs.name = 'hien'
        nt.links.new(tx.outputs['Color'], em.inputs['Color'])
        nt.links.new(tx.outputs['Alpha'], hs.inputs[0])
        nt.links.new(hs.outputs[0], mx.inputs['Fac'])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], ra.inputs['Surface'])
        for f, v in ((1, 0.0), (hien_vach[0], 0.0), (hien_vach[1], 1.0), (n, 1.0)):
            hs.inputs[1].default_value = v
            hs.inputs[1].keyframe_insert('default_value', frame=f)
        o = loi.tam_dung('vach-010', (b['w'], b['h']), tuple(b['tam'] + Vector((-0.006, 0, 0))), m, huong_z=math.radians(-90))
        o.visible_shadow = False


def anh_binh_minh(sc, H):
    AS.den(sc, 'binh-minh', 'AREA', (0.6, 5.15, 1.6), '#9AAAC8', 150, size=1.4, nhin=(-0.6, 3.6, 0.9))
    AS.den(sc, 'binh-minh-tuong', 'AREA', (0.7, 5.0, 1.8), '#9AAAC8', 110, size=1.2, nhin=(1.65, 3.3, 1.0), vol=0.0)
    AS.den(sc, 'binh-minh-vien', 'AREA', (-0.4, 5.1, 1.7), '#A8B8D8', 40, size=0.8, nhin=tuple(H), vol=0.0)


def s19(sc, c):
    """STT 19 · 'In one hand-eye test, a full day awake' · DIAGRAM: màn tay–mắt, chấm trôi lệch dần; đầu Lantern tiền cảnh phải."""
    n = c['n']
    K.F = n
    K.phong_ngu('binh-minh')
    thay_anh('man-hinh-ban', 'man-so-do-ngu-7-ngay.png')
    r = nv_ngoi('dom', 'buon', n, seed=19, dau=(-4, 0, 0))
    NV.quay_dau(r, 1, ngang=-10, cui=-4)
    NV.quay_dau(r, n, ngang=-14, cui=-2)
    man_tay_mat(n, 0)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = K.dau_cua(r)
    nhin = diem_tuong(MAN, 0.95, 0.4)
    vi = H + Vector((-0.36, 0.46, 0.14))
    cam = K.may_nhin(vi, nhin, 33, ten='cam-S19')
    K.preset_rong(sc, 'dem-mot-den', cam, nhin, the_gioi_=dict(mau='#6E7EA4', do=0.1),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.82))
    anh_binh_minh(sc, H)
    AS.den(sc, 'man-hat', 'AREA', tuple(MAN['tam'] + Vector((-0.12, 0, 0))), '#9C88FF', 25, size=0.8, nhin=tuple(H), vol=0.0)
    AS.dof(cam, tuple(diem_tuong(MAN, 0.5, 0.45)), nhoe_px=14)
    day_may(cam, n, (nhin - vi).normalized() * 0.12)
    return cam


def s20(sc, c):
    """STT 20 · 'scored like about point-one percent blood alcohol.' · INSERT: chấm lệch xa, vạch 0.10% BAC hiện, găng run ở mép."""
    n = c['n']
    K.F = n
    K.phong_ngu('binh-minh')
    thay_anh('man-hinh-ban', 'man-so-do-ngu-7-ngay.png')
    t0, t1 = next((a, b) for w, a, b in c['tu'] if w.startswith('point'))
    man_tay_mat(n, 77, hien_vach=(c['k'](t0 - 2), c['k'](t1)))
    r = nv_ngoi('dom', 'buon', n, seed=20, dau=(-6, 0, 0))
    # tay phải giơ ra trước như dò theo chấm, run nhẹ (nhiễu theo khung, có seed)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    T = r.x['than'].matrix_world.inverted()
    vai = r.x['vai_P'].matrix_world.translation
    G = vai + Vector((0.42, -0.04, 0.05))
    a = NVD._ik_tay(r, 'P', T @ G, dau=(70.0, -10.0, 0.0, 20.0, -10.0), co_tay=(10.0, 0.0, -80.0))
    NV.dat_tu_the(r, dict(ngoi=True, T=(22, 4, 0, 30, -10), P=a, than=(4, 0, 0), dau=(-6, 0, 0), co_tay_P=(10.0, 0.0, -80.0)), 1, dai=0)
    rd = random.Random(20)
    pha = [rd.uniform(0, 6.28) for _ in range(3)]
    for f in range(1, n + 1):
        k = 0.6 + 0.6 * _ease((f - 20) / 40)  # run nhẹ, tần số thấp (khoảng 1-2 Hz): găng dịch 10-20 px mỗi khung ở 1920
        rr = [k * (0.22 * math.sin(f * 0.31 + pha[0]) + 0.1 * math.sin(f * 0.53 + pha[1])),
              k * 0.18 * math.sin(f * 0.37 + pha[2]), 0.0]
        r.tay('P', f, truoc=a[0] + rr[0], ngoai=a[1] + rr[1], xoan=a[2], khuyu_truoc=a[3] + 0.5 * rr[1], khuyu_ngoai=a[4], kieu='LINEAR')
    sc.frame_set(1)
    bpy.context.view_layer.update()
    Gw = r.x['tay_P'].matrix_world @ Vector((0, 0, -0.062))
    _, ul, v = _diem_cham(77 + 40)
    nhin = diem_tuong(MAN, ul - 0.04, (v + M.he_cong(ul)) / 2 - 0.02)
    huong = (nhin - Gw).normalized()
    ngang = huong.cross(Vector((0, 0, 1))).normalized()  # về phải khung
    vi = Gw - huong * 0.32 - ngang * 0.07 + Vector((0, 0, 0.045))
    cam = K.may_nhin(vi, nhin, 75, ten='cam-S20')
    K.preset_rong(sc, 'dem-mot-den', cam, nhin, the_gioi_=dict(mau='#6E7EA4', do=0.1),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.82))
    H = K.dau_cua(r)
    anh_binh_minh(sc, H)
    AS.den(sc, 'man-hat', 'AREA', tuple(MAN['tam'] + Vector((-0.12, 0, 0))), '#9C88FF', 25, size=0.8, nhin=tuple(Gw), vol=0.0)
    AS.dof(cam, tuple(nhin), nhoe_px=14)
    day_may(cam, n, (nhin - vi).normalized() * 0.08)
    return cam


SHOTS = {'S08': s08, 'S09': s09, 'S19': s19, 'S20': s20}

"""Cảnh phòng ngủ, cận đồng hồ, màn hình điện thoại của tập "Thức trắng đêm trước ngày lớn": S01–S07 (11 PM → 1 AM), gọi qua canh.py.

Dùng lại hàm dựng của khung.py (storyboard): đặt khung.F = số khung của cảnh trước khi gọi để thở, ôm máy, đèn đầu kéo suốt cảnh.
Ảnh màn hình riêng của nhóm: man_phong_dem.py (tex/man-phong-dem-*.png). Đạo cụ riêng của nhóm (áo khoác treo tường, điện thoại
úp trên chăn, chữ đồng hồ AM/PM, ALARM) dựng ở đây, không sửa the_gioi/.
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import anh_sang as AS
import den_dau
import khung as K
import nhan_vat as NV
from nhan_vat import dien as NVD
from the_gioi import loi

# Lantern nằm ngửa trên nửa phải giường (gần tủ đầu giường), đầu trên gối phải (goi1 ở x −0,55, y 4,38)
X_NAM, Y_DAU = -0.52, 4.36
DT_UP = (-0.2, 3.72)  # chỗ điện thoại úp trên chăn sau S02


# ----------------------------------------------------------------------------- tiện ích chuyển động
def day_may(cam, n, dich, ease=0.6, nhin=None):
    """Máy trôi chậm suốt cảnh: từ vị trí hiện tại tới vị trí + dich (m), nội suy mượt (không đứng yên khung nào).
    nhin=(dx, dy, dz): đổi hướng nhìn nhẹ theo (máy vẫn nhìn điểm cũ + nhin ở cuối cảnh)."""
    p0 = cam.location.copy()
    r0 = cam.rotation_euler.copy()
    cam.keyframe_insert('location', frame=1)
    cam.location = p0 + Vector(dich)
    cam.keyframe_insert('location', frame=n)
    if nhin is not None:  # xoay nhỏ giữ nguyên độ lăn của máy
        fw = (r0.to_matrix() @ Vector((0, 0, -1))).normalized()
        moi = (fw + Vector(nhin)).normalized()
        cam.rotation_euler = r0
        cam.keyframe_insert('rotation_euler', frame=1)
        cam.rotation_euler = (fw.rotation_difference(moi) @ r0.to_quaternion()).to_euler('XYZ', r0)
        cam.keyframe_insert('rotation_euler', frame=n)
    _em_tat_ca(cam.animation_data.action)


def _fcurves(action):
    if action is None:
        return []
    if hasattr(action, 'fcurves'):
        return list(action.fcurves)
    out = []  # Blender 5: action có layer/strip/channelbag
    for ly in getattr(action, 'layers', ()):
        for st in ly.strips:
            for cb in getattr(st, 'channelbags', ()):
                out.extend(cb.fcurves)
    return out


def _em_tat_ca(action):
    for fc in _fcurves(action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'SINE'
            kp.easing = 'EASE_IN_OUT'


def khoa_nang(o, gia_tri, khung):
    """Khoá năng lượng đèn `o` (đối tượng LIGHT) ở các khung: gia_tri, khung là hai list cùng độ dài."""
    for v, f in zip(gia_tri, khung):
        o.data.energy = v
        o.data.keyframe_insert('energy', frame=f)


def khoa_phat(ten_dau, he_so, khung):
    """Khoá độ phát (Emission Strength) mọi vật liệu của đối tượng tên bắt đầu ten_dau: nhân hệ số he_so[i] ở khung[i]."""
    for o in bpy.data.objects:
        if not o.name.startswith(ten_dau) or o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        for m in o.data.materials:
            for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                if nd.type == 'BSDF_PRINCIPLED':
                    s = nd.inputs['Emission Strength']
                    v0 = s.default_value
                    for h, f in zip(he_so, khung):
                        s.default_value = v0 * h
                        s.keyframe_insert('default_value', frame=f)


def den_ten(ten_dau):
    return [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith(ten_dau)]


def tu_tu(c, chu):
    """(khung đầu, khung cuối) cục bộ của chữ đầu tiên chứa `chu` trong lời cảnh (theo giọng)."""
    for t in c['tu']:
        if chu.lower() in t[0].lower():
            return t[1], t[2]
    raise KeyError(chu)


# ----------------------------------------------------------------------------- đạo cụ của nhóm
def ao_khoac():
    """Áo vest đi họp treo móc trên tường trái phía trên gối (đã treo sẵn từ 11 PM, 1 AM vẫn nguyên chỗ)."""
    x, y, z = -1.69, 3.05, 1.62
    vai = loi.vl('#3A4468', 0.75, ten='ao-vest')
    lot = loi.vl('#D8D4E4', 0.8, ten='ao-so-mi')
    kim = loi.vl('#8A8494', 0.35, kim=0.8, ten='moc-ao')
    loi.tru('moc-ao', 0.008, 0.06, (x + 0.03, y, z + 0.04), kim, xoay=(0, math.radians(90), 0))
    loi.duong_cong('moc-ao-cong', [(x + 0.06, y, z + 0.06), (x + 0.07, y, z + 0.02), (x + 0.07, y, z - 0.02)], 0.004, kim)
    loi.duong_cong('moc-ao-mac', [(x + 0.06, y - 0.2, z - 0.1), (x + 0.07, y, z - 0.02), (x + 0.06, y + 0.2, z - 0.1)], 0.006, kim)
    loi.hop('ao-than', (0.05, 0.42, 0.62), (x + 0.07, y, z - 0.42), vai, bo=0.02)
    for s in (-1, 1):
        loi.hop(f'ao-tay{s}', (0.045, 0.1, 0.56), (x + 0.065, y + s * 0.24, z - 0.42), vai, bo=0.02, xoay=(math.radians(-4 * s), 0, 0))
        loi.hop(f'ao-ve{s}', (0.012, 0.07, 0.24), (x + 0.1, y + s * 0.045, z - 0.24), loi.vl('#2C3452', 0.7), bo=0.004,
                xoay=(math.radians(18 * s), 0, 0))
    loi.hop('ao-co', (0.01, 0.07, 0.17), (x + 0.097, y, z - 0.2), lot, bo=0.004)
    for i in range(2):
        loi.cau(f'ao-cuc{i}', 0.008, (x + 0.098, y + 0.012, z - 0.42 - 0.08 * i), kim)


def dt_up(nang=6.0):
    """Điện thoại úp trên chăn (sau S02): lưng máy tối, quầng tím mờ hắt từ khe dưới lên chăn."""
    x, y = DT_UP
    vo = loi.hop('dt-up', (0.08, 0.164, 0.013), (x, y, 0.705), loi.vl('#15121C', 0.3), bo=0.006, xoay=(0, math.radians(3), math.radians(20)))
    d = loi.den('POINT', (x, y, 0.69), '#A060FF', nang, 0.06, bong=False, ten='dt-up-tim', that=False)
    return vo, d


def dong_ho(so, buoi, bao_thuc=False):
    """Chữ đồng hồ đầu giường: số to `so` (vd '11:00'), 'PM'/'AM' nhỏ bên phải, dòng 'ALARM 7:00 AM' dưới nếu bao_thuc."""
    so_ = bpy.data.objects.get('dong-ho-so')
    if so_ is None:
        return
    so_.data.body = so
    so_.data.size = 0.03
    p = so_.location.copy()
    m = so_.data.materials[0]
    xoay = tuple(so_.rotation_euler)
    # mặt đồng hồ quay về −X: trục ngang của chữ là +Y (nhìn từ giường: trái → phải là −Y → ... ), dời theo y
    so_.location = p + Vector((0, 0.008, 0.008 if bao_thuc else 0.0))
    loi.chu('dong-ho-buoi', buoi, tuple(p + Vector((0, -0.043, 0.016 if bao_thuc else 0.008))), 0.013, m, xoay=xoay, day=0.0015)
    if bao_thuc:
        loi.chu('dong-ho-bao', 'ALARM 7:00 AM', tuple(p + Vector((0, 0.0, -0.021))), 0.0105, m, xoay=xoay, day=0.0015)


def xoay_dong_ho(goc):
    """Xoay cả đồng hồ đầu giường (thân + chữ) quanh trục đứng qua tâm, thêm `goc` độ (mặt số hướng về máy quay)."""
    o = bpy.data.objects.get('dong-ho')
    if o is None:
        return
    bpy.context.view_layer.update()
    tru = bpy.data.objects.new('dong-ho-truc', None)
    loi.link(tru)
    tru.location = o.matrix_world.translation.copy()
    bpy.context.view_layer.update()
    for x in [x for x in bpy.data.objects if x.name.startswith('dong-ho') and x.name != 'dong-ho-truc' and x.type != 'LIGHT']:
        mw = x.matrix_world.copy()
        x.parent = tru
        x.matrix_parent_inverse = tru.matrix_world.inverted()
        x.matrix_world = mw
    tru.rotation_euler.z = math.radians(goc)


def trang(sc, nang=90, nhin=(-0.9, 3.9, 0.6)):
    """Ánh trăng tím qua cửa ban công (nguồn thấy được: ô cửa tường cuối)."""
    return AS.den(sc, 'trang-cua-so', 'AREA', (0.75, 5.6, 1.7), '#6A66D0', nang, size=1.4, nhin=nhin)


# ----------------------------------------------------------------------------- Lantern nằm
def _hau_due(goc_o):
    out = []
    for o in bpy.data.objects:
        p = o.parent
        while p is not None and p != goc_o:
            p = p.parent
        if p is not None and o.type == 'MESH':
            out.append(o)
    return out


def _zmin(ds):
    return min((o.matrix_world @ Vector(c)).z for o in ds for c in o.bound_box)


def nam_giuong(bc='binh-thuong', x=X_NAM, y_dau=Y_DAU, z_dau=0.64):
    """Lantern nằm ngửa trên giường, mặt đèn hướng trần, đầu lún vào gối (đáy đầu ở z_dau), thân dốc nhẹ xuống nệm.
    Trả rig (tay buông dọc thân)."""
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(x, y_dau - 1.3, 0.6), xoay_z=0)
    NV.dat_tu_the(r, dict(T=(4, 8, 0, 6, 0), P=(4, 8, 0, 6, 0)), 1, dai=0)
    NV.dat_bieu_cam(r, bc, 1, chop=False, dau=False)
    g = r.x['goc']
    dau_ds = _hau_due(r.x['dau_bc'])
    than_ds = [o for o in _hau_due(g) if o not in dau_ds]
    tot = None
    for a in range(0, 31, 2):  # chọn độ dốc để lưng chạm nệm (z ~0,53) khi đầu lún gối
        g.rotation_euler = (math.radians(-90 + a), 0, 0)
        bpy.context.view_layer.update()
        H = r.x['dau_bc'].matrix_world.translation
        g.location += Vector((x - H.x, y_dau - H.y, 0))
        bpy.context.view_layer.update()
        g.location.z += z_dau - _zmin(dau_ds)
        bpy.context.view_layer.update()
        sai = abs(_zmin(than_ds) - 0.53)
        if tot is None or sai < tot[0]:
            tot = (sai, a, g.location.copy())
    g.rotation_euler = (math.radians(-90 + tot[1]), 0, 0)
    g.location = tot[2]
    bpy.context.view_layer.update()
    return r


def an_chan_gap():
    """Bỏ chăn gấp và hai nếp chăn ở nửa phải giường (chỗ Lantern nằm) để thân không xuyên chăn."""
    for ten in ('chan-gap', 'chan-nep1', 'chan-nep3'):
        for o in [o for o in bpy.data.objects if o.name.startswith(ten)]:
            bpy.data.objects.remove(o)


def chan_dap(x=X_NAM):
    """Chăn đắp ngang hông xuống chân Lantern đang nằm (cùng vải hoa văn của chăn giường): đọc rõ là nằm trong chăn."""
    m = bpy.data.materials.get('chan-hoa-van')
    loi.cau('chan-dap', 1.0, (x, 3.5, 0.45), m, ti_le=(0.42, 0.6, 0.48), seg=40)
    loi.cau('chan-dap-nep', 1.0, (x + 0.1, 3.0, 0.62), m, ti_le=(0.26, 0.34, 0.26), seg=24)


def tay_moc(r, ben, moc):
    """Khoá tay `ben` qua các mốc [(khung, (truoc, ngoai, xoan, khuyu_truoc, khuyu_ngoai)), …] (không đụng đầu, thân)."""
    for f, a in moc:
        r.tay(ben, f, truoc=a[0], ngoai=a[1], xoan=a[2], khuyu_truoc=a[3], khuyu_ngoai=a[4])


def huong_may(vi, nhin, len_=Vector((0, 0, 1))):
    """Góc Euler để máy ở `vi` nhìn `nhin`, trục lên gần `len_` (như khung.may_nhin)."""
    z = -(Vector(nhin) - Vector(vi)).normalized()
    x = Vector(len_).cross(z).normalized()
    y = z.cross(x)
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z))).to_euler()


def ik_toi(r, ben, P, f):
    """Góc tay `ben` để tâm lòng găng tới điểm thế giới P (tính theo trục 'than' ở khung f)."""
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    return NVD._ik_tay(r, ben, r.x['than'].matrix_world.inverted() @ Vector(P))


def tim_tay(r, ben, P, f):
    """Dò lưới góc tay `ben` (đo thẳng trong thế giới ở khung f) để tâm lòng găng gần điểm P nhất. Trả (góc, sai số m)."""
    sc = bpy.context.scene
    sc.frame_set(f)
    tay = r.x['tay_' + ben]
    tot = None
    for tr in range(0, 181, 10):
        for ng in range(-20, 121, 10):
            for kh in (0, 25, 50):
                r.tay(ben, f, truoc=tr, ngoai=ng, xoan=0, khuyu_truoc=kh, khuyu_ngoai=0)
                sc.frame_set(f)
                d = (tay.matrix_world @ Vector((0, 0, -0.062)) - Vector(P)).length
                if tot is None or d < tot[1]:
                    tot = ((tr, ng, 0, kh, 0), d)
    return tot


def dan_gang(r, ben, moc, goc_vao):
    """Tách cẳng tay `ben` khỏi rig (giữ hình), dẫn tâm găng qua các mốc [(khung, điểm thế giới)], cẳng tay luôn chĩa từ
    phía `goc_vao` tới găng (như tay với ra từ ngoài khung). Dùng cho cận cảnh chỉ thấy găng."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    k = r.x['khuyu_' + ben]
    tay = r.x['tay_' + ben]
    dai = (tay.matrix_world @ Vector((0, 0, -0.062)) - k.matrix_world.translation).length
    mw = k.matrix_world.copy()
    k.animation_data_clear()
    k.parent = None
    k.matrix_world = mw
    tay.animation_data_clear()
    tay.rotation_euler = (0, 0, 0)
    k.rotation_mode = 'QUATERNION'
    for f, P in moc:
        P = Vector(P)
        d = (P - Vector(goc_vao)).normalized()
        k.rotation_quaternion = d.to_track_quat('-Z', 'Y')
        k.location = P - d * dai
        k.keyframe_insert('location', frame=f)
        k.keyframe_insert('rotation_quaternion', frame=f)
    _em_tat_ca(k.animation_data.action)


def xoay_man_ve(dt, cam_vi, goc, f0, f1):
    """Xoay điện thoại quanh trục dọc của nó thêm `goc` độ về phía máy quay (khoá lại mọi khung f0..f1)."""
    sc = bpy.context.scene
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        q = dt.rotation_quaternion.copy()
        truc = q @ Vector((0, 0, 1))
        nor = q @ Vector((0, -1, 0))
        d = (Vector(cam_vi) - dt.location).normalized()
        dau = 1 if truc.dot(nor.cross(d)) > 0 else -1
        dt.rotation_quaternion = Quaternion(truc, math.radians(goc) * dau) @ q
        dt.keyframe_insert('rotation_quaternion', frame=f)


# ----------------------------------------------------------------------------- màn hình đổi theo khung
def man_chuoi(ds):
    """Màn hình điện thoại đổi ảnh theo khung: ds = [(tên ảnh tex/man-<tên>.png, khung bắt đầu), …] (ảnh đầu đã nạp)."""
    for m in bpy.data.materials:
        if not (m.name.startswith('dt-man-hinh') and m.use_nodes):
            continue
        N, L = m.node_tree.nodes, m.node_tree.links
        t0 = next(nd for nd in N if nd.type == 'TEX_IMAGE')
        vao = t0.inputs['Vector'].links[0].from_socket
        dich = t0.outputs['Color'].links[0].to_socket
        ra = t0.outputs['Color']
        for ten, f in ds:
            t = N.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(str(K.TEX / f'man-{ten}.png'), check_existing=True)
            t.extension = 'CLIP'
            L.new(vao, t.inputs['Vector'])
            mx = N.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            vao_mx = {s_.identifier: s_ for s_ in mx.inputs}
            L.new(ra, vao_mx['A_Color'])
            L.new(t.outputs['Color'], vao_mx['B_Color'])
            fac = vao_mx['Factor_Float']
            fac.default_value = 0.0
            fac.keyframe_insert('default_value', frame=max(1, f - 1))
            fac.default_value = 1.0
            fac.keyframe_insert('default_value', frame=f)
            ra = next(s_ for s_ in mx.outputs if s_.identifier == 'Result_Color')
        L.new(ra, dich)


def khoa_phat_man(h0, h1, f0, f1):
    """Độ phát màn hình điện thoại từ h0 (khung f0) xuống h1 (khung f1), nhân trên giá trị hiện có."""
    for m in bpy.data.materials:
        if not (m.name.startswith('dt-man-hinh') and m.use_nodes):
            continue
        p = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        s_ = p.inputs['Emission Strength']
        v0 = s_.default_value
        s_.default_value = v0 * h0
        s_.keyframe_insert('default_value', frame=f0)
        s_.default_value = v0 * h1
        s_.keyframe_insert('default_value', frame=f1)


def nhay_man(f0, f1, chu_ky=18, thap=0.45):
    """Màn hình nhấp nháy (cuộc gọi đến): độ phát dao động từ f0 tới f1 rồi giữ."""
    for m in bpy.data.materials:
        if not (m.name.startswith('dt-man-hinh') and m.use_nodes):
            continue
        p = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        s = p.inputs['Emission Strength']
        v0 = s.default_value
        for f in range(f0, f1 + 1, 3):
            s.default_value = v0 * (thap + (1 - thap) * (0.5 + 0.5 * math.cos(2 * math.pi * (f - f0) / chu_ky)))
            s.keyframe_insert('default_value', frame=f)
        s.default_value = v0
        s.keyframe_insert('default_value', frame=f1 + 3)


# ----------------------------------------------------------------------------- các cảnh
def s01(sc, c):
    """STT 1 · MED ngang tầm mắt, 11 PM: Lantern ngồi trên giường, đèn ngủ ấm, điện thoại sáng trong tay, ô lịch
    TOMORROW · MEETING 8:00 AM nghiêng về máy; áo vest treo sẵn trên tường sau đầu. Máy đẩy chậm; thở, chớp, nhìn xuống
    màn hình rồi ngẩng nhẹ ở 'tomorrow'. Đèn đầu đầy."""
    n = c['n']
    K.F = n
    K.phong_ngu('11pm')
    K.nhan_phat('den-chao', 0.45)
    ao_khoac()
    r, dt = K.nv_cam_may_demo('day', 'buon', 'phong-dem-lich', phat=0.7, dau=(24, 0, 0), nghieng_ve=(0.6, -1.1, 0.3),
                              dt_den=40.0, cai_dich={'P': (-0.03, -0.06), 'T': (0.03, -0.06)})  # ngón cái ở đáy kính, không che ô lịch
    den_dau.dat_muc(r, 'day', 1)
    a, b = tu_tu(c, 'tomorrow')
    r.xoay('dau', 1, 24, 0, 0)
    r.xoay('dau', a, 26, 0, 0)
    r.xoay('dau', b + 2, 12, 0, -6)  # ngẩng nhìn ra xa: ngày mai
    r.xoay('dau', n, 13, 0, -7)
    NV.tu_chop(r, 1, n, seed=11)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = K.dau_cua(r)
    P, nor, doc = K.man_hinh_cua(dt)
    tam = (H * 0.45 + P * 0.55)
    # cuối cảnh: máy ở trước-phải, ngang ngực, cách màn hình nửa đường tới vai: màn hình to, đọc được, cẳng tay áo chỉ còn
    # góc dưới-trái (≤ 1/3 khung), thân áo nhoè ở nền; máy xoay 80° về phía máy quay
    vi_ben = H + Vector((0.35, -0.85, -0.1))
    vi1 = P + (vi_ben - P) * 0.5
    vi2 = P + (vi_ben - P) * 0.45
    xoay_man_ve(dt, vi1, 80, 1, n + 4)
    # mở phim: 3/4 trước mặt, ngang tầm mắt (thấy mắt, nét lo, điện thoại cùng khung), máy chỉ nhích vào chậm tới khung F_A
    # (mặt rõ tới khoảng khung 20 vì đầu đường chuyển rất chậm); F_A → F_B (~0,93 s) vòng sang vai phải theo đường cong
    # Bézier, nhịp smootherstep (tăng tốc, hãm mượt, không giật); sau F_B vẫn trôi chậm vào màn hình tới hết cảnh
    vi0 = Vector((H.x + 1.05, H.y - 0.62, H.z - 0.12))
    nhin0 = H * 0.55 + P * 0.45
    nhin1 = P + Vector((0, 0, 0.004))
    vg = (vi0 + vi1) / 2 + Vector((0.12, -0.28, 0.0))  # điểm điều khiển đẩy ra ngoài: đường vòng không cắt chân, tay
    F_A, F_B = 14, 42
    troi0 = (nhin0 - vi0).normalized() * 0.045
    cam = K.may_nhin(vi0, nhin0, 40, ten='cam-S01')
    truoc = cam.rotation_euler.copy()
    for f in range(1, n + 1):
        t = min(1.0, max(0.0, (f - F_A) / (F_B - F_A)))
        e = t * t * t * (t * (6 * t - 15) + 10)
        vi = vi0 * (1 - e) ** 2 + vg * (2 * (1 - e) * e) + vi1 * (e * e)
        vi = vi + troi0 * (min(f - 1, F_A) / F_A) * (1 - e)  # nhích vào mặt trước khi chuyển
        vi = vi + (vi2 - vi1) * max(0.0, (f - F_B) / (n - F_B))  # trôi chậm vào màn hình sau khi chuyển
        nh = nhin0.lerp(nhin1, e)
        z = -(nh - vi).normalized()
        x = Vector((0, 0, 1)).cross(z).normalized()
        y = z.cross(x)
        cam.location = vi
        cam.rotation_euler = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z))).to_euler('XYZ', truoc)
        truoc = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
    for fc in _fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='lanh', do=0.004))
    trang(sc, 30)
    K.vien_nv(sc, r, cam, '#B9A0FF', 25, phia=-1.0)
    bpy.ops.object.empty_add(location=tuple(P))
    net = bpy.context.active_object
    net.name = 'net-S01'
    AS.dof(cam, net, fstop=2.8)
    return cam


def s02(sc, c):
    """STT 2 · POV như K1: INCOMING CALL / MOM nhấp nháy tím, rung ngắn; ngón cái trái vuốt nút đỏ ở 'silence'; thoáng hiện
    thông báo tin thoại mới (VOICEMAIL); hai tay hạ, điện thoại lật úp lên chăn."""
    n = c['n']
    K.F = n
    import json
    K.argv.extend(['--may', json.dumps([0.17, 0.0, 0.2, 32, 0.0, -0.01])])
    cam = K.k1(sc)
    rig = _rig_cuoi()
    dt = bpy.data.objects[f'{rig.ten}-dt']
    for o in bpy.data.objects:  # góc nhìn thứ nhất: cẳng tay thon lại (một nửa bề ngang) để chỉ găng + cổ tay chiếm khung, không phải hai ống
        if '-cang-' in o.name:
            o.scale.x *= 0.5
            o.scale.y *= 0.5
    for o in bpy.data.objects:  # khung cuối không kết bằng hai bàn chân: giày, đế không hiện với máy (vẫn đổ bóng)
        if o.name.startswith((f'{rig.ten}-giay-', f'{rig.ten}-de-')):
            o.visible_camera = False
    s0, s1 = tu_tu(c, 'silence')
    # đúng chữ 'silence' (khung cục bộ 43–55): ngón cái trái hạ chạm kính ở bên trái nút đỏ, trượt ngang qua nút trong 8 khung,
    # màn hình đổi sang VOICEMAIL ngay khung sau cú vuốt; ánh tím tin thoại loé lên trên găng rồi máy lật úp xuống chăn
    f_vuot, f_lat = s0, s1 + 2
    f_man = f_vuot + 8
    nhay_man(1, f_vuot - 2)
    man_chuoi([('phong-dem-tat', f_man)])
    _rung(dt, [(2, 9), (22, 29)])
    _vuot_cai(rig, dt, f_vuot)
    for o in den_ten('goi-tim'):  # ánh tím của màn hình tin thoại thoáng hắt lên găng trước khi úp
        e0 = o.data.energy
        khoa_nang(o, [e0, e0 * 2.6, e0 * 2.2], [f_man, f_man + 2, f_lat])
    _lat_up(sc, rig, dt, f_lat, n)
    day_may(cam, n, (0.0, 0.0, -0.01))
    _ha_may(cam, f_lat, n)
    return cam


def _rig_cuoi():
    return _RIG[-1]


_RIG = []
_tao_goc = NV.tao_nhan_vat


def _tao_nho(*a, **kw):  # nhớ rig vừa tạo (k1 trong khung.py không trả rig)
    r = _tao_goc(*a, **kw)
    _RIG.append(r)
    return r


NV.tao_nhan_vat = _tao_nho


def _rung(dt, doan):
    """Máy rung ngắn: lắc xoay nhỏ quanh trục dọc ở các đoạn khung (f0, f1)."""
    for f0, f1 in doan:
        for f in range(f0, f1 + 1):
            q = _q_khoa(dt, f)
            goc = math.radians(2.2) * (1 if (f - f0) % 2 else -1)
            dt.rotation_quaternion = q @ Quaternion((0, 0, 1), goc)
            dt.keyframe_insert('rotation_quaternion', frame=f)


def _q_khoa(dt, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    return dt.rotation_quaternion.copy()


def _cai_toi(r, ten, f, dich):
    """Xoay khớp ngón cái `ten` ở khung f để đầu ngón (đỉnh mesh xa khớp nhất) chĩa đúng tới điểm thế giới `dich`.
    (Khối ngón cái lệch 48° so với trục khớp nên không dùng được _xoay_khop_toi.)"""
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    kc = r.x[ten]
    m = bpy.data.objects[f"{r.ten}-ngon-{ten.replace('_', '-')}"]
    J = kc.matrix_world.translation.copy()
    mw = m.matrix_world
    dau = max((mw @ v.co for v in m.data.vertices), key=lambda p: (p - J).length)
    R1 = (dau - J).normalized().rotation_difference((Vector(dich) - J).normalized()).to_matrix() @ kc.matrix_world.to_3x3().normalized()
    Rp = kc.parent.matrix_world.to_3x3().normalized()
    e = (Rp.inverted() @ R1).to_euler('XYZ', kc.rotation_euler)
    nghi = r.nghi.get(ten, (0, 0, 0))  # r.xoay cộng góc nghỉ: trừ trước để ra đúng góc tuyệt đối
    r.xoay(ten, f, *(math.degrees(x) - g for x, g in zip(e, nghi)))
    bpy.context.view_layer.update()


def _vuot_cai(r, dt, f_vuot):
    """Ngón cái trái: giữ dáng ôm máy tới f_vuot−10, nhổm khớp ngón cái lên trước mặt kính (khớp vốn nằm sau mặt kính nên
    ngón cái bị thân máy che), hạ đầu ngón chạm kính ở mép trái nút đỏ (f_vuot−1), trượt ngang qua nút sang phải suốt 8 khung
    (khoá từng khung để đầu ngón bám mặt kính, khớp trượt theo), rồi nhấc khỏi kính và về dáng ôm máy."""
    sc = bpy.context.scene
    cx, cz = -0.017, -0.017  # tâm nút đỏ trên mặt kính (toạ độ máy, m)
    kc = r.x['cai_T']
    sc.frame_set(f_vuot - 10)
    goc = kc.location.copy()
    kc.keyframe_insert('rotation_euler', frame=f_vuot - 10)
    kc.keyframe_insert('location', frame=f_vuot - 10)

    def truc(f):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        M = dt.matrix_world
        return (M.translation, (M.to_3x3() @ Vector((1, 0, 0))).normalized(), (M.to_3x3() @ Vector((0, 1, 0))).normalized(),
                (M.to_3x3() @ Vector((0, 0, 1))).normalized())

    def nhom(f, ra, ngang, len_=0.009):  # dời khớp ngón cái: ra trước mặt kính `ra`, sang ngang `ngang`, lên `len_` m (trục máy)
        _, X, Y, Z = truc(f)
        kc.location = goc + kc.parent.matrix_world.to_3x3().inverted() @ (-Y * ra + X * ngang + Z * len_)
        kc.keyframe_insert('location', frame=f)

    def diem(f, ngang, noi):
        C, X, Y, Z = truc(f)
        return C + X * ngang + Z * cz - Y * noi

    nhom(f_vuot - 5, 0.016, 0.004)
    _cai_toi(r, 'cai_T', f_vuot - 5, diem(f_vuot - 5, cx - 0.014, 0.03))
    for i in range(9):  # f_vuot−1 … f_vuot+7: chạm rồi trượt trên kính
        f = f_vuot - 1 + i
        t = i / 8
        e = t * t * (3 - 2 * t)
        nhom(f, 0.016, 0.006 + 0.026 * e)
        _cai_toi(r, 'cai_T', f, diem(f, cx - 0.013 + 0.03 * e, 0.0072))
    nhom(f_vuot + 11, 0.016, 0.028)
    _cai_toi(r, 'cai_T', f_vuot + 11, diem(f_vuot + 11, cx + 0.02, 0.03))
    kc.location = goc
    kc.keyframe_insert('location', frame=f_vuot + 16)


def _ha_may(cam, f0, n, goc=9.0):
    """Từ f0 (lúc lật máy) máy quay chúc xuống chậm `goc` độ theo điện thoại để máy úp nằm gọn trong khung trên chăn."""
    sc = bpy.context.scene
    sc.frame_set(f0)
    r0 = cam.rotation_euler.copy()
    cam.keyframe_insert('rotation_euler', frame=f0)
    q = r0.to_quaternion()
    phai = q @ Vector((1, 0, 0))
    cam.rotation_euler = (Quaternion(phai, -math.radians(goc)) @ q).to_euler('XYZ', r0)
    cam.keyframe_insert('rotation_euler', frame=n)
    _em_tat_ca(cam.animation_data.action)


def _lat_up(sc, r, dt, f0, n):
    """Từ f0: hai tay hạ, điện thoại lật úp (lưng lên trời) rơi xuống chăn trước bụng trong ~12 khung, nảy nhẹ rồi nằm yên."""
    sc.frame_set(f0)
    bpy.context.view_layer.update()
    p0, q0 = dt.matrix_world.translation.copy(), dt.matrix_world.to_quaternion()
    _, nor, doc = K.man_hinh_cua(dt)
    dh = Vector((doc.x, doc.y, 0)).normalized()
    y_ = Vector((0, 0, 1))
    x_ = y_.cross(dh).normalized()
    q1 = Matrix((x_, y_, dh)).transposed().to_quaternion()
    if q0.dot(q1) < 0:
        q1.negate()
    p1 = Vector((p0.x, p0.y, 0.0)) + Vector((-nor.x, -nor.y, 0)).normalized() * 0.04 + Vector((0, 0, 0.66))
    dai = 12
    for f in range(f0, n + 1):
        t = min(1.0, (f - f0) / dai)
        e = t * t * (3 - 2 * t)
        p = p0.lerp(p1, e) + Vector((0, 0, 0.05 * math.sin(math.pi * e)))
        if f > f0 + dai:  # nảy nhẹ khi chạm chăn
            k = f - f0 - dai
            p = p1 + Vector((0, 0, 0.008 * math.exp(-k / 2.5) * abs(math.sin(k * 1.4))))
        dt.location = p
        dt.rotation_quaternion = q0.slerp(q1, e)
        dt.keyframe_insert('location', frame=f)
        dt.keyframe_insert('rotation_quaternion', frame=f)
    NV.dat_tu_the(r, dict(ngoi=True, T=(18, 10, 0, 30, -10), P=(18, 10, 0, 30, -10), than=(5, 0, 0), dau=(26, 0, 0)), f0 + 2, dai=12)
    # màn hình úp xuống: tắt đèn mặt màn hình, đèn tím trước kính, độ phát màn hình ngay từ lúc bắt đầu lật (không loé);
    # hai tay hạ thì đèn đầu không còn bị che: hạ đèn trong đầu bù lại; chỉ còn quầng tím mờ dưới máy úp
    for o in dt.children:
        if o.type == 'LIGHT':
            khoa_nang(o, [o.data.energy, 0.0], [f0, f0 + 3])
    khoa_phat_man(1.0, 0.04, f0, f0 + 3)
    for o in den_ten('goi-tim'):
        khoa_nang(o, [o.data.energy, 0.0], [f0, f0 + 4])
    if r.den is not None:
        khoa_nang(r.den, [r.den.data.energy, r.den.data.energy * 0.5], [f0, f0 + 6])
    up = loi.den('POINT', (p1.x, p1.y, p1.z - 0.012), '#A060FF', 0.0, 0.05, bong=False, ten='dt-up-tim', that=False)
    khoa_nang(up, [0.0, 0.0, 1.5], [1, f0 + dai - 2, f0 + dai + 6])


def s03(sc, c):
    """STT 3 · CU profil: nắp đèn lồng ngả xuống gối; tay găng trái với ra tắt đèn ngủ ở 'back'; ánh ấm tắt dần, còn tím trăng
    và quầng tím của điện thoại úp hắt lên chăn. Đèn đầu đầy."""
    n = c['n']
    K.F = n
    K.phong_ngu('11pm')
    K.nhan_phat('den-chao', 0.45)
    an_chan_gap()
    dt_up(5.0)
    r = nam_giuong('binh-thuong')
    chan_dap()
    den_dau.dat_muc(r, 'day', 1)
    NV.tho(r, 1, n, chu_ky=3.6)
    r.xoay('dau', 1, 20, 0, 0)
    r.xoay('dau', 16, 0, 0, 4)  # ngả đầu xuống gối
    r.xoay('dau', n, -2, 0, 6)
    b0, b1 = tu_tu(c, 'back')
    vuon = ik_toi(r, 'T', (0.05, 4.4, 0.86), b0)
    tay_moc(r, 'T', [(8, (4, 8, 0, 6, 0)), (b0, vuon), (b0 + 6, vuon), (n, (10, 14, 0, 8, 0))])
    t0, t1 = b0 + 2, b0 + 14
    for o in den_ten('den-ngu'):
        khoa_nang(o, [o.data.energy, o.data.energy * 0.35, 0.0], [t0, t0 + 4, t1])
    khoa_phat('den-chao', [1.0, 0.25, 0.0], [t0, t0 + 4, t1])
    NV.tu_chop(r, 1, n, seed=3)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = r.x['dau_bc'].matrix_world.translation
    den = Vector((0.22, 4.45, 0.8))
    cam = K.may_nhin(Vector((0.12, 3.68, 1.08)), H * 0.62 + den * 0.38, 24, ten='cam-S03')
    K.preset_rong(sc, 'dem-mot-den', cam, H, the_gioi_=dict(mau='#2A2050', do=0.005))
    trang(sc, 70, nhin=tuple(H))
    AS.dof(cam, tuple(H), nhoe_px=14)
    day_may(cam, n, (0.05, 0.02, -0.02))
    return cam


def s04(sc, c):
    """STT 4 · INSERT đồng hồ báo thức 11:00 PM / ALARM 7:00 AM, số hổ phách là nguồn sáng chính, tím trăng viền phải; ngón găng
    trái của Lantern (nằm, ngoài khung) lướt vào từ mép trên-trái, chạm góc đồng hồ ở 'seven' rồi rút ra."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    dong_ho('11:00', 'PM', bao_thuc=True)
    for o in bpy.data.objects:  # số hổ phách đọc được màu (không cháy trắng ở cự li cận)
        if o.name.startswith('dong-ho-') and o.type in ('MESH', 'FONT'):
            for m in o.data.materials:
                p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
                if p_ is not None:
                    p_.inputs['Emission Strength'].default_value = 4.0
    an_chan_gap()
    # chỉ cẳng tay + găng trái vào khung (thân Lantern ngoài khung): tách cẳng tay khỏi rig, dẫn găng theo đường trong thế giới
    r = nam_giuong('binh-thuong')
    den_dau.dat_muc(r, 'day', 1)
    NV.tho(r, 1, n, chu_ky=3.6)
    K.an_than_pov(r)
    for o in bpy.data.objects:  # vạch tách ngón vẽ phẳng trên găng: ở cự li cận thành que nhô ra, ẩn đi
        if '-tach-ngon-' in o.name:
            o.visible_camera = False
    s0, s1 = tu_tu(c, 'seven')
    dan_gang(r, 'T', [(s0 - 16, (-0.07, 4.45, 0.68)), (s0 + 2, (0.0, 4.352, 0.592)), (s1 + 4, (0.002, 4.35, 0.59)),
                      (s1 + 16, (-0.08, 4.47, 0.7))], goc_vao=(-0.32, 4.62, 0.9))
    P = Vector((0.027, 4.3, 0.545))
    cam = K.may_nhin(Vector((-0.17, 4.335, 0.6)), P + Vector((0, 0.01, 0.005)), 50, ten='cam-S04')
    K.preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#1A1430', do=0.004))
    AS.den(sc, 'trang-vien-phai', 'AREA', (0.05, 4.0, 0.85), '#7A6CE0', 12, size=0.4, nhin=tuple(P), vol=0.0)
    AS.den(sc, 'dong-ho-hat', 'AREA', tuple(P + Vector((-0.03, 0, -0.06))), '#FFA640', 0.6, size=0.1, nhin=tuple(P + Vector((-0.05, 0, 0.1))), vol=0.0)
    AS.dof(cam, tuple(P), nhoe_px=16)
    day_may(cam, n, (0.05, -0.012, -0.008))
    return cam


def s05(sc, c):
    """STT 5 · HIGH góc cao nghiêng xuống giường: Lantern nằm thẳng, mặt đèn hướng trần, cột sáng đầy hắt vòng sáng lên gối; đồng hồ
    11:00 PM ở mép tủ đầu giường. Máy hạ chậm; thở ra chậm ở 'eight'."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    dong_ho('11:00', 'PM')
    an_chan_gap()
    dt_up(4.0)
    r = nam_giuong('buon')  # nét lặng, không cười
    chan_dap()
    den_dau.dat_muc(r, 'day', 1)
    NV.tho(r, 1, n, chu_ky=3.2, bien=1.3)
    e0, _ = tu_tu(c, 'eight')
    r.xoay('dau', 1, 0, 0, 0)
    r.xoay('dau', e0, -4, 0, 0)
    r.xoay('dau', e0 + 16, 3, 0, 0)
    r.xoay('dau', n, 2, 0, 0)
    NV.tu_chop(r, 1, n, seed=5)
    bpy.context.view_layer.update()
    # góc cao nghiêng ~31° khỏi phương thẳng đứng, từ phía chân giường bên phải: thấy mép nệm, ga, gối, chăn, tủ đầu giường
    tam = Vector((-0.52, 4.02, 0.62))
    cam = K.may_nhin(Vector((0.14, 3.02, 2.4)), tam, 24, ten='cam-S05')
    H = r.x['dau_bc'].matrix_world.translation
    AS.den(sc, 'den-dau-goi', 'POINT', tuple(H + Vector((0, 0.05, -0.12))), '#FFC890', 6.0, size=0.12, bong=False, vol=0.0)
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='#1A1430', do=0.004))
    trang(sc, 70)
    AS.dof(cam, tuple(H), nhoe_px=6)
    day_may(cam, n, (-0.04, 0.06, -0.1))
    return cam


def s06(sc, c):
    """STT 6 · WIDE phòng ngủ 1 AM: vạch tím trăng qua cửa, số hổ phách 1:00 AM; Lantern nằm mở mắt ở 'One', nhìn trần; áo vest
    vẫn treo nguyên chỗ; quạt trần quay. Đèn đầu 3/4. Máy đẩy chậm."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    dong_ho('1:00', 'AM')
    ao_khoac()
    an_chan_gap()
    dt_up(4.0)
    r = nam_giuong('buon')
    chan_dap()
    den_dau.dat_muc(r, 'ba_tu', 1)
    NV.tho(r, 1, n, chu_ky=3.8)
    o0, _ = tu_tu(c, 'One')
    r.chop = [(0, o0 + 3)]
    NV.tu_chop(r, o0 + 30, n, seed=6)
    r.xoay('dau', 1, 0, 0, 0)
    r.xoay('dau', o0 + 8, -3, 0, 6)
    r.xoay('dau', n, -4, 0, 9)
    tam = Vector((-0.72, 3.85, 0.78))
    vi = Vector((0.6, 2.88, 1.08))  # ngang tầm mắt (khác hẳn góc cao của S05)
    cam = K.may_nhin(vi, tam, 22, ten='cam-S06')
    dh = bpy.data.objects['dong-ho'].matrix_world.translation
    xoay_dong_ho(math.degrees(math.atan2(vi.y - dh.y, vi.x - dh.x)) - 180.0 + 8.0)
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='#221A44', do=0.006))
    trang(sc, 120, nhin=(-0.8, 3.6, 0.5))
    AS.dof(cam, tuple(r.x['dau_bc'].matrix_world.translation), nhoe_px=5)
    day_may(cam, n, (-0.12, 0.22, -0.05))
    return cam


def s07(sc, c):
    """STT 7 · CU góc thấp sát mặt gối: Lantern nằm nghiêng đầu ở 1/3 trái, nhìn chéo lên trần; tím trăng xiên từ phải, hổ phách
    đồng hồ hắt ngược. Đèn đầu chớp tắt một nhịp ở 'nineteen' rồi lên lại 3/4. Không HUD."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    dong_ho('1:00', 'AM')
    an_chan_gap()
    r = nam_giuong('buon')
    chan_dap()
    NV.tho(r, 1, n, chu_ky=3.8)
    m0, m1 = tu_tu(c, 'nineteen')
    for nac, f in (('ba_tu', 1), ('ba_tu', m0), ('dom', m0 + 3), ('dom', m0 + 7), ('ba_tu', m0 + 13), ('ba_tu', n)):
        den_dau.dat_muc(r, nac, f)
    r.xoay('dau', 1, -6, 0, 52)
    r.xoay('dau', n, -9, 0, 56)
    NV.tu_chop(r, m1 + 2, n, seed=7)
    bpy.context.view_layer.update()
    H = r.x['dau_bc'].matrix_world.translation
    cam = K.may_nhin(Vector((H.x + 0.72, H.y - 0.42, H.z + 0.08)), Vector((H.x + 0.22, H.y + 0.0, H.z + 0.12)), 35, ten='cam-S07')
    K.preset_rong(sc, 'dem-mot-den', cam, H, the_gioi_=dict(mau='#221A44', do=0.006))
    AS.den(sc, 'trang-xien', 'AREA', tuple(H + Vector((0.9, 0.6, 0.9))), '#6A66D0', 90, size=0.8, nhin=tuple(H), vol=0.0)
    AS.den(sc, 'dong-ho-nguoc', 'POINT', (0.0, 4.3, 0.58), '#FFA640', 6.0, size=0.04, vol=0.0)
    AS.dof(cam, tuple(H), nhoe_px=14)
    day_may(cam, n, (-0.03, 0.04, 0.015))
    return cam


SHOTS = {'S01': s01, 'S02': s02, 'S03': s03, 'S04': s04, 'S05': s05, 'S06': s06, 'S07': s07}

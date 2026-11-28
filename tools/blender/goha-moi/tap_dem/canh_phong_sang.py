"""Cảnh nhóm phong-sang của tập "Thức trắng đêm trước ngày lớn" (gọi qua canh.py / chay-canh.sh):
S10 (2:47 AM, OTS tin thoại) · S18 (6 AM, WIDE bình minh) · S21 (CU ô lịch lật TOMORROW -> TODAY) · S22 (7 AM, INSERT báo thức).

Dùng lại hàm dựng của khung.py (storyboard đã duyệt); đặt K.F = số khung của cảnh trước khi gọi để thở, ôm máy, đèn đầu kéo suốt
cảnh. Ảnh màn hình riêng do man_phong_sang.py tạo (tex/man-phong-sang-*.png). Thử máy: --may '<json>' (dạng theo từng cảnh, xem
đầu hàm). Mọi chuyển động khoá từng khung (LINEAR) theo hàm thời gian, mốc lấy từ c['tu'] (khung đầu/cuối mỗi chữ).
"""
import json
import math
import random

import bpy
from mathutils import Matrix, Vector

import khung as K
import den_dau
import anh_sang as AS
from the_gioi import loi
import nhan_vat as NV
from nhan_vat import dien as NVD

TEX = K.TEX
GOC_DH = 58.0  # độ: xoay đồng hồ báo thức quanh trục đứng để mặt số nhìn về chỗ Lantern ngồi ở mép giường (S18, S22)
DH_TAM = Vector((0.06, 4.3, 0.5375))
CHO_SANG = (-0.3, 3.9, 0.51)  # Lantern ngồi mép giường cạnh tủ đầu giường lúc sáng (S18, S22)


# ----------------------------------------------------------------------------- tiện ích chung
def em(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def tu(c, chu):
    """(khung đầu, khung cuối) cục bộ của chữ đầu tiên khớp `chu` (bỏ dấu câu, không phân biệt hoa thường)."""
    for w, a, b in c['tu']:
        if w.lower().strip('.,!?') == chu:
            return a, b
    raise KeyError(chu)


def dat_may(cam, vi, nhin, len_=Vector((0, 0, 1))):
    fw = (Vector(nhin) - Vector(vi)).normalized()
    z = -fw
    x = Vector(len_).cross(z).normalized()
    y = z.cross(x)
    cam.location = Vector(vi)
    cam.rotation_euler = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z))).to_euler('XYZ', cam.rotation_euler)


def khoa_may(cam, f, net=None):
    """Khoá vị trí, hướng, tiêu cự (và khoảng nét đến điểm `net`) ở khung Blender f, nội suy thẳng giữa các khoá từng khung."""
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.keyframe_insert('lens', frame=f)
    if net is not None:
        cam.data.dof.focus_object = None
        cam.data.dof.focus_distance = (Vector(net) - cam.location).length
        cam.data.dof.keyframe_insert('focus_distance', frame=f)


def chap_chon(rig, n, bien=0.08, buoc=3, seed=7, he_so=1.0):
    """Đèn đầu (đèn điểm trong quả đầu) chập chờn nhẹ suốt cảnh quanh mức đã đặt (dầu cháy, không đứng yên). he_so < 1: hạ
    đèn điểm (nó rọi lụa từ trong ra đều cả quả đầu, làm mất vạch mực khi nhìn gần; mực do mặt nạ phát sáng đọc rõ hơn)."""
    if rig.den is None:
        return
    R = random.Random(seed)
    d = rig.den.data
    sc = bpy.context.scene
    muc = []
    for f in range(1, n + 1, buoc):  # đọc mức đã khoá trước, rồi mới ghi khoá chập chờn
        sc.frame_set(f)
        muc.append((f, d.energy))
    v = 0.0
    for f, goc in muc:
        v = 0.6 * v + 0.4 * R.uniform(-1, 1)
        d.energy = goc * he_so * (1 + bien * v)
        d.keyframe_insert('energy', frame=f)


def chep_khoa(r, tu_=2, toi=1, them=()):
    """Khoá của rig ở khung `tu_` chép về khung `toi` (nv_cam_may_demo một tay đặt tư thế cuối ở khung 2; khung 1 là khung đầu
    tiên được render nên phải giống khung 2)."""
    from nhan_vat.rig import _fcurves
    for o in {v for v in r.x.values() if hasattr(v, 'animation_data')} | set(them):
        for fc in _fcurves(o):
            if any(abs(kp.co.x - tu_) < 0.5 for kp in fc.keyframe_points):
                fc.keyframe_points.insert(toi, fc.evaluate(tu_))


def gang_toi(r, dt, f, px, noi):
    """Ngón cái phải tới điểm px=(x, y) trên ảnh màn hình 540x1170, cách mặt kính `noi` m (lơ lửng, không bấm) ở khung f."""
    sc = bpy.context.scene
    sc.frame_set(f)
    bpy.context.view_layer.update()
    M = dt.matrix_world
    C = M.translation
    X = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    Z = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    x, z = (px[0] - 270) * 0.0001333, (585 - px[1]) * 0.0001316
    Pc = r.x['cai_P'].matrix_world.translation
    K._xoay_khop_toi(r, 'cai_P', f, C + X * x + Z * z - Y * noi - Pc)


def anh_chuoi(ten, n):
    """Thay ảnh màn hình điện thoại bằng chuỗi ảnh tex/man-<ten>-0001.png.. (đổi mỗi khung theo khung Blender 1..n)."""
    img = bpy.data.images.load(str(TEX / f'man-{ten}-0001.png'), check_existing=False)
    img.source = 'SEQUENCE'
    for m in bpy.data.materials:
        if m.name.startswith('dt-man-hinh') and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    nd.image = img
                    nd.extension = 'CLIP'
                    iu = nd.image_user
                    iu.frame_duration = n
                    iu.frame_start = 1
                    iu.frame_offset = 0
                    iu.use_auto_refresh = True
                    iu.use_cyclic = False


def dong_ho_goc(chu_so, them_am=True, goc_dh=None):
    """Gom đồng hồ báo thức (vỏ, số, đèn hắt) vào một trục ở tâm đáy, xoay GOC_DH để mặt số nhìn về mép giường; số `chu_so`
    và chữ AM nhỏ. Trả trục (để rung)."""
    K.dong_ho_chu(chu_so)
    goc = bpy.data.objects.new('dong-ho-truc', None)
    goc.location = DH_TAM - Vector((0, 0, 0.0375))
    loi.link(goc)
    bpy.context.view_layer.update()
    so_ = bpy.data.objects.get('dong-ho-so')
    if them_am and so_ is not None:
        am = bpy.data.objects.new('dong-ho-am-chu', bpy.data.curves.new('dong-ho-am-chu', 'FONT'))
        am.data.body = 'AM'
        am.data.font = so_.data.font
        am.data.size = so_.data.size * 0.36
        am.data.align_x = 'LEFT'
        am.data.extrude = so_.data.extrude
        am.data.materials.append(so_.data.materials[0])
        loi.link(am)
        am.parent = so_
        am.location = (so_.data.size * 1.25, -so_.data.size * 0.32, 0)
    for ten in ('dong-ho', 'dong-ho-so', 'dong-ho-am'):
        o = bpy.data.objects.get(ten)
        if o is not None:
            mw = o.matrix_world.copy()
            o.parent = goc
            o.matrix_world = mw
    goc.rotation_euler.z = math.radians(GOC_DH if goc_dh is None else goc_dh)
    bpy.context.view_layer.update()
    return goc


def mat_so_dong_ho():
    so_ = bpy.data.objects.get('dong-ho-so')
    m = so_.data.materials[0] if so_ else None
    return m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None


def phap_dh():
    """Pháp tuyến mặt số (hướng nhìn ra) sau khi xoay."""
    a = math.radians(GOC_DH)
    return Vector((-math.cos(a), -math.sin(a), 0.0))


def binh_minh(sc, cam, tam, f_n, manh=(0.75, 1.0), the_gioi_do=0.10, sang=1.0):
    """Ánh bình minh xám xanh: trời (thế giới) + đèn vùng ngoài cửa ban công rọi vào phòng, sáng dần suốt cảnh."""
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='#7484AA', do=the_gioi_do),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.82))
    l1 = AS.den(sc, 'binh-minh', 'AREA', (0.75, 5.75, 1.5), '#9AAAC8', 220 * sang, size=1.5, nhin=(-0.4, 3.6, 0.6))
    l2 = AS.den(sc, 'binh-minh-tran', 'AREA', (0.75, 5.4, 2.15), '#B8C4DC', 60 * sang, size=1.2, nhin=(0.2, 3.0, 2.6), vol=0.0)
    ds = [l1, l2]
    if sang > 1.0:  # ánh trời tràn qua cả ô cửa ban công (nguồn thấy được) lấp sáng phòng
        ds.append(AS.den(sc, 'binh-minh-cua', 'AREA', (0.75, 5.2, 1.15), '#A8B6D2', 90 * sang, size=1.4, nhin=(-0.6, 2.6, 0.9),
                         vol=0.0))
    for lo in ds:
        e0 = lo.data.energy
        for f in (1, f_n):
            lo.data.energy = e0 * (manh[0] if f == 1 else manh[1])
            lo.data.keyframe_insert('energy', frame=f)
    return l1


# ----------------------------------------------------------------------------- S10
def s10(sc, c):
    """STT 10 · 'Two forty-seven. Her voicemail is still there.' OTS vai trái như K2, 2:47 AM, suốt cảnh: màn hình tin thoại
    (2:47 AM, MOM, VOICEMAIL 0:09, chép lời 5 dòng) chiếm giữa khung, đầu đèn lồng là mảng nhoè tiền cảnh phải có ánh nửa dưới
    (nấc 1/2). Máy đẩy rất chậm vào màn hình; ngón cái phải nhích sát nút phát ở 'voicemail', lơ lửng, không bấm, lùi ở 'there';
    đầu cúi dần, thở, chớp mắt, đèn đầu chập chờn. --may '[[a,b,c,tc,nx,ny],[a,b,c,tc,nx,ny]]' (đầu, cuối cảnh; hệ màn hình)."""
    n = c['n']
    K.F = n
    K.phong_ngu('247am')
    r, dt = K.nv_cam_may_demo('nua', 'buon', 'phong-sang-tin-thoai', phat=0.65, cao=-0.04, xa=0.04, dau=(30, 0, 0),
                              mot_tay=True, nghieng_ve=(0.3, -0.5, 0.48), cai_dich={'P': (0.0296, -0.0072)})
    chep_khoa(r, them=(dt,))
    # ngón cái: nghỉ cạnh nút -> nhích tới sát nút (chữ 'voicemail') -> lùi (chữ 'there')
    fv, fth = tu(c, 'voicemail')[0], tu(c, 'there')[0]
    nghi, sat = (492, 640), (476, 580)  # dưới nút phát: không che 'VOICEMAIL 0:09'
    for f, px, noi in ((0, nghi, 0.02), (fv - 8, nghi, 0.02), (fv + 8, sat, 0.026), (fth - 4, sat, 0.026), (n, nghi, 0.02)):
        gang_toi(r, dt, f + 1, px, noi)
    # đầu cúi dần vào máy, nghiêng nhẹ khi đọc
    for f, cui, ng in ((2, 30, 0), (fv + 1, 34, -3), (n, 35, -4)):
        NV.quay_dau(r, f, ngang=0, cui=cui, nghieng=ng)
    NV.tu_chop(r, 1, n, seed=10, khoang=(1.6, 2.6))
    for f_ in (1, n):
        den_dau.dat_muc(r, 'nua', f_)
    chap_chon(r, n, seed=10)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    P, nor, doc = K.man_hinh_cua(dt)
    g = json.loads(K.arg('--may', '[[0.40, -0.50, 0.50, 86, -0.012, 0.012], [0.35, -0.46, 0.47, 98, -0.01, 0.0]]'))
    ngang = doc.cross(nor).normalized()
    up = Vector((0, 0, 1)).lerp(doc, 0.6).normalized()
    cam = K.may_nhin(P + nor * g[0][0], P, g[0][3], ten='cam-S10')
    for f in range(1, n + 1):
        t = em((f - 1) / (n - 1))
        a, b, cz, tc, nx, ny = (g[0][i] + (g[1][i] - g[0][i]) * t for i in range(6))
        dat_may(cam, P + nor * a + ngang * b + Vector((0, 0, cz)), P + ngang * nx + doc * ny, up)
        cam.data.lens = tc
        khoa_may(cam, f, net=P)
    K.preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#2A2050', do=0.006))
    AS.den(sc, 'trang-cua-so', 'AREA', (0.75, 5.6, 1.7), '#6A66D0', 90, size=1.4, nhin=(-0.9, 3.9, 0.6))
    AS.den(sc, 'goi-tim', 'POINT', tuple(P + nor * 0.1), '#E07CF0', 5.0, size=0.05, vol=0.0)
    sc.frame_set(1)
    AS.dof(cam, tuple(P), nhoe_px=20)
    khoa_may(cam, 1, net=P)
    return cam


# ----------------------------------------------------------------------------- S18
def chim(f0, f1, y=7.4, z0=2.3, x0=-1.6, x1=3.2, seed=1, co=0.12):
    """Một con chim nhỏ (bóng tối) bay ngang ngoài ban công từ x0 tới x1 trong [f0, f1], vỗ cánh."""
    m = loi.vl('#161820', 0.9, ten='chim')
    than = loi.cau(f'chim{seed}', co * 0.22, (x0, y, z0), m, ti_le=(1.8, 0.7, 0.6))
    canh = [(loi.hop(f'chim{seed}-canh{s}', (co * 0.35, co * 0.9, 0.006), (x0, y, z0), m, bo=0.002), s) for s in (-1, 1)]
    R = random.Random(seed)
    for f in range(max(1, f0 - 1), f1 + 2):
        t = (f - f0) / max(1, f1 - f0)
        p = Vector((x0 + (x1 - x0) * t, y, z0 + 0.25 * t + 0.03 * math.sin(f * 0.9 + R.random())))
        than.location = p
        than.keyframe_insert('location', frame=f)
        vo = math.radians(35 * math.sin(f * 1.4))  # vỗ cánh: hai cánh xoay quanh trục bay (X)
        for o, s in canh:
            o.location = p + Vector((0, s * co * 0.5 * math.cos(vo), co * 0.5 * math.sin(vo)))
            o.rotation_euler = (s * vo, 0, 0)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
    return than


def troi_sang(n):
    """Nền trời bình minh sau dãy nhà đối diện (tấm phát sáng xa, xám xanh, ửng nhẹ ở chân trời), sáng dần suốt cảnh."""
    m = bpy.data.materials.new('troi-binh-minh')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for nd in list(N):
        if nd.type != 'OUTPUT_MATERIAL':
            N.remove(nd)
    tc, sp, ramp, em_ = (N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB'),
                         N.new('ShaderNodeEmission'))
    L.new(tc.outputs['Generated'], sp.inputs[0])
    L.new(sp.outputs['Y'], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = AS.hexrgb('#C8B8C4')
    ramp.color_ramp.elements[1].color = AS.hexrgb('#7A8CB4')
    L.new(ramp.outputs[0], em_.inputs['Color'])
    L.new(em_.outputs[0], N['Material Output'].inputs['Surface'])
    for f, v in ((1, 1.1), (n, 1.6)):
        em_.inputs['Strength'].default_value = v
        em_.inputs['Strength'].keyframe_insert('default_value', frame=f)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.8, 16.0, 4.0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object
    o.name = 'troi'
    o.scale = (40, 14, 1)
    o.data.materials.append(m)
    o.visible_shadow = False
    # dãy nhà đối diện che hết trời khi nhìn qua cửa ban công: mặt nhà nhận ánh trời sớm, xám xanh nhạt dần sáng
    nha = bpy.data.materials.get('nha-toi')
    p_ = nha.node_tree.nodes.get('Principled BSDF') if nha and nha.use_nodes else None
    if p_ is not None:
        p_.inputs['Base Color'].default_value = AS.hexrgb('#4A5672')
        p_.inputs['Emission Color'].default_value = AS.hexrgb('#8090B4')
        for f, v in ((1, 0.45), (n, 0.8)):
            p_.inputs['Emission Strength'].default_value = v
            p_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    return o


def rem_mong(n):
    """Rèm voan mỏng che nửa phải ô cửa ban công, gợn sóng nhẹ theo gió sớm (sóng chạy theo thời gian)."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(1.08, 5.02, 1.12))
    o = bpy.context.active_object
    o.name = 'rem-voan'
    o.scale = (0.72, 2.12, 1)
    o.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    sd = o.modifiers.new('chia', 'SUBSURF')
    sd.subdivision_type = 'SIMPLE'
    sd.levels = sd.render_levels = 5
    w = o.modifiers.new('song', 'WAVE')
    w.use_normal = True
    w.use_y = False
    w.height, w.width, w.speed, w.narrowness = 0.018, 0.22, 0.012, 1.0
    w.start_position_x = -0.5
    m = loi.vl('#C8D2E8', 0.8, phat='#B8C6E4', cuong_do=0.9, alpha=0.4, ten='voan')  # voan sáng lên vì trời sau lưng
    o.data.materials.append(m)
    return o


def s18(sc, c):
    """STT 18 · 'Six AM. Twenty-four hours awake.' WIDE phòng ngủ về phía cửa ban công: bình minh xám xanh đầu tiên qua
    rèm voan (sóng nhẹ), chim bay ngang ngoài ban công ở 'Six AM'; Lantern ngồi mép giường cạnh tủ đầu giường, vai sụp, đèn
    đầu chỉ còn đốm ở cổ; quay đầu chậm ra cửa sổ ở 'Twenty-four'; đồng hồ 6:00 AM hổ phách nhìn về phía nó; trời sáng dần,
    máy trôi ngang chậm. --may '[[vi0],[vi1],[nhin],tc]'."""
    n = c['n']
    K.F = n
    K.phong_ngu('binh-minh')
    g = json.loads(K.arg('--may', '[[0.75, 1.3, 1.85], [0.64, 1.42, 1.82], [-0.1, 4.3, 0.85], 26]'))
    # đồng hồ đổi chỗ với cốc nước sang góc phải mặt tủ (ở góc trái nó nằm ngay sau giày Lantern), to 1,5 lần, mặt số quay
    # về máy: đọc được 6:00 AM trong khung rộng
    dh = DH_TAM + Vector((0.28, 0.0, 0.0))
    huong = Vector(g[0]) - dh
    truc = dong_ho_goc('6:00', goc_dh=math.degrees(math.atan2(-huong.y, -huong.x)))
    truc.location = dh - Vector((0, 0, 0.0375))
    truc.scale = (1.5, 1.5, 1.5)
    ly = bpy.data.objects.get('ly-nuoc')
    if ly is not None:
        ly.location.x = 0.08
    nhan = mat_so_dong_ho()
    if nhan is not None:
        nhan.inputs['Emission Strength'].default_value = 22.0
    vi = CHO_SANG
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=vi, xoay_z=90)
    ngoi = dict(ngoi=True, T=(16, -6, 0, 26, 0), P=(16, -6, 0, 26, 0), than=(14, 0, 0), dau=(10, 0, 0))
    NV.dat_tu_the(r, ngoi, 1, dai=0)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False, dau=False)
    NV.tho(r, 1, n, chu_ky=3.6)
    NV.tu_chop(r, 1, n, seed=18)
    f24 = tu(c, 'twenty-four')[0]
    # quay đầu ra cửa sổ (bên trái nó) chậm từ 'Twenty-four', vai sụp thêm ở 'awake'
    NV.quay_dau(r, 2, ngang=-6, cui=10)
    NV.quay_dau(r, f24 - 6, ngang=-6, cui=10)
    NV.quay_dau(r, min(n, f24 + 30), ngang=34, cui=2, nghieng=4)
    NV.quay_dau(r, n, ngang=38, cui=4, nghieng=5)
    den_dau.dat_muc(r, 'dom', 1)
    chap_chon(r, n, bien=0.12, seed=18)
    fs = tu(c, 'six')[0]
    chim(max(1, fs - 2), fs + 40, y=6.9, z0=1.22, seed=1, co=0.34)
    chim(fs + 8, fs + 52, y=7.6, z0=1.3, seed=2, co=0.28)
    troi_sang(n)
    rem_mong(n)
    cam = K.may_nhin(Vector(g[0]), Vector(g[2]), g[3], ten='cam-S18')
    for f in range(1, n + 1):
        t = em((f - 1) / (n - 1))
        dat_may(cam, Vector(g[0]).lerp(Vector(g[1]), t), Vector(g[2]))
        khoa_may(cam, f)
    H = K.dau_cua(r)
    binh_minh(sc, cam, H, n, the_gioi_do=0.2, sang=2.2)
    AS.dof(cam, tuple(H - Vector((0, 0, 0.3))), nhoe_px=6)
    return cam


# ----------------------------------------------------------------------------- S21
def s21(sc, c):
    """STT 21 · 'You said tomorrow. Now it's today.' CU chéo vào màn hình khoá (khuôn K5): ô lịch TOMORROW lật kiểu bảng lật
    thành TODAY đúng đầu chữ 'today' (chuỗi ảnh man-phong-sang-lich-NNNN); phản chiếu mờ đầu đèn lồng (đốm ở cổ yếu) dưới
    ô lịch; ánh bình minh xám xanh từ cửa sổ trái; máy đẩy rất chậm, hai găng thở theo. --may '[[a,b,c,tc],[a,b,c,tc]]'."""
    n = c['n']
    K.F = n
    K.phong_ngu('binh-minh')
    r, dt = K.nv_cam_may_demo('dom', 'buon', 'phong-sang-lich-0001', phat=0.45, bong=True, dau=(22, 0, 0), dt_den=10.0,
                              cai_dich={'P': (-0.03, -0.06), 'T': (0.03, -0.06)})
    anh_chuoi('phong-sang-lich', n)
    K.an_than_pov(r)
    den_dau.dat_muc(r, 'dom', 1)
    chap_chon(r, n, bien=0.15, seed=21)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    P, nor, doc = K.man_hinh_cua(dt)
    g = json.loads(K.arg('--may', '[[0.31, 0.06, 0.19, 63], [0.27, 0.05, 0.17, 66]]'))
    cam, _ = K.may_theo_man(P, nor, doc, *g[0][:4], 'cam-S21')
    ngang = doc.cross(nor).normalized()
    up = Vector((0, 0, 1)).lerp(doc, 0.6).normalized()
    for f in range(1, n + 1):
        t = em((f - 1) / (n - 1))
        a, b, cz, tc = (g[0][i] + (g[1][i] - g[0][i]) * t for i in range(4))
        dat_may(cam, P + nor * a + ngang * b + Vector((0, 0, cz)), P, up)
        cam.data.lens = tc
        khoa_may(cam, f, net=P)
    K.preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#6E7EA4', do=0.12),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.82))
    AS.den(sc, 'binh-minh', 'AREA', (-0.3, 5.15, 1.5), '#9AAAC8', 160, size=1.4, nhin=tuple(P))
    AS.den(sc, 'binh-minh-kinh', 'AREA', tuple(P + Vector((0.25, 0.55, 0.45))), '#A8B8D8', 25, size=0.6, nhin=tuple(P), vol=0.0)
    sc.frame_set(1)
    AS.dof(cam, tuple(P), nhoe_px=22)
    khoa_may(cam, 1, net=P)
    return cam


# ----------------------------------------------------------------------------- S22
def s22(sc, c):
    """STT 22 · 'The alarm rings. You were already up.' INSERT đồng hồ báo thức 7:00 AM rung lắc, số hổ phách nhấp nháy
    chọi ánh bình minh xám xanh; găng tím trái với vào (từ 'rings') đập tắt ở 'You' -> hết rung, số đứng yên; nắp đèn lồng
    lộ ở mép trên khung; đèn đầu lõi xám, chớp một tàn lửa yếu ở 'up'. --may '[[vi0],[vi1],[nhin],tc]'."""
    n = c['n']
    K.F = n
    K.phong_ngu('binh-minh')
    g = json.loads(K.arg('--may', 'null') or 'null')
    if not g:  # trước tủ đầu giường, chếch phải, thấp: đồng hồ to bên phải khung, Lantern ngồi mép giường bên trái (gối, tay),
        # nghiêng người với tay trái tới đỉnh đồng hồ, đầu (lõi xám) nhoè ló ở mép trên-trái; mặt số quay về máy
        g = [[0.5, 4.0, 1.02], [0.48, 4.03, 1.0], [0.0, 4.3, 0.55], 34]
    huong = Vector(g[0]) - DH_TAM
    goc_dh = math.degrees(math.atan2(-huong.y, -huong.x))
    goc = dong_ho_goc('7:00', goc_dh=goc_dh)
    nhan = mat_so_dong_ho()
    vi = (-0.2, 4.0, 0.51)  # sát tủ hơn S18 một chút để tay với tới đồng hồ
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=vi, xoay_z=90)
    nghi = dict(ngoi=True, T=(16, -6, 0, 26, 0), P=(16, -6, 0, 26, 0), than=(12, 0, 0), dau=(16, 0, 10))
    NV.dat_tu_the(r, nghi, 1, dai=0)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False, dau=False)
    NV.tho(r, 1, n, chu_ky=3.4)
    NV.tu_chop(r, 1, n, seed=22)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    # IK: lòng găng trái tới đỉnh đồng hồ (toạ độ trục 'than' lúc với người tới)
    f_cham = tu(c, 'you')[0]
    f_voi = max(6, f_cham - 18)
    dinh = DH_TAM + Vector((0, 0, 0.075))
    than_voi = (30, 0, 24)
    NV.dat_tu_the(r, dict(nghi, than=than_voi, dau=(22, 0, 8)), 1, dai=0)
    bpy.context.view_layer.update()
    dich = r.x['than'].matrix_world.inverted() @ dinh
    a = NVD._ik_tay(r, 'T', dich, dau=(40, -10, 0, 40, -20))
    NV.dat_tu_the(r, nghi, 1, dai=0)
    voi = dict(nghi, T=a, than=than_voi, dau=(22, 0, 8))
    NV.dat_tu_the(r, nghi, f_voi - 1, dai=0)
    NV.dat_tu_the(r, voi, f_voi, dai=f_cham - f_voi, da=0.0, vuot=0.0)
    NV.dat_tu_the(r, voi, f_cham + 10, dai=0)
    NV.dat_tu_the(r, dict(nghi, T=(30, -8, 0, 50, -10), than=(16, 0, 6), dau=(20, 0, 4)), f_cham + 11, dai=26, vuot=0.0)
    # rung + số nhấp nháy tới lúc găng chạm
    R = random.Random(22)
    for f in range(1, n + 1):
        reo = f < f_cham + 1
        # rung đều kiểu chuông báo: đổi chiều mỗi khung, biên ~1 mm (2–3 px ở 1920), lắc nhẹ quanh trục đứng
        dau = 1 if f % 2 else -1
        k = dau * (0.8 + 0.4 * R.random()) if reo else 0.0
        goc.location = DH_TAM - Vector((0, 0, 0.0375)) + Vector((0.0011 * k, 0.0006 * k * R.uniform(-1, 1), 0.0004 * abs(k)))
        goc.rotation_euler = (0.0, math.radians(0.35 * k), math.radians(goc_dh + 0.6 * k))
        goc.keyframe_insert('location', frame=f)
        goc.keyframe_insert('rotation_euler', frame=f)
        if nhan is not None:
            nhan.inputs['Emission Strength'].default_value = (14.0 if (f // 8) % 2 == 0 else 3.0) if reo else 14.0
            nhan.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    # đèn đầu lõi xám; chớp một tàn lửa yếu ở chữ 'up'
    fu = tu(c, 'up')[0]
    for f, nac in ((1, 'xam'), (fu - 4, 'xam'), (fu + 2, 'dom'), (fu + 12, 'xam'), (n, 'xam')):
        den_dau.dat_muc(r, nac, f)
    if r.den is not None:
        d = r.den.data
        sc.frame_set(fu + 2)
        d.energy *= 0.45
        d.keyframe_insert('energy', frame=fu + 2)
    cam = K.may_nhin(Vector(g[0]), Vector(g[2]), g[3], ten='cam-S22')
    for f in range(1, n + 1):
        t = em((f - 1) / (n - 1))
        dat_may(cam, Vector(g[0]).lerp(Vector(g[1]), t), Vector(g[2]))
        khoa_may(cam, f, net=DH_TAM)
    # 7 AM: ánh xám xanh từ cửa ban công như S18, S21; tắt đèn hắt ấm quanh đồng hồ (chỉ còn số hổ phách tự sáng)
    binh_minh(sc, cam, DH_TAM, n, manh=(0.9, 1.0), the_gioi_do=0.2, sang=2.2)
    am = bpy.data.objects.get('dong-ho-am')
    if am is not None:
        am.data.energy = 0.0
    sc.frame_set(1)
    AS.dof(cam, tuple(DH_TAM), nhoe_px=18)
    khoa_may(cam, 1, net=DH_TAM)
    return cam


SHOTS = {'S10': s10, 'S18': s18, 'S21': s21, 'S22': s22}

"""Cảnh phòng họp 8 AM (S23–S27) của tập "Thức trắng đêm trước ngày lớn" (gọi qua canh.py).

Nền: storyboard K6 (khung.k6, phong_hop.py). Mọi cảnh dựng chung một phòng (`dung`): Lantern lõi xám ở đầu bàn xa, người phụ
thở / chớp / quay đầu (phong_hop.song), điện thoại ngửa trên bàn trước mặt Lantern. Điện thoại theo KHUNG TOÀN CỤC
(g = c['f0'] + khung cục bộ) nên nhịp rung, màn hình, ánh tím liền mạch qua S25 → S26 → S27:
    trước G_RUNG: màn hình chờ tím mờ, ánh tím nhỏ (S23 "chỉ thêm ánh tím nhỏ từ điện thoại")
    từ G_RUNG (khung đầu S25): màn hình MOM, rung theo nhịp âm thanh (0,55 s bật / 0,2 s tắt / 0,55 s bật, chu kỳ 1,6 s),
    máy bò xoay dần trên mặt gỗ, ánh tím đập theo nhịp.
Ảnh màn hình: man_hop.py (man-hop-mom.png, man-hop-cho.png).
"""
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

import anh_sang as AS
import nhan_vat as NV
from nhan_vat import khoi as KH
import den_dau
import khung as K
import phong_hop
from the_gioi import loi

TAP = Path(K.GOC) / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
LANTERN = K.LANTERN_HOP          # (0, 5, 0.47): ghế đầu bàn xa, nhìn −Y về phía bàn
XY_DT = (0.26, 4.50)             # điện thoại ngửa trước mặt Lantern, gần găng trái hơn K6 (để găng vào mép khung INSERT)
NHIN_VE = (LANTERN[0], LANTERN[1], 1.25)


def _nhip():
    return {x['id']: x for x in json.loads((TAP / 'nhip.json').read_text(encoding='utf-8'))['canh']}


NHIP = _nhip()
G_RUNG = NHIP['S25']['f0']        # nhịp rung trong âm thanh bắt đầu từ khung đầu S25
CHU_KY = 48                       # 1,6 s: bật 0,55 s (17 khung) · tắt 0,2 s (6) · bật 0,55 s (17) · nghỉ (8)
BAT = ((0, 16), (23, 39))


# ----------------------------------------------------------------------------- thời gian điện thoại (khung toàn cục)
def _pha(g):
    return (g - G_RUNG) % CHU_KY


def rung(g):
    """1 khi máy đang rung ở khung toàn cục g (khớp nhịp rung của âm thanh), 0 khi nghỉ hoặc chưa gọi."""
    return 1.0 if g >= G_RUNG and any(a <= _pha(g) <= b for a, b in BAT) else 0.0


def rung_mem(g):
    """Đường bao mềm của nhịp rung: lên 2 khung, xuống 3 khung, để ánh tím đập rõ mà không giật."""
    if g < G_RUNG:
        return 0.0
    p = _pha(g)
    v = 0.0
    for a, b in BAT:
        if a <= p <= b:
            v = max(v, min(1.0, (p - a + 1) / 2.0))
        elif b < p <= b + 3:
            v = max(v, 1.0 - (p - b) / 3.0)
    return v


def da_rung(g):
    """Số khung đã rung tính tới g: máy bò và xoay dần theo số này (vật trên gỗ trôi khi rung)."""
    if g < G_RUNG:
        return 0
    q, p = divmod(g - G_RUNG, CHU_KY)
    return q * sum(b - a + 1 for a, b in BAT) + sum(max(0, min(p, b) - a + 1) for a, b in BAT)


def bat_man(g):
    """Màn hình chờ → MOM ngay khung đầu S25 (máy rung đúng lúc đổ chuông)."""
    return 1.0 if g >= G_RUNG else 0.0


# ----------------------------------------------------------------------------- điện thoại trên bàn
def _mat_man():
    """Mặt kính: Mix Shader giữa màn hình chờ và màn hình MOM (hệ số khoá theo khung), cường độ phát khoá theo khung."""
    m = bpy.data.materials.new('hop-man-hinh')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    tc = N.new('ShaderNodeTexCoord')
    sx = N.new('ShaderNodeSeparateXYZ')
    cb = N.new('ShaderNodeCombineXYZ')
    L.new(tc.outputs['Generated'], sx.inputs[0])
    L.new(sx.outputs['X'], cb.inputs['X'])
    L.new(sx.outputs['Z'], cb.inputs['Y'])
    phat = []
    for ten in ('hop-cho', 'hop-mom'):
        t = N.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(str(TAP / 'tex' / f'man-{ten}.png'), check_existing=True)
        t.extension = 'CLIP'
        L.new(cb.outputs[0], t.inputs['Vector'])
        e = N.new('ShaderNodeEmission')
        e.name = f'phat-{ten}'
        L.new(t.outputs['Color'], e.inputs['Color'])
        phat.append(e)
    mx = N.new('ShaderNodeMixShader')
    mx.name = 'tron-man'
    L.new(phat[0].outputs[0], mx.inputs[1])
    L.new(phat[1].outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def dien_thoai(ban_z):
    vo = KH.vuong_bo('hop-dt', (0.04, 0.0065, 0.082), KH.mat_mo('dt-vo', '#26222E', nham=0.45, cel=False), n=5)
    mh = KH.vuong_bo('hop-dt-mh', (0.036, 0.002, 0.077), _mat_man(), n=6)
    mh.parent = vo
    mh.location = (0, -0.0065, 0)
    vo.location = (XY_DT[0], XY_DT[1], ban_z + 0.007)
    vo.rotation_euler = (math.radians(-90), 0, math.radians(172))  # nằm ngửa, chữ MOM đọc xuôi từ phía Lantern
    K.lam_dep_dt(vo)
    sc = bpy.context.scene
    d1 = AS.den(sc, 'dt-tim', 'POINT', (XY_DT[0], XY_DT[1], ban_z + 0.08), '#A060FF', 3.0, size=0.04, vol=0.0)
    d2 = AS.den(sc, 'dt-tim-hat', 'AREA', (XY_DT[0], XY_DT[1], ban_z + 0.03), '#9A5CFF', 2.0, size=0.12,
                nhin=(XY_DT[0], XY_DT[1], 2.0), bong=False, vol=0.0)
    return vo, mh, (d1, d2)


def dong_dien_thoai(vo, mh, dens, g0, so_khung, ban_z):
    """Khoá từng khung: rung (lắc mm, xoay vài phần độ), bò xoay dần, màn hình chờ → MOM, ánh tím đập theo nhịp."""
    N = mh.data.materials[0].node_tree.nodes
    x0, y0 = XY_DT
    for f in range(so_khung + 1):
        g, fb = g0 + f, f + 1
        r, rm, n = rung(g), rung_mem(g), da_rung(g)
        vo.location = (x0 + 0.00007 * n + r * 0.0016 * math.sin(g * 2.7),
                       y0 - 0.00003 * n + r * 0.0013 * math.sin(g * 3.9 + 1.0), ban_z + 0.007 + r * 0.0006 * abs(math.sin(g * 5.1)))
        vo.rotation_euler = (math.radians(-90), r * math.radians(0.5) * math.sin(g * 4.3),
                             math.radians(172) + 0.0007 * n + r * math.radians(1.1) * math.sin(g * 3.3))
        vo.keyframe_insert('location', frame=fb)
        vo.keyframe_insert('rotation_euler', frame=fb)
        b = bat_man(g)
        N['tron-man'].inputs[0].default_value = b
        N['tron-man'].inputs[0].keyframe_insert('default_value', frame=fb)
        N['phat-hop-cho'].inputs['Strength'].default_value = 0.9
        N['phat-hop-mom'].inputs['Strength'].default_value = 2.0 * (0.82 + 0.18 * rm)
        N['phat-hop-mom'].inputs['Strength'].keyframe_insert('default_value', frame=fb)
        dens[0].data.energy = 6.0 + b * (8.0 + 6.0 * rm)
        dens[1].data.energy = 2.0 + b * (6.0 + 5.0 * rm)
        for d in dens:
            d.location = (vo.location.x, vo.location.y, d.location.z)
            d.keyframe_insert('location', frame=fb)
            d.data.keyframe_insert('energy', frame=fb)


# ----------------------------------------------------------------------------- dựng chung
def huong_mac_dinh(i):
    """S23–S25: đầu người phụ hướng về người nói ở đầu bàn gần (số 4), cúi xem giấy; người số 4 nhìn cả bàn."""
    lech = {0: (14, -38), 1: (10, -30), 2: (14, 40), 3: (8, 32), 4: (6, 0)}[i]
    return lambda f: (lech[0], lech[1], 0.0)


XAM_SAM = {'muc-du': 0.02, 'muc-mat': 0.07, 'muc-toi': 0.45}


def xam_sam(r, f):
    """Lõi xám đọc được ở phòng họp: nấc 'xam' của den_dau còn ánh dư xám khá sáng (lụa trắng nhợt dưới LED). Trong cảnh của
    nhóm này hạ ánh dư, ánh vùng mặt và làm lụa sậm hẳn (khoá ở khung f, không sửa den_dau.py), để ánh tím của máy rung là ánh
    chính trên mặt kính."""
    for m in r.mat_mat:
        if 'den' not in m.node_tree.nodes:
            continue
        t = den_dau._mat_na(m)
        for ten, v in XAM_SAM.items():
            t[ten].outputs[0].default_value = v
            t[ten].outputs[0].keyframe_insert('default_value', frame=f)


def tim_dap(r, g0, so_khung):
    """Ánh tím của máy rung hắt lên lụa theo nhịp rung (khung toàn cục): khoá từng khung màu ánh dư sang tím và độ sáng ánh
    dư, vùng mặt theo rung_mem. Lụa đổ bóng kiểu cel nên đèn tím ngoài gần như không đổi độ sáng mặt; đặt thẳng vào nút phát
    sáng của lụa (như den_dau.dat_muc) thì nhịp đọc được."""
    from nhan_vat.khoi import rgb
    xam, tim = rgb('#8E9098'), rgb('#8A3CFF')
    for m in r.mat_mat:
        N = m.node_tree.nodes
        if 'den' not in N:
            continue
        t = den_dau._mat_na(m)
        for f in range(so_khung + 1):
            v = rung_mem(g0 + f)
            N['tint'].outputs[0].default_value = tuple(xam[i] * (1 - v) + tim[i] * v for i in range(3)) + (1.0,)
            N['tint'].outputs[0].keyframe_insert('default_value', frame=f + 1)
            for ten, a, b in (('muc-du', 0.02, 0.12), ('muc-mat', 0.07, 0.32)):
                t[ten].outputs[0].default_value = a + (b - a) * v
                t[ten].outputs[0].keyframe_insert('default_value', frame=f + 1)


TAY = (48, -10, 0, 70, -30)      # tay đặt trên mép bàn (như K6)


def dung(sc, c, huong=None, noi=None, bc='so'):
    """Dựng phòng họp + Lantern lõi xám + điện thoại, chuyển động suốt cảnh. huong(i) -> hàm(f) -> (cúi, ngang, mày)
    cho từng người phụ; noi = {i: hàm miệng}. Trả (rig, kq phòng, điện thoại)."""
    n = c['n']
    K.F = n
    kq = phong_hop.dung(nhin_ve=NHIN_VE)
    huong = huong or huong_mac_dinh
    for i, ng in enumerate(kq['nguoi']):
        phong_hop.song(ng, i, c['f0'], n, huong(i), (noi or {}).get(i))
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=LANTERN, xoay_z=0)
    NV.dat_tu_the(r, tu_the(), 1, dai=0)
    NV.dat_bieu_cam(r, bc, 1, chop=False, dau=False)
    NV.tho(r, 1, n + 4, chu_ky=3.6, pha=c['f0'] / 30.0)
    NV.tu_chop(r, 1, n, seed=c['stt'], khoang=(1.6, 3.2))
    for f in (1, n):
        den_dau.dat_muc(r, 'xam', f)
        xam_sam(r, f)
    vo, mh, dens = dien_thoai(kq['ban_z'])
    dong_dien_thoai(vo, mh, dens, c['f0'], n, kq['ban_z'])
    return r, kq, vo


def tu_the(T=TAY, dau=(14, 0, 0)):
    return dict(ngoi=True, T=T, P=TAY, than=(6, 0, 0), dau=dau)


def day_may(cam, n, dich):
    """Máy trôi chậm suốt cảnh tới vị trí + dich (m), nội suy mượt (như canh_phong_dem.day_may)."""
    p0 = cam.location.copy()
    cam.keyframe_insert('location', frame=1)
    cam.location = p0 + Vector(dich)
    cam.keyframe_insert('location', frame=n)
    cam.location = p0
    for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else ()):
        for kp in fc.keyframe_points:
            kp.interpolation = 'SINE'
            kp.easing = 'EASE_IN_OUT'


def hau_ky(sc, cam, tam=(0, 3.0, 1.0)):
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='#C8D2E6', do=0.05),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.8, vignette=0.35))


def an(*ten):
    """Ẩn khỏi render các vật bày trên bàn (cảnh cận: sổ đen cạnh găng nhìn như điện thoại thứ hai, chai nước sát máy loá)."""
    for t in ten:
        o = bpy.data.objects.get(t)
        if o is not None:
            o.hide_render = True


def mo_mat_ban():
    """Cảnh cận: mặt gỗ bớt lớp phủ bóng (lớp phủ phản chiếu tấm LED trần làm cả mặt bàn trắng loá, mất vân gỗ)."""
    m = bpy.data.materials.get('hop-mat-ban')
    p = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
    if p is not None:
        p.inputs['Coat Weight'].default_value = 0.05
        p.inputs['Roughness'].default_value = 0.55


def tu(c, chu):
    """Khung cục bộ đầu của chữ `chu` trong lời cảnh (khớp động tác vào chữ)."""
    return next(t[1] for t in c['tu'] if t[0].strip('.,').lower() == chu.lower())


# ----------------------------------------------------------------------------- năm cảnh
def s23(sc, c):
    """STT 23 · 'Eight AM. Focus gets harder.' WIDE từ đầu bàn gần, cao: bàn dài, ánh LED trắng lạnh, 5 người que, Lantern cuối
    bàn lõi xám, đốm tím nhỏ từ điện thoại. Người số 4 (đầu gần) đang nói; đầu Lantern gục dần trên chữ 'harder' rồi giật lên.
    Máy đặt nửa bàn phía trái, cao hơn đầu người ngồi: Lantern gần hơn, hai tấm LED trần (nguồn sáng) nằm trong mép trên khung."""
    n = c['n']
    r, kq, vo = dung(sc, c, noi={4: phong_hop.noi_sin(0, n, toc=6.0, bien=0.3)})
    h = tu(c, 'harder')
    for f, cui in ((1, 14), (h - 8, 15), (h + 8, 34), (h + 12, 10), (n, 13)):
        NV.quay_dau(r, f, cui=cui)
    cam = K.may_nhin(Vector((-1.50, 1.00, 1.92)), Vector((0.0, 4.8, 1.05)), 22, ten='cam-S23')
    day_may(cam, n, (0.10, 0.25, 0.0))
    hau_ky(sc, cam)
    sc.view_settings.exposure = 0.35
    AS.dof(cam, (0.0, 4.8, 1.2), nhoe_px=6)
    return cam


def s24(sc, c):
    """STT 24 · 'So does reading faces.' CU mặt người que bên phải bàn (nhìn từ cạnh đầu Lantern, nắp đèn lồng nhoè ở tiền
    cảnh, tối và nhoè); nét trôi từ mặt người sang bảng trắng cuối phòng từ chữ 'reading' tới hết 'faces': mặt nhoè dần,
    bảng trắng nét ở cuối cảnh."""
    n = c['n']

    def huong(i):
        lech = {0: (10, -20), 1: (6, -8), 2: (8, 14), 3: (4, 6), 4: (6, 0)}[i]
        return lambda f: (lech[0], lech[1], 4.0 if i in (1, 3) else 0.0)
    r, kq, vo = dung(sc, c, huong=huong, noi={3: phong_hop.noi_sin(0, n, toc=5.5, bien=0.32)})
    for f, ng in ((1, 0), (n, 4)):
        NV.quay_dau(r, f, cui=14, ngang=ng, nghieng=-9)
    # máy dời sang trái-lên so với đầu Lantern (thị sai gần): nắp chỉ còn một mảng nhỏ ở góc dưới-phải, mặt người xa gần như
    # giữ chỗ; tấm che trên đầu (không hiện trước máy) chặn ánh LED trần nên nắp và lụa tiền cảnh thành bóng tối viền ngọc
    dv = Vector(json.loads(K.arg('--may24', '[0.09, 0.06, 0.07]')))
    cam = K.may_nhin(Vector((-0.21, 5.23, 1.66)) + dv, Vector((0.80, 3.62, 1.12)), 42, ten='cam-S24')
    day_may(cam, n, (0.02, -0.06, 0.0))
    hau_ky(sc, cam)
    K.nhan_den('hop-led-den2', 0.25)  # tấm LED ngay trên đầu Lantern: hạ để nắp tiền cảnh tối, không giành mắt
    bpy.context.view_layer.update()
    che = loi.hop('s24-che-nap', (0.7, 0.7, 0.01), tuple(K.dau_cua(r) + Vector((0, 0, 0.55))),
                  loi.vl('#05060A', 1.0, ten='s24-che'))
    che.visible_camera = False
    che.visible_glossy = False
    mat = kq['nguoi'][3]['dau'].matrix_world.translation
    AS.dof(cam, tuple(mat), nhoe_px=36)
    d_mat = (Vector(mat) - cam.location).length
    d_xa = (Vector((1.2, phong_hop.W0 + 0.02, 1.45)) - cam.location).length  # nét dừng hẳn ở bảng trắng có nét biểu đồ
    cd = cam.data.dof
    a, b = tu(c, 'reading'), min(n - 4, tu(c, 'faces') + 14)
    for f in range(1, n + 1):
        t = max(0.0, min(1.0, (f - 1 - a) / (b - a)))
        cd.focus_distance = d_mat + (d_xa - d_mat) * t * t * (3 - 2 * t)
        cd.keyframe_insert('focus_distance', frame=f)
    return cam


def s25(sc, c):
    """STT 25 · 'Your phone buzzes on the table. Mom.' INSERT điện thoại ngửa trên mặt gỗ: màn hình chờ bật MOM ngay trước
    'buzzes', rung từng nhịp, máy bò xoay dần; ánh tím là ánh duy nhất không trắng lạnh. Găng tím ở mép trái khung, trên chữ
    'Mom' găng nhích về phía máy rồi khựng lại."""
    n = c['n']
    r, kq, vo = dung(sc, c)
    m = tu(c, 'mom')
    NV.dat_tu_the(r, tu_the(), m - 6, dai=0)
    NV.dat_tu_the(r, tu_the(T=(62, -8, 0, 45, -20)), m - 5, dai=12, da=0.0, vuot=0.1)
    cam = K.may_nhin(Vector((0.40, 4.88, 1.00)), Vector((0.205, 4.52, 0.75)), 38, ten='cam-S25')
    day_may(cam, n, (-0.015, -0.03, -0.025))
    an('hop-so', 'hop-but', 'hop-chai2', 'hop-chai-nap2')
    mo_mat_ban()
    hau_ky(sc, cam, tam=XY_DT + (0.75,))
    sc.view_settings.exposure = -0.9
    AS.dof(cam, (XY_DT[0], XY_DT[1], 0.75), nhoe_px=12)
    return cam


def s26(sc, c):
    """STT 26 · 'You had all night to worry.' OTS qua vai Lantern như K6: tiền cảnh đầu Lantern lõi xám chiếm 1/3, người phụ
    lần lượt quay đầu nhìn về Lantern (so le từ 'had' tới 'night'), mày nhướn; điện thoại vẫn rung trên bàn."""
    n = c['n']
    a = tu(c, 'had')
    nhin = {0: a, 1: a + 6, 2: a + 3, 3: a + 10, 4: a + 14}
    goc = huong_mac_dinh

    def huong(i):
        g0 = goc(i)
        def h(f):
            t = max(0.0, min(1.0, (f - nhin[i]) / 9.0))
            t = t * t * (3 - 2 * t)
            c0, n0, _ = g0(f)
            return (c0 * (1 - t) + 2 * t, n0 * (1 - t), 7.0 * t)
        return h
    r, kq, vo = dung(sc, c, huong=huong)
    for f, cui in ((1, 14), (a + 10, 10), (n, 8)):
        NV.quay_dau(r, f, cui=cui)
    cam = K.may_nhin(Vector((0.5, 5.55, 2.2)), Vector((0.05, 2.6, 0.19)), 24, ten='cam-S26')
    day_may(cam, n, (-0.02, -0.12, -0.04))
    hau_ky(sc, cam)
    AS.dof(cam, ((XY_DT[0] - 0.3) / 2, (XY_DT[1] + 3.0) / 2, 0.9), fstop=4.0)
    return cam


def s27(sc, c):
    """STT 27 · 'You never texted back.' CU mặt đèn lồng lõi xám từ phía bàn; ánh tím từ điện thoại rung bên dưới hắt lên lụa và
    kính theo nhịp rung; chớp mắt chậm sau 'back', giữ tới hết cảnh (phiên điều phối cắt đen)."""
    n = c['n']

    def huong(i):
        return lambda f: (2.0, 0.0, 7.0)
    r, kq, vo = dung(sc, c, huong=huong, bc='buon')
    b = tu(c, 'back')
    for f, cui, ng in ((1, 12, 0), (b, 15, -2), (n, 17, -3)):
        NV.quay_dau(r, f, cui=cui, ngang=ng)
    NV.chop_mat(r, c['loi_khung'][1] + 6, dai=6)
    tim_dap(r, c['f0'], n)
    d = AS.den(sc, 'dt-tim-mat', 'SPOT', (XY_DT[0] - 0.04, XY_DT[1] + 0.02, 0.78), '#9A5CFF', 40.0, size=0.06,
               nhin=(0.0, 4.80, 1.25), spot=38, blend=0.8, bong=False, vol=0.0)
    for f in range(n + 1):
        d.data.energy = 2.0 + 120.0 * rung_mem(c['f0'] + f)
        d.data.keyframe_insert('energy', frame=f + 1)
    # lõi xám: hạ ánh văn phòng chiếu vào mặt để lụa sậm xám, ánh tím của máy rung là ánh chính trên mặt kính
    K.nhan_den('hop-led-den', 0.12)
    K.nhan_den('hop-anh-ngay', 0.3)
    cam = K.may_nhin(Vector((0.12, 3.62, 1.24)), Vector((0.0, 4.96, 1.30)), 40, ten='cam-S27')
    day_may(cam, n, (-0.01, 0.07, 0.0))
    an('hop-chai2', 'hop-chai-nap2')
    K.preset_rong(sc, 'dem-mot-den', cam, (0.0, 4.96, 1.2), the_gioi_=dict(mau='#C8D2E6', do=0.03),
                  hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.85, vignette=0.45))
    sc.view_settings.exposure = -0.2
    AS.dof(cam, (0.0, 4.70, 1.25), nhoe_px=10)
    return cam


SHOTS = {'S23': s23, 'S24': s24, 'S25': s25, 'S26': s26, 'S27': s27}

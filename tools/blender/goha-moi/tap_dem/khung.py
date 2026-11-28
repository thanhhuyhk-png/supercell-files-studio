"""Storyboard ảnh tĩnh tập "Thức trắng đêm trước ngày lớn" (EN): render MỘT khung tĩnh cho một cảnh K1..K6.

    blender -b --factory-startup --python-exit-code 1 -P khung.py -- --khung K1 [--bac chot|thu|nhap] [--res 50] [--samples 64]
        [--phu tomorrow] (K5: ảnh phụ trạng thái TOMORROW) [--out <thư mục>] [--cam-j '<json ghi đè máy>']

Khuôn theo cuoc_thu/cuon11.py (thế giới + ánh sáng + Lantern + máy + điện thoại cầm tay + màn hình đổi ảnh), các hàm cần dùng
được chép sang đây (không import cuon11.py vì nó chạy main() khi import). Chỉ ĐỌC the_gioi / nhan_vat / anh_sang.
Đèn đầu Lantern: cột dầu theo nấc (den_dau.py). Bối cảnh mới: bep_dem.py (bếp 4 AM), phong_hop.py (phòng họp 8 AM).
Ra: studio/out/goha-moi/tap-dem/storyboard/<K>.png (K5 phụ: K5-tomorrow.png).
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import anh_sang as AS  # noqa: E402
import the_gioi  # noqa: E402
from the_gioi import loi  # noqa: E402
import nhan_vat as NV  # noqa: E402
from nhan_vat import dien as NVD  # noqa: E402
from nhan_vat import ve_mat as _VM  # noqa: E402
import den_dau  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


KHUNG = arg('--khung', 'K1')
BAC = arg('--bac', 'thu')
PHU = arg('--phu', '')
TEX = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'tex'
OUT = Path(arg('--out', str(GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem' / 'storyboard')))
F = 12  # khung render (tư thế khoá từ khung 1, chuyển đèn biểu cảm đã xong)
CHO_NGOI = (-1.15, 4.0, 0.51)  # mặt ga giường phòng ngủ; Lantern ngồi ngang giường nhìn +X (về tủ đầu giường, đèn ngủ, đồng hồ)
XOAY_NGOI = 90.0
NVD.DT_NUA_RONG = 0.051
_VM.BUON_GIOT = False  # nét buồn không giọt nước mắt


# ----------------------------------------------------------------------------- hàm chép từ cuon11 (đã gọn tham số)
def _xoay_khop_toi(r, ten, f, huong_moi):
    o = r.x[ten]
    R0 = o.matrix_world.to_3x3().normalized()
    d0 = (R0 @ Vector((0, 0, -1))).normalized()
    R1 = d0.rotation_difference(huong_moi.normalized()).to_matrix() @ R0
    Rp = o.parent.matrix_world.to_3x3().normalized()
    e = (Rp.inverted() @ R1).to_euler('XYZ')
    g = tuple(math.degrees(x) for x in e)
    r.xoay(ten, f, *g)
    return g


def om_may(r, dt, f0, f1, dt_lui=0.02, om_sau=0.022, om_trong=0.025, cai_trong=0.03, cai_noi=0.02, cai_noi_P=None, ben=('T', 'P'),
           cai_dich=None):
    """Hai lòng găng ôm hai mép máy, hai ngón cái đặt trên mặt kính (cai_noi: trục ngón cái cách tâm bề dày máy về phía màn
    hình; lớn hơn = ngón cái lơ lửng trên kính). cai_noi_P: riêng ngón cái tay phải."""
    sc = bpy.context.scene
    for kf in range(f0, f1 + 1):
        sc.frame_set(kf)
        dt.location = dt.location + dt.rotation_quaternion.to_matrix() @ Vector((0, -dt_lui, 0))
        dt.keyframe_insert('location', frame=kf)
    sc.frame_set(f0)
    bpy.context.view_layer.update()
    M = dt.matrix_world
    C = M.translation
    X = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    for b in ben:
        kn = r.x['ngon_' + b]
        Pk = kn.matrix_world.translation
        dau = 1 if (Pk - C).dot(X) > 0 else -1
        doc = (Pk - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        _xoay_khop_toi(r, 'ngon_' + b, f0, C + doc + X * dau * om_trong + Y * om_sau - Pk)
        bpy.context.view_layer.update()
        kc = r.x['cai_' + b]
        Pc = kc.matrix_world.translation
        doc_c = (Pc - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        noi = cai_noi_P if (b == 'P' and cai_noi_P is not None) else cai_noi
        if cai_dich and b in cai_dich:  # (ngang, dọc) trên mặt kính, toạ độ của máy (m): đặt ngón cái lên đúng nút
            Z = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
            _xoay_khop_toi(r, 'cai_' + b, f0, C + X * cai_dich[b][0] + Z * cai_dich[b][1] - Y * noi - Pc)
        else:
            _xoay_khop_toi(r, 'cai_' + b, f0, C + doc_c + X * dau * cai_trong - Y * noi - Pc)
        bpy.context.view_layer.update()


def lam_dep_dt(dt):
    """Lưng máy bóng, viền Fresnel nhẹ; cụm camera nhô ở lưng (lưng máy là +Y cục bộ)."""
    import bmesh as _bm
    for m in bpy.data.materials:
        if m.name.startswith('dt-vo') and m.use_nodes:
            nt = m.node_tree
            p = nt.nodes.get('Principled BSDF')
            if p is None:
                continue
            p.inputs['Base Color'].default_value = (0.075, 0.068, 0.11, 1.0)
            p.inputs['Roughness'].default_value = 0.28
            lw = nt.nodes.new('ShaderNodeLayerWeight')
            lw.inputs['Blend'].default_value = 0.3
            mu = nt.nodes.new('ShaderNodeMath')
            mu.operation = 'MULTIPLY_ADD'
            mu.inputs[1].default_value = 1.6
            mu.inputs[2].default_value = 0.22
            nt.links.new(lw.outputs['Fresnel'], mu.inputs[0])
            nt.links.new(mu.outputs[0], p.inputs['Emission Strength'])
            p.inputs['Emission Color'].default_value = (0.45, 0.58, 1.0, 1.0)
    ma = bpy.data.materials.new('dt-cam')
    ma.use_nodes = True
    ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.03, 1)
    ma.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.15
    ma2 = bpy.data.materials.new('dt-cam-vien')
    ma2.use_nodes = True
    ma2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.26, 1)
    ma2.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    ma2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
    for ten, vt, rr, mat in (('dt-cum-cam', (-0.022, 0.0074, 0.060), 0.013, ma2), ('dt-kinh-1', (-0.022, 0.0092, 0.066), 0.0046, ma),
                             ('dt-kinh-2', (-0.022, 0.0092, 0.054), 0.0046, ma)):
        bm = _bm.new()
        _bm.ops.create_cone(bm, cap_ends=True, segments=24, radius1=rr, radius2=rr, depth=0.003)
        me = bpy.data.meshes.new(ten)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.materials.append(mat)
        o = bpy.data.objects.new(ten, me)
        o.parent = dt
        o.location = vt
        o.rotation_euler = (1.5708, 0, 0)
        loi.link(o)


def doi_man_hinh(ten, phat, bong=False):
    """Thay ảnh màn hình điện thoại bằng ảnh của tập (tex/man-<ten>.png), hạ độ phát. bong=True: kính hơi bóng (phản chiếu)."""
    img = bpy.data.images.load(str(TEX / f'man-{ten}.png'), check_existing=True)
    for m in bpy.data.materials:
        if m.name.startswith('dt-man-hinh') and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    nd.image = img
                    nd.extension = 'CLIP'
                elif nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Emission Strength'].default_value = phat
                    nd.inputs['Roughness'].default_value = 0.08 if bong else 1.0
                    nd.inputs['Specular IOR Level'].default_value = 0.6 if bong else 0.0
                    nd.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1.0)


def nhan_phat(ten_dau, he_so):
    """Nhân độ phát của mọi vật liệu trên đối tượng có tên bắt đầu bằng ten_dau."""
    for o in bpy.data.objects:
        if not o.name.startswith(ten_dau) or o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        for m in o.data.materials:
            for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                if nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Emission Strength'].default_value *= he_so
                elif nd.type == 'EMISSION':
                    nd.inputs['Strength'].default_value *= he_so


def nhan_den(ten_dau, he_so):
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith(ten_dau):
            o.data.energy *= he_so


# ----------------------------------------------------------------------------- phòng ngủ (dùng lại phong_ngu_viet)
def trang_tri_phong():
    """Như cuon11: dây bóng đèn sau giường, polaroid, laptop, sách; đồng hồ bo tròn chạm mặt tủ, vũng hổ phách quanh đồng hồ."""
    B = loi.bm_mau(None)
    am = loi.sang('#FFC27A', 7.0, ten='bong-day-sau')
    day_toi = loi.vl('#0A0810', 0.5, ten='day-sau')
    pts = []
    for i in range(15):
        t = i / 14
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t)
        pts.append((x, 5.17, z))
        loi.cau(f'bong-day-sau{i}', 0.017, (x, 5.15, z - 0.02), am, seg=10)
    loi.duong_cong('day-den-sau', pts, 0.003, day_toi)
    for i, x in enumerate((-1.3, -0.62)):
        loi.den('POINT', (x, 5.0, 1.68), '#FFB870', 5.0, 0.15, bong=False, ten=f'day-sau-den{i}', that=False)
    trang = loi.vl('#EDE6DA', 0.7, ten='polaroid')
    for i, (t, c, g) in enumerate(((0.16, B['tim'], 6), (0.33, B['am'], -5), (0.67, B['lanh'], 4), (0.84, B['xanh_la'], -7))):
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t) - 0.1
        loi.hop(f'polaroid{i}', (0.1, 0.006, 0.12), (x, 5.185, z), trang, bo=0.004, xoay=(0, math.radians(g), 0))
        loi.hop(f'polaroid-anh{i}', (0.08, 0.004, 0.08), (x, 5.18, z + 0.012), loi.vl(loi.tron(c, B['nen'], 0.25), 0.8), bo=0.002,
                xoay=(0, math.radians(g), 0))
    for i, (h_, c, g) in enumerate(((0.035, B['tim'], 0), (0.03, B['am'], 8), (0.028, B['lanh'], -5))):
        loi.hop(f'sach{i}', (0.16, 0.11, h_), (0.34, 4.55, 0.5 + 0.035 * i + h_ / 2), loi.vl(c, 0.7), bo=0.004, xoay=(0, 0, math.radians(g)))
    cu = bpy.data.objects.get('dong-ho')
    if cu is not None:
        import bmesh as _bm
        m_ = cu.active_material
        bpy.data.objects.remove(cu)
        me = bpy.data.meshes.new('dong-ho')
        bm = _bm.new()
        _bm.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m_)
        o = bpy.data.objects.new('dong-ho', me)
        o.scale = (0.13, 0.065, 0.075)
        o.location = (0.06, 4.3, 0.5375)
        o.rotation_euler = (0, 0, math.radians(-90))
        loi.link(o)
        bv = o.modifiers.new('bo', 'BEVEL')
        bv.width, bv.segments, bv.use_clamp_overlap = 0.016, 5, True
        for poly in me.polygons:
            poly.use_smooth = True
    so_ = bpy.data.objects.get('dong-ho-so')
    if so_ is not None:  # đồng hồ quay mặt về giường (−X), nơi Lantern ngồi
        so_.location = (0.06 - 0.0335, 4.3, 0.5375)
        so_.rotation_euler = (math.radians(90), 0, math.radians(-90))
        for m in so_.data.materials:  # số đồng hồ hổ phách, phát sáng làm nguồn
            p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
            if p_ is not None:
                p_.inputs['Emission Color'].default_value = loi.hexrgb('#FFA640')
                p_.inputs['Emission Strength'].default_value = 14.0
    ly = bpy.data.objects.get('ly-nuoc')
    if ly is not None:
        ly.location.x, ly.location.y = 0.25, 4.27
    loi.den('POINT', (0.08, 4.16, 0.6), '#FFA850', 5.0, 0.05, bong=False, ten='dong-ho-am', that=False)


def dong_ho_chu(noi_dung):
    so_ = bpy.data.objects.get('dong-ho-so')
    if so_ is not None:
        so_.data.body = noi_dung


def bo_dien_thoai_phong():
    for o in list(bpy.data.objects):
        if o.name.startswith('dien-thoai') or o.name.startswith('dt-'):
            bpy.data.objects.remove(o)


def tat_den_ngu():
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('den-ngu'):
            o.data.energy = 0.0
    nhan_phat('den-chao', 0.02)


def phong_ngu(gio):
    """Dựng phòng ngủ cho giờ: '11pm' (đèn ngủ còn sáng), '247am' (tím trăng + hổ phách đồng hồ), 'binh-minh' (xám xanh)."""
    the_gioi.dung('phong_ngu_viet', bien_the=dict(quat=True))
    trang_tri_phong()
    bo_dien_thoai_phong()
    for o in bpy.data.objects:
        if o.name.startswith('quat-'):
            o.visible_shadow = False
    nhan_phat('led-tim', 0.25)
    nhan_den('led-tim', 0.15)
    if gio == '11pm':
        dong_ho_chu('11:00')
        nhan_phat('den-chao', 0.6)
        nhan_den('den-ngu', 0.5)
    else:
        tat_den_ngu()
    if gio == '247am':
        dong_ho_chu('2:47')
    if gio == 'binh-minh':
        dong_ho_chu('6:00')
        nhan_phat('dong-ho-so', 0.5)
        # phố đã tắt đèn: neon, cửa sổ nhà đối diện, đèn đường hạ mạnh; dây bóng đèn tắt
        nhan_den('neon-pho', 0.05)
        nhan_phat('neon', 0.1)
        nhan_phat('cua-so-sang', 0.15)
        nhan_den('den-duong', 0.1)
        nhan_den('day-den', 0.0)
        nhan_den('day-sau-den', 0.0)
        nhan_phat('bong-day', 0.0)
        nhan_phat('led-tim', 0.0)
        nhan_den('led-tim', 0.0)
    for o in bpy.data.objects:  # đèn thật của thế giới: mức đêm như cuon11
        if o.type == 'LIGHT' and o.get('den_that') and not o.name.startswith(('den-ngu',)):
            o.data.energy *= 0.1


def tu_the_cam_lech(r, ngoi=True, lech=0.0, cao=0.0, xa=0.0, dau=(20, 0, 0), than=None, mot_tay=False):
    """Như dien.tu_the_cam_may nhưng dời tâm máy sang ngang `lech` m (âm = về tay phải), lên `cao`, ra trước `xa`
    (để máy không nằm thẳng sau đầu khi quay qua vai). Trả dict tư thế."""
    tam = NVD.DT_THAN + Vector((lech, -xa, cao))
    ct = {b: (-14.0, 0.0, (1 if b == 'T' else -1) * NVD.XOAN_CAI) for b in ('T', 'P')}
    t = dict(ngoi=ngoi, than=than or ((5, 0, 0) if ngoi else (0, 0, 0)), dau=dau)
    t['P'] = NVD._ik_tay(r, 'P', tam + Vector((-NVD.DT_NUA_RONG, 0.012, -0.01)), co_tay=ct['P'])
    if mot_tay:  # tay trái buông xuôi
        t['T'] = (6, -6, 0, 14, 0)
    else:
        t['T'] = NVD._ik_tay(r, 'T', tam + Vector((NVD.DT_NUA_RONG, 0.012, -0.01)), co_tay=ct['T'])
        t['co_tay_T'] = ct['T']
    t['co_tay_P'] = ct['P']
    return t


def nv_ngoi_cam_may(nac, bieu_cam, man, phat=0.55, bong=False, cai_noi_P=None, dau=(20, 0, 0), lech=(0.0, 0.0, 0.0),
                    nhin=None, vi_tri=None, xoay_z=None, ngoi=True, than=None, cai_trong=0.03, dt_den=70.0, mot_tay=False):
    """Lantern ngồi trên giường (hoặc đứng, ngoi=False), hai găng ôm điện thoại (màn hình `man`), đèn đầu theo nấc.
    lech = (ngang, cao, xa) dời máy; nhin = điểm (máy quay) mà màn hình nghiêng 30 % về phía đó. Trả (rig, điện thoại)."""
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=vi_tri or CHO_NGOI, xoay_z=XOAY_NGOI if xoay_z is None else xoay_z)
    hai_tay = tu_the_cam_lech(r, ngoi, *lech, dau=dau, than=than)
    NV.dat_tu_the(r, hai_tay, 1, dai=0)
    NV.dat_bieu_cam(r, bieu_cam, 1, chop=False, dau=False)
    NV.tho(r, 1, F + 4, chu_ky=3.4)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    dt = NV.gan_dien_thoai(r, 1, F + 4, tex=TEX, manh_den=dt_den, khung_bam=1, nhin=nhin)
    doi_man_hinh(man, phat, bong)
    lam_dep_dt(dt)
    f_om, ben = 1, ('T', 'P')
    if mot_tay:  # máy đã gắn vào tay phải; tay trái hạ xuống đùi để không che mặt kính khi máy nhìn từ bên trái
        mt = {k: v for k, v in hai_tay.items() if k != 'co_tay_T'}
        mt['T'] = (12, -6, 0, 24, 0)
        NV.dat_tu_the(r, mt, 2, dai=0)
        f_om, ben = 2, ('P',)
    om_may(r, dt, f_om, F + 4, cai_trong=cai_trong, cai_noi_P=cai_noi_P, ben=ben)
    den_dau.dat_muc(r, nac, F)
    if '--dbg' in argv:
        in_toa_do(r, dt)
    return r, dt


def in_toa_do(r, dt=None):
    """--dbg: in toạ độ đầu, thân, tay, máy ở khung F (để đặt máy quay)."""
    bpy.context.scene.frame_set(F)
    bpy.context.view_layer.update()
    v = lambda x: tuple(round(c, 3) for c in x)  # noqa: E731
    print('DBG H', v(dau_cua(r)), 'dau_bc', v(r.x['dau_bc'].matrix_world.translation), flush=True)
    for k in ('tay_T', 'tay_P', 'than', 'co', 'goc'):
        print('DBG', k, v(r.x[k].matrix_world.translation), flush=True)
    if dt is not None:
        P, nor, doc = man_hinh_cua(dt)
        print('DBG P', v(P), 'nor', v(nor), 'doc', v(doc), flush=True)


def dau_cua(r):
    return r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))


def man_hinh_cua(dt):
    """(tâm máy, pháp tuyến màn hình hướng ra ngoài, trục dọc máy) tại khung hiện tại."""
    M = dt.matrix_world
    q = M.to_quaternion()
    return M.translation.copy(), (q @ Vector((0, -1, 0))).normalized(), (q @ Vector((0, 0, 1))).normalized()


def may_nhin(vi, nhin, tieu_cu, len_=Vector((0, 0, 1)), ten='cam'):
    """Máy tĩnh ở `vi` nhìn `nhin`, trục lên gần `len_`."""
    cam = loi.may(tuple(vi), tuple(nhin), tieu_cu, 2.8, None, ten=ten)
    fw = (Vector(nhin) - Vector(vi)).normalized()
    z = -fw
    x = Vector(len_).cross(z).normalized()
    y = z.cross(x)
    cam.rotation_euler = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z))).to_euler()
    cam.data.clip_start = 0.01
    bpy.context.view_layer.update()  # matrix_world của máy phải mới trước khi tính khoảng nét
    return cam


def preset_rong(sc, ten, cam, tam, the_gioi_=None, suong=None, hau_ky=None, muc=0.0, vien=0.0, vat_vien=None):
    """Áp preset chỉ để lấy hậu kỳ, thế giới (và sương nếu có); bỏ hết đèn của preset — đèn do bối cảnh đặt bằng vật thấy được."""
    gd = {'den': []}
    if the_gioi_:
        gd['the_gioi'] = the_gioi_
    if suong:
        gd['suong'] = suong
    if hau_ky:
        gd['hau_ky'] = hau_ky
    return AS.ap_preset(sc, ten, tam=tuple(tam), cam=cam, muc=muc, suong=bool(suong), ghi_de=gd, vien=vien, vat_vien=vat_vien)


def vien_nv(sc, r, cam, mau, nang, phia=1.0, cao=0.35, xa=0.9):
    """Đèn viền nhỏ cho Lantern, đặt sau-lệch so với máy, giả định đến từ nguồn thật cùng phía (đã có trong cảnh)."""
    H = dau_cua(r)
    c = cam.matrix_world.translation
    fw = (H - c).normalized()
    ph = fw.cross(Vector((0, 0, 1))).normalized()
    vi = H + fw * xa + ph * phia * 0.8 + Vector((0, 0, cao))
    return AS.den(sc, 'vien-nv', 'SPOT', tuple(vi), mau, nang, size=0.08, nhin=tuple(H - Vector((0, 0, 0.35))), spot=40, blend=0.7, vol=0.0)


# ----------------------------------------------------------------------------- từng khung
# ----------------------------------------------------------------------------- phòng ngủ: cầm máy đúng cách demo v11 (s2)
def nv_cam_may_demo(nac, bc, man, phat=0.55, xoay=XOAY_NGOI, vi_tri=CHO_NGOI, cao=0.0, xa=0.0, dau=(20, 0, 0), bong=False,
                    dt_den=70.0, cai_dich=None, mot_tay=False, nghieng_ve=None, ngoi=True, rig=None):
    """Lantern ngồi trên giường cầm điện thoại như demo v11 cảnh s2: tư thế IK cầm máy (hai lòng găng ôm hai cạnh máy,
    cách ngực ~12 cm), máy gắn vào tay phải, `om_may` đặt hai ngón cái trên mặt kính. cao/xa: hạ/đẩy máy (m) như
    dien.tu_the_cam_may. Cỡ máy là cỡ của rig (8 x 16,4 cm), giống mọi khung. Trả (rig, điện thoại)."""
    r = rig or NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=vi_tri, xoay_z=xoay)
    tt = dict(NVD.tu_the_cam_may(r, ngoi=ngoi, cao=cao, xa=xa), dau=dau)
    NV.dat_tu_the(r, tt, 1, dai=0)
    NV.dat_bieu_cam(r, bc, 1, chop=False, dau=False)
    NV.tho(r, 1, F + 4, chu_ky=3.4)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    nhin = None
    if nghieng_ve is not None:  # (a, b, c) như may_theo_man: màn hình nghiêng 30 % về phía máy quay sẽ đặt
        g_ = Vector((0.0, 0.0, -0.062))
        P0 = (r.x['tay_T'].matrix_world @ g_ + r.x['tay_P'].matrix_world @ g_) / 2
        n0 = r.x['dau_bc'].matrix_world.translation - P0
        n0.z *= 0.35
        n0.normalize()
        ngang0 = Vector((0, 0, 1)).cross(n0).normalized()
        nhin = tuple(P0 + n0 * nghieng_ve[0] + ngang0 * nghieng_ve[1] + Vector((0, 0, nghieng_ve[2])))
    dt = NV.gan_dien_thoai(r, 1, F + 4, tex=TEX, manh_den=dt_den, khung_bam=1, nhin=nhin)
    doi_man_hinh(man, phat, bong)
    lam_dep_dt(dt)
    f_om, ben = 1, ('T', 'P')
    if mot_tay:  # máy đã gắn vào tay phải; tay trái hạ xuống đùi để cẳng tay không che mặt kính khi quay qua vai trái
        mt = {k: v for k, v in tt.items() if k != 'co_tay_T'}
        mt['T'] = (12, -6, 0, 24, 0)
        NV.dat_tu_the(r, mt, 2, dai=0)
        f_om, ben = 2, ('P',)
    om_may(r, dt, f_om, F + 4, cai_dich=cai_dich, ben=ben)
    for o in dt.children:  # đèn của màn hình không tạo đốm loá trên mặt kính bóng
        if o.type == 'LIGHT':
            o.data.specular_factor = 0.0
    den_dau.dat_muc(r, nac, F)
    if '--dbg' in argv:
        in_toa_do(r, dt)
    return r, dt


def an_than_pov(r, giu_phan_chieu=True):
    """Góc nhìn thứ nhất (như dat_may_pov của cuon11): đầu, cổ, thân không hiện với máy quay, không đổ bóng; giữ cẳng tay,
    găng, chân; cẳng tay chia nhỏ cho tròn. giu_phan_chieu: đầu vẫn hiện trong phản chiếu mặt kính."""
    giu = {r.x[k] for k in ('khuyu_T', 'khuyu_P', 'chan_T', 'chan_P') if k in r.x}
    for o in bpy.data.objects:
        p_, thay_tay = o, False
        while p_ is not None and p_ != r.x['goc']:
            thay_tay = thay_tay or p_ in giu
            p_ = p_.parent
        if p_ is not None and not thay_tay:
            o.visible_camera = False
            o.visible_shadow = False
            if not giu_phan_chieu:
                o.visible_glossy = False
        elif p_ is not None and thay_tay and o.type == 'MESH' and '-cang-' in o.name:
            sd = o.modifiers.new('min', 'SUBSURF')
            sd.levels = sd.render_levels = 2
            for poly in o.data.polygons:
                poly.use_smooth = True


def may_theo_man(P, nor, doc, a, b, c, tc, ten, nhin=(0.0, 0.0)):
    """Máy đặt theo hệ của điện thoại: a theo pháp tuyến màn hình, b ngang mặt kính, c lên (thế giới);
    nhìn vào tâm máy dời nhin=(ngang, dọc). Trục lên của máy nghiêng theo trục dọc điện thoại như dat_may_pov."""
    ngang = doc.cross(nor).normalized()
    vi = P + nor * a + ngang * b + Vector((0, 0, c))
    dich = P + ngang * nhin[0] + doc * nhin[1]
    up = Vector((0, 0, 1)).lerp(doc, 0.6).normalized()
    return may_nhin(vi, dich, tc, len_=up, ten=ten), ngang


def thu_may(g_mac_dinh):
    return json.loads(arg('--may', json.dumps(g_mac_dinh)))


def k1(sc):
    """STT 2 · POV góc nhìn thứ nhất như s2 demo, 11 PM: màn hình INCOMING CALL / MOM lớn, hai găng ôm hai cạnh, ngón cái phải trên
    nút đỏ; đèn ngủ ấm nhoè ở nền; đèn đầu đầy (ánh ấm hắt lên găng, bóng đầu sáng phản chiếu mờ trên kính)."""
    phong_ngu('11pm')
    nhan_phat('den-chao', 0.35)  # chao đèn ngủ không cháy trắng
    r, dt = nv_cam_may_demo('day', 'binh-thuong', 'k1-cuoc-goi', phat=0.6, bong=False, dau=(22, 0, 0),
                            cai_dich={'T': tuple(json.loads(arg('--cai', '[-0.017, -0.017]')))})
    an_than_pov(r)
    sc.frame_set(F)
    bpy.context.view_layer.update()
    P, nor, doc = man_hinh_cua(dt)
    g = thu_may([0.22, 0.0, 0.24, 35, 0.0, -0.005])
    cam, _ = may_theo_man(P, nor, doc, g[0], g[1], g[2], g[3], 'cam-K1', nhin=(g[4], g[5]))
    preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='lanh', do=0.004))
    AS.den(sc, 'goi-tim', 'POINT', tuple(P + nor * 0.1), '#B47CFF', 4.0, size=0.05, vol=0.0)
    AS.dof(cam, tuple(P), nhoe_px=26)
    return cam


def k2(sc):
    """STT 10 · OTS vai trái 50 mm, 2:47 AM: cổ tay hạ, máy to; dòng chép lời đọc được; đầu đèn lồng nửa sáng ở 1/3 phải;
    tím trăng + số hổ phách đồng hồ ở nền."""
    phong_ngu('247am')
    r, dt = nv_cam_may_demo('nua', 'buon', 'k2-tin-thoai', phat=0.65, cao=float(arg('--cao', -0.04, float)), xa=float(arg('--xa', 0.04, float)), dau=(30, 0, 0),
                            mot_tay='--hai-tay' not in argv, nghieng_ve=(0.3, -0.5, 0.48))
    sc.frame_set(F)
    bpy.context.view_layer.update()
    P, nor, doc = man_hinh_cua(dt)
    g = thu_may([0.32, -0.5, 0.48, 75, -0.04, 0.06])
    cam, _ = may_theo_man(P, nor, doc, g[0], g[1], g[2], g[3], 'cam-K2', nhin=(g[4], g[5]))
    preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#2A2050', do=0.006))
    AS.den(sc, 'trang-cua-so', 'AREA', (0.75, 5.6, 1.7), '#6A66D0', 90, size=1.4, nhin=(-0.9, 3.9, 0.6))
    AS.den(sc, 'goi-tim', 'POINT', tuple(P + nor * 0.1), '#E07CF0', 5.0, size=0.05, vol=0.0)
    AS.dof(cam, tuple(P), nhoe_px=20)
    return cam


def k5(sc):
    """STT 21 · CU chéo vào màn hình 65 mm, bình minh xám xanh từ cửa sổ bên trái hắt lên kính, phản chiếu mờ mặt đèn lồng
    (đốm ở cổ) trên kính; ô lịch TODAY · MEETING 8:00 AM (phụ: TOMORROW)."""
    phong_ngu('binh-minh')
    man = 'k5-tomorrow' if PHU == 'tomorrow' else 'k5-today'
    r, dt = nv_cam_may_demo('dom', 'buon', man, phat=0.45, bong=True, dau=(22, 0, 0), dt_den=10.0,
                            cai_dich={'P': (-0.03, -0.06), 'T': (0.03, -0.06)})
    an_than_pov(r)
    sc.frame_set(F)
    bpy.context.view_layer.update()
    P, nor, doc = man_hinh_cua(dt)
    g = thu_may([0.3, 0.06, 0.18, 65, 0.0, 0.0])
    cam, _ = may_theo_man(P, nor, doc, g[0], g[1], g[2], g[3], 'cam-K5', nhin=(g[4], g[5]))
    preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#6E7EA4', do=0.12),
                hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.82))
    AS.den(sc, 'binh-minh', 'AREA', (-0.3, 5.15, 1.5), '#9AAAC8', 160, size=1.4, nhin=tuple(P))
    AS.den(sc, 'binh-minh-kinh', 'AREA', tuple(P + Vector((0.25, 0.55, 0.45))), '#A8B8D8', 25, size=0.6, nhin=tuple(P), vol=0.0)
    AS.dof(cam, tuple(P), nhoe_px=22)
    return cam


# ----------------------------------------------------------------------------- bếp 4 AM (bep_dem.py)
def coc_nuoc(vi):
    """Cốc thuỷ tinh có nước (bắt ánh tủ lạnh, không tự phát sáng)."""
    thuy_tinh = loi.vl('#B8D0E8', 0.05, alpha=0.35, ten='coc-thuy-tinh')
    loi.tru('coc', 0.034, 0.11, tuple(vi), thuy_tinh, r2=0.04, seg=32, nap=False)
    loi.tru('coc-day', 0.033, 0.008, tuple(Vector(vi) - Vector((0, 0, 0.051))), thuy_tinh, seg=32)
    nuoc = loi.vl('#7FB4E8', 0.05, phat='#9CCCFF', cuong_do=0.35, alpha=0.8, ten='nuoc')  # nước bắt ánh khoang tủ lạnh
    loi.tru('coc-nuoc', 0.031, 0.07, tuple(Vector(vi) - Vector((0, 0, 0.015))), nuoc, r2=0.034, seg=32)


def nv_bep(nac, bieu_cam, xoay=35.0):
    import bep_dem
    kq = bep_dem.dung('4:01' if KHUNG == 'K4' else '4:00')
    cx, cy = kq['cho_dung']
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(cx, cy, 0.0), xoay_z=xoay)
    return kq, r


def k3(sc):
    """STT 13 · WIDE bếp tối 4 AM: tủ lạnh mở (thấy kệ, đồ, nguồn sáng lạnh trong khoang), Lantern xoay 3/4 ở 1/3 phải, găng tím
    nâng cốc nước đón sáng, lò vi sóng 4:00 ở 1/3 trái; ghế nhựa tối nhoè ở mép trái; đèn đầu 1/3."""
    kq, r = nv_bep('mot_ba', 'buon', xoay=float(arg('--xoay', -8, float)))
    NV.dat_tu_the(r, dict(P=(62, -14, 0, 112, -30), T=(8, -6, 0, 14, 0), dau=(4, 0, -10), than=(2, 0, 0)), 1, dai=0)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False, dau=False)
    NV.tho(r, 1, F + 4, chu_ky=3.4)
    den_dau.dat_muc(r, 'mot_ba', F)
    sc.frame_set(F)
    bpy.context.view_layer.update()
    tay = r.x['tay_P'].matrix_world
    coc_nuoc(tay @ Vector((0.0, 0.0, -0.075)) + Vector((0, 0, 0.045)))
    if '--dbg' in argv:
        in_toa_do(r)
    g = json.loads(arg('--may', '[[-1.05, 0.15, 0.95], [0.35, 2.9, 0.95], 24]'))
    cam = may_nhin(Vector(g[0]), Vector(g[1]), g[2], ten='cam-K3')
    preset_rong(sc, 'dem-mot-den', cam, dau_cua(r), the_gioi_=dict(mau='#120E24', do=0.004),
                suong=None)
    # ánh khoang tủ lạnh soi mặt trước Lantern (cùng hướng nguồn thật), viền lạnh sau vai, chút ánh phố ấm hắt áo
    H = dau_cua(r)
    AS.den(sc, 'tl-soi-nv', 'SPOT', (1.35, 2.75, 0.75), '#D6F0FF', 140, size=0.2, nhin=tuple(H - Vector((0, 0, 0.62))), spot=38, blend=0.8, vol=0.0)
    vien_nv(sc, r, cam, '#BFD6FF', 70, phia=1.0)
    # ánh khoang tủ lạnh tràn sang dãy tủ bếp (không chiếu vào đầu để mực đèn đầu còn đọc được)
    AS.den(sc, 'tl-tran-bep', 'AREA', (1.15, 3.0, 1.2), '#C8DCF5', 70, size=0.6, nhin=(-0.6, 3.3, 0.9), vol=0.0)
    AS.den(sc, 'pho-am', 'AREA', (0.3, 3.4, 1.6), '#E0A070', 14, size=0.6, nhin=tuple(H - Vector((0, 0, 0.5))), vol=0.0)
    AS.dof(cam, tuple(H - Vector((0, 0, 0.3))), nhoe_px=7)
    return cam


def k4(sc):
    """STT 16 · INSERT ngang cạnh điện thoại: hai găng ôm máy như demo, khung nhắn tin tới MOM (4:01 AM ở đầu màn hình), ô gõ dở
    'Hi Mom'; ánh tím màn hình + ánh lạnh ngược từ khoang tủ lạnh phía sau-trái; sương hơi thở mờ trước nắp đèn."""
    kq, r = nv_bep('mot_ba', 'buon', xoay=float(arg('--xoay', 35, float)))
    r, dt = nv_cam_may_demo('mot_ba', 'buon', 'k4-nhan-tin', phat=0.7, ngoi=False, rig=r, cao=0.04, xa=0.04, dau=(26, 0, 0),
                            dt_den=18.0)
    an_than_pov(r)  # máy quay đặt cạnh má: đầu, thân không chắn (vẫn đổ ánh, phản chiếu)
    sc.frame_set(F)
    bpy.context.view_layer.update()
    P, nor, doc = man_hinh_cua(dt)
    g = thu_may([0.28, -0.15, 0.1, 58, 0.0, 0.022])
    cam, ngang = may_theo_man(P, nor, doc, g[0], g[1], g[2], g[3], 'cam-K4', nhin=(g[4], g[5]))
    preset_rong(sc, 'dem-mot-den', cam, P, the_gioi_=dict(mau='#120E24', do=0.004))
    # ánh lạnh khoang tủ lạnh ngược từ sau-trái máy quay (viền găng, cạnh máy), ánh tím màn hình hắt găng
    c = cam.matrix_world.translation
    sau_trai = (P - c).normalized() * 0.9 + (P - c).normalized().cross(Vector((0, 0, 1))) * -0.6 + Vector((0, 0, 0.3))
    AS.den(sc, 'tl-nguoc', 'SPOT', tuple(P + sau_trai), '#D6F0FF', 60, size=0.15, nhin=tuple(P), spot=40, blend=0.6, vol=0.0)
    AS.den(sc, 'man-tim', 'POINT', tuple(P + nor * 0.05), '#A070FF', 1.5, size=0.03, vol=0.0)
    # sương hơi thở: một khối khí mờ nhỏ trước miệng (thể tích), chỉ bắt ánh ngược
    H = dau_cua(r)
    mieng = H + (P - H).normalized() * 0.26 + Vector((0, 0, 0.02))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=tuple(mieng))
    hoi = bpy.context.active_object
    hoi.name = 'hoi-tho'
    hoi.scale = (1.6, 1.0, 0.7)
    mv = bpy.data.materials.new('hoi-tho')
    mv.use_nodes = True
    nt = mv.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.6
    vol.inputs['Color'].default_value = (0.85, 0.92, 1.0, 1)
    nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    hoi.data.materials.append(mv)
    AS.dof(cam, tuple(P), nhoe_px=22)
    return cam


# ----------------------------------------------------------------------------- phòng họp 8 AM (phong_hop.py)
LANTERN_HOP = (0.0, 5.0, 0.47)
XY_DT = tuple(json.loads(arg('--dt', '[0.34, 4.38]')))


def k6(sc):
    """STT 26 · OTS qua vai Lantern ở đầu bàn: tiền cảnh tối (đầu, vai Lantern lõi xám) 1/3 khung, bàn dài, ánh văn phòng trắng
    lạnh, người phụ nhìn về Lantern; điện thoại ngửa rung trên bàn, chữ MOM tím, ánh duy nhất không trắng lạnh."""
    import phong_hop
    kq = phong_hop.dung(nhin_ve=(LANTERN_HOP[0], LANTERN_HOP[1], 1.25))
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=LANTERN_HOP, xoay_z=0)
    NV.dat_tu_the(r, dict(ngoi=True, T=(48, -10, 0, 70, -30), P=(48, -10, 0, 70, -30), than=(6, 0, 0), dau=(14, 0, 0)), 1, dai=0)
    NV.dat_bieu_cam(r, 'so', 1, chop=False, dau=False)
    den_dau.dat_muc(r, 'xam', F)
    # điện thoại ngửa trên bàn trước mặt Lantern, màn hình MOM; rung: lệch nhẹ khỏi trục bàn
    sc.frame_set(F)
    import nhan_vat.khoi as K
    vo = K.vuong_bo('hop-dt', (0.04, 0.0065, 0.082), K.mat_mo('dt-vo', '#26222E', nham=0.45, cel=False), n=5)
    mh = K.vuong_bo('hop-dt-mh', (0.036, 0.002, 0.077), NVD._mat_man_hinh(TEX), n=6)
    mh.parent = vo
    mh.location = (0, -0.0065, 0)
    vo.location = (XY_DT[0], XY_DT[1], kq['ban_z'] + 0.007)
    vo.rotation_euler = (math.radians(-90), 0, math.radians(172))  # nằm ngửa (mặt kính lên trời), đầu máy chỉ về Lantern
    doi_man_hinh('k6-mom', 2.2)
    lam_dep_dt(vo)
    AS.den(sc, 'dt-tim', 'POINT', (XY_DT[0], XY_DT[1], kq['ban_z'] + 0.08), '#A060FF', 14.0, size=0.04, vol=0.0)
    AS.den(sc, 'dt-tim-hat', 'AREA', (XY_DT[0], XY_DT[1], kq['ban_z'] + 0.03), '#9A5CFF', 10.0, size=0.12, nhin=(XY_DT[0], XY_DT[1], 2.0), bong=False, vol=0.0)
    if '--dbg' in argv:
        in_toa_do(r)
    g = json.loads(arg('--may', '[[0.5, 5.55, 1.78], [0.05, 2.6, 0.32], 28]'))
    cam = may_nhin(Vector(g[0]), Vector(g[1]), g[2], ten='cam-K6')
    preset_rong(sc, 'dem-mot-den', cam, (0, 3.0, 1.0), the_gioi_=dict(mau='#C8D2E6', do=0.05),
                hau_ky=dict(gain=(0.97, 1.0, 1.04), bao_hoa=0.8, vignette=0.35))
    # f/4: nét ở điện thoại và người ngồi giữa, tiền cảnh đầu Lantern nhoè nhẹ
    AS.dof(cam, ((XY_DT[0] - 0.3) / 2, (XY_DT[1] + 3.0) / 2, 0.9), fstop=4.0)
    cam.data.dof.aperture_fstop = float(arg('--f', 4.0, float))
    return cam


DUNG = {'K1': k1, 'K2': k2, 'K3': k3, 'K4': k4, 'K5': k5, 'K6': k6}


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    kw = dict(res=arg('--res', None, int), samples=arg('--samples', None, int))
    AS.cai_render(sc, BAC, **{k: v for k, v in kw.items() if v})
    loi.NGON_NGU = 'en'
    sc.frame_start = sc.frame_end = F
    cam = DUNG[KHUNG](sc)
    if '--dbg' in argv:
        return
    g = json.loads(arg('--cam-j', '{}'))  # thử máy: {"vi": [x,y,z], "nhin": [x,y,z], "tc": mm, "net": [x,y,z]}
    if g:
        vi = Vector(g.get('vi', cam.location))
        nhin = Vector(g['nhin']) if 'nhin' in g else vi + cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        cam.location = vi
        cam.rotation_euler = (nhin - vi).to_track_quat('-Z', 'Y').to_euler()
        if 'tc' in g:
            cam.data.lens = g['tc']
        AS.dof(cam, tuple(g.get('net', nhin)), nhoe_px=g.get('nhoe', 18))
    sc.camera = cam
    sc.frame_set(F)
    OUT.mkdir(parents=True, exist_ok=True)
    ten = KHUNG + (f'-{PHU}' if PHU else '')
    AS.dat_khung_hat(sc, F)
    t = AS.render_khung(sc, OUT / f'{ten}.png', F)
    print(f'THOI-GIAN {ten}: {t:.1f}s ({sc.render.resolution_percentage}%, {sc.eevee.taa_render_samples} mẫu)', flush=True)


if __name__ == '__main__':  # canh.py import khung để dùng lại hàm dựng; chạy thẳng bằng `blender -P khung.py` vẫn như cũ
    main()

"""Bảng thử tạo hình nhân vật (chạy trong Blender, mỗi lần một phần):

  blender -b --factory-startup --python-exit-code 1 -P thu.py -- --huong banh-bao --phan a --out <thư mục>
          [--res 50] [--samples 32]
Phần: xem (nhìn nhanh nam + nữ), a (xoay 4 góc + đổi Look), b (6 biểu cảm), c (bóng đen 4 dáng), d (khung 1920×1080
cho thử cỡ điện thoại), e (cận mặt trong tối, một nguồn sáng là màn hình điện thoại), f (đoạn 3 s 30 fps nửa cỡ).
Ảnh rời ghi vào <out>/<huong>/<phan>/; ghép bảng bằng ghep.py (Python thường, PIL).
"""
import math
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nhan_vat as NV  # noqa: E402
from nhan_vat import khoi as K  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None, cast=str):
    return cast(argv[argv.index(name) + 1]) if name in argv else default


HUONG = arg('--huong', 'banh-bao')
PHAN = arg('--phan', 'xem')
OUT = Path(arg('--out', '<THU_MUC_DU_AN>/studio/out/goha-moi/nhan-vat')) / HUONG / PHAN
if '--ra' in argv:  # ghi thẳng vào thư mục này (thu_chot.py dùng)
    OUT = Path(arg('--ra'))
RES = arg('--res', 50, int)
SAMPLES = arg('--samples', 32, int)
OUT.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
for _o in list(bpy.data.objects):  # bỏ khối, máy, đèn mặc định của factory-startup
    bpy.data.objects.remove(_o)
NHAT_KY = []


# ------------------------------------------------------------------ dàn dựng chung
def cai_render(w=1920, h=1080, res=RES, trong_suot=False):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = res
    sc.render.fps = 30
    sc.render.film_transparent = trong_suot
    sc.eevee.taa_render_samples = SAMPLES
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
    try:
        sc.eevee.ray_tracing_options.resolution_scale = '2'
    except (AttributeError, TypeError):
        pass
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except TypeError:
        sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if trong_suot else 'RGB'
    if not trong_suot:
        bloom()


def bloom(nguong=0.9, do=0.45):
    sc.render.use_compositing = True
    nt = bpy.data.node_groups.new('hau-ky', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    vao = nt.nodes.new('CompositorNodeRLayers')
    g = nt.nodes.new('CompositorNodeGlare')
    for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
        try:
            g.inputs[k].default_value = v
        except (TypeError, KeyError):
            pass
    for k, v in (('Threshold', nguong), ('Strength', do), ('Size', 0.6)):
        if k in g.inputs:
            g.inputs[k].default_value = v
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = nt.nodes.new('NodeGroupOutput')
    nt.links.new(vao.outputs['Image'], g.inputs['Image'])
    cuoi = g.outputs['Image']
    try:  # quang sai màu nhẹ: mép tách xanh/vàng 1-2 px như ống kính thật
        ld = nt.nodes.new('CompositorNodeLensdist')
        for k, v in (('Distortion', 0.0), ('Dispersion', 0.012)):
            if k in ld.inputs:
                ld.inputs[k].default_value = v
        nt.links.new(cuoi, ld.inputs['Image'])
        cuoi = ld.outputs['Image']
    except (RuntimeError, KeyError) as e:
        print(f'CANH-BAO bloom: không có Lens Distortion ({e})', flush=True)
    nt.links.new(cuoi, out.inputs[0])


def the_gioi(mau='#120E16', manh=1.0):
    w = bpy.data.worlds.new('troi')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = K.rgb(mau)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = manh
    sc.world = w


def may(pos, nhin, lens=50, fstop=None, ortho=None):
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.clip_start = 0.05
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(nhin) - Vector(pos)).length
    co = bpy.data.objects.new('cam', cd)
    sc.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (Vector(nhin) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def nhin_may(co, pos, nhin, fstop=None):
    co.location = pos
    co.rotation_euler = (Vector(nhin) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        co.data.dof.focus_distance = (Vector(nhin) - Vector(pos)).length


def den(kind, loc, mau, power, size=0.5, nhin=(0, 0, 0.8), bong=True, spot=None):
    d = bpy.data.lights.new(kind, kind)
    d.color = K.rgb(mau)[:3]
    d.energy = power
    d.use_shadow = bong
    if kind == 'AREA':
        d.size = size
    elif kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    if spot:
        d.spot_size = math.radians(spot)
        d.spot_blend = 0.7
    o = bpy.data.objects.new(kind, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def phong_chup(mau_nen='#211826', mau_san='#1A1420'):
    """Phông studio tối: nền cong liền sàn, hai đèn chính + một viền lạnh."""
    import bmesh
    bm = bmesh.new()
    # tấm cong: sàn từ y=-6 tới y=2, cong lên tường tại y=2..3.2
    prof = [(y, 0.0) for y in (-8, -4, 0, 1.5)]
    for i in range(1, 13):
        a = i / 12 * math.pi / 2
        prof.append((1.5 + 1.4 * math.sin(a), 1.4 - 1.4 * math.cos(a)))
    prof.append((2.9, 6.0))
    vs = []
    for x in (-12, 12):
        vs.append([bm.verts.new((x, y, z)) for y, z in prof])
    for j in range(len(prof) - 1):
        bm.faces.new((vs[0][j], vs[1][j], vs[1][j + 1], vs[0][j + 1]))
    me = bpy.data.meshes.new('phong')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    m = K.mat_mo('phong', mau_nen, nham=0.9, cel=False)
    m.node_tree.nodes['vien'].outputs[0].default_value = (0, 0, 0, 1)
    me.materials.append(m)
    o = bpy.data.objects.new('phong', me)
    sc.collection.objects.link(o)
    return o


def den_studio(cao=1.2):
    den('AREA', (-2.2, -3.0, cao * 1.9), '#FFD9B0', 260, 2.0, nhin=(0, 0, cao * 0.7))
    den('AREA', (2.6, 2.2, cao * 1.6), '#8FB0FF', 320, 1.2, nhin=(0, 0, cao * 0.8))
    den('AREA', (2.4, -2.4, cao * 0.8), '#B8A0FF', 40, 3.0, nhin=(0, 0, cao * 0.6), bong=False)
    the_gioi('#0E0A12', 1.0)


def chup(ten, khung=1):
    sc.frame_set(khung)
    sc.render.filepath = str(OUT / f'{ten}.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    NHAT_KY.append(f'{ten}\t{dt:.2f}s')
    print(f'CHUP {ten} {dt:.2f}s', flush=True)


def an(rig, an=True):
    for o in [rig.goc()] + list(rig.goc().children_recursive):
        o.hide_render = an


MAT_TRUOC = {'banh-bao': 0.24, 'lat-dat': 0.33, 'den-long': 0.23}  # mặt nằm trước tâm đầu bao xa (lấy nét)
TAM_DAU = {'banh-bao': 0.236, 'lat-dat': 0.16, 'den-long': 0.285}


def tam_dau(rig):
    """Toạ độ thế giới của tâm đầu (khung nghỉ)."""
    bpy.context.view_layer.update()
    return rig.x['dau_bc'].matrix_world.translation + Vector((0, 0, TAM_DAU[rig.huong] * rig.goc().scale[2]))


def ghi_nhat_ky():
    (OUT / 'thoi-gian.txt').write_text('\n'.join(NHAT_KY) + '\n', encoding='utf-8')


# ------------------------------------------------------------------ các phần
def phan_xem():
    cai_render()
    phong_chup()
    a = NV.tao_nhan_vat(HUONG, 'nam', vi_tri=(-0.45, 0, 0), xoay_z=-18)
    b = NV.tao_nhan_vat(HUONG, 'nu', vi_tri=(0.45, 0, 0), xoay_z=18)
    NV.dat_bieu_cam(b, 'vui', 1, chop=False)
    cao = a.cao
    den_studio(cao)
    may((0, -5.2, cao * 0.62), (0, 0, cao * 0.52), lens=50)
    chup('xem')


def phan_a():
    cai_render(w=800, h=1200)
    phong_chup()
    cao = NV.hinh.THONG_SO[HUONG]['cao']
    den_studio(cao)
    co = may((0, -cao * 3.0, cao * 0.6), (0, 0, cao * 0.54), lens=85)
    for gioi in ('nam', 'nu'):
        r = NV.tao_nhan_vat(HUONG, gioi)
        NV.tho(r, 1, 1)
        for i, g in enumerate((0, 45, 90, 180)):
            r.goc().rotation_euler[2] = math.radians(g)
            chup(f'{gioi}-{g:03d}')
        # đổi Look: 4 màu phe, góc 3/4
        r.goc().rotation_euler[2] = math.radians(25)
        for lk in NV.LOOK:
            NV.doi_look(r, lk)
            chup(f'{gioi}-look-{lk}')
        an(r)


def phan_b():
    cai_render(w=1000, h=1000)
    phong_chup()
    cao = NV.hinh.THONG_SO[HUONG]['cao']
    den_studio(cao)
    co = may((0.3, -2.0, 1.0), (0, 0, 0.9), lens=85, fstop=1.4)
    for gioi in ('nam', 'nu'):
        r = NV.tao_nhan_vat(HUONG, gioi, xoay_z=-8)
        t = tam_dau(r)
        nhin_may(co, (t.x + 0.3, t.y - 1.85, t.z + 0.02), (t.x, t.y - MAT_TRUOC[HUONG], t.z - 0.07), fstop=2.0)
        for i, ten in enumerate(('vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong', 'binh-thuong')):
            f = 10 + i * 20
            NV.dat_bieu_cam(r, ten, f, chop=False)
            tt = {'vui': 'vui', 'buon': 'buon', 'so': 'so', 'gian': 'gian', 'nguong': 'nguong'}.get(ten)
            NV.tu_the(r, tt or 'dung', f + 4)
        for i, ten in enumerate(('vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong', 'binh-thuong')):
            chup(f'{gioi}-{ten}', 10 + i * 20 + 10)
        an(r)


def phan_c():
    cai_render(w=800, h=1200, trong_suot=True)
    cao = NV.hinh.THONG_SO[HUONG]['cao']
    den_studio(cao)
    may((0, -cao * 3.2, cao * 0.6), (0, 0, cao * 0.56), lens=85)
    for gioi in ('nam', 'nu'):
        r = NV.tao_nhan_vat(HUONG, gioi, xoay_z=-15)
        for i, tt in enumerate(('dung', 'vui', 'buon', 'so', 'vay')):
            NV.tu_the(r, tt, 10 + i * 10)
        for i, tt in enumerate(('dung', 'vui', 'buon', 'so', 'vay')):
            chup(f'{gioi}-{tt}', 10 + i * 10)
        an(r)


def phong_dem(rong=6.0, sau=4.0, cao_tuong=3.0):
    """Phòng tối giản: tường sau, tường trái, sàn gỗ tối, một đèn ngủ ấm (nguồn sáng trong cảnh), cửa sổ trăng lạnh."""
    sàn = K.vuong_bo('san', (rong, sau, 0.05), K.mat_mo('san', '#5A3A28', nham=0.6, cel=False), n=8)
    sàn.location = (0, sau * 0.5 - 1.0, -0.05)
    tuong = K.vuong_bo('tuong', (rong, 0.05, cao_tuong), K.mat_mo('tuong', '#3A2E4A', nham=0.95, cel=False), n=8)
    tuong.location = (0, 1.6, cao_tuong * 0.5)
    tuong.data.materials[0].node_tree.nodes['vien'].outputs[0].default_value = (0, 0, 0, 1)
    sàn.data.materials[0].node_tree.nodes['vien'].outputs[0].default_value = (0, 0, 0, 1)
    # cửa sổ phát sáng lạnh trên tường
    cs = K.vuong_bo('cua-so', (0.42, 0.02, 0.55), K.mat_phat('cua-so-m', '#6F8FD0', 1.6), n=6)
    cs.location = (-1.7, 1.54, 1.75)
    for x in (-1.7,):
        nan = K.vuong_bo('nan', (0.02, 0.03, 0.55), K.mat_mo('nan', '#1A1420', cel=False), n=6)
        nan.location = (x, 1.52, 1.75)
        nan2 = K.vuong_bo('nan2', (0.42, 0.03, 0.02), K.mat_mo('nan', '#1A1420', cel=False), n=6)
        nan2.location = (x, 1.52, 1.75)
    den('AREA', (-1.7, 1.3, 1.75), '#7C9CE0', 180, 0.9, nhin=(0.2, -1.0, 0.6))
    den('AREA', (-2.5, -2.5, 2.2), '#6A78C8', 120, 3.0, nhin=(0, 0.3, 0.7), bong=False)  # ánh trăng dội, rất dịu
    # đèn ngủ: tủ đầu giường + chao phát sáng + đèn điểm
    tu = K.vuong_bo('tu', (0.28, 0.24, 0.3), K.mat_mo('tu', '#4A3226', nham=0.6, cel=False), n=6)
    tu.location = (1.65, 0.9, 0.3)
    chao = K.cau('chao', 0.16, K.mat_phat('chao-m', '#FFD08A', 4.0), scale=(1, 1, 0.9))
    chao.location = (1.65, 0.9, 0.78)
    chao.visible_shadow = False
    chan = K.vien_nang('chan-den', 0.018, 0.16, K.mat_mo('chan-den', '#8A6A40', cel=False), huong=1)
    chan.location = (1.65, 0.9, 0.6)
    den('POINT', (1.65, 0.9, 0.8), '#FFB870', 260, 0.12)
    the_gioi('#120E1C', 1.0)


def phan_d():
    cai_render(res=100)
    phong_dem()
    a = NV.tao_nhan_vat(HUONG, 'nam', vi_tri=(-0.5, 0.2, 0), xoay_z=-15)
    b = NV.tao_nhan_vat(HUONG, 'nu', vi_tri=(0.55, 0.3, 0), xoay_z=20)
    NV.dat_bieu_cam(a, 'ngac-nhien', 1, chop=False)
    NV.dat_bieu_cam(b, 'vui', 1, chop=False)
    NV.tu_the(a, 'vay', 1)
    cao = a.cao
    may((0.0, -2.9, cao * 0.62), (0.05, 0.3, cao * 0.5), lens=32, fstop=1.6)
    chup('khung-1080')


TEX_C = Path(__file__).resolve().parents[4] / 'studio' / 'out' / 'goha-moi' / 'ui' / 'tex' / 'danh-sach-tim'


def _mh_dien_thoai():
    """Màn hình điện thoại: texture đồ hoạ của phần C (nếu có) phát sáng mạnh, là nguồn sáng chính của cảnh cận."""
    m = K.mat_phat('dt-mh-m', '#BFEFFF', 2.5)
    anh = sorted(TEX_C.glob('*.png'))
    if anh:
        N, L = m.node_tree.nodes, m.node_tree.links
        t = N.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(str(anh[0]), check_existing=True)
        mp = N.new('ShaderNodeMapping')  # khung dọc lấy giữa ảnh ngang
        tc = N.new('ShaderNodeTexCoord')
        L.new(tc.outputs['Generated'], mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = (0.32, 1.0, 1.0)
        mp.inputs['Location'].default_value = (0.34, 0.0, 0.0)
        L.new(mp.outputs[0], t.inputs['Vector'])
        p = N['Principled BSDF']
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs[0].default_value = 0.22  # pha trắng xanh cho màn hình sáng đều, không chỉ nét đồ hoạ
        L.new(t.outputs['Color'], mx.inputs[6])
        mx.inputs[7].default_value = K.rgb('#CFF4FF')
        L.new(mx.outputs[2], p.inputs['Emission Color'])
    return m


def _dien_thoai(rig):
    """Điện thoại sáng giữa hai bàn tay: nguồn sáng chính hắt lên tay, ngực, cằm (như s001)."""
    bpy.context.view_layer.update()
    pt = (rig.x['tay_T'].matrix_world.translation + rig.x['tay_P'].matrix_world.translation) / 2
    dau = rig.x['dau_bc'].matrix_world.translation
    vo = K.vuong_bo('dt', (0.045, 0.006, 0.08), K.mat_phat('dt-v', '#9C90C8', 0.6), n=5)
    mh = K.vuong_bo('dt-mh', (0.047, 0.002, 0.083), _mh_dien_thoai(), n=6)
    vo.location = pt + Vector((0, -0.045, 0.06))
    huong = (dau - vo.location).normalized()
    cam = sc.camera.location if sc.camera else vo.location + Vector((0, -1, 0))
    mat_mh = (huong * 0.45 + (cam - vo.location).normalized() * 0.55).normalized()  # hé màn hình về máy: thấy nội dung
    q = (-mat_mh).to_track_quat('-Y', 'Z')
    vo.rotation_mode = mh.rotation_mode = 'QUATERNION'
    vo.rotation_quaternion = mh.rotation_quaternion = q
    mh.location = vo.location + mat_mh * 0.007
    mh.visible_shadow = False
    den('AREA', tuple(vo.location + huong * 0.02), '#BFEFFF', 14.0, 0.09, nhin=tuple(dau), bong=True)
    den('POINT', tuple(vo.location + mat_mh * 0.05 + Vector((0, -0.04, -0.02))), '#A8E4FF', 10.0, 0.08)  # hắt mu tay, ngực
    return vo


def giuong(r):
    """Khung giường cho cận tối (như s001): đầu giường, hai gối, chăn che từ hông xuống có mép ga sáng; hứng ánh điện thoại."""
    bpy.context.view_layer.update()
    h = r.x['hong'].matrix_world.translation
    vat = []
    vat.append(K.vuong_bo('giuong-dau', (1.0, 0.05, 0.42), K.mat_mo('g-go', '#5A4038', nham=0.5, cel=False), n=6))
    vat[-1].location = (h.x, h.y + 0.62, h.z + 0.32)
    for x in (-0.32, 0.32):
        vat.append(K.vuong_bo(f'giuong-goi{x}', (0.27, 0.11, 0.1), K.mat_mo('g-goi', '#E6DED6', nham=0.8, cel=False),
                              n=2.6))
        vat[-1].location = (h.x + x, h.y + 0.46, h.z + 0.2)
    vat.append(K.vuong_bo('giuong-chan', (1.0, 0.6, 0.13), K.mat_mo('g-chan', '#2E3C70', nham=0.85, cel=False), n=3,
                          bien=lambda x, y, z: (x, y, z + 0.06 * math.sin(x * 5.0) * max(0.0, z))))
    vat[-1].location = (h.x, h.y - 0.25, h.z - 0.02)
    vat.append(K.vuong_bo('giuong-ga', (1.0, 0.05, 0.03), K.mat_mo('g-ga', '#E8E2DA', nham=0.8, cel=False), n=3))
    vat[-1].location = (h.x, h.y + 0.02, h.z + 0.11)
    return vat


def phan_e():
    cai_render(res=100, w=1920, h=1080)
    phong_dem()
    for gioi in ('nam', 'nu'):
        r = NV.tao_nhan_vat(HUONG, gioi, vi_tri=(0, 0.2, 0), xoay_z=0)
        NV.tu_the(r, 'cam-dt', 1)
        NV.dat_bieu_cam(r, 'vui' if gioi == 'nu' else 'binh-thuong', 1, chop=False)
        bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update()
        t = tam_dau(r)
        may((t.x + 0.22, t.y - 2.1, t.z - 0.05), (t.x, t.y - MAT_TRUOC[HUONG], t.z - 0.2), lens=50, fstop=2.0)
        dt = _dien_thoai(r)
        vat = giuong(r)
        # tắt đèn phòng: chỉ còn điện thoại (và đèn trong đầu của đèn lồng); đèn ngủ ở xa làm viền ấm rất nhẹ
        for o in (sc.objects if gioi == 'nam' else ()):  # đèn phòng hạ một lần: điện thoại là nguồn chính
            if o.type == 'LIGHT' and o.data.type == 'AREA' and o.data.energy > 20:
                o.data.energy *= 0.7
            elif o.type == 'LIGHT' and o.data.type == 'POINT' and o.data.energy > 100:
                o.data.energy *= 0.2
        the_gioi('#22305A', 5.0)  # ánh đêm xanh rất dịu cho phông, không chiếu mặt
        chup(f'{gioi}-can-toi')
        an(r)
        for o in list(sc.objects):
            if o.name.startswith('dt') or o.name.startswith('giuong') or o.name == 'cam' or (o.type == 'LIGHT' and o.data.energy in (14.0, 10.0) and o.data.type in
                                           ('AREA', 'POINT')):
                bpy.data.objects.remove(o)


def phan_f():
    cai_render(res=50)
    sc.eevee.taa_render_samples = min(SAMPLES, 24)
    phong_dem()
    a = NV.tao_nhan_vat(HUONG, 'nam', vi_tri=(-0.5, 0.2, 0), xoay_z=-12)
    b = NV.tao_nhan_vat(HUONG, 'nu', vi_tri=(0.55, 0.3, 0), xoay_z=18)
    NV.tho(a, 1, 90, chu_ky=3.0)
    NV.tho(b, 1, 90, chu_ky=3.4, pha=1.3)
    NV.tu_chop(a, 1, 90, seed=11)
    NV.tu_chop(b, 1, 90, seed=23)
    NV.quay_dau(a, 1, ngang=0)
    NV.quay_dau(a, 14, ngang=18, cui=-4)
    NV.vay_tay(a, 18, 66, ben='P')
    NV.dat_bieu_cam(a, 'vui', 24)
    NV.quay_dau(a, 70, ngang=6)
    NV.di_tai_cho(b, 1, 40)
    NV.dat_bieu_cam(b, 'ngac-nhien', 44)
    NV.quay_dau(b, 44, ngang=-14, cui=-6)
    NV.dat_bieu_cam(b, 'nguong', 68)
    NV.quay_dau(b, 74, ngang=-20, cui=8)
    cao = a.cao
    co = may((0.0, -2.9, cao * 0.62), (0.05, 0.3, cao * 0.5), lens=32, fstop=1.6)
    sc.frame_start, sc.frame_end = 1, 90
    (OUT / 'khung').mkdir(exist_ok=True)
    for f in range(1, 91):
        sc.frame_set(f)
        sc.render.filepath = str(OUT / 'khung' / f'f{f:03d}.png')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        NHAT_KY.append(f'f{f:03d}\t{time.time() - t:.2f}s')
    print('CHUP xong 90 khung', flush=True)


PHAN_HAM = {'xem': phan_xem, 'a': phan_a, 'b': phan_b, 'c': phan_c, 'd': phan_d, 'e': phan_e, 'f': phan_f}
if __name__ == '__main__':
    PHAN_HAM[PHAN]()
    ghi_nhat_ky()

"""Khối và vật liệu cho nhân vật Goha mới: khối tròn nhẵn như đồ chơi, vật liệu mờ, viền sáng mép, mặt dán atlas.

Mọi khối dựng bằng bmesh quanh gốc của đối tượng (gốc = khớp xoay), rồi gắn vào một trục (empty) của rig.
Màu là hex sRGB; `lin()` đổi sang tuyến tính để màu hiện đúng hex dưới view transform Standard/AgX.
"""
import math
import os

import bmesh
import bpy
import numpy as np

from . import ve_mat


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(h, a=1.0):
    h = h.lstrip('#')
    return (lin(int(h[0:2], 16) / 255), lin(int(h[2:4], 16) / 255), lin(int(h[4:6], 16) / 255), a)


def toi_hon(h, k=0.35):
    """Kéo hex về phía đen k phần (nét vẽ phẳng trên khối)."""
    h = h.lstrip('#')
    return '#' + ''.join(f'{round(int(h[i:i + 2], 16) * (1 - k)):02X}' for i in (0, 2, 4))


def sang_hon(h, k=0.35):
    """Pha hex về phía trắng k phần (dùng cho màu viền)."""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return '#' + ''.join(f'{round(v + (255 - v) * k):02X}' for v in c)


# ------------------------------------------------------------------ lưới
def _ra_obj(ten, bm, m=None, min_=True):
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = min_
    if m is not None:
        me.materials.append(m)
    o = bpy.data.objects.new(ten, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def _cau_bm(seg=40, rings=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    return bm


def cau(ten, r, m, scale=(1, 1, 1), tam=(0, 0, 0), seg=40, rings=20, bien=None):
    """Khối cầu/elip. bien(x, y, z) -> (x, y, z): uốn đỉnh trên mặt cầu đơn vị trước khi co giãn."""
    bm = _cau_bm(seg, rings)
    for v in bm.verts:
        x, y, z = v.co
        if bien:
            x, y, z = bien(x, y, z)
        v.co = (tam[0] + x * r * scale[0], tam[1] + y * r * scale[1], tam[2] + z * r * scale[2])
    return _ra_obj(ten, bm, m)


def vuong_bo(ten, kich, m, n=4.0, tam=(0, 0, 0), seg=40, rings=20, bien=None):
    """Siêu elip (hộp bo tròn): kich = nửa kích thước (x, y, z); n = 2 tròn, càng lớn càng vuông."""
    bm = _cau_bm(seg, rings)
    for v in bm.verts:
        x, y, z = v.co
        s = (abs(x) ** n + abs(y) ** n + abs(z) ** n) ** (1.0 / n)
        x, y, z = x / s, y / s, z / s
        if bien:
            x, y, z = bien(x, y, z)
        v.co = (tam[0] + x * kich[0], tam[1] + y * kich[1], tam[2] + z * kich[2])
    return _ra_obj(ten, bm, m)


def vien_nang(ten, r, dai, m, tam=(0, 0, 0), huong=-1, seg=24, r2=None):
    """Viên nang dọc trục z: từ tam xuống (huong=-1) hoặc lên (+1) dài `dai`; r2 = bán kính đầu kia (thuôn)."""
    r2 = r if r2 is None else r2
    bm = _cau_bm(seg, 12)
    for v in bm.verts:
        x, y, z = v.co
        if z * huong >= 0:  # nửa phía đầu xa
            k = r2
            v.co = (tam[0] + x * k, tam[1] + y * k, tam[2] + z * k + huong * dai)
        else:
            v.co = (tam[0] + x * r, tam[1] + y * r, tam[2] + z * r)
    return _ra_obj(ten, bm, m)


def xuyen(ten, R, r, m, tam=(0, 0, 0), scale=(1, 1, 1), quay=(0, 0, 0), seg=40, seg2=14):
    """Vòng xuyến (torus) nằm trong mặt XY rồi quay."""
    bm = bmesh.new()
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        hang = []
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            hang.append(bm.verts.new((x * scale[0], y * scale[1], z * scale[2])))
        vs.append(hang)
    for i in range(seg):
        for j in range(seg2):
            a, b = vs[i][j], vs[(i + 1) % seg][j]
            c, d = vs[(i + 1) % seg][(j + 1) % seg2], vs[i][(j + 1) % seg2]
            bm.faces.new((a, b, c, d))
    from mathutils import Euler, Matrix
    M = Matrix.Translation(tam) @ Euler(quay, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _ra_obj(ten, bm, m)


def ong_cong(ten, pts, r, m, seg=12, r_cuoi=None):
    """Ống tròn theo đường gấp khúc pts (đã làm mịn), hai đầu bịt cầu: dây mũ, chỏm tóc, quai đèn."""
    cd = bpy.data.curves.new(ten, 'CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = r
    cd.bevel_resolution = 4
    cd.use_fill_caps = True
    sp = cd.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0], c[1], c[2], 1.0)
    sp.order_u = min(4, len(pts))
    sp.use_endpoint_u = True
    sp.resolution_u = seg
    if r_cuoi is not None:  # thuôn: bán kính theo điểm
        for i, p in enumerate(sp.points):
            p.radius = 1.0 + (r_cuoi / r - 1.0) * i / max(1, len(pts) - 1)
    if m is not None:
        cd.materials.append(m)
    o = bpy.data.objects.new(ten, cd)
    bpy.context.scene.collection.objects.link(o)
    return o


def gan(o, cha, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Gắn o vào trục cha ở toạ độ tương đối (cha chưa xoay khi dựng)."""
    o.parent = cha
    o.location = loc
    o.rotation_euler = rot
    return o


def truc(ten, cha=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(ten, None)
    e.empty_display_size = 0.05
    e.rotation_mode = 'XYZ'
    bpy.context.scene.collection.objects.link(e)
    if cha is not None:
        e.parent = cha
    e.location = loc
    return e


# ------------------------------------------------------------------ vật liệu
_CACHE = {}


def _nhom_vien():
    """Nhóm nút chung tính viền sáng mép (fresnel): mọi vật liệu nhân vật dùng; đổi một chỗ là đổi hết."""
    g = bpy.data.node_groups.get('nv-vien')
    if g:
        return g
    g = bpy.data.node_groups.new('nv-vien', 'ShaderNodeTree')
    g.interface.new_socket('Mau', in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket('Ra', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = g.nodes, g.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    lw = N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    p = N.new('ShaderNodeMath')
    p.operation = 'POWER'
    L.new(lw.outputs['Facing'], p.inputs[0])
    p.inputs[1].default_value = 3.0
    k = N.new('ShaderNodeValue')
    k.name = 'k'
    k.outputs[0].default_value = 0.03 if CEL else 0.12
    mk = N.new('ShaderNodeMath')
    mk.operation = 'MULTIPLY'
    L.new(p.outputs[0], mk.inputs[0])
    L.new(k.outputs[0], mk.inputs[1])
    sc = N.new('ShaderNodeVectorMath')
    sc.operation = 'SCALE'
    L.new(gi.outputs['Mau'], sc.inputs[0])
    L.new(mk.outputs[0], sc.inputs['Scale'])
    L.new(sc.outputs[0], go.inputs['Ra'])
    return g


def dat_vien(k=0.12):
    """Độ mạnh viền sáng mép cho mọi nhân vật trong cảnh (0 = tắt)."""
    _nhom_vien().nodes['k'].outputs[0].default_value = k


CEL = os.environ.get('GOHA_NV_CEL', '1') != '0'  # 0 = giữ Principled cũ để so A/B


def _nhom_cel():
    """Đổ bóng cel mềm 3 dải từ ánh sáng thật (Shader to RGB): chỗ tối vẫn tối, bóng ngả tím lạnh, chỗ sáng nhuốm màu đèn,
    viền ấm mảnh chỉ ở mép đang được chiếu. Vào: Mau (màu gốc), Phat (phát sáng cộng thêm). Ra: Shader (Emission)."""
    g = bpy.data.node_groups.get('nv-cel')
    if g:
        return g
    g = bpy.data.node_groups.new('nv-cel', 'ShaderNodeTree')
    g.interface.new_socket('Mau', in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket('Phat', in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N, L = g.nodes, g.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')

    def mth(op, a, b=None):
        nd = N.new('ShaderNodeMath')
        nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]

    def vec(op, a, b, scale=False):
        nd = N.new('ShaderNodeVectorMath')
        nd.operation = op
        L.new(a, nd.inputs[0])
        L.new(b, nd.inputs['Scale' if scale else 1])
        return nd.outputs[0]

    dif = N.new('ShaderNodeBsdfDiffuse')
    s2r = N.new('ShaderNodeShaderToRGB')
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW')
    L.new(s2r.outputs['Color'], bw.inputs[0])
    lum = bw.outputs[0]
    muc = mth('SUBTRACT', 1.0, mth('EXPONENT', mth('MULTIPLY', lum, -3.0)))
    ramp = N.new('ShaderNodeValToRGB')
    ramp.name = 'dai'
    cr = ramp.color_ramp
    cr.interpolation = 'LINEAR'
    diem = [(0.0, 0.0), (0.035, 0.17), (0.13, 0.21), (0.22, 0.56), (0.42, 0.62), (0.55, 0.96), (1.0, 1.0)]
    while len(cr.elements) < len(diem):
        cr.elements.new(0.5)
    for e, (x, v) in zip(sorted(cr.elements, key=lambda e: e.position), diem):
        e.position = x
        e.color = (v, v, v, 1)
    L.new(muc, ramp.inputs[0])
    v = ramp.outputs['Color']
    vf = N.new('ShaderNodeRGBToBW')
    L.new(v, vf.inputs[0])
    v1 = vf.outputs[0]
    # màu đèn kéo về trắng để màu gốc vẫn đọc được dưới đèn màu
    sac = vec('SCALE', s2r.outputs['Color'], mth('DIVIDE', 1.0, mth('ADD', lum, 0.0005)), scale=True)
    mw = N.new('ShaderNodeMix')
    mw.data_type = 'RGBA'
    mw.inputs[0].default_value = 0.55
    mw.inputs[6].default_value = (1, 1, 1, 1)
    L.new(sac, mw.inputs[7])
    bong = N.new('ShaderNodeRGB')
    bong.name = 'bong'
    bong.outputs[0].default_value = rgb('#8C7AB4')
    mb = N.new('ShaderNodeMix')
    mb.data_type = 'RGBA'
    L.new(v1, mb.inputs[0])
    L.new(bong.outputs[0], mb.inputs[6])
    L.new(mw.outputs[2], mb.inputs[7])
    c1 = vec('MULTIPLY', gi.outputs['Mau'], mb.outputs[2])
    c2 = vec('SCALE', c1, mth('MULTIPLY', v1, 1.1), scale=True)
    # viền ấm mảnh ở mép phía có đèn
    lw = N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.22
    sm = N.new('ShaderNodeMapRange')
    sm.interpolation_type = 'SMOOTHSTEP'
    L.new(muc, sm.inputs['Value'])
    sm.inputs['From Min'].default_value = 0.18
    sm.inputs['From Max'].default_value = 0.6
    k = N.new('ShaderNodeValue')
    k.name = 'k_vien'
    k.outputs[0].default_value = 0.85
    vr_k = mth('MULTIPLY', mth('MULTIPLY', mth('POWER', lw.outputs['Facing'], 4.0), sm.outputs[0]), k.outputs[0])
    vm = N.new('ShaderNodeRGB')
    vm.outputs[0].default_value = rgb('#FFD8A0')
    vr = vec('MULTIPLY', vm.outputs[0], mw.outputs[2])
    vien = vec('SCALE', vr, vr_k, scale=True)
    tong = vec('ADD', vec('ADD', c2, gi.outputs['Phat']), vien)
    em = N.new('ShaderNodeEmission')
    L.new(tong, em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    L.new(em.outputs[0], go.inputs['Shader'])
    return g


def cel_hoa(m):
    """Nối nhánh màu gốc và phát sáng đang vào Principled sang nhóm cel (Principled để lại, không nối, làm dự phòng)."""
    if not CEL:
        return m
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']

    def nguon(sock):
        if sock.links:
            return sock.links[0].from_socket
        c = N.new('ShaderNodeRGB')
        c.outputs[0].default_value = tuple(sock.default_value)
        return c.outputs[0]
    g = N.new('ShaderNodeGroup')
    g.node_tree = _nhom_cel()
    L.new(nguon(p.inputs['Base Color']), g.inputs['Mau'])
    L.new(nguon(p.inputs['Emission Color']), g.inputs['Phat'])
    L.new(g.outputs['Shader'], N['Material Output'].inputs['Surface'])
    return m


def _chi_tiet(N, L):
    """Hệ số tối (0..1) cho chi tiết vẽ phẳng trên bề mặt, bật theo thuộc tính đối tượng:
    bo_on/bo_z/bo_n = gân bo dọc dưới mức z (gấu áo, cổ tay) + đường may ngang ở mép dải;
    tui_on/tui_a/tui_c = mũi chỉ đứt quãng viền trong túi áo (toạ độ x, z của túi)."""
    def mth(op, a, b=None):
        nd = N.new('ShaderNodeMath')
        nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]

    def thuoc(ten):
        a = N.new('ShaderNodeAttribute')
        a.attribute_type = 'OBJECT'
        a.attribute_name = ten
        return a.outputs['Fac']
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])
    x, y, z = sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z']
    goc = mth('ARCTAN2', y, x)
    gan = mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('ABSOLUTE', mth('SINE', mth('MULTIPLY', goc, thuoc('bo_n')))), 3.2))
    gan = mth('MAXIMUM', gan, 0.0)
    trong = mth('MULTIPLY', thuoc('bo_on'), mth('LESS_THAN', z, thuoc('bo_z')))
    may = mth('MULTIPLY', thuoc('bo_on'), mth('LESS_THAN', mth('ABSOLUTE', mth('SUBTRACT', z, thuoc('bo_z'))), 0.004))
    u = mth('DIVIDE', x, mth('MAXIMUM', thuoc('tui_a'), 0.001))
    w = mth('DIVIDE', z, mth('MAXIMUM', thuoc('tui_c'), 0.001))
    d = mth('POWER', mth('ADD', mth('POWER', mth('ABSOLUTE', u), 4.0), mth('POWER', mth('ABSOLUTE', w), 4.0)), 0.25)
    vong = mth('MULTIPLY', mth('GREATER_THAN', d, 0.72), mth('LESS_THAN', d, 0.785))
    dut = mth('GREATER_THAN', mth('FRACT', mth('MULTIPLY', mth('ARCTAN2', w, u), 8.0)), 0.45)
    chi = mth('MULTIPLY', mth('MULTIPLY', vong, dut), thuoc('tui_on'))
    toi = mth('MAXIMUM', mth('MAXIMUM', mth('MULTIPLY', gan, trong), may), chi)
    return mth('SUBTRACT', 1.0, mth('MULTIPLY', toi, 0.24))


def mat_mo(ten, mau, nham=0.62, vien=None, tu_sang=0.0, sss=0.0, cel=True):
    """cel=False: giữ Principled (dùng cho bối cảnh thử). Vật liệu mờ nhẵn (nhựa/vải đồ chơi). Nút RGB 'mau' giữ màu gốc để đổi Look; 'vien' là màu viền mép."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']
    c = N.new('ShaderNodeRGB')
    c.name = 'mau'
    c.outputs[0].default_value = rgb(mau)
    ct = N.new('ShaderNodeVectorMath')
    ct.operation = 'SCALE'
    L.new(c.outputs[0], ct.inputs[0])
    L.new(_chi_tiet(N, L), ct.inputs['Scale'])
    L.new(ct.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = nham
    p.inputs['Specular IOR Level'].default_value = 0.35
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss
        p.inputs['Subsurface Radius'].default_value = (0.08, 0.035, 0.02)
        p.inputs['Subsurface Scale'].default_value = 0.05
    vc = N.new('ShaderNodeRGB')
    vc.name = 'vien'
    vc.outputs[0].default_value = rgb(vien or sang_hon(mau, 0.45))
    gv = N.new('ShaderNodeGroup')
    gv.node_tree = _nhom_vien()
    L.new(vc.outputs[0], gv.inputs[0])
    if tu_sang:
        ad = N.new('ShaderNodeVectorMath')
        ad.operation = 'MULTIPLY_ADD'
        L.new(c.outputs[0], ad.inputs[0])
        ad.inputs[1].default_value = (tu_sang,) * 3
        L.new(gv.outputs[0], ad.inputs[2])
        L.new(ad.outputs[0], p.inputs['Emission Color'])
    else:
        L.new(gv.outputs[0], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 1.0
    return cel_hoa(m) if cel else m


def mat_phat(ten, mau, manh=3.0):
    """Vật tự phát sáng (màn hình điện thoại, hạt đèn)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    p.inputs['Emission Color'].default_value = rgb(mau)
    p.inputs['Emission Strength'].default_value = manh
    return m


def mat_net(mau, manh=0.35, ten='net'):
    """Vật liệu vỏ viền (inverted hull): chỉ thấy mặt trong, phát sáng nhẹ thành nét viền sáng quanh khối.
    Nút RGB 'mau' giữ màu để đổi Look."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']
    c = N.new('ShaderNodeRGB')
    c.name = 'mau'
    c.outputs[0].default_value = rgb(mau)
    L.new(c.outputs[0], p.inputs['Base Color'])
    L.new(c.outputs[0], p.inputs['Emission Color'])
    p.inputs['Roughness'].default_value = 1.0
    p.inputs['Specular IOR Level'].default_value = 0.0
    p.inputs['Emission Strength'].default_value = manh
    m.use_backface_culling = True
    if hasattr(m, 'use_backface_culling_shadow'):
        m.use_backface_culling_shadow = True
    return m


def net_vien(o, m, day=0.007):
    """Nét viền quanh khối bằng vỏ phình ra lật pháp tuyến (đọc dáng trong tối, kiểu nét vẽ 2D). m = mat_net(...)."""
    if o.type != 'MESH' or m is None:
        return o
    o.data.materials.append(m)
    s = o.modifiers.new('net', 'SOLIDIFY')
    s.thickness = day
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = len(o.data.materials) - 1
    s.use_even_offset = True
    return o


# ------------------------------------------------------------------ mặt dán atlas
def anh_atlas(huong, gioi, n):
    key = ('atlas', huong, gioi, n)
    if key in _CACHE and _CACHE[key][0].name in bpy.data.images:
        return _CACHE[key]
    mau, sang = ve_mat.atlas(huong, gioi, n)
    N = mau.shape[0]
    im = bpy.data.images.new(f'mat-{huong}-{gioi}', N, N, alpha=True)
    im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(mau.ravel())
    im.pack()
    s4 = np.concatenate([sang, np.ones(sang.shape[:2] + (1,), np.float32)], axis=2)
    ims = bpy.data.images.new(f'sang-{huong}-{gioi}', N, N, alpha=False)
    ims.pixels.foreach_set(s4.ravel())
    ims.pack()
    _CACHE[key] = (im, ims)
    return im, ims


def mat_mat(ten, huong, gioi, nen, R, z0=0.0, n=640, kieu='da', vien=None, k_sang=2.6, tu_sang=0.16):
    """Vật liệu mặt: atlas chiếu thẳng theo trục -Y của đối tượng (mặt nhìn về -Y), tâm mặt ở (0, z0), bán kính R.

    Nút Value 'bc' = số ô biểu cảm (0..15, khoá kiểu hằng). kieu='giay' (đèn lồng): nền giấy tự phát sáng theo nút
    Value 'den' và nút RGB 'mau_den', nét mực đè lên. Trả về vật liệu."""
    im, ims = anh_atlas(huong, gioi, n)
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']

    def mth(op, a, b=None):
        nd = N.new('ShaderNodeMath')
        nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]

    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])
    u = mth('ADD', mth('DIVIDE', sp.outputs['X'], 2 * R), 0.5)
    v = mth('ADD', mth('DIVIDE', mth('SUBTRACT', sp.outputs['Z'], z0), 2 * R), 0.5)
    bc = N.new('ShaderNodeValue')
    bc.name = 'bc'
    bc.outputs[0].default_value = 0.0
    bcr = mth('FLOOR', mth('ADD', bc.outputs[0], 0.5))  # làm tròn: lỡ khoá bị nội suy vẫn ra đúng một ô
    col = mth('FLOORED_MODULO', bcr, 4.0)
    row = mth('FLOOR', mth('DIVIDE', mth('ADD', bcr, 0.01), 4.0))
    au = mth('DIVIDE', mth('ADD', col, mth('MAXIMUM', mth('MINIMUM', u, 0.999), 0.001)), 4.0)
    av = mth('DIVIDE', mth('ADD', row, mth('MAXIMUM', mth('MINIMUM', v, 0.999), 0.001)), 4.0)
    cb = N.new('ShaderNodeCombineXYZ')
    L.new(au, cb.inputs['X'])
    L.new(av, cb.inputs['Y'])
    t1 = N.new('ShaderNodeTexImage')
    t1.image = im
    t1.extension = 'CLIP'
    t1.interpolation = 'Linear'
    t2 = N.new('ShaderNodeTexImage')
    t2.image = ims
    t2.extension = 'CLIP'
    t2.interpolation = 'Linear'
    L.new(cb.outputs[0], t1.inputs['Vector'])
    L.new(cb.outputs[0], t2.inputs['Vector'])
    trong = mth('MULTIPLY', mth('MULTIPLY', mth('GREATER_THAN', u, 0.0), mth('LESS_THAN', u, 1.0)),
                mth('MULTIPLY', mth('GREATER_THAN', v, 0.0), mth('LESS_THAN', v, 1.0)))
    spn = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Normal'], spn.inputs[0])
    mr = N.new('ShaderNodeMapRange')
    L.new(spn.outputs['Y'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = -0.02
    mr.inputs['From Max'].default_value = -0.3
    mask = mth('MULTIPLY', trong, mr.outputs[0])
    a = mth('MULTIPLY', t1.outputs['Alpha'], mask)
    nenc = N.new('ShaderNodeRGB')
    nenc.name = 'mau'
    nenc.outputs[0].default_value = rgb(nen)
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(a, mix.inputs[0])
    L.new(nenc.outputs[0], mix.inputs[6])
    L.new(t1.outputs['Color'], mix.inputs[7])
    L.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Specular IOR Level'].default_value = 0.35
    # phát sáng: đốm sáng mắt, nước mắt, má (ảnh 'sang') + viền mép + (đèn lồng) nền giấy sáng
    gs = N.new('ShaderNodeVectorMath')
    gs.operation = 'SCALE'
    L.new(t2.outputs['Color'], gs.inputs[0])
    L.new(mth('MULTIPLY', mask, k_sang), gs.inputs['Scale'])
    vc = N.new('ShaderNodeRGB')
    vc.name = 'vien'
    vc.outputs[0].default_value = rgb(vien or sang_hon(nen, 0.4))
    gv = N.new('ShaderNodeGroup')
    gv.node_tree = _nhom_vien()
    L.new(vc.outputs[0], gv.inputs[0])
    tong = N.new('ShaderNodeVectorMath')
    tong.operation = 'ADD'
    L.new(gs.outputs[0], tong.inputs[0])
    L.new(gv.outputs[0], tong.inputs[1])
    if kieu == 'giay':
        p.inputs['Roughness'].default_value = 0.9
        den = N.new('ShaderNodeValue')
        den.name = 'den'
        den.outputs[0].default_value = 1.0
        mden = N.new('ShaderNodeRGB')
        mden.name = 'mau_den'
        mden.outputs[0].default_value = rgb(nen)  # lụa phát sáng đúng màu phe
        tint = N.new('ShaderNodeRGB')
        tint.name = 'tint'  # sắc theo cảm xúc (trắng = trung tính), khoá trong rig._den_khoa
        tint.outputs[0].default_value = (1, 1, 1, 1)
        lw = N.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.5
        # lụa sáng ở giữa, sậm ở mép (độ dày lụa) -> ra khối
        mat_giua = mth('ADD', 0.28, mth('MULTIPLY', mth('SUBTRACT', 1.0, lw.outputs['Facing']), 0.6))
        # 10 múi lụa: sáng giữa múi, tối dần về đường nan (vẽ phẳng, không dựng hình học)
        # cos: giữa mặt (hướng −Y) nằm giữa một múi, đường nan không chẻ đôi khuôn mặt
        g = mth('ABSOLUTE', mth('COSINE', mth('MULTIPLY', mth('ARCTAN2', sp.outputs['Y'], sp.outputs['X']), 4.0)))
        # 8 múi nhạt + nan tre mảnh thấy qua lụa (vẽ phẳng)
        nan = mth('MAXIMUM', mth('SUBTRACT', 1.0, mth('MULTIPLY', g, 14.0)), 0.0)
        # vùng nét mặt (ô mặt, chỉ phía trước): nan mờ đi để khi xoay đầu nan không chạy qua giữa hai mắt
        mvung = N.new('ShaderNodeMapRange')
        L.new(mth('MAXIMUM', mth('ABSOLUTE', mth('SUBTRACT', u, 0.5)), mth('ABSOLUTE', mth('SUBTRACT', v, 0.5))),
              mvung.inputs['Value'])
        mvung.inputs['From Min'].default_value = 0.3
        mvung.inputs['From Max'].default_value = 0.46
        mvung.inputs['To Min'].default_value = 1.0
        mvung.inputs['To Max'].default_value = 0.0
        nan = mth('MULTIPLY', nan, mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('MULTIPLY', mvung.outputs[0], mask), 0.85)))
        mui = mth('MULTIPLY', mth('ADD', 0.62, mth('MULTIPLY', mth('POWER', g, 0.4), 0.38)),
                  mth('SUBTRACT', 1.0, mth('MULTIPLY', nan, 0.7)))
        kk = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', mat_giua, den.outputs[0]), mth('SUBTRACT', 1.0, a)), mui)
        tron = N.new('ShaderNodeValue')
        tron.name = 'tron'  # 0 = màu lụa, 1 = màu cảm xúc: giận ra đỏ cam cả trên lụa xanh (không nhân ra nâu)
        tron.outputs[0].default_value = 0.0
        mt0 = N.new('ShaderNodeMix')
        mt0.data_type = 'RGBA'
        L.new(tron.outputs[0], mt0.inputs[0])
        L.new(mden.outputs[0], mt0.inputs[6])
        L.new(tint.outputs[0], mt0.inputs[7])
        # lõi sáng bên trong: phần nhìn thẳng ánh màu cảm xúc nhẹ, rìa giữ nguyên màu lụa phe
        loi = N.new('ShaderNodeVectorMath')
        loi.operation = 'SCALE'
        L.new(tint.outputs[0], loi.inputs[0])
        L.new(mth('MULTIPLY', mth('MULTIPLY', mth('POWER', mth('SUBTRACT', 1.0, lw.outputs['Facing']), 2.0),
                                  tron.outputs[0]), mth('MULTIPLY', den.outputs[0], 0.5)), loi.inputs['Scale'])
        gd = N.new('ShaderNodeVectorMath')
        gd.operation = 'SCALE'
        L.new(mt0.outputs[2], gd.inputs[0])
        L.new(kk, gd.inputs['Scale'])
        bm = N.new('ShaderNodeVectorMath')  # màu nền (phần cel) cũng tối ở đường nan
        bm.operation = 'SCALE'
        L.new(mix.outputs[2], bm.inputs[0])
        L.new(mui, bm.inputs['Scale'])
        L.new(bm.outputs[0], p.inputs['Base Color'])
        t3 = N.new('ShaderNodeVectorMath')
        t3.operation = 'ADD'
        L.new(tong.outputs[0], t3.inputs[0])
        t4 = N.new('ShaderNodeVectorMath')
        t4.operation = 'ADD'
        L.new(gd.outputs[0], t4.inputs[0])
        L.new(loi.outputs[0], t4.inputs[1])
        L.new(t4.outputs[0], t3.inputs[1])
        L.new(t3.outputs[0], p.inputs['Emission Color'])
    else:
        p.inputs['Roughness'].default_value = 0.55
        p.inputs['Subsurface Weight'].default_value = 0.12
        p.inputs['Subsurface Radius'].default_value = (0.08, 0.035, 0.02)
        p.inputs['Subsurface Scale'].default_value = 0.05
        ts = N.new('ShaderNodeVectorMath')
        ts.operation = 'MULTIPLY_ADD'
        L.new(mix.outputs[2], ts.inputs[0])
        ts.inputs[1].default_value = (tu_sang,) * 3
        L.new(tong.outputs[0], ts.inputs[2])
        L.new(ts.outputs[0], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 1.0
    return cel_hoa(m)

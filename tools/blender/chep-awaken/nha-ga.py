"""Chép thử nội bộ (không đăng): cảnh nhà ga 5:02 kiểu awaken. Chạy:
blender -b --factory-startup --python-exit-code 1 -P nha-ga.py -- <ra.png> [--res 100] [--anim a b] [--spp 48]
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
RES = int(argv[argv.index('--res') + 1]) if '--res' in argv else 100
SPP = int(argv[argv.index('--spp') + 1]) if '--spp' in argv else 48
ANIM = (int(argv[argv.index('--anim') + 1]), int(argv[argv.index('--anim') + 2])) if '--anim' in argv else None
FONT = Path(__file__).resolve().parents[3] / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def mat(name, col, rough=0.7, emit=0.0, metal=0.0, spec=0.3, nodes=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if emit:
        p.inputs['Emission Color'].default_value = lin(col)
        p.inputs['Emission Strength'].default_value = emit
    if nodes:
        nodes(m.node_tree, p)
    return m


def brick_mat(name, c1, c2, mortar, scale, ratio=2.0, rough=0.85, sq=False, face='z'):
    def f(nt, p):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale,) * 3
        b = nt.nodes.new('ShaderNodeTexBrick')
        b.inputs['Color1'].default_value = lin(c1)
        b.inputs['Color2'].default_value = lin(c2)
        b.inputs['Mortar'].default_value = lin(mortar)
        b.inputs['Mortar Size'].default_value = 0.03
        b.inputs['Brick Width'].default_value = 1.0 if sq else ratio
        b.inputs['Row Height'].default_value = 1.0 if sq else 0.5
        b.inputs['Bias'].default_value = 0.0
        if sq:
            b.offset = 0.0
        sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        cb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(tc.outputs['Object'], sp.inputs[0])
        a, b_ = {'z': ('X', 'Y'), 'x': ('Y', 'Z'), 'y': ('X', 'Z')}[face]
        nt.links.new(sp.outputs[a], cb.inputs['X'])
        nt.links.new(sp.outputs[b_], cb.inputs['Y'])
        nt.links.new(cb.outputs[0], mp.inputs[0])
        nt.links.new(mp.outputs[0], b.inputs['Vector'])
        nt.links.new(b.outputs['Color'], p.inputs['Base Color'])
    return mat(name, c1, rough, nodes=f)


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def box(name, loc, size, m, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    return link(o, parent)


def cyl(name, loc, r, h, m, parent=None, rot=(0, 0, 0), seg=24, base=False):
    """cylinder along local Z; centred, or base at the origin when base=True."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((0, 0, h / 2 if base else 0)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    return link(o, parent)


def ball(name, loc, r, m, parent=None, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location, o.scale = loc, scale
    return link(o, parent)


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    return link(o, parent)


def text(name, s, loc, size, m, parent=None, extrude=0.0, align='CENTER', rot=(math.pi / 2, 0, 0), bevel=0.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.extrude, cu.bevel_depth = s, size, extrude, bevel
    cu.align_x, cu.align_y = align, 'CENTER'
    cu.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    return link(o, parent)


def strut(bm, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r, depth=d.length,
                          matrix=Matrix.Translation((a + b) / 2) @ rot)


# ---------------------------------------------------------------- vật liệu
M_BRICK = brick_mat('gach', '#A5402F', '#7E2C24', '#2A1618', 1.1, face='x')
M_BRICK2 = brick_mat('gach2', '#B04A38', '#8A3228', '#2A1618', 1.1, face='y')
M_TILE = brick_mat('san', '#9A7B66', '#8A6C58', '#4A3A30', 1.6, sq=True, rough=0.55)
M_IRON = mat('sat', '#0E1816', 0.45, metal=0.5)
M_GOLD = mat('vang', '#C79A3A', 0.35, metal=0.8)
M_BOARD = mat('bang', '#0C1A17', 0.5)
M_TEAL = mat('teal-tau', '#17A896', 0.55)
M_CREAM = mat('kem', '#C9B994', 0.6)
M_AMBER = mat('cua-sang', '#FFB060', 1, emit=1.2)
M_AMBER_D = mat('cua-toi', '#A56A38', 1, emit=0.6)
M_DARK = mat('toi', '#15121A', 0.6)
M_STONE = mat('da', '#2A2630', 0.6)
M_PLATE = mat('mep-san', '#6B5B54', 0.7)
M_WHITE_LN = mat('vach', '#F2EFEA', 0.6, emit=0.4)
M_SUIT = mat('do-bay', '#14A592', 0.55, spec=0.45)
M_SUIT_D = mat('do-bay-toi', '#0B6E64', 0.6)
M_HEAD = mat('dau-cau', '#0A0A10', 0.12, spec=1.0)
M_EYE = mat('mat', '#FFFFFF', 1, emit=6)
M_GLOVE = mat('gang', '#101014', 0.5)
M_TEXT_TEAL = mat('chu-teal', '#33D8C0', 0.3, emit=0.9)
M_TEXT_SIDE = mat('chu-teal-toi', '#0F7168', 0.5)
M_TEXT_AMB = mat('chu-ban', '#EBD9A2', 0.4, emit=1.6)
M_TEXT_WHITE = mat('chu-trang', '#F4F4F4', 0.4, emit=1.8)
M_RED = mat('chu-do', '#FF6A5E', 0.4, emit=1.8)
M_LABEL = mat('nhan-teal', '#5FE0CC', 0.5, emit=1.2)
M_FACE = mat('mat-dong-ho', '#EFE6CC', 0.5, emit=0.4)
M_GREEN = mat('chau-cay', '#2E8A52', 0.7)
M_POT = mat('chau', '#1D6E66', 0.6)
M_WOOD = mat('go', '#3B2A24', 0.6)
M_PAPER = mat('giay', '#EDE6D6', 0.6)

# ---------------------------------------------------------------- hình học nhà ga
box('san', (-2, 12, -0.15), (18, 40, 0.3), M_TILE)
box('mep-ga', (1.95, 12, -0.12), (0.3, 40, 0.3), M_PLATE)
for dx in (0.0, 0.32):  # hai vạch trắng mép ga
    box('vach', (1.55 + dx, 12, 0.005), (0.07, 40, 0.01), M_WHITE_LN)
box('duong-ray', (5, 12, -1.1), (8, 40, 0.3), M_DARK)
box('tuong-trai', (-7.5, 12, 3.2), (0.4, 40, 7), M_BRICK)
box('tuong-sau', (-1, 24, 3.2), (24, 0.4, 7), M_BRICK2)
box('tuong-phai-xa', (9.5, 14, 3.2), (0.4, 30, 7), M_BRICK)
box('chan-tuong', (-7.2, 12, 0.35), (0.4, 40, 0.7), M_STONE)
for y in (3.5, 9.5, 15.5):  # cửa vòm tường trái
    box('cua-vom', (-7.25, y, 1.4), (0.2, 1.8, 2.6), M_AMBER_D)
    cyl('vom', (-7.25, y, 2.7), 0.9, 0.2, M_AMBER_D, rot=(0, math.pi / 2, 0))
    box('khung-doc', (-7.15, y - 1.0, 2.0), (0.3, 0.25, 4.2), M_STONE)
    box('khung-doc', (-7.15, y + 1.0, 2.0), (0.3, 0.25, 4.2), M_STONE)
    box('cot-tuong', (-7.1, y + 3.0, 3.2), (0.5, 0.7, 7), M_STONE)
# sảnh phía sau: cửa vòm sáng + biển + cửa nhỏ
box('cua-sau', (0.4, 23.7, 1.7), (2.6, 0.2, 3.4), M_AMBER)
cyl('vom-sau', (0.4, 23.7, 3.3), 1.3, 0.2, M_AMBER, rot=(math.pi / 2, 0, 0))
box('khung-vom', (-1.0, 23.6, 2.0), (0.25, 0.3, 4.2), M_STONE)
box('khung-vom', (1.8, 23.6, 2.0), (0.25, 0.3, 4.2), M_STONE)
box('o-sau', (0.4, 23.5, 1.7), (0.06, 0.1, 3.4), M_DARK)
box('o-sau', (0.4, 23.5, 2.4), (2.6, 0.1, 0.06), M_DARK)
box('bien-news', (0.4, 23.5, 3.55), (3.3, 0.2, 0.4), M_BOARD)
text('news', 'NEWS · SNACKS', (0.4, 23.38, 3.55), 0.28, M_TEXT_AMB)
box('bien-tic', (0.4, 23.4, 5.6), (1.6, 0.2, 0.4), M_BOARD)
text('tic', 'TICKETS', (0.4, 23.28, 5.6), 0.24, M_TEXT_AMB)
box('cua-phai', (4.6, 23.7, 1.4), (2.0, 0.2, 2.8), M_AMBER_D)
for k in range(4):
    cyl('lo-khoa', (4.0 + k * 0.4, 23.55, 1.0), 0.07, 0.1, M_DARK, rot=(math.pi / 2, 0, 0))
# ghế dài, hành lý, chậu cây
box('ghe', (-0.2, 15.5, 0.45), (3.2, 0.7, 0.14), M_WOOD)
for gx in (-1.6, 1.2):
    box('chan-ghe', (gx, 15.5, 0.22), (0.1, 0.6, 0.45), M_IRON)
box('hanh-ly', (-0.3, 17.8, 0.4), (1.5, 0.7, 0.8), mat('hl', '#1B2430', 0.7))
box('hanh-ly2', (-1.0, 18.6, 0.5), (1.0, 0.6, 1.0), mat('hl2', '#3A2A22', 0.7))
cyl('chau', (3.6, 14.2, 0.0), 0.35, 0.6, M_POT, base=True)
for k in range(5):
    a = k * 1.26
    ball('la', (3.6 + 0.2 * math.cos(a), 14.2 + 0.2 * math.sin(a), 0.95), 0.22, M_GREEN)


def cot(x, y, r, h):
    cyl('cot', (x, y, 0), r, h, M_IRON, base=True)
    cyl('dai-vang', (x, y, 0.95), r * 1.18, 0.16, M_GOLD, base=True)
    box('de-cot', (x, y, 0.35), (r * 3.2, r * 3.2, 0.7), M_IRON)
    box('de-vang', (x, y, 0.72), (r * 3.4, r * 3.4, 0.08), M_GOLD)
    cyl('dau-cot', (x, y, h - 0.2), r * 1.4, 0.25, M_IRON, base=True)


cot(-1.15, 4.4, 0.32, 7.0)
cot(0.3, 13.0, 0.17, 6.5)
cot(2.0, 20, 0.2, 6.5)
cot(-5.5, 11, 0.25, 6.5)
cot(-5.5, 20, 0.25, 6.5)

# ---------------------------------------------------------------- mái vòm kính (khung sắt, bóng đổ xuống sàn)
bm = bmesh.new()
RX, RZ, ZB = 8.5, 5.4, 6.0


def arc(y, t):
    a = math.pi * t
    return (-1 - RX * math.cos(a), y, ZB + RZ * math.sin(a))


ribs = list(range(-2, 28, 2))
N = 20
for y in ribs:
    for i in range(N):
        strut(bm, arc(y, i / N), arc(y, (i + 1) / N), 0.1)
for i in range(0, N, 2):
    for y0, y1 in zip(ribs[:-1], ribs[1:]):
        strut(bm, arc(y0, i / N), arc(y1, (i + 1) / N), 0.06)
        strut(bm, arc(y0, (i + 1) / N), arc(y1, i / N), 0.06)
for i in range(1, N, 3):
    strut(bm, arc(-2, i / N), arc(25, i / N), 0.045)
roof = bpy.data.meshes.new('mai')
bm.to_mesh(roof)
bm.free()
roof.materials.append(M_IRON)
link(bpy.data.objects.new('mai', roof))


# ---------------------------------------------------------------- bảng + đồng hồ + toa tàu
def bang_chu(x, y, z, w, h):
    box('bang', (x, y, z), (w, 0.3, h), M_BOARD)
    for sx in (-1, 1):
        box('vien-v', (x + sx * (w / 2 - 0.05), y - 0.16, z), (0.07, 0.02, h - 0.05), M_GOLD)
    for sz in (-1, 1):
        box('vien-v2', (x, y - 0.16, z + sz * (h / 2 - 0.05)), (w - 0.05, 0.02, 0.07), M_GOLD)


bang_chu(0.5, 12.2, 4.6, 6.2, 1.7)
box('nhan-1his', (-1.95, 12.0, 4.6), (1.2, 0.04, 1.15), M_LABEL)
text('1his', '1 HIS', (-1.95, 11.95, 4.6), 0.55, M_BOARD)
text('ontime', 'ON TIME', (1.2, 11.98, 4.65), 0.5, M_TEXT_AMB)
box('thanh-treo', (0.3, 12.4, 6.2), (0.1, 0.1, 2.0), M_IRON)

bang_chu(4.3, 14.5, 3.2, 4.5, 3.2)
for k, (ten, plat, st) in enumerate((('HIS', '1', 'ON TIME'), ('HERS', '2', 'DELAYED'))):
    z = 3.8 - k * 0.9
    text('tau', ten, (2.4, 14.3, z), 0.45, M_TEXT_AMB, align='LEFT')
    text('plat', plat, (4.2, 14.3, z), 0.45, M_TEXT_AMB)
    text('st', st, (5.0, 14.3, z), 0.45, M_RED if k else M_TEXT_AMB, align='LEFT')
text('hdr', 'TRAIN      PLAT   STATUS', (3.6, 14.3, 4.55), 0.22, M_TEXT_AMB)

CK = (3.0, 17.0, 8.3)  # đồng hồ lớn
cyl('vanh-dh', CK, 1.55, 0.4, M_GOLD, rot=(math.pi / 2, 0, 0))
cyl('mat-dh', (CK[0], CK[1] - 0.22, CK[2]), 1.4, 0.1, M_FACE, rot=(math.pi / 2, 0, 0))
for k in range(12):
    a = k * math.pi / 6
    box('vach-gio', (CK[0] + 1.2 * math.sin(a), CK[1] - 0.3, CK[2] + 1.2 * math.cos(a)), (0.08, 0.04, 0.22), M_DARK,
        rot=(0, -a, 0))
box('kim-gio', (CK[0] - 0.35, CK[1] - 0.3, CK[2] - 0.05), (0.8, 0.05, 0.1), M_DARK, rot=(0, 0.1, 0))
box('kim-phut', (CK[0] + 0.15, CK[1] - 0.3, CK[2] + 0.4), (0.1, 0.05, 1.1), M_DARK, rot=(0, -0.2, 0))
text('central', 'CENTRAL', (CK[0], CK[1] - 0.29, CK[2] + 0.55), 0.17, M_DARK)
cyl('vom-arr', (CK[0] + 0.3, CK[1] - 0.2, CK[2] - 1.9), 1.9, 0.3, M_BOARD, rot=(math.pi / 2, 0, 0))
box('cat-arr', (CK[0] + 0.3, CK[1] - 0.2, CK[2] - 3.1), (4.5, 0.4, 1.4), M_BOARD)
text('arr', 'ARRIVALS', (CK[0] + 0.3, CK[1] - 0.45, CK[2] - 2.4), 0.62, M_GOLD)
for dx in (-1.2, 1.2):
    ball('den-treo', (CK[0] + dx, CK[1] - 1.0, CK[2] - 3.7), 0.18, M_AMBER)

box('toa-duoi', (5.4, 9.5, 0.5), (4.6, 12, 2.4), M_TEAL)  # toa tàu bên phải
box('toa-tren', (5.4, 9.5, 3.0), (4.6, 12, 2.9), M_CREAM)
box('soc-vang', (3.11, 9.5, 1.8), (0.06, 12, 0.14), M_GOLD)
box('mui-toa', (5.4, 9.5, 4.5), (4.9, 12.2, 0.2), M_IRON)
for y in (6.0, 9.3, 12.6):
    box('cua-so', (3.08, y, 3.3), (0.06, 2.4, 1.5), M_AMBER)
    box('khung-cs', (3.07, y, 3.3), (0.04, 2.55, 1.65), M_GOLD)
box('khoang-his', (3.2, 6.4, 1.0), (0.3, 2.4, 2.0), M_TEAL)
text('toa-his', 'HIS', (3.02, 6.4, 0.9), 0.7, M_GOLD, rot=(math.pi / 2, 0, -math.pi / 2))


# ---------------------------------------------------------------- nhân vật
def nhan_vat(ten, x, y, yaw, tay_trai_len=True, tay_phai_len=True):
    r = empty(ten, (x, y, 0))
    r.rotation_euler = (0, 0, yaw)
    for sx in (-1, 1):
        cyl('chan', (sx * 0.11, 0, 0.1), 0.095, 0.8, M_SUIT, r, base=True)
        box('giay', (sx * 0.11, -0.05, 0.05), (0.17, 0.3, 0.1), M_GLOVE, r)
    cyl('than', (0, 0, 0.82), 0.2, 0.65, M_SUIT, r, base=True)
    ball('hong', (0, 0, 0.88), 0.21, M_SUIT, r, scale=(1, 0.9, 0.8))
    ball('vai', (0, 0, 1.47), 0.21, M_SUIT, r, scale=(1.2, 0.9, 0.55))
    cyl('that-lung', (0, 0, 1.0), 0.205, 0.07, M_GLOVE, r, base=True)
    box('the-ten', (0.1, -0.2, 1.3), (0.1, 0.02, 0.05), M_SUIT_D, r)
    cyl('co', (0, 0, 1.52), 0.09, 0.1, M_SUIT_D, r, base=True)
    ball('dau', (0, 0, 1.82), 0.29, M_HEAD, r)
    for sx in (-1, 1):  # mắt cười: cung ngược
        cu = bpy.data.curves.new('mat', 'CURVE')
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', 0.02, 2
        sp = cu.splines.new('POLY')
        sp.points.add(8)
        for i in range(9):
            t = (i / 8 - 0.5) * 2
            sp.points[i].co = (t * 0.045, 0, 0.03 * (1 - t * t), 1)
        cu.materials.append(M_EYE)
        eo = bpy.data.objects.new('mat', cu)
        eo.location = (sx * 0.1, -0.272, 1.86)
        link(eo, r)
    ball('phan-chieu', (-0.13, -0.2, 1.96), 0.022, M_EYE, r, scale=(1, 0.5, 1.2))
    arms = []
    for sx, up in ((-1, tay_trai_len), (1, tay_phai_len)):
        sh = empty('vai', (sx * 0.25, 0, 1.43), r)
        cyl('canh-tay', (0, 0, 0), 0.075, 0.4, M_SUIT, sh, base=True)
        ball('khop', (0, 0, 0), 0.085, M_SUIT, sh)
        el = empty('khuyu', (0, 0, 0.4), sh)
        cyl('cang-tay', (0, 0, 0), 0.068, 0.36, M_SUIT, el, base=True)
        ball('khuyu-b', (0, 0, 0), 0.075, M_SUIT, el)
        ball('gang', (0, 0, 0.4), 0.085, M_GLOVE, el)
        arms.append((sx, up, sh, el))
    return r, arms


def tao_dang(arms, t, ph):
    for sx, up, sh, el in arms:
        w = math.sin(t * 2 * math.pi * 1.6 + ph + (0 if sx > 0 else 1.4))
        if up:  # giơ tay mừng
            sh.rotation_euler = (math.radians(-6 + 5 * w), math.radians(sx * (38 + 8 * w)), 0)
            el.rotation_euler = (0, math.radians(sx * -(32 + 12 * w)), 0)
        else:
            sh.rotation_euler = (math.radians(25), math.radians(sx * 170), 0)
            el.rotation_euler = (math.radians(75), 0, 0)


A, armsA = nhan_vat('A', -1.35, 5.9, 0.18, tay_trai_len=True, tay_phai_len=False)
B, armsB = nhan_vat('B', 0.7, 6.2, -0.12)
C, armsC = nhan_vat('C', -1.1, 9.0, 0.0, tay_trai_len=False, tay_phai_len=True)
bia = box('bia', (0.3, -0.42, 1.0), (0.5, 0.03, 0.66), M_WOOD, parent=A)
box('giay', (0, -0.02, 0), (0.42, 0.02, 0.58), M_PAPER, bia)
ball('mu', (0, 0, 1.95), 0.3, M_SUIT_D, C, scale=(1, 1, 0.5))

# ---------------------------------------------------------------- máy + số liệu nổi trong cảnh
cam_data = bpy.data.cameras.new('cam')
cam_data.lens = 24
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 3.5
cam_data.dof.focus_distance = 7.0
CAM = bpy.data.objects.new('cam', cam_data)
link(CAM)
sc.camera = CAM
tx = text('95', '95%', (0, -0.72, -3.2), 0.62, M_TEXT_TEAL, CAM, extrude=0.05, rot=(0, 0, 0), bevel=0.012)
tx2 = text('95b', '95%', (0.012, -0.732, -3.24), 0.62, M_TEXT_SIDE, CAM, extrude=0.05, rot=(0, 0, 0), bevel=0.012)
sub = text('sub', 'HIS · WITH A PARTNER', (0, -1.08, -3.2), 0.17, M_TEXT_WHITE, CAM, rot=(0, 0, 0))

# ---------------------------------------------------------------- ánh sáng
w = bpy.data.worlds.new('troi')
w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = lin('#B58AA0')
bg.inputs['Strength'].default_value = 0.3
sc.world = w
sun = bpy.data.lights.new('mat-troi', 'SUN')
sun.energy = 3.2
sun.color = lin('#FFC890')[:3]
sun.angle = math.radians(1.5)
so = bpy.data.objects.new('mat-troi', sun)
so.rotation_euler = (math.radians(58), math.radians(-12), math.radians(-60))
link(so)


def den(name, kind, loc, col, power, size, tgt=None):
    d = bpy.data.lights.new(name, kind)
    d.color, d.energy = lin(col)[:3], power
    if kind == 'AREA':
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    if tgt:
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return link(o)


den('quay-sang', 'AREA', (0.4, 20, 2.0), '#FFA860', 700, 3.0, (0.4, 10, 1.5))
den('ban-doc', 'AREA', (0.5, 10.5, 5.6), '#FFE2B0', 300, 3.0, (0.5, 11, 0.5))
den('lanh', 'AREA', (-6, 6, 4), '#6F8CFF', 300, 4.0, (0, 8, 1.5))
den('xanh-toa', 'AREA', (1.4, 5, 2.5), '#FFB070', 90, 2.0, (-1, 8, 1.2))
den('trang-ca', 'AREA', (-0.2, 1.5, 2.2), '#FFF0DC', 60, 3.0, (-0.5, 8.0, 1.4))

# ---------------------------------------------------------------- render
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = RES
sc.render.fps = 30
sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = -0.9
sc.eevee.taa_render_samples = SPP
sc.eevee.use_raytracing = True
sc.render.use_compositing = True
nt = bpy.data.node_groups.new('toa-sang', 'CompositorNodeTree')
sc.compositing_node_group = nt
vao = nt.nodes.new('CompositorNodeRLayers')
g = nt.nodes.new('CompositorNodeGlare')
for k, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.4), ('Strength', 0.3), ('Size', 0.6)):
    if k in g.inputs:
        try:
            g.inputs[k].default_value = v
        except TypeError:
            pass
nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
out = nt.nodes.new('NodeGroupOutput')
nt.links.new(vao.outputs['Image'], g.inputs['Image'])
nt.links.new(g.outputs['Image'], out.inputs[0])


def dat(f, tong=90):
    t = (f - 1) / (tong - 1)
    CAM.location = (0.2 + 0.3 * t, -0.2 + 0.35 * t, 1.55 + 0.02 * math.sin(t * 6))
    tg = Vector((0.55 + 0.35 * t, 12, 2.3))
    CAM.rotation_euler = (tg - CAM.location).to_track_quat('-Z', 'Y').to_euler()
    k = min(1.0, t / 0.7)
    tx2.data.body = tx.data.body = f'{round(95 * (1 - (1 - k) ** 2)) if ANIM else 95}%'
    for r0, arms, ph, dy in ((A, armsA, 0.0, 0.05), (B, armsB, 1.2, 0.07), (C, armsC, 2.1, 0.04)):
        r0.location.z = abs(math.sin(t * 2 * math.pi * 1.6 + ph)) * dy if ANIM else 0
        tao_dang(arms, t, ph)


if ANIM:
    a, b = ANIM
    for f in range(a, b + 1):
        dat(f)
        sc.frame_set(f)
        sc.render.filepath = f'{OUT}_{f:04d}.png'
        bpy.ops.render.render(write_still=True)
        print('KHUNG', f, flush=True)
else:
    dat(1)
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

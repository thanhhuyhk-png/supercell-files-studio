"""Chép thử nội bộ: cảnh phòng ngủ đêm (khung mẫu s222). Không đăng, không dùng thương mại.

Chạy: blender -b --factory-startup --python-exit-code 1 -P phong-ngu.py -- --out <thư mục> [--res 50] [--samples 48]
        [--frame 45] [--anim] [--tag vong1]
Ghi: <out>/<tag>.png (một khung) hoặc <out>/anim/f_####.png (--anim, 90 khung 30 fps).
Cảnh dựng bằng khối cơ bản; vị trí đồ đạc đặt theo toạ độ điểm ảnh của khung mẫu qua hàm P(px, py, Y).
"""
import math
import os
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

# ---------------------------------------------------------------- tham số
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None, cast=str):
    if name in argv:
        return cast(argv[argv.index(name) + 1])
    return default


OUT = Path(arg('--out', '<THU_MUC_DU_AN>/studio/out/chep-awaken/phong-ngu'))
RES = arg('--res', 50, int)
SAMPLES = arg('--samples', 48, int)
FRAME = arg('--frame', 45, int)
TAG = arg('--tag', 'khung')
ANIM = '--anim' in argv
W, H = 1920, 1080
FONT = Path(__file__).resolve().parents[3] / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'

# ---------------------------------------------------------------- tiện ích
def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h, a=1.0):
    h = h.lstrip('#')
    return (srgb2lin(int(h[0:2], 16) / 255), srgb2lin(int(h[2:4], 16) / 255), srgb2lin(int(h[4:6], 16) / 255), a)


def mat(col, rough=0.65, emit=None, es=0.0, metal=0.0, coat=0.0, ten='m', cull=False, tex=None):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(col)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if coat:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.08
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(emit)
        p.inputs['Emission Strength'].default_value = es
    if tex is not None:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = tex
        m.node_tree.links.new(t.outputs['Color'], p.inputs['Base Color'])
        m.node_tree.links.new(t.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = es
    m.use_backface_culling = cull
    return m


def sang(col, es=3.0, ten='sang'):
    """Vật tự phát sáng (đèn, màn hình, nút)."""
    return mat('#000000', rough=1.0, emit=col, es=es, ten=ten)


COLL = bpy.context.scene.collection


def link(o, parent=None):
    COLL.objects.link(o)
    if parent is not None:
        par(o, parent)
    return o


def par(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def obj(ten, me, m, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, smooth=True):
    if smooth:
        me.shade_smooth()
    me.materials.append(m)
    o = bpy.data.objects.new(ten, me)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    return link(o, parent)


def box(ten, size, loc, m, bevel=0.01, rot=(0, 0, 0), parent=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    o = obj(ten, me, m, loc, rot, parent=parent, smooth=False)
    if bevel:
        b = o.modifiers.new('bv', 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.limit_method = 'ANGLE'
        if smooth:
            me.shade_smooth()
    return o


def cyl(ten, r, h, loc, m, r2=None, rot=(0, 0, 0), seg=24, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return obj(ten, me, m, loc, rot, parent=parent)


def sph(ten, r, loc, m, scale=(1, 1, 1), seg=32, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return obj(ten, me, m, loc, rot, scale, parent=parent)


def plane(ten, size, loc, m, rot=(0, 0, 0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(size[0] * 2, size[1] * 2, 1), verts=bm.verts)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    uv = me.uv_layers.new(name='UV')
    return obj(ten, me, m, loc, rot, parent=parent, smooth=False)


def seg_between(ten, a, b, r, m, parent=None):
    """Hình trụ từ điểm a tới điểm b (toạ độ thế giới)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl(ten, r, d.length, (a + b) / 2, m, parent=parent)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def empty(ten, loc, parent=None):
    o = bpy.data.objects.new(ten, None)
    o.location = loc
    link(o, None)
    if parent is not None:
        par(o, parent)
    return o


def pixels_to_image(ten, arr):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(ten, w, h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    lin = np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
    rgba[..., :3] = lin
    im.pixels.foreach_set(rgba[::-1].ravel())  # ảnh Blender tính từ dưới lên
    im.pack()
    return im


def hexf(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


def vline(a, x0, y0, x1, y1, col, w=2):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 2
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = y0 + (y1 - y0) * i / n
        a[int(max(0, y - w / 2)):int(y + w / 2) + 1, int(max(0, x - w / 2)):int(x + w / 2) + 1] = col


def ve_vanh(a, cx, cy, r, col, w=3):
    h, ww = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:ww]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    a[np.abs(d - r) < w / 2] = col


# ---------------------------------------------------------------- khởi tạo
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = RES
sc.render.fps = 30
ee = sc.eevee
ee.taa_render_samples = SAMPLES
ee.use_raytracing = True
ee.use_shadows = True
ee.use_volumetric_shadows = True
ee.volumetric_samples = 48
try:
    ee.shadow_pool_size = '1024'
except (AttributeError, TypeError):
    pass
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.frame_start, sc.frame_end = 1, 90

# Camera: đặt cao 1,22 m, cúi 5,7 độ, ống kính 35 mm, dội DOF nhẹ lấy nét nhân vật.
CAM = Vector((0.0, -3.0, 1.22))
PITCH = math.radians(5.7)
cd = bpy.data.cameras.new('cam')
cd.lens = 35
cd.clip_end = 200
cd.dof.use_dof = True
cd.dof.aperture_fstop = 3.2
cd.dof.focus_distance = 3.1
cam = bpy.data.objects.new('cam', cd)
COLL.objects.link(cam)
cam.location = CAM
cam.rotation_euler = (math.pi / 2 - PITCH, 0, 0)
sc.camera = cam
bpy.context.view_layer.update()
RMAT = cam.matrix_world.to_3x3()


def P(px, py, Y):
    """Điểm thế giới nằm trên mặt phẳng y=Y, chiếu ra điểm ảnh (px, py) của khung 1920x1080."""
    nx, ny = (px - 960) / 960, -(py - 540) / 540
    d = RMAT @ Vector((nx * 18 / 35, ny * 18 / 35 * 9 / 16, -1))
    t = (Y - CAM.y) / d.y
    return CAM + d * t


# ---------------------------------------------------------------- vật liệu chính
M = dict(
    tuong=mat('#1a2138', 0.92, ten='tuong'),
    tuong_toi=mat('#161c2e', 0.92, ten='tuong2'),
    tran=mat('#8a7a62', 0.9, ten='tran'),
    ve_chan=mat('#d8cdb8', 0.7, ten='vechan'),
    den=mat('#0a0a10', 0.35, coat=0.3, ten='den'),
    den_tho=mat('#101018', 0.6, ten='dentho'),
    go_toi=mat('#2a1810', 0.5, ten='gotoi'),
    go_sang=mat('#6e4526', 0.5, ten='gosang'),
    xanh_thang=mat('#142e9a', 0.85, emit='#1a3cc0', es=0.5, ten='duvet'),
    duvet_tren=mat('#454c88', 0.9, emit='#3a4296', es=0.3, ten='duvet2'),
    goi=mat('#d9d9e2', 0.8, emit='#cfd0e0', es=0.25, ten='goi'),
    kem=mat('#f3dfae', 0.7, emit='#f6dca0', es=3.2, ten='chup'),
    vang=mat('#c9a14a', 0.35, metal=0.8, ten='vang'),
    do_khan=mat('#5c1a22', 0.85, ten='khan'),
    chan_ghe=mat('#16161d', 0.5, metal=0.4, ten='changhe'),
    lon=mat('#2e8a3a', 0.4, metal=0.3, ten='lon'),
    lon_mui=mat('#b9e07a', 0.5, emit='#b9e07a', es=0.4, ten='lonmui'),
    xanh_led=sang('#8ff6e4', 2.2, 'led'),
)

# ---------------------------------------------------------------- phòng
# Sàn: ván gỗ; ấm bên phải (đèn ngủ), tối lục bên trái (ánh màn hình).
mf = bpy.data.materials.new('san')
mf.use_nodes = True
nt = mf.node_tree
pb = nt.nodes['Principled BSDF']
pb.inputs['Roughness'].default_value = 0.45
brick = nt.nodes.new('ShaderNodeTexBrick')
brick.inputs['Scale'].default_value = 5.0
brick.inputs['Mortar Size'].default_value = 0.004
brick.inputs['Mortar Smooth'].default_value = 0.2
brick.inputs['Brick Width'].default_value = 2.6
brick.inputs['Row Height'].default_value = 0.25
brick.inputs['Bias'].default_value = 0.0
brick.inputs['Color1'].default_value = hexrgb('#6a3a1c')
brick.inputs['Color2'].default_value = hexrgb('#4a2812')
brick.inputs['Mortar'].default_value = hexrgb('#22120a')
nt.links.new(brick.outputs['Color'], pb.inputs['Base Color'])
san = plane('san', (6.0, 6.0), (0.0, 0.0, 0.0), mf)
# toạ độ UV mặc định của lưới phẳng đủ cho vân ván; xoay để ván chạy theo trục x

box('tran', (7.0, 8.0, 0.1), (0.0, 0.5, 2.85), M['tran'], bevel=0)
box('tuong-sau', (3.4, 0.1, 2.9), (1.05, 3.75, 1.4), M['tuong'], bevel=0)
box('tuong-ho', (1.9, 0.1, 2.9), (-1.5, 0.55, 1.4), M['tuong_toi'], bevel=0)         # góc lõm bên trái (bàn, poster)
box('tuong-hong-trai', (0.1, 3.3, 2.9), (-0.55, 2.15, 1.4), M['tuong_toi'], bevel=0)   # tường nối, có rèm
box('tuong-phai', (0.1, 8.0, 2.9), (2.65, 1.0, 1.4), M['tuong'], bevel=0)
box('tuong-tran-trai', (0.1, 6.0, 2.9), (-3.0, 0.0, 1.4), M['tuong_toi'], bevel=0)
# phào chân tường
box('phao-sau', (3.4, 0.03, 0.12), (1.05, 3.69, 0.06), M['ve_chan'], bevel=0.004)
box('phao-phai', (0.03, 5.0, 0.12), (2.6, 1.2, 0.06), M['ve_chan'], bevel=0.004)
box('phao-ho', (1.9, 0.03, 0.12), (-1.5, 0.49, 0.06), M['ve_chan'], bevel=0.004)
box('phao-tran-sau', (3.4, 0.03, 0.08), (1.05, 3.69, 2.76), M['ve_chan'], bevel=0.004)

# ---- Bàn máy tính (trái)
bantop = box('ban-mat', (1.7, 0.95, 0.05), (-1.85, 0.0, 0.76), M['den'], bevel=0.008)
box('ban-hop', (0.5, 0.9, 0.72), (-2.45, 0.02, 0.36), M['den_tho'], bevel=0.01)
box('ban-chan', (0.05, 0.85, 0.72), (-1.0, 0.0, 0.36), M['den_tho'], bevel=0.005)
box('ban-led', (0.012, 0.9, 0.012), (-1.0, 0.0, 0.73), M['xanh_led'], bevel=0.0)
box('ban-led2', (1.65, 0.012, 0.012), (-1.85, -0.46, 0.73), M['xanh_led'], bevel=0.0)

# màn hình 1: đồ thị đường (xanh đêm + vạch dọc + đường tím)
a = np.zeros((300, 520, 3), dtype=np.float32)
a[:] = hexf('#0c1034')
for x in range(10, 520, 22):
    a[:, x:x + 1] = hexf('#1c2570')
rng = np.random.default_rng(7)
ys = 210 + np.cumsum(rng.normal(0, 14, 40))
ys = np.clip(ys, 120, 250)
for i in range(39):
    vline(a, 10 + i * 13, ys[i] - (i * 0.9), 10 + (i + 1) * 13, ys[i + 1] - ((i + 1) * 0.9), hexf('#8a7af0'), 3)
im1 = pixels_to_image('scr1', a)
# màn hình 2: radar
b = np.zeros((420, 360, 3), dtype=np.float32)
b[:] = hexf('#06141a')
for r in (40, 80, 120, 160):
    ve_vanh(b, 180, 210, r, hexf('#1fb8a0'), 4)
vline(b, 180, 50, 180, 370, hexf('#137a6c'), 2)
vline(b, 20, 210, 340, 210, hexf('#137a6c'), 2)
for (bx, by) in ((120, 170), (215, 250), (170, 285), (230, 150)):
    b[by - 4:by + 5, bx - 4:bx + 5] = hexf('#7af0d8')
im2 = pixels_to_image('scr2', b)

# vị trí theo ảnh mẫu: màn 1 px 0-295, py 392-612 ở Y=0.45; màn 2 px 300-455, py 380-578
A, B = P(-10, 395, 0.45), P(298, 612, 0.45)
mw, mh = B.x - A.x, A.z - B.z
cx1, cz1 = (A.x + B.x) / 2, (A.z + B.z) / 2
box('man1-khung', (mw + 0.04, 0.04, mh + 0.04), (cx1, 0.50, cz1), M['den'], bevel=0.008, rot=(0, 0, math.radians(-4)))
plane('man1', (mw / 2, mh / 2), (cx1, 0.475, cz1), mat('#000000', 1.0, emit='#ffffff', es=0.9, tex=im1, ten='man1m'),
      rot=(math.pi / 2, 0, math.radians(-4)))
A, B = P(303, 382, 0.4), P(458, 576, 0.4)
mw2, mh2 = B.x - A.x, A.z - B.z
cx2, cz2 = (A.x + B.x) / 2, (A.z + B.z) / 2
box('man2-khung', (mw2 + 0.04, 0.04, mh2 + 0.04), (cx2, 0.43, cz2), M['den'], bevel=0.008, rot=(0, 0, math.radians(-12)))
plane('man2', (mw2 / 2, mh2 / 2), (cx2 + 0.002, 0.39, cz2), mat('#000000', 1.0, emit='#ffffff', es=1.0, tex=im2, ten='man2m'),
      rot=(math.pi / 2, 0, math.radians(-12)))
cyl('man2-chan', 0.012, 0.18, (cx2 + 0.02, 0.45, 0.86), M['den_tho'])
box('man2-de', (0.12, 0.08, 0.01), (cx2 + 0.02, 0.45, 0.775), M['den_tho'], bevel=0.003)
# bàn phím + nút hồng/trắng
kb = P(380, 640, 0.15)
box('banphim', (0.34, 0.12, 0.012), (kb.x, 0.15, 0.79), M['den_tho'], bevel=0.003, rot=(0, 0, math.radians(-8)))
for i, (dx, dy, col) in enumerate(((-0.1, -0.02, '#f2a1c6'), (-0.04, 0.0, '#e9e9f2'), (0.02, -0.02, '#f2a1c6'),
                                   (0.1, 0.01, '#e9e9f2'), (0.14, -0.02, '#f2a1c6'), (-0.14, 0.02, '#e9e9f2'))):
    box(f'phim{i}', (0.035, 0.016, 0.006), (kb.x + dx, 0.15 + dy, 0.8), sang(col, 1.4), bevel=0.002)
# chồng lon xanh (3-2-1)
c0 = P(55, 640, -0.1)
for row, n in enumerate((3, 2, 1)):
    for i in range(n):
        x = c0.x + (i - (n - 1) / 2) * 0.1
        z = 0.785 + 0.06 + row * 0.12
        cyl(f'lon{row}{i}', 0.042, 0.115, (x, -0.1, z), M['lon'], seg=20)
        box(f'lonmui{row}{i}', (0.018, 0.004, 0.035), (x, -0.145, z), M['lon_mui'], bevel=0.0, smooth=False)

# poster NIGHT CIRCUIT (trên tường hõm, y=0.49)
po = np.zeros((560, 400, 3), dtype=np.float32)
g = np.linspace(0, 1, 560)[:, None]
po[:] = (hexf('#8c2c2c')[None, None, :] * (1 - g[..., None]) + hexf('#c85a34')[None, None, :] * g[..., None])
for r in (35, 62, 88, 114, 142, 172):
    ve_vanh(po, 200, 175, r, hexf('#dcb24a'), 3)
imp = pixels_to_image('poster', po)
pA, pB = P(20, 0, 0.49), P(295, 375, 0.49)
pw, ph = pB.x - pA.x, pA.z - pB.z
pcx, pcz = (pA.x + pB.x) / 2, (pA.z + pB.z) / 2
plane('poster', (pw / 2, ph / 2), (pcx, 0.485, pcz), mat('#000000', 0.9, emit='#ffffff', es=0.55, tex=imp, ten='posterm'),
      rot=(math.pi / 2, 0, 0))
fnt = bpy.data.fonts.load(str(FONT))
for txt, py_, size, col in (('NIGHT', 290, 0.105, '#c9e08a'), ('CIRCUIT', 335, 0.088, '#dfe7a0')):
    cu = bpy.data.curves.new(txt, 'FONT')
    cu.body = txt
    cu.font = fnt
    cu.size = size
    cu.extrude = 0.002
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    pt = P(170, py_, 0.48)
    o = bpy.data.objects.new(txt, cu)
    o.location = (pt.x, 0.478, pt.z)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(sang(col, 1.3, 'chu'))
    COLL.objects.link(o)

# ---- Ghế xoay (quay lưng, to và đen) đứng phía sau nhân vật
GY = 0.35
ghe = P(655, 610, GY)
box('ghe-lung', (0.52, 0.09, 0.90), (ghe.x, GY, ghe.z), M['den'], bevel=0.04)
box('ghe-khan', (0.55, 0.13, 0.30), (ghe.x - 0.01, GY, ghe.z + 0.52), M['do_khan'], bevel=0.05)
box('ghe-khan2', (0.44, 0.15, 0.13), (ghe.x - 0.02, GY, ghe.z + 0.37), M['do_khan'], bevel=0.05)
seat = P(590, 845, GY)
box('ghe-nem', (0.66, 0.60, 0.10), (seat.x, GY + 0.06, seat.z), M['den'], bevel=0.04)
cyl('ghe-tru', 0.03, 0.50, (seat.x, GY + 0.06, seat.z - 0.30), M['chan_ghe'])
for i in range(5):
    an = math.radians(72 * i + 12)
    ex, ey = seat.x + 0.39 * math.cos(an), GY + 0.06 + 0.39 * math.sin(an)
    seg_between(f'ghe-chan{i}', (seat.x, GY + 0.06, 0.09), (ex, ey, 0.05), 0.022, M['chan_ghe'])
    sph(f'ghe-banh{i}', 0.035, (ex, ey, 0.04), M['den_tho'])
# gối tròn xanh/trắng để trên ghế phía sau
gp = P(470, 770, 0.15)
sph('goi-tron', 0.11, (gp.x, 0.15, gp.z), mat('#3b4f92', 0.8, ten='goitron'), scale=(1, 0.8, 0.55))
sph('goi-tron2', 0.07, (gp.x + 0.07, 0.1, gp.z + 0.03), mat('#cfd3e6', 0.8, ten='goitron2'), scale=(1, 0.8, 0.5))

# ---- Rèm cửa sổ (trên tường nối)
for i, (cx_px, w_px) in enumerate(((545, 80), (730, 70))):
    A, B = P(cx_px - w_px / 2, 0, 3.0), P(cx_px + w_px / 2, 0, 3.0)
    box(f'rem{i}', (B.x - A.x, 0.08, 2.4), ((A.x + B.x) / 2, 3.0, 1.55), mat('#0e101c', 0.95, ten='rem'), bevel=0.01)
wA, wB = P(640, 90, 3.05), P(668, 300, 3.05)
box('cuaso', (wB.x - wA.x, 0.03, wA.z - wB.z), ((wA.x + wB.x) / 2, 3.02, (wA.z + wB.z) / 2), sang('#d7a45a', 0.7, 'cuaso'), bevel=0)
rA, rB = P(500, 78, 3.0), P(790, 78, 3.0)
seg_between('rem-thanh', (rA.x, 2.95, rA.z), (rB.x, 2.95, rB.z), 0.012, M['den_tho'])

# ---- Giường (phải)
bed_x0, bed_x1, bed_y0, bed_y1 = 0.3, 1.8, 1.05, 3.62
box('giuong-khung', (bed_x1 - bed_x0 + 0.1, bed_y1 - bed_y0, 0.25), ((bed_x0 + bed_x1) / 2, (bed_y0 + bed_y1) / 2, 0.22), M['go_toi'], bevel=0.015)
hb = P(1362, 485, 3.55)
box('dau-giuong', (bed_x1 - bed_x0 + 0.12, 0.06, 0.62), ((bed_x0 + bed_x1) / 2, 3.58, 0.97), M['go_toi'], bevel=0.02)
box('nem', (bed_x1 - bed_x0, bed_y1 - bed_y0 - 0.1, 0.22), ((bed_x0 + bed_x1) / 2, (bed_y0 + bed_y1) / 2, 0.46), M['goi'], bevel=0.04)
# chăn: lưới có gợn sóng
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=60, y_segments=90, size=1.0)
me = bpy.data.meshes.new('chan-tren')
for v in bm.verts:
    u, w = v.co.x, v.co.y
    v.co.x = (bed_x0 - 0.02) + (u + 1) / 2 * (bed_x1 - bed_x0 + 0.04)
    v.co.y = bed_y0 + (w + 1) / 2 * (3.0 - bed_y0)
    v.co.z = 0.6 + 0.045 * noise.fractal(Vector((v.co.x * 3.5, v.co.y * 2.2, 3.0)), 1.0, 2.0, 4) \
        + 0.03 * math.sin(v.co.x * 9 + v.co.y * 3)
bm.to_mesh(me)
bm.free()
obj('chan-tren', me, M['duvet_tren'], (0, 0, 0))
box('chan-treo-truoc', (bed_x1 - bed_x0 + 0.06, 0.05, 0.40), ((bed_x0 + bed_x1) / 2, bed_y0 - 0.01, 0.42), M['xanh_thang'], bevel=0.02)
box('chan-treo-phai', (0.05, 2.0, 0.40), (bed_x1 + 0.0, (bed_y0 + 3.0) / 2, 0.42), M['xanh_thang'], bevel=0.02)
g1, g2 = P(1235, 500, 3.2), P(1430, 505, 3.2)
box('goi1', (0.44, 0.34, 0.14), (g1.x, 3.28, 0.78), M['goi'], bevel=0.05, rot=(0, 0, math.radians(2)))
box('goi2', (0.50, 0.34, 0.16), (g2.x, 3.28, 0.8), M['goi'], bevel=0.05, rot=(0, 0, math.radians(-2)))

# ---- Tủ đầu giường, đèn ngủ, khung ảnh
tu = P(1695, 640, 3.0)
box('tu', (0.55, 0.50, 0.62), (tu.x, 3.2, 0.33), M['go_toi'], bevel=0.012)
box('tu-mat', (0.57, 0.52, 0.03), (tu.x, 3.2, 0.655), M['go_sang'], bevel=0.008)
box('tu-ngan', (0.45, 0.01, 0.17), (tu.x, 2.94, 0.45), mat('#1f130d', 0.5, ten='ngan'), bevel=0.004)
sph('tu-nut', 0.016, (tu.x, 2.925, 0.45), M['vang'])
lamp = P(1672, 580, 3.2)
cyl('den-de', 0.07, 0.03, (lamp.x, 3.2, 0.69), M['den_tho'])
cyl('den-than', 0.012, 0.28, (lamp.x, 3.2, 0.84), M['vang'])
chup = cyl('den-chup', 0.115, 0.17, (lamp.x, 3.2, 1.02), M['kem'], r2=0.075)
fr = P(1730, 565, 3.0)
box('khung-anh', (0.14, 0.02, 0.16), (fr.x, 3.06, 0.74), M['den_tho'], bevel=0.006)
box('khung-anh-in', (0.11, 0.005, 0.13), (fr.x, 3.048, 0.74), sang('#44b7a8', 0.8), bevel=0.0)
sph('khung-anh-do', 0.03, (fr.x - 0.012, 3.044, 0.76), sang('#2b2b34', 0.5), scale=(1, 0.2, 1))

# ---------------------------------------------------------------- nhân vật (khối mềm, cầu đen, hoodie teal)
HX, HZ = 0.04, 1.66
M_head = mat('#0b0b15', 0.12, coat=0.6, ten='dau')
M_teal = mat('#2aa9a2', 0.55, emit='#2aa9a2', es=0.45, ten='teal')
M_teal_d = mat('#1b8f8b', 0.55, emit='#1b8f8b', es=0.35, ten='teald')
M_teal_l = mat('#3ebdb5', 0.55, emit='#3ebdb5', es=0.5, ten='teall')
M_quan = mat('#858ba3', 0.6, emit='#858ba3', es=0.3, ten='quan')
M_tay = mat('#4a4a5e', 0.5, emit='#4a4a5e', es=0.2, ten='tay')
M_day = mat('#e7e1f2', 0.5, emit='#e7e1f2', es=0.5, ten='day')
M_mat = mat('#000000', 1.0, emit='#eef0f7', es=4.0, ten='mat')
OUTLINE = {}


def vien(o, col, es=0.8, day=0.011):
    """Viền sáng nhẹ quanh khối: bản sao phình ra, chỉ vẽ mặt sau."""
    mo = OUTLINE.get(col)
    if mo is None:
        mo = OUTLINE[col] = mat('#000000', 1.0, emit=col, es=es, cull=True, ten='vien')
    o.data.materials.append(mo)
    s = o.modifiers.new('vien', 'SOLIDIFY')
    s.thickness = day
    s.offset = 1
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = len(o.data.materials) - 1 - 0
    s.material_offset = 1 if len(o.data.materials) == 2 else len(o.data.materials) - 1


root = empty('nv-goc', (0, 0, 0))
nguc = empty('nv-nguc', (0.02, 0.0, 0.78), root)           # trục thở: nở nhẹ theo chiều cao
nguc.rotation_mode = 'XYZ'

torso = box('ao', (0.46, 0.22, 0.58), (0.02, 0.0, 1.07), M_teal, bevel=0.07, parent=nguc)
vien(torso, '#a8d8c0')
box('ao-gau', (0.50, 0.24, 0.08), (0.02, 0.0, 0.82), M_teal_d, bevel=0.03, parent=nguc)
tui = box('ao-tui', (0.34, 0.02, 0.24), (0.02, -0.116, 0.96), M_teal_l, bevel=0.012, parent=nguc)
sph('mui-tui', 0.02, (0.02, -0.12, 0.84), M_teal_l, scale=(8, 0.4, 0.5), parent=nguc)
# mũ áo: vòng cổ + lòng tối
co = bpy.data.objects.new('ao-co', bpy.data.meshes.new('torus'))
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.17, radius2=0.19, depth=0.10)
bm.to_mesh(co.data)
bm.free()
co.data.shade_smooth()
co.data.materials.append(M_teal_l)
co.location = (0.02, 0.0, 1.35)
co.scale = (1.0, 0.75, 1.0)
link(co, nguc)
sph('co-trong', 0.17, (0.02, -0.01, 1.355), mat('#12606a', 0.8, emit='#12606a', es=0.2, ten='cotrong'),
    scale=(1.0, 0.7, 0.2), parent=nguc)
for dx, tip in ((-0.065, '#bda3c9'), (0.04, '#bda3c9')):
    seg_between('day-rut', (0.02 + dx, -0.12, 1.24), (0.02 + dx, -0.12, 1.07), 0.008, M_day, parent=nguc)
    sph('dau-day', 0.012, (0.02 + dx, -0.12, 1.065), mat(tip, 0.5, emit=tip, es=0.3, ten='dauday'), scale=(1, 1, 1.6), parent=nguc)

# đầu (cầu đen) + mắt
dau = empty('nv-dau', (HX, 0.0, HZ), root)
cau = sph('dau-cau', 0.265, (HX, 0.0, HZ), M_head, seg=64, parent=dau)
vien(cau, '#8a8470', 0.7, 0.006)
eyes = []
for side in (-1, 1):
    az = math.radians(-14 + side * 19.5)
    el = math.radians(2.6)
    pos = Vector((HX + 0.262 * math.sin(az) * math.cos(el), -0.262 * math.cos(az) * math.cos(el), HZ + 0.262 * math.sin(el)))
    e = sph('mat', 0.04, pos, M_mat, scale=(0.72, 0.18, 1.2), seg=24, parent=dau)
    e.rotation_euler = (0, 0, az)
    eyes.append(e)

# chân (quần xám)
for i, dx in enumerate((-0.054, 0.094)):
    cyl(f'chan{i}', 0.076, 0.86, (dx, 0.0, 0.43), M_quan, parent=root)
    sph(f'chan-n{i}', 0.076, (dx, 0.0, 0.86), M_quan, parent=root)
box('quan-ranh', (0.012, 0.15, 0.7), (0.02, -0.02, 0.4), mat('#5d6277', 0.6, ten='ranh'), bevel=0.003, parent=root)

# tay trái nhân vật (bên phải khung): buông xuống
S2 = Vector((0.23, 0.0, 1.31))
W2 = Vector((0.20, -0.02, 0.88))
vai2 = sph('vai-p', 0.075, S2, M_teal_l, parent=nguc)
vien(vai2, '#a8d8c0')
ta2 = seg_between('tay-p', S2, (0.215, -0.01, 0.92), 0.062, M_teal, parent=nguc)
vien(ta2, '#a8d8c0')
sph('bo-tay-p', 0.062, (0.215, -0.01, 0.91), M_teal_d, parent=nguc)
hand2 = sph('ban-p', 0.065, (0.205, -0.015, 0.83), M_tay, scale=(0.85, 0.55, 1.35), parent=nguc, rot=(0, math.radians(8), 0))
vien(hand2, '#9a98b0', 0.5, 0.006)
sph('ngon-cai-p', 0.026, (0.162, -0.03, 0.86), M_tay, scale=(0.7, 0.7, 1.2), parent=nguc)

# tay phải nhân vật (bên trái khung): đang vẫy
S1 = Vector((-0.18, 0.0, 1.31))
E1 = Vector((-0.52, 0.0, 1.17))
vai1 = sph('vai-t', 0.075, S1, M_teal_l, parent=nguc)
vien(vai1, '#a8d8c0')
vai_pv = empty('nv-vai-t', S1, nguc)
ta1 = seg_between('tay-t', S1, E1, 0.06, M_teal, parent=vai_pv)
vien(ta1, '#a8d8c0')
khuyu = empty('nv-khuyu', E1, vai_pv)
sph('khuyu-cau', 0.062, E1, M_teal_d, parent=khuyu)
wr = E1 + Vector((-0.07, 0.0, 0.24))
fa = seg_between('cang-tay-t', E1, wr, 0.052, M_teal, parent=khuyu)
vien(fa, '#a8d8c0')
sph('co-tay-t', 0.056, wr, M_teal_d, parent=khuyu)
hc = wr + Vector((-0.012, 0.0, 0.085))
palm = sph('ban-t', 0.07, hc, M_tay, scale=(0.9, 0.5, 1.0), parent=khuyu)
vien(palm, '#9a98b0', 0.5, 0.006)
for k, (dx, ln, ang) in enumerate(((-0.062, 0.075, 28), (-0.022, 0.092, 8), (0.018, 0.09, -10), (0.05, 0.075, -28))):
    base = hc + Vector((dx * 0.8, -0.01, 0.045))
    tip = base + Vector((-math.sin(math.radians(ang)) * ln * -1, 0, math.cos(math.radians(ang)) * ln))
    seg_between(f'ngon{k}', base, tip, 0.017, M_tay, parent=khuyu)
    sph(f'dau-ngon{k}', 0.018, tip, M_tay, parent=khuyu)
sph('ngon-cai-t', 0.03, hc + Vector((0.07, -0.01, -0.01)), M_tay, scale=(0.8, 0.8, 1.2), parent=khuyu)

_tg = P(985, 220, 0.0)  # đầu phải rơi đúng điểm ảnh (985, 220) của khung mẫu
root.location = (_tg.x - HX, 0.0, _tg.z - HZ)

# ---------------------------------------------------------------- ánh sáng
def den(kind, loc, col, power, size=0.1, nhin=None, spot=None, shadow=True):
    d = bpy.data.lights.new(kind, kind)
    d.color = hexrgb(col)[:3]
    d.energy = power
    d.use_shadow = shadow
    if kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    if kind == 'AREA':
        d.size = size
    if spot:
        d.spot_size = math.radians(spot)
        d.spot_blend = 0.7
    o = bpy.data.objects.new(kind, d)
    o.location = loc
    if nhin is not None:
        o.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    COLL.objects.link(o)
    return o


# đèn ngủ ấm (nguồn chính phải) + hắt lên trần
den('POINT', (lamp.x, 3.1, 0.96), '#ffae5a', 700, 0.12)
den('POINT', (lamp.x - 0.3, 2.9, 1.5), '#ffb470', 40, 0.3, shadow=False)
den('SPOT', (lamp.x, 3.1, 1.0), '#ff9a50', 200, 0.1, nhin=(lamp.x - 0.5, 2.5, 2.8), spot=70)
# màn hình + dải LED bàn: lạnh xanh ngọc (đối ấm/lạnh)
den('AREA', (cx1, 0.0, cz1), '#25d6c0', 45, 0.6, nhin=(cx1 + 0.5, -1.2, 0.5))
den('AREA', (cx2, 0.2, cz2), '#25d6c0', 18, 0.3, nhin=(cx2 + 0.4, -1.2, 0.6))
den('AREA', (-0.95, 0.0, 0.7), '#30e8c8', 22, 0.8, nhin=(-0.7, -0.6, 0.0))
den('POINT', (-1.4, -0.2, 0.15), '#22d89a', 40, 0.2, shadow=False)       # lục dưới sàn trái
den('POINT', (-1.6, 0.3, 1.8), '#e0b070', 40, 0.3, shadow=False)           # hắt poster
# lấp cho nhân vật: nền hơi lạnh, viền sáng từ lưng
den('AREA', (0.3, -3.0, 2.4), '#9fc8ff', 28, 2.0, nhin=(0.0, 0.0, 1.2))
den('AREA', (-1.0, 1.5, 2.2), '#b8c8ff', 25, 1.0, nhin=(0.0, 0.0, 1.5))
# nền: hơi xanh đêm rất tối
w = bpy.data.worlds.new('troi')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = hexrgb('#0d1120')
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12
sc.world = w

# ---------------------------------------------------------------- hậu kỳ: bloom (Glare) + tối góc
def hau_ky():
    sc.render.use_compositing = True
    nt = bpy.data.node_groups.new('hau-ky', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    vao = nt.nodes.new('CompositorNodeRLayers')
    g = nt.nodes.new('CompositorNodeGlare')
    for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
        try:
            g.inputs[k].default_value = v
        except (TypeError, KeyError):
            g.inputs[k].default_value = 'Fog Glow' if k == 'Type' else v
    if 'Threshold' in g.inputs:
        g.inputs['Threshold'].default_value = 0.85
    if 'Strength' in g.inputs:
        g.inputs['Strength'].default_value = 0.55
    if 'Size' in g.inputs:
        g.inputs['Size'].default_value = 0.7
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = nt.nodes.new('NodeGroupOutput')
    nt.links.new(vao.outputs['Image'], g.inputs['Image'])
    nt.links.new(g.outputs['Image'], out.inputs[0])


hau_ky()

# ---------------------------------------------------------------- chuyển động 90 khung
def key(o, path, idx, f, v):
    setattr_path = o
    if path == 'location':
        o.location[idx] = v
    elif path == 'rotation_euler':
        o.rotation_euler[idx] = v
    elif path == 'scale':
        o.scale[idx] = v
    o.keyframe_insert(path, index=idx, frame=f)


for f in range(1, 91, 2):
    t = (f - 1) / 30.0
    # vẫy: cẳng tay lắc quanh khuỷu, vai nhấp nhẹ
    key(khuyu, 'rotation_euler', 1, f, math.radians(16) * math.sin(2 * math.pi * 1.15 * (t - 1.47)))
    key(vai_pv, 'rotation_euler', 1, f, math.radians(2.5) * math.sin(2 * math.pi * 1.15 * (t - 1.47) + 0.8))
    # thở (chu kỳ 3 s): ngực nở theo chiều cao, đầu nhấp
    br = math.sin(2 * math.pi * t / 3.0)
    key(nguc, 'scale', 2, f, 1 + 0.012 * br)
    key(nguc, 'scale', 0, f, 1 + 0.006 * br)
    key(dau, 'location', 2, f, HZ + 0.006 * br)
    key(dau, 'rotation_euler', 1, f, math.radians(1.6) * math.sin(2 * math.pi * t / 2.4))
    key(root, 'rotation_euler', 2, f, math.radians(0.8) * math.sin(2 * math.pi * t / 4.0))
    # máy đẩy rất chậm
    cam.location.y = CAM.y + 0.22 * (f - 1) / 89
    cam.keyframe_insert('location', index=1, frame=f)
# chớp mắt: hai lần
for f0 in (36, 76):
    for off, s in ((0, 1.35), (2, 0.1), (4, 1.35)):
        for e in eyes:
            e.scale[2] = s
            e.keyframe_insert('scale', index=2, frame=f0 + off)
for fc_owner in (cam, ):
    pass

# ---------------------------------------------------------------- render
OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()
if ANIM:
    d = OUT / 'anim'
    d.mkdir(exist_ok=True)
    sc.render.filepath = str(d / 'f_')
    bpy.ops.render.render(animation=True)
    n = 90
else:
    sc.frame_set(FRAME)
    sc.render.filepath = str(OUT / f'{TAG}.png')
    bpy.ops.render.render(write_still=True)
    n = 1
dt = time.time() - t0
print(f'THOI-GIAN {dt:.1f}s / {n} khung = {dt / n:.2f}s mỗi khung ở {RES}% ({SAMPLES} mẫu)', flush=True)

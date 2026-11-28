"""Hero props for "Sinh tồn 365": recognisable toy-like objects for close-ups (the old props were single blocks).
Each builder assembles its parts around an Empty root at the origin, then the root is moved to the ground point.
The root carries `co` (rough size in metres) so the camera can frame it.

  import dao_cu as dc
  root = dc.tao('day-thung', (x, y, z), rz=0.3, phe='nam')
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector

import chung
from dao import cau, khoi, tru, vl
from nhan_vat import hexrgb, tron, xuyen


# ------------------------------------------------------------------ helpers
def _goc(ten, co):
    r = bpy.data.objects.new(ten, None)
    r.empty_display_size = co
    r['co'] = co
    bpy.context.scene.collection.objects.link(r)
    return r


def _gan(root, *objs):
    for o in objs:
        if o is not None:
            o.parent = root
    return objs[0] if objs else None


def _xuyen(ten, R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), seg=32):
    o = xuyen(ten, R, r, bpy.context.scene.collection, m, seg)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    return o


def _vl_bump(col, rough, kieu='wave', scale=12.0, manh=0.4, ten='bump', kim=0.0):
    """A material with a procedural bump: 'wave' for rope twist and planks, 'noise' for grain and bark, 'vong' for
    tree rings and woven rings (wave texture in rings mode)."""
    m = vl(col, rough, ten=ten)
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Metallic'].default_value = kim
    if kieu == 'noise':
        t = nt.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
    else:
        t = nt.nodes.new('ShaderNodeTexWave')
        t.wave_type = 'RINGS' if kieu == 'vong' else 'BANDS'
        t.inputs['Scale'].default_value = scale
        t.inputs['Distortion'].default_value = 1.5
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = manh
    nt.links.new(t.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    # a touch of the pattern in the colour too, so it reads on a phone screen
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs[0].default_value = 0.0
    nt.links.new(t.outputs['Fac'], mix.inputs[0])
    mix.inputs[6].default_value = hexrgb(tron(col, '#000000', 0.18))
    mix.inputs[7].default_value = hexrgb(tron(col, '#FFFFFF', 0.08))
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    return m


def _kim_loai(col, rough=0.32):
    m = vl(col, rough, ten='kim')
    m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    return m


def _duong(ten, pts, r, m, kin=False):
    """A tube along a poly path (rope ends, straps, handles)."""
    cu = bpy.data.curves.new(ten, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = kin
    o = bpy.data.objects.new(ten, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    return o


def _bang(ten, pts, rong, m):
    """A flat ribbon along a path (scarf, straps lying flat)."""
    cu = bpy.data.curves.new(ten, 'CURVE')
    cu.dimensions = '3D'
    cu.extrude = rong / 2
    cu.twist_mode = 'Z_UP'
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(ten, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    so = o.modifiers.new('day', 'SOLIDIFY')
    so.thickness = 0.008
    return o


# ------------------------------------------------------------------ the props
def day_thung(ten, phe='nam'):
    """A coiled rope: stacked twisted loops with a loose end trailing on the sand."""
    r = _goc(ten, 0.5)
    m = _vl_bump('#C8A27A', 0.85, 'wave', 40.0, 0.6, 'day')
    rng = random.Random(len(ten))
    parts = []
    for k in range(6):
        R = 0.17 - 0.012 * (k % 3)
        parts.append(_xuyen(f'{ten}-v{k}', R, 0.024, m, (rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), 0.025 + k * 0.042),
                            (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 0)))
    parts.append(_duong(f'{ten}-dau', [(0.17, 0, 0.23), (0.28, -0.05, 0.1), (0.42, -0.2, 0.025), (0.62, -0.18, 0.025)], 0.023, m))
    _gan(r, *parts)
    return r


def ba_lo(ten, phe='nam'):
    """The issue backpack: rounded body, flap lid with buckle, front pocket, side bottle sleeve, straps, top loop."""
    r = _goc(ten, 0.55)
    col = '#6B4A3A' if phe == 'nam' else '#5A3A6A'
    m = _vl_bump(col, 0.8, 'noise', 220.0, 0.15, 'balo')
    m2 = vl(tron(col, '#000000', 0.3), 0.8, ten='balo2')
    mk = _kim_loai('#C8B898')
    p = [khoi(f'{ten}-than', (0.36, 0.22, 0.46), (0, 0, 0.23), m, 0.08, seg=4),
         khoi(f'{ten}-nap', (0.37, 0.25, 0.1), (0, -0.01, 0.46), m2, 0.04, seg=3),
         khoi(f'{ten}-nap-truoc', (0.3, 0.05, 0.16), (0, -0.125, 0.4), m2, 0.025, seg=3),
         khoi(f'{ten}-khoa', (0.06, 0.02, 0.04), (0, -0.152, 0.33), mk, 0.008),
         khoi(f'{ten}-tui', (0.26, 0.07, 0.18), (0, -0.13, 0.13), m, 0.04, seg=3),
         khoi(f'{ten}-khoa2', (0.05, 0.02, 0.03), (0, -0.168, 0.2), mk, 0.006),
         tru(f'{ten}-ong', 0.055, 0.2, (0.2, 0, 0.12), m2, seg=12),
         _xuyen(f'{ten}-quai', 0.05, 0.012, m2, (0, 0.03, 0.52), (math.radians(90), 0, 0))]
    for s in (-1, 1):
        p.append(_duong(f'{ten}-dai{s}', [(s * 0.1, 0.11, 0.44), (s * 0.12, 0.17, 0.28), (s * 0.11, 0.12, 0.06)], 0.018, m2))
    _gan(r, *p)
    return r


def phao_do(ten, phe='nam'):
    """The red hand flare: a red tube with a cream cap, a black band and a grey striker end."""
    r = _goc(ten, 0.35)
    p = [tru(f'{ten}-ong', 0.038, 0.28, (0, 0, 0.038), vl('#C8322A', 0.45, ten='phao'), rot=(0, math.radians(90), 0.4), seg=20),
         tru(f'{ten}-nap', 0.041, 0.05, (0.13 * math.cos(0.4), 0.13 * math.sin(0.4), 0.038), vl('#EAD4BA', 0.5, ten='nap'),
             rot=(0, math.radians(90), 0.4), seg=20),
         tru(f'{ten}-dai', 0.0395, 0.04, (-0.04 * math.cos(0.4), -0.04 * math.sin(0.4), 0.038), vl('#1E1A1E', 0.5, ten='daiphao'),
             rot=(0, math.radians(90), 0.4), seg=20),
         tru(f'{ten}-chot', 0.03, 0.04, (-0.16 * math.cos(0.4), -0.16 * math.sin(0.4), 0.038), _kim_loai('#8A8890'),
             rot=(0, math.radians(90), 0.4), seg=16)]
    _gan(r, *p)
    return r


def khan_tim(ten, phe='nu'):
    """The aubergine scarf lying on the sand in a loose S, striped, with fringed ends."""
    r = _goc(ten, 0.8)
    m = _vl_bump('#3E1634', 0.85, 'wave', 9.0, 0.2, 'khan')
    pts = [(-0.45, -0.1, 0.02), (-0.2, 0.12, 0.05), (0.05, -0.05, 0.03), (0.3, 0.1, 0.05), (0.5, 0.0, 0.02)]
    p = [_bang(f'{ten}-vai', pts, 0.16, m)]
    mt = vl('#5A2A4A', 0.8, ten='tua')
    for e, (x, y, z) in ((-1, pts[0]), (1, pts[-1])):
        for k in range(5):
            p.append(tru(f'{ten}-tua{e}{k}', 0.006, 0.07, (x + e * 0.035, y - 0.06 + k * 0.03, 0.012), mt,
                         rot=(0, math.radians(90), 0), seg=5))
    _gan(r, *p)
    return r


def can_nuoc(ten, phe='nam'):
    """A plastic jerrycan with a carry handle, a cap and three level marks; the lower part reads as water."""
    r = _goc(ten, 0.45)
    m = vl('#9AA8C8', 0.25, ten='can')
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = 0.06
    nt.links.new(sep.outputs['Z'], lt.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(lt.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value = hexrgb('#B8C2DA')
    mix.inputs[7].default_value = hexrgb('#4A5A9A')
    nt.links.new(mix.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color'])
    than = khoi(f'{ten}-than', (0.28, 0.16, 0.36), (0, 0, 0.18), m, 0.05, seg=4)
    p = [than, _xuyen(f'{ten}-quai', 0.07, 0.016, vl('#7A88A8', 0.3, ten='quaican'), (-0.04, 0, 0.38), (math.radians(90), 0, 0)),
         tru(f'{ten}-nap', 0.03, 0.05, (0.1, 0, 0.385), vl('#C8442A', 0.4, ten='napcan'), seg=14)]
    for k, z in enumerate((0.1, 0.19, 0.28)):
        p.append(khoi(f'{ten}-vach{k}', (0.09, 0.004, 0.008), (-0.06, -0.081, z), vl('#2A2A3A', 0.5, ten='vach'), 0))
    _gan(r, *p)
    return r


def dua(ten, phe='nam', nua=False):
    """A green coconut (slightly pointed, with its brown calyx), or a split half: shell outside, white flesh inside."""
    r = _goc(ten, 0.35)
    if nua:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.13)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context='VERTS')
        me = bpy.data.meshes.new(ten)
        bm.to_mesh(me)
        bm.free()
        vo = bpy.data.objects.new(ten + '-vo', me)
        bpy.context.scene.collection.objects.link(vo)
        me.materials.append(_vl_bump('#6A4A2A', 0.8, 'noise', 60.0, 0.4, 'vodua'))
        me.shade_smooth()
        vo.modifiers.new('day', 'SOLIDIFY').thickness = 0.02
        vo.location = (0, 0, 0.13)
        vo.rotation_euler.x = math.pi
        com = tru(ten + '-com', 0.112, 0.01, (0, 0, 0.13), vl('#F2EADC', 0.5, ten='comdua'), seg=24)
        _gan(r, vo, com)
        return r
    qua = cau(ten + '-qua', 0.15, (0, 0, 0.15), _vl_bump('#5A7A30', 0.55, 'noise', 30.0, 0.15, 'dua'), (1, 1, 1.12), 24)
    dai = cau(ten + '-dai', 0.045, (0, 0, 0.31), vl('#6A4A2A', 0.8, ten='daidua'), (1, 1, 0.4), 10)
    _gan(r, qua, dai)
    return r


def ga(ten, phe='nam'):
    """The runaway rooster: round body, lighter breast, red comb and wattle, yellow beak, a fan of dark tail feathers,
    small wings and thin yellow legs."""
    r = _goc(ten, 0.6)
    than_m = vl('#C8602A', 0.7, ten='ga')
    p = [cau(ten + '-than', 0.17, (0, 0.02, 0.3), than_m, (0.9, 1.2, 1.0), 20),
         cau(ten + '-nguc', 0.12, (0, -0.1, 0.3), vl('#E0904A', 0.7, ten='nguc'), (0.9, 0.8, 1.0), 16),
         cau(ten + '-dau', 0.085, (0, -0.17, 0.48), than_m, (1, 1, 1.05), 16),
         tru(ten + '-mo', 0.025, 0.06, (0, -0.25, 0.48), vl('#F0B030', 0.5, ten='mo'), r2=0.002, rot=(math.radians(90), 0, 0), seg=10),
         cau(ten + '-yem', 0.025, (0, -0.22, 0.42), vl('#C8282A', 0.5, ten='yem'), (0.8, 1, 1.5), 10)]
    for k, (dy, dz) in enumerate(((-0.05, 0.57), (-0.16, 0.58), (-0.2, 0.55))):
        p.append(cau(f'{ten}-mao{k}', 0.03, (0, -0.16 + 0.04 * k, 0.56), vl('#C8282A', 0.5, ten='mao'), (0.6, 1, 1), 10))
    for s in (-1, 1):
        p.append(cau(f'{ten}-mat{s}', 0.012, (s * 0.06, -0.21, 0.5), vl('#1A1418', 0.3, ten='mat'), seg=8))
        p.append(cau(f'{ten}-canh{s}', 0.1, (s * 0.13, 0.04, 0.32), vl('#A04A22', 0.7, ten='canhga'), (0.35, 1.1, 0.7), 12))
        p.append(tru(f'{ten}-chan{s}', 0.012, 0.16, (s * 0.06, 0.02, 0.08), vl('#E0A030', 0.5, ten='changa'), seg=6))
        p.append(khoi(f'{ten}-ngon{s}', (0.05, 0.09, 0.012), (s * 0.06, -0.01, 0.006), vl('#E0A030', 0.5, ten='changa'), 0.004))
    for k in range(5):
        a = math.radians(-30 + 15 * k)
        f = khoi(f'{ten}-duoi{k}', (0.04, 0.28, 0.06), (0, 0.24 + 0.05 * math.cos(a), 0.45 + 0.08 * math.sin(a)),
                 vl(['#2A3A4A', '#1E2A3A', '#3A2A4A'][k % 3], 0.35, ten='duoi'), 0.02, (math.radians(-55) + a * 0.4, a * 0.5, 0))
        sd = f.modifiers.new('cong', 'SIMPLE_DEFORM')
        sd.deform_method, sd.angle, sd.deform_axis = 'BEND', math.radians(70), 'X'
        p.append(f)
    _gan(r, *p)
    return r


def ca_kho(ten, phe='nam'):
    """Salted dried fish: a short string between two sticks with six golden fish hanging by the tail."""
    r = _goc(ten, 0.9)
    mg = vl('#7A5A40', 0.8, ten='que')
    mc = _vl_bump('#C08A4A', 0.4, 'noise', 80.0, 0.2, 'ca')
    p = []
    for s in (-1, 1):
        p.append(tru(f'{ten}-que{s}', 0.02, 0.7, (s * 0.42, 0, 0.35), mg, seg=6))
    p.append(tru(f'{ten}-day', 0.005, 0.84, (0, 0, 0.66), vl('#C8A27A', 0.8, ten='daycau'), rot=(0, math.radians(90), 0), seg=5))
    for k in range(6):
        x = -0.3 + 0.12 * k
        p.append(cau(f'{ten}-ca{k}', 0.06, (x, 0, 0.44), mc, (0.4, 1.0, 2.7), 12))
        p.append(khoi(f'{ten}-vay{k}', (0.012, 0.1, 0.07), (x, 0, 0.62), mc, 0.005))
        p.append(cau(f'{ten}-mat{k}', 0.011, (x, -0.02, 0.32), vl('#1A1418', 0.3, ten='matca'), seg=6))
    _gan(r, *p)
    return r


def muoi(ten, phe='nam'):
    """A woven basket heaped with coarse white salt."""
    r = _goc(ten, 0.6)
    gio = tru(ten + '-gio', 0.26, 0.2, (0, 0, 0.1), _vl_bump('#A07A4A', 0.85, 'wave', 30.0, 0.5, 'gio'), r2=0.21, seg=24)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.24)
    rng = random.Random(9)
    for v in bm.verts:
        v.co.z = max(0.0, v.co.z) * 0.7
        v.co *= 1 + rng.uniform(-0.04, 0.04)
    me = bpy.data.meshes.new(ten + '-dong')
    bm.to_mesh(me)
    bm.free()
    dong = bpy.data.objects.new(ten + '-dong', me)
    bpy.context.scene.collection.objects.link(dong)
    me.materials.append(_vl_bump('#F2EEEA', 0.55, 'noise', 400.0, 0.5, 'muoi'))
    dong.location = (0, 0, 0.18)
    _gan(r, gio, dong)
    return r


def go(ten, phe='nam'):
    """A cut log: bark sides with a grain bump and pale end caps with rings."""
    r = _goc(ten, 1.4)
    o = tru(ten + '-than', 0.15, 1.2, (0, 0, 0.15), _vl_bump('#5A3E2A', 0.9, 'noise', 25.0, 0.8, 'vo'), rot=(0, math.radians(90), 0), seg=16)
    caps = [tru(f'{ten}-dau{s}', 0.14, 0.01, (s * 0.6, 0, 0.15), _vl_bump('#D8B888', 0.7, 'vong', 6.0, 0.3, 'loi'),
                rot=(0, math.radians(90), 0), seg=16) for s in (-1, 1)]
    _gan(r, o, *caps)
    return r


def non_la(ten, phe='nam'):
    """A conical leaf hat with concentric rib rings and a chin strap."""
    r = _goc(ten, 0.6)
    o = tru(ten + '-non', 0.28, 0.2, (0, 0, 0.1), _vl_bump('#D8C08A', 0.8, 'vong', 14.0, 0.5, 'non'), r2=0.004, seg=32)
    quai = _duong(ten + '-quai', [(-0.2, 0, 0.03), (0, -0.12, 0.005), (0.2, 0, 0.03)], 0.006, vl('#B83A3A', 0.6, ten='quainon'))
    _gan(r, o, quai)
    return r


def lich(ten, phe='nam'):
    """A tear-off block calendar showing 365: a red header band, cream pages, a curling top page."""
    r = _goc(ten, 0.7)
    p = [khoi(ten + '-de', (0.5, 0.12, 0.6), (0, 0, 0.3), vl('#EAD4BA', 0.7, ten='lich'), 0.02),
         khoi(ten + '-dau', (0.52, 0.13, 0.12), (0, 0, 0.62), vl('#B8322A', 0.5, ten='dauLich'), 0.02)]
    f = chung.font_dam()
    for txt, size, z in (('365', 0.2, 0.32), ('NGÀY', 0.07, 0.14)):
        cu = bpy.data.curves.new(ten + txt, 'FONT')
        cu.body, cu.font, cu.size = txt, f, size
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        o = bpy.data.objects.new(ten + txt, cu)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = (0, -0.075, z), (math.radians(90), 0, 0)
        cu.extrude = 0.006
        cu.materials.append(vl('#2A1A1E', 0.6, ten='chulich'))
        p.append(o)
    trang = khoi(ten + '-trang', (0.48, 0.01, 0.3), (0, -0.09, 0.42), vl('#F2E6D2', 0.7, ten='trang'), 0.0, (math.radians(-35), 0, 0))
    p.append(trang)
    _gan(r, *p)
    return r


def am_nhom(ten, phe='nam'):
    """A Vietnamese aluminium kettle: squat body, shoulder, lid with a knob, a tilted spout and an arched handle."""
    r = _goc(ten, 0.5)
    mk = _kim_loai('#C4C2CC', 0.38)
    p = [tru(ten + '-than', 0.17, 0.17, (0, 0, 0.085), mk, r2=0.17, seg=32),
         tru(ten + '-vai', 0.17, 0.07, (0, 0, 0.205), mk, r2=0.1, seg=32),
         tru(ten + '-nap', 0.1, 0.02, (0, 0, 0.25), mk, r2=0.09, seg=24),
         cau(ten + '-num', 0.022, (0, 0, 0.275), vl('#1E1A1E', 0.4, ten='num'), seg=10),
         tru(ten + '-voi', 0.035, 0.2, (0.2, 0, 0.17), mk, r2=0.015, rot=(0, math.radians(55), 0), seg=12),
         _xuyen(ten + '-quai', 0.13, 0.012, mk, (0, 0, 0.26), (0, math.radians(90), 0), (1, 1, 0.9))]
    _gan(r, *p)
    return r


def be_nuoc(ten, phe='nam'):
    """A wooden cistern: a ring of planks, two hoops, a dark water surface."""
    r = _goc(ten, 1.8)
    mg = _vl_bump('#7A5A3A', 0.85, 'noise', 30.0, 0.5, 'van')
    p = []
    for k in range(18):
        a = 2 * math.pi * k / 18
        p.append(khoi(f'{ten}-van{k}', (0.24, 0.05, 0.9), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.45), mg, 0.015, (0, 0, a + math.pi / 2)))
    for z in (0.2, 0.75):
        p.append(_xuyen(f'{ten}-dai{z}', 0.75, 0.025, _kim_loai('#3A3438', 0.5), (0, 0, z)))
    p.append(tru(ten + '-nuoc', 0.7, 0.02, (0, 0, 0.7), vl('#2A3456', 0.08, ten='nuoc'), seg=24))
    _gan(r, *p)
    return r


def la_che_mua(ten, phe='nam'):
    """A big rain-shelter leaf: a long flattened blade with a midrib and side ribs."""
    r = _goc(ten, 1.5)
    ml = vl('#5E6A3A', 0.6, ten='lachua')
    la = cau(ten + '-la', 0.7, (0, 0, 0.04), ml, (1.0, 0.36, 0.03), 20)
    p = [la, tru(ten + '-gan', 0.015, 1.5, (0, 0, 0.06), vl('#8A9A5A', 0.6, ten='gan'), rot=(0, math.radians(90), 0), seg=6)]
    for k in range(7):
        x = -0.5 + k * 0.17
        for s in (-1, 1):
            p.append(khoi(f'{ten}-gan{k}{s}', (0.01, 0.2, 0.01), (x + s * 0.03, s * 0.11, 0.055), vl('#7A8A4A', 0.6, ten='gan2'), 0,
                          (0, 0, s * math.radians(-35))))
    _gan(r, *p)
    return r


def luoi(ten, phe='nam'):
    """A fishing net draped over a pole: a wireframe mesh with a row of floats."""
    r = _goc(ten, 1.6)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=14, size=0.7)
    for v in bm.verts:
        v.co.z = -0.25 * (v.co.y + 0.7) ** 2
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(ten + '-luoi', me)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('day', 'WIREFRAME').thickness = 0.006
    me.materials.append(vl('#6A5A50', 0.9, ten='luoi'))
    o.location, o.rotation_euler = (0, 0, 1.0), (math.radians(90), 0, 0)
    p = [o, tru(ten + '-cay', 0.025, 1.7, (0, 0, 1.0), vl('#7A5A40', 0.8, ten='cayluoi'), rot=(0, math.radians(90), 0), seg=8)]
    for k in range(6):
        p.append(cau(f'{ten}-phao{k}', 0.04, (-0.6 + 0.24 * k, -0.02, 0.98), vl('#E0A030', 0.5, ten='phaoluoi'), (1, 1, 0.7), 10))
    _gan(r, *p)
    return r


def thuoc_do_luc(ten, phe='nam'):
    """A hand dynamometer: an oval case with a cream dial, a red needle and a squeeze grip."""
    r = _goc(ten, 0.4)
    p = [cau(ten + '-vo', 0.1, (0, 0, 0.3), vl('#6A5698', 0.4, ten='vothuoc'), (1, 0.35, 1.15), 20),
         cau(ten + '-mat', 0.082, (0, -0.03, 0.3), vl('#F2E6D2', 0.5, ten='matthuoc'), (1, 0.1, 1.1), 20),
         khoi(ten + '-kim', (0.006, 0.006, 0.07), (0.015, -0.042, 0.32), vl('#C8282A', 0.4, ten='kim'), 0, (0, math.radians(-30), 0)),
         khoi(ten + '-tay', (0.05, 0.05, 0.2), (0, 0, 0.1), vl('#2A2430', 0.6, ten='taycam'), 0.02),
         khoi(ten + '-bop', (0.04, 0.05, 0.18), (0.07, 0, 0.12), _kim_loai('#B8B4BC'), 0.015)]
    _gan(r, *p)
    return r


def bat(ten, phe='nam'):
    """A rice bowl: a white shell with a blue rim band on a short foot."""
    r = _goc(ten, 0.3)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context='VERTS')
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(ten + '-bat', me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(vl('#EEE8E2', 0.3, ten='su'))
    me.shade_smooth()
    o.modifiers.new('day', 'SOLIDIFY').thickness = 0.008
    o.location = (0, 0, 0.1)
    p = [o, _xuyen(ten + '-vien', 0.1, 0.006, vl('#3A4A8A', 0.3, ten='vienbat'), (0, 0, 0.1)),
         tru(ten + '-de', 0.04, 0.015, (0, 0, 0.007), vl('#EEE8E2', 0.3, ten='su'), seg=16)]
    _gan(r, *p)
    return r


def dao_nho(ten, phe='nam'):
    """A small knife: a tapered steel blade and a wooden handle."""
    r = _goc(ten, 0.35)
    p = [khoi(ten + '-luoi', (0.16, 0.035, 0.006), (0.08, 0, 0.012), _kim_loai('#C8C6D0', 0.25), 0.005),
         khoi(ten + '-can', (0.1, 0.03, 0.022), (-0.05, 0, 0.014), vl('#6A4A30', 0.7, ten='can'), 0.01)]
    _gan(r, *p)
    return r


TAO = {'day-thung': day_thung, 'ba-lo': ba_lo, 'phao-do': phao_do, 'khan-tim': khan_tim, 'can-nuoc': can_nuoc, 'dua': dua,
       'ga': ga, 'ca-kho': ca_kho, 'muoi': muoi, 'go': go, 'non-la': non_la, 'lich': lich, 'am-nhom': am_nhom,
       'be-nuoc': be_nuoc, 'la-che-mua': la_che_mua, 'luoi': luoi, 'thuoc-do-luc': thuoc_do_luc, 'bat': bat, 'dao': dao_nho}


def tao(ten_dc, loc, rz=0.0, phe='nam', i=0):
    """Build prop `ten_dc` standing on the ground point loc, turned rz radians. Returns its root (has ['co'])."""
    root = TAO[ten_dc](f'{ten_dc}{i}', phe)
    root.location = loc
    root.rotation_euler.z = rz
    return root

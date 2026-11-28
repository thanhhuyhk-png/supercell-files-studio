"""Goha A·B characters as soft 3D blocks for Blender (Eevee): a toy-like body (bevelled torso, capsule limbs, round
hands, block shoes), a squashed-sphere head whose face is the 2D `Mat` of goha-nv2.tsx projected into the head material
(PNG from the Remotion composition MatDecal), and paper-cut hair (a shell cut along the 2D fringe line, so the cut edge
shows its thickness like card paper).

Library module, imported by the shot scripts:
    sys.path.insert(0, <this dir>); import nhan_vat as nv
    a = nv.tao('ban', (0, 0, 0), huong=0, lod=0)       # build one character, returns a dict of its joints and parts
    nv.tu_the(a, 'vay')                                  # pose preset (or a dict of joint -> euler degrees)
    nv.bieu_cam(a, 'shock')                              # swap the face PNG

Units are metres; a character stands on its root at z = 0 and faces -Y (toward a camera placed at -Y).
Joints are Empties (root > hong > lung > co > dau; lung > vai.L/R > khuyu.L/R; hong > dui.L/R > goi.L/R), so a pose is a
set of Euler rotations and can be keyframed. `.L` is the character's left (+X when facing the camera).
"""
import math
import os
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

GOC = Path(__file__).resolve().parents[3]
MAT_DIR = GOC / 'studio' / 'out' / 'doi-chung' / 'mat'
DECAL_R = 400 / 1024  # the decal draws a head of radius 1 as 400 px in a 1024 px image, centred
TOON = os.environ.get('GOHA_LOOK', '') in ('toon', 'dam')  # the approved toon look (toon.py), or the dam test look built on it (dam.py); unset = the old look, for A/B


def hexrgb(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def lin(c):
    """sRGB channel (0..1) -> linear. The old look writes hex/255 straight into linear slots (washed-out colours); the
    toon look converts, so a hex shows on screen as that hex."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def tron(c1, c2, t):
    a, b = hexrgb(c1), hexrgb(c2)
    return '#' + ''.join(f'{round((a[i] * (1 - t) + b[i] * t) * 255):02X}' for i in range(3))


# ------------------------------------------------------------------ cast (colours from mau-ca-phe-dem.tsx / goha-cast.ts)
# dang: body build. cao = height (m), vai = shoulder half-width, gau = hem half-width, the = torso depth half, chan = leg
# radius, nu = softer female torso (narrow shoulders, slight flare at the hem).
CAST = {
    'ban': dict(mat='you', da='#F4C9A1', toc='#3A2620', kieu_toc='sprout', ao='#D29A4A', vien='#FFF0D2',
                quan='#2E2420', giay='#F0E6D8', loai_ao='hoodie', cao=1.72, vai=0.20, gau=0.185),
    'co-ay': dict(mat='classmate', da='#F1CDB0', toc='#5A3524', kieu_toc='long', ao='#6A4A80', vien='#E2D6DE',
                  quan='#33283A', giay='#EDE4DA', loai_ao='tee', cao=1.64, vai=0.165, gau=0.18, nu=True,
                  khan='#5A2A4A'),
    'anh-gym': dict(mat='player', da='#D8B08E', toc='#2A2220', kieu_toc='headband', ao='#6E2228', vien='#EFE2D4',
                    quan='#1C1716', giay='#E8E0D6', loai_ao='tank', cao=1.80, vai=0.26, gau=0.19, phu='#C49A5A'),
    'anh-bep': dict(mat='seller', da='#DDB08C', toc='#3A2618', kieu_toc='buzz', ao='#9A5A34', vien='#EACBA6',
                    quan='#40342C', giay='#2E241E', loai_ao='tee', cao=1.70, vai=0.20, gau=0.205),
    'chi-truong': dict(mat='mom', da='#B57A55', toc='#22160F', kieu_toc='bunPin', ao='#5A5A8A', vien='#EDE4DA',
                       quan='#241E26', giay='#E2D6DE', loai_ao='tee', cao=1.70, vai=0.175, gau=0.18, nu=True,
                       phu='#B08A5A'),
    'chi-tho': dict(mat='coach', da='#D39A70', toc='#4A3C36', kieu_toc='bob', ao='#8E6E8E', vien='#F0E4D4',
                    quan='#2E2428', giay='#5E4234', loai_ao='tee', cao=1.66, vai=0.175, gau=0.18, nu=True),
}
# The toon look re-dresses the cast (07/11/2026, approved on the sample frames): saturated accent clothes with a painted
# pattern against a dark set; the south island keeps the warm family (orange, red, saffron, cream), the north the cool
# one (violet, magenta, blue-violet). hv = (pattern, colour 1, colour 2, colour 3, scale per metre) of toon.hoa_van;
# phu_kien = identity props built by toon.mac_vai. Faces stay the 2D face on a skin-coloured head (never a black head
# with white eyes), hair and build stay as in CAST.
CAST_TOON = {
    'ban': dict(ao='#F4A62A', vien='#FFF4DC', quan='#2A3A66', giay='#F6F0E6', toc='#2A1A16',
                hv=('soc', '#F4A62A', '#E07A1E', None, 6.0), phu_kien=['quai-ba-lo']),
    'co-ay': dict(ao='#B992F0', vien='#FFFFFF', quan='#3A2A5A', giay='#F6F0E6', toc='#3A2016', khan='#8A2C78',
                  hv=('hoa', '#B992F0', '#FFF6EE', '#F2C230', 7.0), phu_kien=['khan-dai']),
    'anh-gym': dict(ao='#E0473A', vien='#FFFFFF', quan='#202436', giay='#F6F0E6', toc='#1E1614', phu='#FFD23A',
                    hv=('soc-doc', '#E0473A', '#FFFFFF', None, 4.0), phu_kien=[]),
    'anh-bep': dict(ao='#2FA39A', vien='#FFF4DC', quan='#3A2A26', giay='#4A3428', toc='#2A1A12',
                    hv=('caro', '#E8F4EA', '#2FA39A', '#1E7A72', 9.0), phu_kien=['tap-de-la']),
    'chi-truong': dict(ao='#D23C86', vien='#FFFFFF', quan='#2A1E36', giay='#F6F0E6', toc='#3A2418', phu='#FFD23A', da='#C48C64',
                       hv=('tho-cam', '#D23C86', '#FFB0D8', '#FFE680', 6.0), phu_kien=['coi']),
    'chi-tho': dict(ao='#6E7CF0', vien='#FFFFFF', quan='#2A2A44', giay='#6A4A34', toc='#3A2A24',
                    hv=('cham', '#6E7CF0', '#FFFFFF', None, 6.0), phu_kien=['non-la', 'thuoc-day']),
}
TEN_VAI = {'ban': 'BẠN', 'co-ay': 'CÔ ẤY', 'anh-gym': 'ANH GYM', 'anh-bep': 'ANH BẾP', 'chi-truong': 'CHỊ TRƯỞNG ĐẢO',
           'chi-tho': 'CHỊ THỢ'}
# toon crowd: the side's accent family, each top with its pattern ('tron' = plain); a leaf hat on every fourth person
AO_NAM_T = [('soc', '#F08A3A', '#FFE2B8'), ('caro', '#FFF0D8', '#E0532E'), ('cham', '#F2C230', '#8A3A1A'),
            ('soc-doc', '#C8442A', '#FFD8A8'), ('tron', '#E8B060', None), ('soc', '#3AA0A0', '#F0E6C8'),
            ('cham', '#E07A5A', '#FFF0DC'), ('tron', '#F4D27A', None)]
AO_NU_T = [('hoa', '#A070E0', '#FFF0F8'), ('soc', '#D85AA8', '#FFE0F0'), ('cham', '#7A6AE8', '#FFFFFF'),
           ('tho-cam', '#B04A9A', '#F0B0E0'), ('tron', '#E09AD8', None), ('caro', '#F4E8FF', '#8A5AD0'),
           ('hoa', '#5ABAC8', '#FFFFFF'), ('soc-doc', '#9A4AC0', '#F0D8FF')]
DA_T = ['#F4C9A1', '#EBB98F', '#D8A882', '#C99A78', '#B57A55', '#E2B793']
TOC_T = ['#6A3E24', '#2A1A16', '#8A5232', '#4A3024', '#A0643A']  # warm browns: backs of heads are not black discs


def look_vai(ten):
    """The look of a named cast member for the active look (toon adds its clothes, pattern and identity props)."""
    L = dict(CAST[ten])
    if TOON:
        L.update(CAST_TOON[ten])
    return L


# crowd tops: brown family for the south (men's) island, violet family for the north (women's) island
AO_NAM = ['#B0602A', '#8E3A22', '#C88A3A', '#5A3020', '#A07A2A', '#B05A3A']  # copper, rust, caramel, chocolate, mustard, terracotta
AO_NU = ['#7A3A9A', '#5A2A7A', '#A05AA0', '#8A6AB8', '#4A2A5A', '#B07AB0']  # plum, aubergine, orchid, lavender, eggplant, mauve
DA = ['#F4C9A1', '#EBB98F', '#D8B08E', '#C99A78', '#B57A55', '#E2B793']
TOC = ['#3A2620', '#22160F', '#4A3C36', '#2A2220', '#5A3524']


def dam_dong_look(phe, i):
    """A crowd member's look: deterministic from its index so a re-render keeps the same faces."""
    nu = phe == 'nu'
    k = ['bob', 'long', 'bunPin'][i % 3] if nu else ['buzz', 'sprout0', 'buzz', 'headband'][i % 4]
    L = dict(mat='stranger', da=DA[(i * 7) % len(DA)], toc=TOC[(i * 3) % len(TOC)], kieu_toc=k,
             ao=(AO_NU if nu else AO_NAM)[(i * 5) % 6], vien='#EAD4BA', quan=['#2E2420', '#33283A', '#241E26'][i % 3],
             giay=['#EDE4DA', '#2E241E', '#C8B8A8'][i % 3], loai_ao='tee',
             cao=(1.62 if nu else 1.72) + ((i * 37) % 9 - 4) * 0.012, vai=0.17 if nu else 0.2, gau=0.18 if nu else 0.19,
             nu=nu)
    if TOON:
        kieu, c1, c2 = (AO_NU_T if nu else AO_NAM_T)[i % 8]
        L.update(ao=c1, da=DA_T[(i * 5) % 6], toc=TOC_T[i % 5], quan=['#2A3A66', '#3A2A5A', '#2A2A2A', '#4A3A6A'][i % 4],
                 giay=['#F6F0E6', '#4A3428', '#E0D8F0'][i % 3], vien='#FFF4DC',
                 hv=(kieu, c1, c2, None, 7.0) if kieu != 'tron' else None, phu_kien=['non-la'] if i % 4 == 3 else [])
    return L


# ------------------------------------------------------------------ materials (cached by colour + kind)
_MAT = {}


def vat_lieu(col, kind='vai', emit=0.0):
    key = (col, kind, emit)
    if key in _MAT:
        return _MAT[key]
    m = bpy.data.materials.new(f'{kind}-{col}')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(col)
    if kind == 'vai':  # fabric: matte with a soft sheen that lifts the silhouette edge
        p.inputs['Roughness'].default_value = 0.78
        p.inputs['Sheen Weight'].default_value = 0.15
        p.inputs['Sheen Tint'].default_value = hexrgb(col)
    elif kind == 'da':
        p.inputs['Roughness'].default_value = 0.5
        p.inputs['Subsurface Weight'].default_value = 0.12
        p.inputs['Subsurface Radius'].default_value = (0.4, 0.2, 0.12)
        p.inputs['Subsurface Scale'].default_value = 0.02
    elif kind == 'giay':
        p.inputs['Roughness'].default_value = 0.45
    elif kind == 'toc':  # card paper: matte, no sheen
        p.inputs['Roughness'].default_value = 0.9
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(col)
        p.inputs['Emission Strength'].default_value = emit
    _MAT[key] = m
    return m


def vat_lieu_dau(ten, da, mat_png):
    """Skin with the 2D face projected from the front of the head (object space, so it follows the head)."""
    m = bpy.data.materials.new(f'dau-{ten}')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.68
    p.inputs['Subsurface Weight'].default_value = 0.06
    p.inputs['Subsurface Radius'].default_value = (0.4, 0.2, 0.12)
    p.inputs['Subsurface Scale'].default_value = 0.02
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    # head-local unit coordinates are filled in by tao(): x right, z up, -y toward the viewer
    uv = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, axis in ((0, 'X'), (1, 'Z')):
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY_ADD'
        mul.name = f'k{axis}'
        nt.links.new(sep.outputs[axis], mul.inputs[0])
        mul.inputs[1].default_value = 1.0
        mul.inputs[2].default_value = 0.5
        nt.links.new(mul.outputs[0], uv.inputs[i])
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.name = 'mat'
    tex.image = bpy.data.images.load(str(mat_png), check_existing=True)
    tex.image.alpha_mode = 'STRAIGHT'
    tex.extension = 'CLIP'
    tex.interpolation = 'Cubic'
    nt.links.new(uv.outputs[0], tex.inputs['Vector'])
    # only the front half of the head takes the face (else it would show through on the back)
    front = nt.nodes.new('ShaderNodeMath')
    front.operation = 'MULTIPLY'
    front.name = 'kY'
    front.use_clamp = True
    nt.links.new(sep.outputs['Y'], front.inputs[0])
    front.inputs[1].default_value = -8.0
    a = nt.nodes.new('ShaderNodeMath')
    a.operation = 'MULTIPLY'
    nt.links.new(tex.outputs['Alpha'], a.inputs[0])
    nt.links.new(front.outputs[0], a.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(a.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value = hexrgb(da)
    nt.links.new(tex.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    # the face marks are ink on skin: no subsurface glow through them
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'MULTIPLY_ADD'
    nt.links.new(a.outputs[0], inv.inputs[0])
    inv.inputs[1].default_value = -0.06
    inv.inputs[2].default_value = 0.06
    nt.links.new(inv.outputs[0], p.inputs['Subsurface Weight'])
    return m


# ------------------------------------------------------------------ primitives
def _link(o, col):
    for c in o.users_collection:
        c.objects.unlink(o)
    col.objects.link(o)


def _mesh_obj(name, bm, col, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.data.materials.append(m)
    return o


def con_nhong(name, r1, r2, dai, col, m, seg=24):
    """A capsule hanging down -Z from its origin: radius r1 at the top, r2 at the bottom, both ends rounded."""
    bm = bmesh.new()
    rings = max(4, seg // 4)
    pts = []  # profile (radius, z) from top pole to bottom pole
    for i in range(rings + 1):
        a = math.pi / 2 * (1 - i / rings)
        pts.append((r1 * math.cos(a), r1 * math.sin(a)))
    for i in range(rings + 1):
        a = -math.pi / 2 * i / rings
        pts.append((r2 * math.cos(a), -dai + r2 * math.sin(a)))
    verts = []
    for (r, z) in pts:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)]
        verts.append(ring)
    for k in range(len(verts) - 1):
        for j in range(seg):
            bm.faces.new((verts[k][j], verts[k][(j + 1) % seg], verts[k + 1][(j + 1) % seg], verts[k + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh_obj(name, bm, col, m)


def cau(name, r, col, m, seg=24, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return _mesh_obj(name, bm, col, m)


def khoi(name, size, col, m, bevel=0.04, seg=4, taper=None):
    """Soft box centred on its origin. taper=(sx_top, sx_bottom) scales X of the top / bottom faces (torso shape)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if taper:
        for v in bm.verts:
            v.co.x *= taper[0] if v.co.z > 0 else taper[1]
    o = _mesh_obj(name, bm, col, m)
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL')
        b.width = min(bevel, min(size) * 0.48)
        b.segments = seg
        b.harden_normals = False
        b.limit_method = 'NONE'
    return o


def xuyen(name, R, r, col, m, seg=32):
    bm = bmesh.new()
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    bm_t = bmesh.new()
    # torus by sweeping a circle
    rings = []
    s2 = max(8, seg // 3)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        ring = []
        for j in range(s2):
            b = 2 * math.pi * j / s2
            rr = R + r * math.cos(b)
            ring.append(bm_t.verts.new((rr * c, rr * s, r * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        for j in range(s2):
            bm_t.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % s2], rings[i][(j + 1) % s2]))
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    bm_t.to_mesh(me)
    bm_t.free()
    bm.free()
    me.shade_smooth()
    me.materials.append(m)
    return o


def khop(name, parent, loc, col):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    e.empty_display_type = 'SPHERE'
    col.objects.link(e)
    e.parent = parent
    e.location = loc
    e.rotation_mode = 'XYZ'
    return e


def _gan(o, parent, loc=(0, 0, 0)):
    o.parent = parent
    o.location = loc


def _ap_dung(o):
    """Bake modifiers into the mesh (booleans are slow to evaluate per frame)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data
    o.modifiers.clear()
    o.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


# ------------------------------------------------------------------ paper-cut hair
# fringe lines in head units (x right, z up; the head has radius 1). Each list is the lower edge of the hair seen from
# the front, from the character's right (-x) to its left (+x). 'sprout' is the zigzag of goha-nv2-toc.tsx (SVG y flips).
FRINGE = {
    'sprout': [(-1.3, 0.0), (-1.06, 0.0), (-0.94, 0.52), (-0.78, 0.40), (-0.58, 0.66), (-0.40, 0.50), (-0.20, 0.72),
               (0.0, 0.50), (0.20, 0.70), (0.38, 0.46), (0.60, 0.64), (0.76, 0.36), (0.92, 0.44), (1.06, 0.0), (1.3, 0.0)],
    'buzz': [(-1.3, 0.1), (-1.0, 0.1), (-0.8, 0.58), (0.8, 0.58), (1.0, 0.1), (1.3, 0.1)],
    'bob': [(-1.3, -0.62), (-1.0, -0.62), (-0.9, -0.1), (-0.78, 0.42), (-0.5, 0.48), (0.0, 0.40), (0.5, 0.48),
            (0.78, 0.42), (0.9, -0.1), (1.0, -0.62), (1.3, -0.62)],
    'long': [(-1.3, -0.9), (-1.0, -0.9), (-0.86, -0.2), (-0.7, 0.36), (-0.3, 0.52), (0.1, 0.56), (0.6, 0.30),
             (0.86, -0.2), (1.0, -0.9), (1.3, -0.9)],
    'bunPin': [(-1.3, 0.0), (-1.0, 0.0), (-0.86, 0.44), (-0.4, 0.64), (0.2, 0.58), (0.7, 0.40), (0.98, 0.0), (1.3, 0.0)],
}
FRINGE['headband'] = FRINGE['buzz']
FRINGE['sprout0'] = FRINGE['sprout']
BACK = {'sprout': -0.62, 'sprout0': -0.62, 'buzz': -0.45, 'headband': -0.45, 'bob': -0.9, 'long': -1.1, 'bunPin': -0.6}
DAY = {'buzz': 1.035, 'headband': 1.035}  # hair shell scale over the head (thicker = more paper edge)


def _lang_tru(name, poly_xz, y0, y1, col):
    """A prism: polygon in the XZ plane extruded along Y from y0 to y1 (the boolean cutter)."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in poly_xz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(a)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    return o


def toc(name, kieu, R, dims, col, m, seg=48):
    """The hair shell: an ellipsoid a bit larger than the head, minus the face area under the fringe line and the
    nape below the back line. The cut faces between shell and skull read as the thickness of card paper."""
    s = DAY.get(kieu, 1.06)
    o = cau(name, 1.0, col, m, seg=seg, scale=(dims[0] * s, dims[1] * s, dims[2] * s))
    f = FRINGE[kieu]
    poly = [(x * R, z * R) for x, z in f] + [(1.3 * R, -2.2 * R), (-1.3 * R, -2.2 * R)]
    c1 = _lang_tru(name + '-cat1', poly, -2 * R, 0.25 * R, col)
    # nape line seen from the side: low at the back of the skull, rising to ear level at the front, so the profile
    # reads as a hair cap and not a box
    back = BACK[kieu]
    c2 = _lang_tru(name + '-cat2', [(-3 * R, 0.0), (3 * R, 0.0), (3 * R, -3 * R), (-3 * R, -3 * R)], -3 * R, 3 * R, col)
    c2.rotation_euler.x = -math.atan2(-back, 1.6)
    c2.location = (0, 0.1 * R, back * R * 0.45)
    for c in (c1, c2):
        b = o.modifiers.new('cat', 'BOOLEAN')
        b.operation = 'DIFFERENCE'
        b.solver = 'EXACT'
        b.object = c
    _ap_dung(o)
    for c in (c1, c2):
        bpy.data.objects.remove(c)
    return o


def choi_hoi(name, R, col, m):
    """The question-mark curl of "you" (the stroke path of goha-nv2-toc.tsx, SVG y flipped), a round tube."""
    s = R / 16
    cx, cy = -R * 0.12, R * 1.0
    pts = [(cx, cy - s), (cx + s, cy + 6 * s), (cx + 8 * s, cy + 9 * s), (cx + 7 * s, cy + 13.5 * s),
           (cx + 6 * s, cy + 17 * s), (cx + 1.2 * s, cy + 16 * s), (cx + 2 * s, cy + 12.8 * s)]
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1.3 * s
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(2)
    knots = [pts[0], pts[3], pts[6]]
    hin = [pts[0], pts[2], pts[5]]
    hout = [pts[1], pts[4], pts[6]]
    for bp, k, hi, ho in zip(sp.bezier_points, knots, hin, hout):
        bp.co = (k[0], 0, k[1])
        bp.handle_left = (hi[0], 0, hi[1])
        bp.handle_right = (ho[0], 0, ho[1])
    sp.bezier_points[0].handle_left = (pts[0][0], 0, pts[0][1] - s)
    sp.bezier_points[2].handle_right = (pts[6][0] - 0.3 * s, 0, pts[6][1] - s)
    o = bpy.data.objects.new(name, cu)
    col.objects.link(o)
    cu.materials.append(m)
    return o


# ------------------------------------------------------------------ build
def tao(ten, vi_tri=(0, 0, 0), huong=0.0, look=None, lod=0, bieu='smile', col=None, mat_png=None):
    """Build one character standing at vi_tri, turned huong degrees about Z (0 = facing -Y).
    look: a CAST entry name in `ten` or an explicit dict. lod 0 = hero, 1 = crowd (fewer polygons, no hair curl)."""
    L = dict(look or CAST[ten])
    seg = 40 if lod == 0 else 14
    if col is None:
        col = bpy.data.collections.new(ten)
        bpy.context.scene.collection.children.link(col)
    H = L['cao']
    R = H * 0.122  # head radius: the head is ~25 % of the height (the A·B card is 24 %, the benchmark a little more)
    dims = (0.97 * R, 0.9 * R, 1.03 * R)
    nu = L.get('nu', False)
    # vertical layout (fractions of the height, measured on the A·B card and lengthened in the legs for adults)
    z_hip = 0.40 * H
    z_hem = 0.355 * H
    z_sh = 0.70 * H
    z_head = H - dims[2] * 1.06 - 0.01 - 0.035 * H / 1.72  # the head sits low on the collar, almost no neck
    vai, gau = L['vai'] * H / 1.72, L['gau'] * H / 1.72
    the = 0.12 * H / 1.72
    j = {}
    root = khop(f'{ten}', None, vi_tri, col)
    root.empty_display_type = 'PLAIN_AXES'
    root.rotation_euler.z = math.radians(huong)
    j['root'] = root
    hong = j['hong'] = khop(f'{ten}.hong', root, (0, 0, z_hip), col)
    lung = j['lung'] = khop(f'{ten}.lung', hong, (0, 0, 0), col)
    m_ao = vat_lieu(L['ao'])
    m_vien = vat_lieu(L['vien'])
    m_quan = vat_lieu(L['quan'])
    m_da = vat_lieu(L['da'], 'da')
    m_giay = vat_lieu(L['giay'], 'giay')
    m_de = vat_lieu(tron(L['giay'], '#000000', 0.55), 'giay')
    m_toc = vat_lieu(L['toc'], 'toc')
    parts = []
    # torso: a soft trapezoid block; women's slightly narrower at the shoulder, wider at the hem
    th_h = z_sh - z_hem
    tw = max(vai, gau)
    torso = khoi(f'{ten}.than', (2 * tw, 2 * the, th_h), col, m_ao, bevel=0.07 * H / 1.72 if lod == 0 else 0.05,
                 seg=4 if lod == 0 else 2, taper=(vai / tw, gau / tw))
    _gan(torso, lung, (0, 0, (z_hem + z_sh) / 2 - z_hip))
    parts.append(torso)
    if lod == 0:
        lai = khoi(f'{ten}.lai', (2 * gau + 0.012, 2 * the + 0.012, 0.05), col, vat_lieu(tron(L['ao'], '#000000', 0.18)), 0.022, 3)
        _gan(lai, lung, (0, 0, z_hem + 0.025 - z_hip))
        parts.append(lai)
        if L['loai_ao'] == 'hoodie':
            # hood rolled behind the neck, the kangaroo pocket, two drawstrings in the trim colour
            mu = xuyen(f'{ten}.mu', 0.105 * H / 1.72, 0.05 * H / 1.72, col, vat_lieu(tron(L['ao'], '#000000', 0.12)))
            mu.scale = (1.15, 1.0, 0.75)
            mu.rotation_euler.x = math.radians(-18)
            _gan(mu, lung, (0, 0.035, z_sh - z_hip - 0.005))
            tui = khoi(f'{ten}.tui', (1.25 * gau, 0.03, 0.15 * H / 1.72), col, vat_lieu(tron(L['ao'], '#000000', 0.08)), 0.014, 3,
                       taper=(0.82, 1.0))
            _gan(tui, lung, (0, -the - 0.004, z_hem + 0.13 * H / 1.72 - z_hip))
            parts += [mu, tui]
            for sx in (-1, 1):
                d = con_nhong(f'{ten}.day{sx}', 0.007, 0.007, 0.17 * H / 1.72, col, m_vien, 10)
                _gan(d, lung, (sx * 0.045, -the - 0.012, z_sh - 0.03 - z_hip))
                d.rotation_euler.x = math.radians(-6)
                n = cau(f'{ten}.nut{sx}', 0.012, col, m_vien, 10)
                _gan(n, d, (0, 0, -0.17 * H / 1.72))
                parts += [d, n]
        else:
            co_ao = xuyen(f'{ten}.coao', 0.07 * H / 1.72, 0.018, col, m_vien)
            co_ao.scale = (1.2, 1.0, 1.0)
            _gan(co_ao, lung, (0, 0, z_sh - z_hip + 0.005))
            parts.append(co_ao)
    co = j['co'] = khop(f'{ten}.co', lung, (0, 0, z_sh - z_hip), col)
    neck = con_nhong(f'{ten}.coda', 0.06 * H / 1.72, 0.065 * H / 1.72, 0.05, col, m_da, 16 if lod == 0 else 8)
    _gan(neck, co, (0, 0, 0.07))
    parts.append(neck)
    dau = j['dau'] = khop(f'{ten}.dau', co, (0, 0, z_head - z_sh), col)
    mat_png = mat_png or tim_mat(L['mat'], bieu)
    m_dau = vat_lieu_dau(ten, L['da'], mat_png)
    nt = m_dau.node_tree
    nt.nodes['kX'].inputs[1].default_value = DECAL_R / R
    nt.nodes['kZ'].inputs[1].default_value = DECAL_R / R
    nt.nodes['kY'].inputs[1].default_value = -8.0 / R
    head = cau(f'{ten}.dauda', 1.0, col, m_dau, seg=seg + 8, scale=dims)
    _gan(head, dau)
    parts.append(head)
    kieu = L['kieu_toc']
    hair = toc(f'{ten}.toc', kieu, R, dims, col, m_toc, seg=seg + 8)
    _gan(hair, dau)
    parts.append(hair)
    if kieu == 'sprout' and lod == 0:
        cu = choi_hoi(f'{ten}.choi', R, col, m_toc)
        _gan(cu, dau, (0, 0.05 * R, 0.02 * R))
        parts.append(cu)
    if kieu == 'headband':
        band = xuyen(f'{ten}.bangdo', 1.0, 0.07, col, vat_lieu(L.get('phu', '#C49A5A')), seg)
        band.scale = (dims[0] * 1.04, dims[1] * 1.04, dims[2] * 1.04)
        band.rotation_euler.x = math.radians(-12)
        _gan(band, dau, (0, 0, 0.52 * R))
        parts.append(band)
    if kieu == 'bunPin':
        bun = cau(f'{ten}.bui', 0.42 * R, col, m_toc, seg)
        _gan(bun, dau, (0, 0.62 * R, 0.78 * R))
        ghim = con_nhong(f'{ten}.ghim', 0.04 * R, 0.04 * R, 0.9 * R, col, vat_lieu(L.get('phu', '#B08A5A'), 'giay'), 8)
        ghim.rotation_euler.y = math.radians(80)
        _gan(ghim, dau, (0.45 * R, 0.62 * R, 0.88 * R))
        parts += [bun, ghim]
    if kieu == 'long' and lod == 0:
        tam = khoi(f'{ten}.tocsau', (1.7 * R, 0.16 * R, 1.6 * R), col, m_toc, 0.07 * R, 3, taper=(1.0, 0.9))
        _gan(tam, dau, (0, 0.62 * R, -0.65 * R))
        parts.append(tam)
    if L.get('khan'):
        k = xuyen(f'{ten}.khan', 0.075 * H / 1.72, 0.032 * H / 1.72, col, vat_lieu(L['khan']), 28)
        k.scale = (1.15, 1.05, 1.0)
        _gan(k, co, (0, 0, 0.02))
        duoi = khoi(f'{ten}.khanduoi', (0.07, 0.025, 0.2), col, vat_lieu(L['khan']), 0.012, 3)
        duoi.rotation_euler = (math.radians(-8), 0, math.radians(8))
        _gan(duoi, co, (0.05, -0.085, -0.09))
        parts += [k, duoi]
    # arms: upper sleeve, forearm (sleeve for hoodie, skin for tee/tank), round hand
    ua, fa = 0.15 * H, 0.13 * H
    r_tay = (0.05 if L['loai_ao'] == 'hoodie' else 0.04) * H / 1.72
    r_ban = 0.045 * H / 1.72
    for sx, sd in ((1, 'L'), (-1, 'R')):
        vai_j = j[f'vai.{sd}'] = khop(f'{ten}.vai.{sd}', lung, (sx * (vai + r_tay * 0.35), 0, z_sh - z_hip - 0.05 * H / 1.72), col)
        tren_m = m_da if L['loai_ao'] == 'tank' else m_ao
        tren = con_nhong(f'{ten}.taytren.{sd}', r_tay, r_tay * 0.92, ua, col, tren_m, 18 if lod == 0 else 8)
        _gan(tren, vai_j)
        kh = j[f'khuyu.{sd}'] = khop(f'{ten}.khuyu.{sd}', vai_j, (0, 0, -ua), col)
        duoi_m = m_ao if L['loai_ao'] == 'hoodie' else m_da
        duoi = con_nhong(f'{ten}.tayduoi.{sd}', r_tay * (0.92 if duoi_m is m_ao else 0.7), r_tay * (0.85 if duoi_m is m_ao else 0.62), fa, col, duoi_m, 18 if lod == 0 else 8)
        _gan(duoi, kh)
        tay = j[f'tay.{sd}'] = khop(f'{ten}.tay.{sd}', kh, (0, 0, -fa - r_ban * 0.6), col)
        ban = cau(f'{ten}.bantay.{sd}', r_ban, col, m_da, 18 if lod == 0 else 8, scale=(0.95, 0.85, 1.05))
        _gan(ban, tay)
        parts += [tren, duoi, ban]
        if L['loai_ao'] == 'tee' and lod == 0:
            tay_ao = con_nhong(f'{ten}.tayao.{sd}', r_tay * 1.18, r_tay * 1.12, ua * 0.45, col, m_ao, 18)
            _gan(tay_ao, vai_j, (0, 0, 0.005))
            parts.append(tay_ao)
        # legs: stick legs in the trouser colour, block shoes
        lx = sx * gau * 0.5
        dui = j[f'dui.{sd}'] = khop(f'{ten}.dui.{sd}', hong, (lx, 0, 0), col)
        r_chan = 0.034 * H / 1.72
        l1, l2 = (z_hip - 0.075) * 0.5, (z_hip - 0.075) * 0.5
        c1 = con_nhong(f'{ten}.dui.{sd}m', r_chan, r_chan * 0.95, l1, col, m_quan, 14 if lod == 0 else 6)
        _gan(c1, dui)
        goi = j[f'goi.{sd}'] = khop(f'{ten}.goi.{sd}', dui, (0, 0, -l1), col)
        c2 = con_nhong(f'{ten}.ong.{sd}', r_chan * 0.95, r_chan * 0.9, l2, col, m_quan, 14 if lod == 0 else 6)
        _gan(c2, goi)
        co_chan = j[f'cochan.{sd}'] = khop(f'{ten}.cochan.{sd}', goi, (0, 0, -l2), col)
        giay = khoi(f'{ten}.giay.{sd}', (0.105 * H / 1.72, 0.2 * H / 1.72, 0.07), col, m_giay, 0.03 if lod == 0 else 0.02, 3 if lod == 0 else 1)
        _gan(giay, co_chan, (0, -0.045 * H / 1.72, -0.035))
        parts += [c1, c2, giay]
        if lod == 0:
            de = khoi(f'{ten}.de.{sd}', (0.112 * H / 1.72, 0.208 * H / 1.72, 0.02), col, m_de, 0.008, 2)
            _gan(de, co_chan, (0, -0.045 * H / 1.72, -0.065))
            parts.append(de)
    a = {'ten': ten, 'j': j, 'parts': parts, 'col': col, 'R': R, 'H': H, 'look': L, 'mat_dau': m_dau}
    if TOON and ('hv' in L or 'phu_kien' in L):
        import toon  # late import: toon builds on this module
        toon.mac_vai(a, lod)
    return a


def tim_mat(ai, bieu):
    """Face PNG for this cast member and expression; falls back to the "you" face, then to a smile."""
    for p in (MAT_DIR / f'{ai}-{bieu}.png', MAT_DIR / f'you-{bieu}.png', MAT_DIR / f'{ai}-smile.png', MAT_DIR / 'you-smile.png'):
        if p.exists():
            return p
    raise SystemExit(f'no face PNG in {MAT_DIR}')


def bieu_cam(a, ten_bieu, mat_png=None):
    """Swap the face. Falls back to the "you" face when the cast member has no PNG for that expression yet."""
    p = Path(mat_png) if mat_png else tim_mat(a['look']['mat'], ten_bieu)
    a['mat_dau'].node_tree.nodes['mat'].image = bpy.data.images.load(str(p), check_existing=True)


# ------------------------------------------------------------------ poses
# joint -> (x, y, z) Euler degrees. Arm conventions (arm hangs along -Z, character faces -Y): x < 0 swings the arm
# forward; for the left arm y < 0 lifts it outward, for the right arm y > 0. Elbow/knee bend: x < 0 bends the forearm
# forward, x > 0 bends the shin backward. lung tilts the whole upper body (x > 0 leans back, x < 0 bows).
TU_THE = {
    'dung': {'vai.L': (0, -6, 0), 'vai.R': (0, 6, 0), 'khuyu.L': (-8, 0, 0), 'khuyu.R': (-8, 0, 0)},
    'vay': {'vai.L': (0, -6, 0), 'vai.R': (-10, 150, 0), 'khuyu.R': (-35, 0, 0), 'dau': (0, -8, 0), 'lung': (0, 4, 0)},
    'cuoi': {'lung': (14, 0, 0), 'dau': (12, 0, 0), 'vai.L': (-30, -12, 0), 'vai.R': (-30, 12, 0),
             'khuyu.L': (-95, 0, 0), 'khuyu.R': (-95, 0, 0)},
    'chi-tay': {'vai.R': (-82, 10, 0), 'khuyu.R': (-6, 0, 0), 'vai.L': (0, -6, 0), 'dau': (0, 0, -8), 'lung': (0, 0, -6)},
    'vac': {'vai.L': (-150, -10, 0), 'vai.R': (-150, 10, 0), 'khuyu.L': (-70, 0, 0), 'khuyu.R': (-70, 0, 0), 'lung': (-6, 0, 0)},
    'ngoi': {'dui.L': (-90, 0, 0), 'dui.R': (-90, 0, 0), 'goi.L': (90, 0, 0), 'goi.R': (90, 0, 0), 'lung': (4, 0, 0),
             'vai.L': (-40, -8, 0), 'vai.R': (-40, 8, 0), 'khuyu.L': (-40, 0, 0), 'khuyu.R': (-40, 0, 0), '_ha': 0.36},
    'nam': {'root': (-90, 0, 0), 'vai.L': (0, -20, 0), 'vai.R': (0, 20, 0)},
    'chay': {'lung': (-12, 0, 0), 'vai.L': (40, -8, 0), 'vai.R': (-50, 8, 0), 'khuyu.L': (-80, 0, 0), 'khuyu.R': (-80, 0, 0),
             'dui.L': (-50, 0, 0), 'goi.L': (60, 0, 0), 'dui.R': (25, 0, 0), 'goi.R': (70, 0, 0), '_ha': 0.06},
    'ngoc-len': {'dau': (22, 0, 0), 'lung': (5, 0, 0), 'vai.L': (0, -8, 0), 'vai.R': (0, 8, 0)},
    'cam-vat': {'vai.L': (-28, -4, 0), 'vai.R': (-28, 4, 0), 'khuyu.L': (-62, 0, 14), 'khuyu.R': (-62, 0, -14)},
    'keo-day': {'lung': (18, 0, 0), 'vai.L': (-70, -4, 0), 'vai.R': (-75, 4, 0), 'khuyu.L': (-10, 0, 0), 'khuyu.R': (-10, 0, 0),
                'dui.L': (-25, 0, 0), 'goi.L': (20, 0, 0), 'dui.R': (15, 0, 0), 'goi.R': (25, 0, 0), '_ha': 0.06},
    'om': {'vai.L': (-60, -10, -20), 'vai.R': (-60, 10, 20), 'khuyu.L': (-70, 0, 20), 'khuyu.R': (-70, 0, -20), 'dau': (0, 10, 0)},
    'ngu': {'root': (-90, 0, 0), 'dau': (0, 0, 20), 'vai.L': (0, -10, 0), 'vai.R': (0, 10, 0)},
    'ban-phao': {'vai.R': (-10, 170, 0), 'khuyu.R': (-5, 0, 0), 'vai.L': (0, -10, 0), 'dau': (20, 0, 0)},
    'buoc-nut': {'lung': (-14, 0, 0), 'dau': (-18, 0, 0), 'vai.L': (-45, -2, 0), 'vai.R': (-45, 2, 0),
                 'khuyu.L': (-55, 0, 20), 'khuyu.R': (-55, 0, -20)},
    'ganh': {'vai.R': (-160, 30, 0), 'khuyu.R': (-120, 0, 0), 'vai.L': (-20, -8, 0), 'khuyu.L': (-20, 0, 0)},
    'cui': {'lung': (-35, 0, 0), 'dau': (-10, 0, 0), 'vai.L': (-30, -4, 0), 'vai.R': (-30, 4, 0)},
}
TU_THE['ngon-cai'] = {'vai.R': (-62, 10, 0), 'khuyu.R': (-80, 0, 0), 'vai.L': (0, -6, 0), 'khuyu.L': (-8, 0, 0), 'dau': (4, 0, 0)}
TU_THE['dua-tay'] = {'vai.R': (-58, 4, 0), 'khuyu.R': (-12, 0, 0), 'vai.L': (0, -6, 0), 'khuyu.L': (-8, 0, 0), 'dau': (-6, 0, 0)}
TU_THE['di'] = {'vai.L': (25, -6, 0), 'vai.R': (-25, 6, 0), 'khuyu.L': (-15, 0, 0), 'khuyu.R': (-25, 0, 0),
                'dui.L': (-22, 0, 0), 'goi.L': (10, 0, 0), 'dui.R': (16, 0, 0), 'goi.R': (22, 0, 0), '_ha': 0.02}


def tu_the(a, ten_hoac_dict, frame=None):
    """Apply a pose (resetting the other joints) and keyframe it when frame is given."""
    t = TU_THE[ten_hoac_dict] if isinstance(ten_hoac_dict, str) else ten_hoac_dict
    j = a['j']
    base_root = j['root'].get('_rz', None)
    if base_root is None:
        j['root']['_rz'] = j['root'].rotation_euler.z
        j['root']['_z'] = j['root'].location.z
        base_root = j['root']['_rz']
    for k, e in j.items():
        if k == 'root':
            e.rotation_euler = (0, 0, base_root)
        else:
            e.rotation_euler = (0, 0, 0)
    for k, v in t.items():
        if k.startswith('_'):
            continue
        rx, ry, rz = (math.radians(x) for x in v)
        if k == 'root':
            j['root'].rotation_euler = (rx, ry, base_root + rz)
        else:
            j[k].rotation_euler = (rx, ry, rz)
    # _ha: how far the hips drop (m) — sitting, running crouch; lying poses lift the root by the body's half depth
    j['hong'].location.z = 0.40 * a['H'] - t.get('_ha', 0.0)
    nam = 'root' in t and abs(t['root'][0]) > 45
    j['root'].location.z = j['root']['_z'] + (0.13 * a['H'] / 1.72 if nam else 0.0)
    if frame is not None:
        for e in j.values():
            e.keyframe_insert('rotation_euler', frame=frame)
            e.keyframe_insert('location', frame=frame)
# Strong acting poses (the benchmark acts with clear silhouettes: cheering arms, a pointing arm, hands on the head,
# hands on the hips). Used by dien.py's acting library (DONG_TAC) and by the scene picker (dien.chon_dien).
TU_THE['om-dau'] = {'vai.L': (-158, -34, 0), 'vai.R': (-158, 34, 0), 'khuyu.L': (-118, 0, 0), 'khuyu.R': (-118, 0, 0),
                    'lung': (-14, 0, 0), 'dau': (-12, 0, 0), 'dui.L': (-8, 0, 0), 'goi.L': (14, 0, 0), '_ha': 0.02}
TU_THE['gio-hai-tay'] = {'vai.L': (-22, -150, 0), 'vai.R': (-22, 150, 0), 'khuyu.L': (-18, 0, 0), 'khuyu.R': (-18, 0, 0),
                         'lung': (9, 0, 0), 'dau': (14, 0, 0)}
TU_THE['chi-manh'] = {'vai.R': (-96, 12, 0), 'khuyu.R': (-4, 0, 0), 'vai.L': (24, -28, 0), 'khuyu.L': (-70, 0, 0),
                      'lung': (-4, 0, -14), 'dau': (0, 0, -12), 'dui.L': (-14, 0, 0), 'dui.R': (10, 0, 0),
                      'goi.R': (8, 0, 0), '_ha': 0.01}
TU_THE['khoanh-tay'] = {'vai.L': (-40, -10, -25), 'vai.R': (-40, 10, 25), 'khuyu.L': (-100, 0, 35),
                        'khuyu.R': (-100, 0, -35), 'lung': (5, 0, 0), 'dau': (6, 0, 6)}
TU_THE['chong-nanh'] = {'vai.L': (12, -42, 0), 'vai.R': (12, 42, 0), 'khuyu.L': (-30, 95, 0), 'khuyu.R': (-30, -95, 0),
                        'lung': (6, 0, 0), 'dau': (8, 0, 0), 'dui.L': (0, -6, 0), 'dui.R': (0, 6, 0)}
TU_THE['ngoi-phich'] = {'dui.L': (-84, -8, 0), 'dui.R': (-84, 8, 0), 'goi.L': (8, 0, 0), 'goi.R': (14, 0, 0),
                        'lung': (16, 0, 0), 'dau': (-6, 0, 0), 'vai.L': (32, -16, 0), 'vai.R': (32, 16, 0),
                        'khuyu.L': (-6, 0, 0), 'khuyu.R': (-6, 0, 0), '_ha': 0.6}
TU_THE['quy'] = {'dui.L': (0, -4, 0), 'dui.R': (0, 4, 0), 'goi.L': (92, 0, 0), 'goi.R': (92, 0, 0), 'lung': (-6, 0, 0),
                 'dau': (-10, 0, 0), 'vai.L': (-24, -6, 0), 'vai.R': (-24, 6, 0), 'khuyu.L': (-40, 0, 0),
                 'khuyu.R': (-40, 0, 0), '_ha': 0.31}
TU_THE['nhun-vai'] = {'vai.L': (-8, -22, 0), 'vai.R': (-8, 22, 0), 'khuyu.L': (-84, 0, -34), 'khuyu.R': (-84, 0, 34),
                      'dau': (0, 14, 0), 'lung': (0, -4, 0)}
TU_THE['om-nhau'] = {'vai.L': (-72, -14, 22), 'vai.R': (-72, 14, -22), 'khuyu.L': (-58, 0, 42), 'khuyu.R': (-58, 0, -42),
                     'lung': (-8, 0, 0), 'dau': (-4, 0, 12)}
TU_THE['dap-tay'] = {'vai.R': (-150, 24, 0), 'khuyu.R': (-16, 0, 0), 'vai.L': (6, -14, 0), 'khuyu.L': (-20, 0, 0),
                     'lung': (6, 0, -8), 'dau': (10, 0, -6), 'dui.L': (-12, 0, 0), 'dui.R': (8, 0, 0)}
TU_THE['nga-ngua'] = {'dui.L': (-70, -12, 0), 'dui.R': (-96, 10, 0), 'goi.L': (40, 0, 0), 'goi.R': (6, 0, 0),
                      'lung': (34, 0, 0), 'dau': (-18, 0, 0), 'vai.L': (-150, -40, 0), 'vai.R': (-120, 60, 0),
                      'khuyu.L': (-30, 0, 0), 'khuyu.R': (-50, 0, 0), '_ha': 0.6}

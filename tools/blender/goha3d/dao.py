"""The island world of "Sinh tồn 365" as soft toy-like blocks (Eevee): two islands across a strait, a sandbar between
them, palms, huts, hammocks, campfires, the counter board in the sky, crowds by instancing, and five times of day in
the Cà phê đêm palette (black, brown, violet; the men's island leans brown, the women's island leans violet).

World map (metres, one layout for every shot so the geography stays consistent):
  south island "Nam": mound centred (0, -120), its north beach meets the sea near y = 0
  north island "Nữ":  mound centred (0, 390), its south beach meets the sea near y = 270
  sandbar "doi cát":  a low strip along x = 60 from y = 0 to y = 270 (dry at low tide)
  sea level z = -0.9; the sand of each island is just above it near the shore.
"""
import math
import os
import random
import zlib

import bpy
import bmesh
from mathutils import Vector

import chung
import nhan_vat as nv
from nhan_vat import hexrgb, tron, vat_lieu, TOON

if TOON:
    import toon

BIEN_Z = -0.9
DD_DIEN = None  # crowd mood of the scene being built (toon look): 'mung' cheers, None = the usual mix
# toon sand per island (base, ripple light, speckle): warm south, a little rosier north
CAT_TOON = {'#B88A62': ('#B8946E', '#C8A67E', '#8E7058'), '#A68AA6': ('#B0928E', '#C2A49E', '#88707A'),
            '#D2B696': ('#C0A07A', '#D0B28A', '#94785E')}
# toon sky (top, horizon, strength) and fog factor: the approved frames' violet sky, little haze
TOON_TROI = {'ngay': ('#2E2A5E', '#D49C8C', 0.75), 'binh-minh': ('#322860', '#DE9070', 0.8),
             'hoang-hon': ('#2E2050', '#E8784A', 0.9), 'dem': ('#0A0814', '#2A1E44', 0.6), 'bao': ('#22202E', '#4A4660', 0.7)}


def seed(ten):
    """A random seed from a name that is the same on every run (str hash() changes per process)."""
    return zlib.crc32(ten.encode('utf-8')) & 0xFFFF
DAO = {'nam': ((0.0, -120.0), (150.0, 125.0), 7.0), 'nu': ((0.0, 390.0), (150.0, 125.0), 7.0)}
DOI_X = 60.0

# time of day: sky top, sky horizon, sky strength, sun colour, sun power, sun elevation (deg), sun azimuth (deg),
# fog colour, fog density, sea colour
GIO = {
    'binh-minh': ('#3A2A66', '#F0905A', 0.55, '#FFAA70', 4.0, 9, 70, '#E8A090', 0.0006, '#221E3E'),
    'ngay': ('#33267A', '#F2A47E', 0.55, '#FFCC90', 5.0, 30, 140, '#C89CC8', 0.0003, '#1C1C40'),
    'hoang-hon': ('#2A1A48', '#E2683A', 0.5, '#FF8A44', 4.0, 7, 250, '#D88070', 0.0006, '#1E1832'),
    'dem': ('#0C0814', '#2A1E3A', 0.5, '#9C88E0', 0.5, 40, 200, '#3A2E50', 0.0012, '#14121E'),
    'bao': ('#26222C', '#4A4452', 0.6, '#B8B0C8', 1.2, 60, 160, '#5A5462', 0.004, '#1E222A'),
}


TOON_BIEN = {'binh-minh': '#3A4A7A', 'ngay': '#2E6A8A', 'hoang-hon': '#3A3A6A', 'dem': '#1A1E3A',
             'bao': '#2E3A48'}
DAO_CAO = 3.0  # island plateau height above the sea floor offset
DAO_SAU = 0.5  # how far below sea level the island rim sits


def _dao_z(u):
    """Island height for u = (normalised radius)^2: a plateau with a gentle beach near the rim."""
    return BIEN_Z - DAO_SAU + DAO_CAO * (1 - u ** 4)


def do_cao(x, y):
    """Ground height at (x, y): the island plateaus, the sandbar, else the sea floor under the water."""
    best = BIEN_Z - 1.5
    for (cx, cy), (rx, ry), h in DAO.values():
        u = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
        if u < 1.05:
            best = max(best, _dao_z(u))
    if abs(x - DOI_X) < 6 and -5 < y < 275:
        best = max(best, BIEN_Z + 0.15 - 0.02 * (x - DOI_X) ** 2)
    return best


def vl(col, rough=0.6, emit=0.0, ten='vl'):
    m = bpy.data.materials.new(f'{ten}-{col}')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(col)
    p.inputs['Roughness'].default_value = rough
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(col)
        p.inputs['Emission Strength'].default_value = emit
    return m


def cat_vl(col):
    """Sand: a soft colour with fine grain bump and a darker wet band handled by the shore ring. Toon look: painted
    sand with wind ripples, damp patches, speckles and footprints."""
    if TOON:
        c1, c2, c3 = CAT_TOON.get(col, (col, tron(col, '#FFFFFF', 0.25), tron(col, '#000000', 0.2)))
        return toon.hoa_van('cat-chan', c1, c2, c3, co=1.0, ten='cat-ve')
    m = vl(col, 0.92, ten='cat')
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 900.0
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.25
    nt.links.new(n.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    return m


def bien_vl(col, gon=False):
    """Sea. gon (night): fine ripples in metres break the moon's mirror image into a thin glitter streak that fades
    with distance, instead of a lamp-like column of light."""
    m = vl(col, 0.12, ten='bien')
    nt = m.node_tree
    w = nt.nodes.new('ShaderNodeTexWave')
    w.inputs['Scale'].default_value = 0.6
    w.inputs['Distortion'].default_value = 6.0
    w.inputs['Detail'].default_value = 3.0
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.0
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'ADD'
    nt.links.new(w.outputs['Fac'], mx.inputs[0])
    nt.links.new(n.outputs['Fac'], mx.inputs[1])
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.35
    b.inputs['Distance'].default_value = 0.2
    nt.links.new(mx.outputs[0], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    if gon:
        gon_song(m, b)
    return m


def gon_song(m, b=None):
    """Night water: fine ripples in metres (object space) on top of the material's own bump, so the moon's mirror
    image breaks into a thin glitter streak that fades with distance instead of a lamp-like column."""
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    g = nt.nodes.new('ShaderNodeTexNoise')
    g.inputs['Scale'].default_value = float(os.environ.get('GOHA_GON', '2.5'))  # ripples about 0.4 m across
    g.inputs['Detail'].default_value = 4.0
    g.inputs['Distortion'].default_value = 1.5
    g.noise_dimensions = '4D'  # the ripples drift with time: the glitter twinkles while the camera moves
    fc = g.inputs['W'].driver_add('default_value')
    fc.driver.expression = 'frame * 0.035'
    nt.links.new(tc.outputs['Object'], g.inputs['Vector'])
    b2 = nt.nodes.new('ShaderNodeBump')
    b2.inputs['Strength'].default_value = float(os.environ.get('GOHA_GON_BUMP', '0.9'))
    b2.inputs['Distance'].default_value = 0.05
    nt.links.new(g.outputs['Fac'], b2.inputs['Height'])
    if b is not None:
        nt.links.new(b.outputs['Normal'], b2.inputs['Normal'])
    nt.links.new(b2.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.06


def _obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    return o


def khoi(name, size, loc, m, bevel=0.04, rot=(0, 0, 0), seg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = _obj(name, bm, m)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL')
        b.width = min(bevel, min(size) * 0.45)
        b.segments = seg
    return o


def tru(name, r, h, loc, m, r2=None, rot=(0, 0, 0), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = _obj(name, bm, m)
    o.location, o.rotation_euler = loc, rot
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width = min(0.03, r * 0.25)
    b.segments = 2
    return o


def cau(name, r, loc, m, scale=(1, 1, 1), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = _obj(name, bm, m)
    o.location = loc
    return o


# ------------------------------------------------------------------ terrain
def dia_hinh(gio):
    t = GIO[gio]
    bo = ((1 - DAO_SAU / DAO_CAO) ** 0.25) ** 0.5  # rim fraction where the beach meets the water
    for phe, ((cx, cy), (rx, ry), h) in DAO.items():
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=180, y_segments=180, size=1.08)
        for v in bm.verts:
            u = v.co.x ** 2 + v.co.y ** 2
            v.co.z = _dao_z(min(u, 1.3)) if u < 1.3 else BIEN_Z - 2
            v.co.x *= rx
            v.co.y *= ry
        col = '#B88A62' if phe == 'nam' else '#A68AA6'  # the men's island leans brown, the women's violet
        o = _obj(f'dao-{phe}', bm, cat_vl(col))
        o.location = (cx, cy, 0)
        # wet sand: a darker flat disc just above the water, showing only in the thin band where the beach dips
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=128, radius=1)
        bmesh.ops.scale(bm, vec=(rx, ry, 1), verts=bm.verts)
        r = _obj(f'cat-uot-{phe}', bm, vl(tron(col, '#2A1E1A', 0.45), 0.35, ten='uot'))
        r.location = (cx, cy, BIEN_Z + 0.06)
    # a jungle hill in the middle of each island: the silhouette that reads across the strait
    for phe, ((cx, cy), (rx, ry), h) in DAO.items():
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1)
        rng = random.Random(11 if phe == 'nam' else 23)
        for v in bm.verts:
            v.co *= 1 + 0.06 * math.sin(5 * v.co.x + rng.random()) * math.cos(4 * v.co.y)
        bmesh.ops.scale(bm, vec=(rx * 0.42, ry * 0.4, 26), verts=bm.verts)
        m_doi = vl(LA_TOI if phe == 'nam' else '#4A3E4A', 0.85, ten='doi')
        if TOON:  # leaf clumps painted on the hill, so it reads as jungle and not as a smooth green dome
            m_doi = toon.hoa_van('rung', '#2E5A44', '#1A3A2E', '#3E7050', co=0.12) if phe == 'nam' else \
                toon.hoa_van('rung', '#3A4E5A', '#22303E', '#4A6270', co=0.12)
        hill = _obj(f'doi-{phe}', bm, m_doi)
        hill.location = (cx + (12 if phe == 'nam' else -14), cy + (-18 if phe == 'nam' else 20), BIEN_Z + 1.5)
        # palms around the rim, just above the beach, instanced from three prototypes
        n = 64
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.03, 0.03)
            f = rng.uniform(0.86, 0.92)
            x, y = cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)
            out = Vector((math.cos(a) / rx, math.sin(a) / ry)).normalized() * rng.uniform(0.05, 0.14)
            dua_inst((x, y, do_cao(x, y)), k % 3, rng.uniform(0, 6.28), rng.uniform(0.85, 1.15), (out.x, out.y))
    # shallow lagoon around each island: a lighter violet-teal ring on the water, so a high angle reads an island
    # in a lagoon instead of a flat disc
    for phe, ((cx, cy), (rx, ry), h) in DAO.items():
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=128, radius=1)
        bmesh.ops.scale(bm, vec=(rx * 1.16, ry * 1.18, 1), verts=bm.verts)
        m_nong = vl('#4A5A8A', 0.12, ten='nong')
        if gio == 'dem':
            gon_song(m_nong)
        r = _obj(f'nuoc-nong-{phe}', bm, m_nong)
        r.location = (cx, cy, BIEN_Z + 0.008)
    # sandbar
    khoi('doi-cat', (12, 285, 1.0), (DOI_X, 135, BIEN_Z - 0.35), cat_vl('#D2B696'), 0.4)
    # sea: a large plane with ripple bump; a pale foam ring along each island
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2500)
    o = _obj('bien', bm, toon.hoa_van('nuoc', TOON_BIEN.get(gio, t[9]), '#9AB8D8', None, co=0.15, ten='bien') if TOON
             else bien_vl(t[9], gio == 'dem'), smooth=False)
    o.location = (0, 135, BIEN_Z)
    for phe, ((cx, cy), (rx, ry), h) in DAO.items():
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, segments=128, radius=1)
        for v in bm.verts:
            v.co.x *= rx * bo * 1.003
            v.co.y *= ry * bo * 1.003
        me = bpy.data.meshes.new('bot')
        bm.to_mesh(me)
        bm.free()
        cu = bpy.data.objects.new(f'bot-{phe}', me)
        bpy.context.scene.collection.objects.link(cu)
        cu.location = (cx, cy, BIEN_Z + 0.02)
        s = cu.modifiers.new('day', 'SKIN')
        for sv in me.skin_vertices[0].data:
            sv.radius = (0.6, 0.04)
        me.materials.append(vl('#D8CCD8', 0.5, 0.0, 'bot'))


def troi(gio, bang=None):
    t = GIO[gio]
    tr = TOON_TROI[gio] if TOON else (t[0], t[1], t[2])
    chung.bau_troi(tr[0], tr[1], tr[2] * float(os.environ.get('GOHA_TROI', '1')))
    suong = float(os.environ.get('GOHA_SUONG', '0.35' if TOON else '1'))
    if suong > 0:
        chung.khoi_suong(t[8] * suong, t[7], (0, 135, 0))
    el, az = math.radians(t[5]), math.radians(t[6])
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    sun = chung.den('SUN', tuple(d * 50), t[3], t[4] * float(os.environ.get('GOHA_NANG', '1')), 1.5, nhin=(0, 0, 0))
    # a sun or moon disc on the sky for the low-sun times and night
    if gio in ('binh-minh', 'hoang-hon', 'dem'):
        p = Vector((0, 135, 0)) + d * 900
        cau('mat-troi', 34 if gio != 'dem' else 22, tuple(p), vl(t[3], 0.5, 6.0 if gio != 'dem' else 3.0, 'mt'), seg=24)
    if gio == 'dem':
        chung.den('SUN', (0, 0, 50), '#6A5698', 0.15, 10, nhin=(0, 10, 0))
        rng = random.Random(7)
        star = vl('#EAD4F0', 0.5, 8.0, 'sao')
        for i in range(160):
            a, e = rng.uniform(-1.2, 1.2), rng.uniform(0.15, 1.1)
            v = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * 1100
            cau(f'sao{i}', rng.uniform(1.0, 2.6), tuple(v + Vector((0, 135, 0))), star, seg=6)
    return sun


# ------------------------------------------------------------------ props
LA = '#55623A'
LA_TOI = '#3A4630'
THAN = '#7A5A40'


def dua(name, loc, cao=7.0, nghieng=(0.0, 0.0), la=LA):
    """A palm: a stack of bevelled trunk rings bending along the lean, a crown of bent fronds, coconuts."""
    x, y, z = loc
    m_than = vl(THAN, 0.8, ten='than')
    m_than2 = vl(tron(THAN, '#000000', 0.25), 0.8, ten='than2')
    n = 14
    top = Vector(loc)
    for i in range(n):
        u = i / n
        off = Vector((nghieng[0] * u * u * cao, nghieng[1] * u * u * cao, cao * u))
        r = 0.22 * (1 - 0.35 * u)
        tru(f'{name}-t{i}', r, cao / n * 1.02, tuple(Vector(loc) + off + Vector((0, 0, cao / n / 2))), m_than if i % 2 else m_than2, r * 0.92, seg=12)
        top = Vector(loc) + off + Vector((0, 0, cao / n))
    m_la = vl(la, 0.7, ten='la')
    m_la2 = vl(tron(la, '#000000', 0.25), 0.7, ten='la2')
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.3
        L = 2.6 + 0.4 * ((k * 7) % 3)
        f = khoi(f'{name}-la{k}', (L, 0.55, 0.04), (0, 0, 0), m_la if k % 2 else m_la2, 0.02)
        bm = f.modifiers.new('cong', 'SIMPLE_DEFORM')
        bm.deform_method = 'BEND'
        bm.angle = math.radians(-70)
        bm.deform_axis = 'Y'
        f.location = tuple(top + Vector((math.cos(a), math.sin(a), 0)) * L * 0.45)
        f.rotation_euler = (0, math.radians(18), a)
    m_qua = vl('#5A3A22', 0.6, ten='qua')
    for k in range(3):
        a = 2 * math.pi * k / 3
        cau(f'{name}-qua{k}', 0.16, tuple(top + Vector((math.cos(a) * 0.22, math.sin(a) * 0.22, -0.2))), m_qua, seg=12)
    return top


_DUA = {}


def dua_inst(loc, k, quay_z, s, nghieng):
    """An instance of palm prototype k. The lean is baked per prototype, so turn it toward `nghieng` by rotation."""
    key = k
    if key not in _DUA:
        col = bpy.data.collections.new(f'dua-mau-{k}')
        bpy.context.scene.collection.children.link(col)
        before = set(bpy.context.scene.collection.objects)
        dua(f'duamau{k}', (0, 0, 0), [7.5, 6.5, 8.2][k], ([0.12, 0.08, 0.16][k], 0.0), [LA, '#4E5A36', '#5E6A3E'][k])
        for o in set(bpy.context.scene.collection.objects) - before:
            bpy.context.scene.collection.objects.unlink(o)
            col.objects.link(o)
        bpy.context.scene.collection.children.unlink(col)
        _DUA[key] = col
    e = bpy.data.objects.new(f'dua-{k}-{len(bpy.data.objects)}', None)
    e.instance_type = 'COLLECTION'
    e.instance_collection = _DUA[key]
    e.location = loc
    e.rotation_euler.z = math.atan2(nghieng[1], nghieng[0]) if (nghieng[0] or nghieng[1]) else quay_z
    e.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    return e


def bui_co(name, loc, to=1.0, col='#5E6A3A'):
    """A tuft of beach grass: a fan of thin cones. Used as soft foreground."""
    rng = random.Random(seed(name))
    m = vl(col, 0.7, ten='co')
    for i in range(9):
        a = rng.uniform(0, 6.28)
        t = rng.uniform(0.3, 0.6)
        h = rng.uniform(0.5, 0.9) * to
        tru(f'{name}-{i}', 0.025 * to, h, (loc[0] + math.cos(a) * 0.1 * to, loc[1] + math.sin(a) * 0.1 * to, loc[2] + h / 2),
            m, r2=0.002, rot=(t * math.sin(a), t * math.cos(a), 0), seg=5)


def da(name, loc, r=0.6, col='#5A4A48'):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    rng = random.Random(seed(name))
    for v in bm.verts:
        v.co *= 1 + rng.uniform(-0.18, 0.18)
        v.co.z *= 0.6
    o = _obj(name, bm, toon.hoa_van('da', '#8A7A8E', '#3A2E40', '#A898AA', co=2.4) if TOON else vl(col, 0.85, ten='da'),
             smooth=False)
    o.location = loc
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width = 0.05
    b.segments = 2
    return o


def leu(name, loc, huong=0.0, col='#8A6A44'):
    """An A-frame hut of thatch blocks on a pole frame."""
    x, y, z = loc
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location, root.rotation_euler = loc, (0, 0, math.radians(huong))
    m = vl(col, 0.9, ten='mai')
    m2 = vl(tron(col, '#000000', 0.3), 0.9, ten='mai2')
    if TOON:  # thatch rows on the roof, the side's tint in the straw
        rom = tron('#C8A060', col, 0.3)
        m, m2 = toon.hoa_van('la', rom, tron(rom, '#000000', 0.45), co=3.5), toon.hoa_van('la', tron(rom, '#000000', 0.2),
                                                                                       tron(rom, '#000000', 0.55), co=3.5)
    for s in (-1, 1):
        r = khoi(f'{name}-mai{s}', (1.9, 3.2, 0.12), (s * 0.78, 0, 1.15), m if s > 0 else m2, 0.05, (0, s * math.radians(52), 0))
        r.parent = root
    for s in (-1, 1):
        c = tru(f'{name}-cot{s}', 0.06, 2.3, (0, s * 1.55, 1.15), vl(THAN, 0.8, ten='cot'), seg=10)
        c.parent = root
    noc = tru(f'{name}-noc', 0.07, 3.4, (0, 0, 2.3), vl(THAN, 0.8, ten='noc'), rot=(math.radians(90), 0, 0), seg=10)
    noc.parent = root
    return root


def vong(name, a, b, col='#C8A890'):
    """A hammock slung between two posts at a and b (ground points)."""
    m_cot = vl(THAN, 0.8, ten='cot')
    for i, p in enumerate((a, b)):
        tru(f'{name}-coc{i}', 0.07, 1.6, (p[0], p[1], p[2] + 0.8), m_cot, seg=10)
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.18
    cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    pa, pb = Vector(a) + Vector((0, 0, 1.4)), Vector(b) + Vector((0, 0, 1.4))
    sp.points.add(8)
    for i, pt in enumerate(sp.points):
        u = i / 8
        q = pa.lerp(pb, u) - Vector((0, 0, 0.55 * math.sin(math.pi * u)))
        pt.co = (q.x, q.y, q.z, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.scale = (1, 1, 1)
    cu.materials.append(toon.hoa_van('soc', '#D8B880', '#A8784A', None, 6.0) if TOON else vl(col, 0.9, ten='vong'))
    return o


def lua(name, loc, to=1.0):
    """Campfire: stone ring, crossed logs, glowing flame blobs and a warm light that flickers by seed. Toon look: three
    nested layers of curling flame tongues, embers and see-through smoke; its light casts no shadow until the shot
    turns it on for the fires near the camera (animatic.bong_lua_gan)."""
    x, y, z = loc
    if TOON:
        toon.lua(f'{name}-goc', loc, 0.75 * to, seed=seed(name), den=True, khoi_cao=2.2, bong=False)
        return
    m_da = vl('#4A3E3C', 0.85, ten='dalua')
    for k in range(8):
        a = 2 * math.pi * k / 8
        cau(f'{name}-d{k}', 0.13 * to, (x + math.cos(a) * 0.45 * to, y + math.sin(a) * 0.45 * to, z + 0.05), m_da, (1, 1, 0.7), 8)
    m_go = vl('#4A3020', 0.8, ten='golua')
    for k in range(3):
        a = math.pi * k / 3
        tru(f'{name}-g{k}', 0.06 * to, 0.8 * to, (x, y, z + 0.12 * to), m_go, rot=(math.radians(80), 0, a), seg=8)
    # flame: tongues of tapering cones, red at the rim, yellow at the core, leaning a little each
    rng = random.Random(seed(name))
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        r = 0.12 if k else 0.0
        h = rng.uniform(0.45, 0.8) * to
        c, e = (('#D8380E', 2.2), ('#F26A12', 2.6), ('#FFA030', 3.0))[k % 3]
        f = tru(f'{name}-ngon{k}', 0.11 * to, h, (x + math.cos(a) * r * to, y + math.sin(a) * r * to, z + 0.15 * to + h / 2),
                vl(c, 0.5, e, 'ngon'), r2=0.004, rot=(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0), seg=8)
        f.visible_shadow = False
    loi = cau(f'{name}-loi', 0.1 * to, (x, y, z + 0.3 * to), vl('#FFD070', 0.5, 4.0, 'loi'), (1, 1, 1.6), 10)
    loi.visible_shadow = False
    chung.den('POINT', (x, y, z + 0.7 * to), '#FF7A2A', 380 * to, 0.25).name = f'{name}-den'  # firelight (lua_sang)


def ba_lo(name, loc, col='#6B4A3A', huong=0.0):
    o = khoi(name, (0.36, 0.22, 0.48), (loc[0], loc[1], loc[2] + 0.24), vl(col, 0.8, ten='balo'), 0.07, (0, 0, math.radians(huong)))
    khoi(name + '-tui', (0.26, 0.06, 0.18), (loc[0], loc[1] - 0.13, loc[2] + 0.16), vl(tron(col, '#000000', 0.2), 0.8, ten='tui'), 0.03)
    return o


def phao(name, loc, bay=False):
    """The red flare: a stubby tube on the ground, or a bright ball high in the sky with a smoke trail and red light."""
    if not bay:
        tru(name, 0.05, 0.3, (loc[0], loc[1], loc[2] + 0.15), vl('#B8322A', 0.5, ten='phao'), seg=12)
        cau(name + '-nap', 0.05, (loc[0], loc[1], loc[2] + 0.31), vl('#EAD4BA', 0.5, ten='nap'), seg=10)
        return
    b = cau(name, 0.8, loc, vl('#FF4A3A', 0.4, 30.0, 'phaobay'), seg=16)
    b.visible_shadow = False
    tru(name + '-khoi', 0.5, 30, (loc[0], loc[1], loc[2] - 15), vl('#8A7A7A', 0.9, ten='khoi'), r2=0.9, seg=12)
    chung.den('POINT', loc, '#FF3A2A', 60000, 1.0)


def bang_dem(chu, loc=(0, 135, 80), rong=60.0):
    """The counter board in the sky (also the caption card of graphic scenes): a dark slab with glowing text. Long
    captions are wrapped into lines and the slab grows to hold them."""
    import textwrap
    dong = textwrap.wrap(chu, 26) if len(chu) > 22 else [chu]
    co = rong * (0.11 if len(dong) == 1 else 0.06)
    cao = max(rong * 0.22, len(dong) * co * 1.35 + co)
    khoi('bang', (rong, 1.0, cao), loc, vl('#140D10', 0.6, ten='bang'), min(1.2, rong * 0.03))
    f = chung.font_dam()
    cu = bpy.data.curves.new('chu', 'FONT')
    cu.body = chr(10).join(dong)
    cu.font = f
    cu.size = co
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = min(0.2, rong * 0.004)
    o = bpy.data.objects.new('chu', cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = (loc[0], loc[1] - 0.7, loc[2])
    o.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(vl('#EAD4BA', 0.5, 6.0, 'chubang'))
    o.visible_shadow = False
    return o


def truc_thang(name, loc, huong=0.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location, root.rotation_euler = loc, (0, 0, math.radians(huong))
    m = vl('#4A4250', 0.45, ten='tt')
    parts = [cau(name + '-than', 1.0, (0, 0, 0), m, (1.0, 2.0, 1.0)),
             tru(name + '-duoi', 0.25, 4.0, (0, 3.6, 0.3), m, r2=0.12, rot=(math.radians(90), 0, 0)),
             khoi(name + '-canh', (0.12, 8.0, 0.04), (0, 0, 1.15), vl('#2A2430', 0.5, ten='canh'), 0.02),
             khoi(name + '-kinh', (1.2, 0.9, 0.7), (0, -1.3, 0.2), vl('#9C88E0', 0.1, 0.6, 'kinh'), 0.3)]
    for s in (-1, 1):
        parts.append(tru(f'{name}-chan{s}', 0.05, 3.0, (s * 0.8, 0, -1.1), m, rot=(math.radians(90), 0, 0)))
    for p in parts:
        p.parent = root
    den = chung.den('SPOT', (loc[0], loc[1], loc[2] - 1.2), '#FFF0D8', 30000, 0.3, nhin=(loc[0], loc[1], 0), spot=30)
    bpy.context.view_layer.update()
    den.parent = root  # the searchlight flies with the hull
    den.matrix_parent_inverse = root.matrix_world.inverted()
    return root


def coc_tay_vin(y0, y1, buoc=6.0, dut=None):
    """Posts and a rope handrail along the sandbar; dut=(ya, yb) leaves a broken gap."""
    m = vl(THAN, 0.8, ten='coc')
    ys = []
    y = y0
    while y <= y1:
        ys.append(y)
        y += buoc
    for i, yy in enumerate(ys):
        z = do_cao(DOI_X + 2.2, yy)
        tru(f'coc{i}', 0.07, 1.4, (DOI_X + 2.2, yy, z + 0.6), m, seg=8)
    cu = bpy.data.curves.new('daytay', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.025
    for a, b in zip(ys, ys[1:]):
        if dut and a >= dut[0] and b <= dut[1]:
            continue
        sp = cu.splines.new('POLY')
        sp.points.add(4)
        for k, pt in enumerate(sp.points):
            u = k / 4
            yy = a + (b - a) * u
            pt.co = (DOI_X + 2.2, yy, do_cao(DOI_X + 2.2, yy) + 1.15 - 0.18 * math.sin(math.pi * u), 1)
    o = bpy.data.objects.new('daytay', cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(vl('#C8A27A', 0.8, ten='day'))


DAO_CU_DON = {  # simple block props: size, colour, roughness, emission
    'dua': ((0.3, 0.3, 0.34), '#5A6A30', 0.6, 0), 'am-nhom': ((0.4, 0.4, 0.32), '#B8B4BC', 0.25, 0),
    'non-la': ((0.6, 0.6, 0.22), '#D8C08A', 0.8, 0), 'can-nuoc': ((0.28, 0.2, 0.42), '#8EA6C8', 0.2, 0),
    'la-che-mua': ((1.4, 0.9, 0.04), '#5E6A3A', 0.7, 0), 'go': ((2.4, 0.3, 0.3), '#6A4A30', 0.8, 0),
    'muoi': ((0.5, 0.5, 0.3), '#F0EAE6', 0.6, 0), 'ca-kho': ((1.6, 0.1, 1.0), '#A07A4A', 0.7, 0),
    'luoi': ((1.4, 0.05, 1.0), '#8A7A6A', 0.9, 0), 'be-nuoc': ((1.6, 1.6, 0.8), '#7A6A5A', 0.8, 0),
    'lich': ((0.6, 0.06, 0.8), '#EAD4BA', 0.7, 0.4), 'thuoc-do-luc': ((0.3, 0.14, 0.45), '#6A5698', 0.4, 0),
    'bat': ((0.24, 0.24, 0.1), '#C8B8A8', 0.4, 0), 'dao': ((0.04, 0.3, 0.02), '#B8B4BC', 0.2, 0),
    'day-thung': ((0.4, 0.4, 0.18), '#C8A27A', 0.8, 0), 'khan-tim': ((0.5, 0.3, 0.05), '#5A2A4A', 0.8, 0),
    'ga': ((0.3, 0.42, 0.42), '#C86A3A', 0.7, 0),
}


def dao_cu(ten, loc, i=0, phe='nam', rz=0.0):
    """Place one prop on the ground at loc. Returns the object the camera can focus on (hero props from dao_cu.py
    carry their size in ['co'])."""
    import dao_cu as dc  # late import: dao_cu builds on this module's helpers
    x, y, z = loc
    if ten in dc.TAO:
        return dc.tao(ten, loc, rz, phe, i)
    if ten == 'ba-lo':
        return ba_lo(f'balo{i}', loc)
    if ten == 'phao-do':
        return phao(f'phao{i}', loc)
    if ten == 'lua':
        lua(f'lua{i}', loc)
        return None
    if ten == 'leu':
        return leu(f'leu{i}', (x, y + 3, z), 15)
    if ten == 'vong':
        return vong(f'vong{i}', (x - 1.4, y + 2, z), (x + 1.4, y + 2.4, z))
    if ten == 'truc-thang':
        return truc_thang(f'tt{i}', (x + 4, y + 10, z + 9), 30)
    if ten == 'coc-tay-vin':
        return None  # built with the sandbar set
    if ten == 'ga':
        g = cau(f'ga{i}', 0.18, (x, y, z + 0.25), vl('#C86A3A', 0.7, ten='ga'), (1, 1.3, 1))
        cau(f'gadau{i}', 0.09, (x, y - 0.22, z + 0.45), vl('#C86A3A', 0.7, ten='ga'))
        khoi(f'gamao{i}', (0.03, 0.12, 0.1), (x, y - 0.22, z + 0.56), vl('#B8322A', 0.6, ten='mao'), 0.01)
        khoi(f'gaduoi{i}', (0.05, 0.2, 0.3), (x, y + 0.2, z + 0.42), vl('#2A2A3A', 0.6, ten='duoi'), 0.02, (math.radians(-30), 0, 0))
        return g
    size, col, rough, emit = DAO_CU_DON.get(ten, ((0.3, 0.3, 0.3), '#8A6A50', 0.7, 0))
    shape = cau if ten in ('dua', 'bat') else None
    if shape:
        return cau(f'{ten}{i}', size[0] / 2, (x, y, z + size[2] / 2), vl(col, rough, emit, ten), (1, 1, size[2] / size[0]))
    if ten == 'non-la':
        return tru(f'{ten}{i}', size[0] / 2, size[2], (x, y, z + size[2] / 2), vl(col, rough, ten=ten), r2=0.01, seg=24)
    if ten in ('am-nhom', 'can-nuoc', 'day-thung', 'be-nuoc', 'muoi'):
        return tru(f'{ten}{i}', size[0] / 2, size[2], (x, y, z + size[2] / 2), vl(col, rough, emit, ten), seg=24)
    return khoi(f'{ten}{i}', size, (x, y, z + size[2] / 2), vl(col, rough, emit, ten), 0.03)


# ------------------------------------------------------------------ crowds
_MAU_DAM = {}


def _mau_dam_dong(phe, k):
    """Prototype crowd members (lod 1) built once in a hidden collection, posed, instanced many times."""
    key = (phe, k)
    if key in _MAU_DAM:
        return _MAU_DAM[key]
    col = bpy.data.collections.new(f'mau-{phe}-{k}')
    if TOON:
        # in the scene while it is built: the hair's boolean face cut is applied from the evaluated mesh, and a
        # collection outside the scene is never evaluated (the old look's crowd heads are whole hair balls, no face);
        # an_mau_dam_dong() takes it out again
        bpy.context.scene.collection.children.link(col)
    a = nv.tao(f'm{phe}{k}', (0, 0, 0), 0, look=nv.dam_dong_look(phe, k), lod=1, col=col,
               bieu=['smile', 'laugh', 'determined', 'smile'][k % 4] if DD_DIEN != 'mung' else ['laugh', 'smile'][k % 2])
    tu = ['dung', 'vay', 'cuoi', 'dung', 'di', 'chi-tay', 'dung', 'ngoc-len']
    if DD_DIEN == 'mung':  # a cheering crowd: arms up, waving, pointing
        tu = ['gio-hai-tay', 'vay', 'gio-hai-tay', 'cuoi', 'gio-hai-tay', 'chi-manh', 'vay', 'gio-hai-tay']
    nv.tu_the(a, tu[k % 8])
    _MAU_DAM[key] = col
    return col


def dam_dong(phe, n, tam, rong, sau, nhin, seed=1, tranh=()):
    """n people of one side scattered over a rectangle (centre tam, width rong, depth sau) on the ground, facing the
    point nhin; tranh = points to keep clear (the named characters)."""
    if n <= 0:
        return
    rng = random.Random(seed)
    k_mau = 8
    cols = [_mau_dam_dong(phe, k) for k in range(k_mau)]
    placed = 0
    tries = 0
    while placed < n and tries < n * 20:
        tries += 1
        x = tam[0] + rng.uniform(-rong / 2, rong / 2)
        y = tam[1] + rng.uniform(-sau / 2, sau / 2)
        if any((Vector((x, y)) - Vector(p[:2])).length < 0.9 for p in tranh):
            continue
        z = do_cao(x, y)
        if z < BIEN_Z + 0.05:
            continue
        e = bpy.data.objects.new(f'dd-{phe}-{placed}', None)
        e.instance_type = 'COLLECTION'
        e.instance_collection = cols[rng.randrange(k_mau)]
        e.location = (x, y, z)
        d = Vector(nhin[:2]) - Vector((x, y))
        e.rotation_euler.z = math.atan2(d.x, -d.y) + rng.uniform(-0.5, 0.5)
        s = rng.uniform(0.94, 1.06)
        e.scale = (s, s, s)
        bpy.context.scene.collection.objects.link(e)
        placed += 1


def an_mau_dam_dong():
    """Prototype collections live outside the scene tree, so only their instances render."""
    for col in _MAU_DAM.values():
        if col.name in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.unlink(col)


def reset():
    _MAU_DAM.clear()
    _DUA.clear()
    nv._MAT.clear()

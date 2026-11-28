"""Toon look for the goha3d engine ("Sinh tồn 365" look approved on 07/11/2026): soft two-tone toon shading with a
paper grain, hex colours shown as their hex (linear conversion), painted procedural patterns for clothes and for the big
surfaces (sand with wind ripples and footprints, planks, thatch, canvas, rock), stylised three-layer fire and see-through
smoke, wooden boards with Vietnamese text and tally posts, Kenney CC0 models (instanced, recoloured to the palette), and
the compositor pass (glow halo around the named characters from the Cryptomatte asset matte, bloom, vignette).

Switched on by the environment: GOHA_LOOK=toon (anything else keeps the old Principled look, for A/B).
    import toon
    if toon.BAT: ...
The sample-frame scripts of tools/blender/khung-mau/ import this module through phong_cach.py.
"""
import math
import os
import random
from pathlib import Path

import bpy
import bmesh

import chung
from nhan_vat import hexrgb as _hex_srgb, tron

BAT = os.environ.get('GOHA_LOOK', '') in ('toon', 'dam')  # dam.py builds on the toon set-up
GOC = Path(__file__).resolve().parents[3]
KENNEY = GOC / 'tai-san' / 'cc0' / 'kenney'


def lin(c):
    """sRGB channel (0..1) -> linear, so a hex colour shows on screen as that hex under the Standard transform."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h, a=1.0):
    r, g, b, _ = _hex_srgb(h)
    return (lin(r), lin(g), lin(b), a)


def _lin4(v):
    return (lin(v[0]), lin(v[1]), lin(v[2]), v[3] if len(v) > 3 else 1.0)

# ------------------------------------------------------------------ toon shading
# The look is a soft two-tone: lit side = base colour tinted by the light colour and compressed (so a fire still
# brightens what is near it), shadow side = base colour times a cool violet. A faint paper grain keeps flat colours
# from looking like plastic. Everything goes out as emission, so the view transform leaves the colours clean.
CFG = dict(bong='#4A3C6E', lo=0.004, hi=0.05, gain=1.15, tint=0.6, grain=0.07)
CFG0 = dict(CFG)
# per time of day for the animatic: shadow tint, terminator band, gain, light-colour tint (the sample frames used the
# 'ngay' row for the market and a darker violet for the night)
TOON_GIO = {
    'ngay': dict(bong='#8A7AB8', lo=0.02, hi=0.25, gain=1.05, tint=0.5),
    'binh-minh': dict(bong='#7A6AA8', lo=0.02, hi=0.22, gain=1.08, tint=0.55),
    'hoang-hon': dict(bong='#6A5498', lo=0.02, hi=0.22, gain=1.08, tint=0.6),
    'dem': dict(bong='#3A3060', lo=0.01, hi=0.12, gain=1.15, tint=0.6),
    'bao': dict(bong='#5A5A7A', lo=0.02, hi=0.2, gain=1.05, tint=0.4),
}


def _nhom_toon():
    g = bpy.data.node_groups.get('goha-toon')
    if g:
        return g
    g = bpy.data.node_groups.new('goha-toon', 'ShaderNodeTree')
    it = g.interface
    it.new_socket('Color', in_out='INPUT', socket_type='NodeSocketColor').default_value = (0.8, 0.8, 0.8, 1)
    s = it.new_socket('Vien', in_out='INPUT', socket_type='NodeSocketFloat')
    s.default_value = 0.0
    it.new_socket('VienMau', in_out='INPUT', socket_type='NodeSocketColor').default_value = (1, 0.85, 0.6, 1)
    it.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N, L = g.nodes, g.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')

    def m(op, a=None, b=None, clamp=False):
        n = N.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def val(name, v):
        n = N.new('ShaderNodeValue')
        n.name = name
        n.outputs[0].default_value = v
        return n.outputs[0]

    dif = N.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = N.new('ShaderNodeShaderToRGB')
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW')
    L.new(s2r.outputs['Color'], bw.inputs[0])
    lum = bw.outputs[0]
    # hue of the light, pulled toward white so the base colour stays readable under coloured light
    inv = m('DIVIDE', 1.0, m('ADD', lum, 0.0005))
    tint = N.new('ShaderNodeVectorMath')
    tint.operation = 'SCALE'
    L.new(s2r.outputs['Color'], tint.inputs[0])
    L.new(inv, tint.inputs['Scale'])
    mixw = N.new('ShaderNodeMix')
    mixw.data_type = 'RGBA'
    L.new(val('tint', CFG['tint']), mixw.inputs[0])
    mixw.inputs[6].default_value = (1, 1, 1, 1)
    L.new(tint.outputs[0], mixw.inputs[7])
    # level = 1 - exp(-k * lum): compresses bright light, keeps falloff
    level = m('SUBTRACT', 1.0, m('EXPONENT', m('MULTIPLY', lum, -3.0)))
    lvl = m('MULTIPLY', level, val('gain', CFG['gain']))
    lit = N.new('ShaderNodeVectorMath')
    lit.operation = 'SCALE'
    L.new(mixw.outputs[2], lit.inputs[0])
    L.new(lvl, lit.inputs['Scale'])
    # terminator: a short soft band, so cast shadows read as shapes
    mr = N.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    L.new(lum, mr.inputs['Value'])
    L.new(val('lo', CFG['lo']), mr.inputs['From Min'])
    L.new(val('hi', CFG['hi']), mr.inputs['From Max'])
    sh = N.new('ShaderNodeMix')
    sh.data_type = 'RGBA'
    L.new(mr.outputs[0], sh.inputs[0])
    rgb = N.new('ShaderNodeRGB')
    rgb.name = 'bong'
    rgb.outputs[0].default_value = hexrgb(CFG['bong'])
    L.new(rgb.outputs[0], sh.inputs[6])
    L.new(lit.outputs[0], sh.inputs[7])
    # paper grain on the base colour
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 22.0
    nz.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    grn = N.new('ShaderNodeVectorMath')
    grn.operation = 'SCALE'
    L.new(gi.outputs['Color'], grn.inputs[0])
    gmul = m('ADD', m('MULTIPLY', m('SUBTRACT', nz.outputs['Fac'], 0.5), val('grain', CFG['grain'])), 1.0)
    L.new(gmul, grn.inputs['Scale'])
    out = N.new('ShaderNodeMix')
    out.data_type = 'RGBA'
    out.blend_type = 'MULTIPLY'
    out.inputs[0].default_value = 1.0
    L.new(grn.outputs[0], out.inputs[6])
    L.new(sh.outputs[2], out.inputs[7])
    # inner rim (optional per material): facing ^ 3 on the lit side
    lw = N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    rim = m('MULTIPLY', m('MULTIPLY', m('POWER', lw.outputs['Facing'], 3.0), gi.outputs['Vien']), mr.outputs[0])
    rimc = N.new('ShaderNodeVectorMath')
    rimc.operation = 'SCALE'
    L.new(gi.outputs['VienMau'], rimc.inputs[0])
    L.new(rim, rimc.inputs['Scale'])
    add = N.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    L.new(out.outputs[2], add.inputs[0])
    L.new(rimc.outputs[0], add.inputs[1])
    em = N.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    L.new(add.outputs[0], em.inputs['Color'])
    L.new(em.outputs[0], go.inputs['Shader'])
    return g


def cau_hinh(**kw):
    """Tune the shared toon group for the current scene (shadow tint, terminator band, gain)."""
    CFG.update(kw)
    g = _nhom_toon()
    g.nodes['bong'].outputs[0].default_value = hexrgb(CFG['bong'])
    for k in ('lo', 'hi', 'gain', 'tint', 'grain'):
        g.nodes[k].outputs[0].default_value = CFG[k]


_TOON = {}


def reset():
    """Forget the caches: a scene rebuilt from an empty file must not reuse materials or models of the last one."""
    _TOON.clear()
    _KEN.clear()
    CFG.clear()
    CFG.update(CFG0)


def _toon_nut(nt, vien=0.0):
    gn = nt.nodes.new('ShaderNodeGroup')
    gn.node_tree = _nhom_toon()
    gn.inputs['Vien'].default_value = vien
    out = nt.nodes.get('Material Output') or nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(gn.outputs[0], out.inputs['Surface'])
    return gn


def toon(col, ten='toon', vien=0.0):
    """A flat toon material of one colour."""
    key = (col, ten, vien)
    if key in _TOON:
        return _TOON[key]
    m = bpy.data.materials.new(f'{ten}-{col}')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    gn = _toon_nut(nt, vien)
    gn.inputs['Color'].default_value = hexrgb(col)
    m['toon'] = True
    _TOON[key] = m
    return m


def phat_sang(col, sang=4.0, ten='sang'):
    """An emissive material (fire, lamp glass, glowing windows): no toon, it blooms in the compositor."""
    key = (col, ten, -sang)
    if key in _TOON:
        return _TOON[key]
    m = bpy.data.materials.new(f'{ten}-{col}')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = hexrgb(col)
    e.inputs['Strength'].default_value = sang
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    m['toon'] = True
    _TOON[key] = m
    return m


def toon_hoa(m, vien=0.0):
    """Convert a Principled material in place to the toon group, keeping whatever feeds its base colour (a colour, a
    face decal mix, an image texture). Strongly emissive materials stay emissive."""
    if m is None or m.get('toon') or not m.use_nodes:
        return m
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p is None:
        return m
    es = p.inputs['Emission Strength'].default_value
    if es > 0.5 and not p.inputs['Emission Color'].is_linked:
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = _lin4(p.inputs['Emission Color'].default_value)
        e.inputs['Strength'].default_value = es * 1.6
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        nt.links.new(e.outputs[0], out.inputs['Surface'])
        m['toon'] = True
        return m
    base = p.inputs['Base Color']
    src = base.links[0].from_socket if base.is_linked else None
    col = _lin4(base.default_value)  # goha3d writes hex/255 straight into linear slots
    if src is not None and src.node.type == 'MIX' and not src.node.name.startswith('nhuom'):  # the face decal: skin colour under the ink
        for i in (6, 7):
            if not src.node.inputs[i].is_linked:
                src.node.inputs[i].default_value = _lin4(src.node.inputs[i].default_value)
    alpha = p.inputs['Alpha']
    asrc = alpha.links[0].from_socket if alpha.is_linked else None
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
    gn = nt.nodes.new('ShaderNodeGroup')
    gn.node_tree = _nhom_toon()
    gn.inputs['Vien'].default_value = vien
    if src is not None:
        nt.links.new(src, gn.inputs['Color'])
    else:
        gn.inputs['Color'].default_value = col
    if asrc is not None:  # cut-out textures (leaves): mix with transparent by alpha
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(asrc, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(gn.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(gn.outputs[0], out.inputs['Surface'])
    nt.nodes.remove(p)
    m['toon'] = True
    return m


def toon_tat_ca(vien=0.0):
    for m in list(bpy.data.materials):
        toon_hoa(m, vien)


# ------------------------------------------------------------------ painted patterns
def _nhan(N, L, x, k):
    n = N.new('ShaderNodeMath')
    n.operation = 'MULTIPLY'
    L.new(x, n.inputs[0])
    n.inputs[1].default_value = k
    return n.outputs[0]


def _cat_ve(N, L, v, mix, step, c1, c2, c3):
    """Painted sand: soft wind ripples (distorted bands), big damp patches, fine speckles of c3."""
    w = N.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'Y'
    w.inputs['Scale'].default_value = 1.2
    w.inputs['Distortion'].default_value = 5.0
    w.inputs['Detail'].default_value = 1.5
    L.new(v, w.inputs['Vector'])
    col = mix(step(w.outputs['Fac'], 0.82, 0.06), c1, c2)
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.35
    L.new(v, nz.inputs['Vector'])
    col = mix(step(nz.outputs['Fac'], 0.62, 0.06), col, tron(c1, '#5A4A6A', 0.12))
    vo = N.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 9.0
    L.new(v, vo.inputs['Vector'])
    col = mix(step(vo.outputs['Distance'], 0.09, 0.02), c3 or tron(c1, '#000000', 0.2), col)
    return col


def hoa_van(kieu, c1, c2, c3=None, co=10.0, ten=None, vien=0.0, quay=0.0):
    """A toon material whose colour is a painted pattern in object space (metres):
    soc = horizontal stripes, soc-doc = vertical, cham = polka dots, hoa = scattered five-petal flowers (c3 = centre),
    caro = gingham, tho-cam = diamond band (Vietnamese brocade), van-go = wood planks with grain, la = thatch."""
    key = ('hv', kieu, c1, c2, c3, co, vien, quay)
    if key in _TOON:
        return _TOON[key]
    m = bpy.data.materials.new(ten or f'hv-{kieu}-{c1}')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N['Principled BSDF'])
    gn = _toon_nut(nt, vien)
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (co, co, co)
    mp.inputs['Rotation'].default_value = (0, 0, quay)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    v = mp.outputs[0]
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(v, sep.inputs[0])

    def mix(fac, a, b):
        n = N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            L.new(fac, n.inputs[0])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str):
                n.inputs[i].default_value = hexrgb(c)
            else:
                L.new(c, n.inputs[i])
        return n.outputs[2]

    def step(x, edge, soft=0.04):
        mr = N.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        L.new(x, mr.inputs['Value'])
        mr.inputs['From Min'].default_value = edge - soft
        mr.inputs['From Max'].default_value = edge + soft
        return mr.outputs[0]

    def frac_wave(x, duty=0.5):
        """1 inside the stripe: fract(x) < duty (a triangle wave keeps it anti-aliased)."""
        fr = N.new('ShaderNodeMath')
        fr.operation = 'FRACT'
        L.new(x, fr.inputs[0])
        tri = N.new('ShaderNodeMath')
        tri.operation = 'PINGPONG'
        L.new(x, tri.inputs[0])
        tri.inputs[1].default_value = 0.5
        return step(tri.outputs[0], 0.5 - duty / 2, 0.03)

    if kieu in ('soc', 'soc-doc'):
        f = frac_wave(sep.outputs['Z' if kieu == 'soc' else 'X'], 0.45)
        col = mix(f, c1, c2)
        if c3:  # thin pinstripe in the middle of the base band
            g = frac_wave(sep.outputs['Z' if kieu == 'soc' else 'X'], 0.08)
            col = mix(g, col, c3)
    elif kieu == 'caro':
        a = frac_wave(sep.outputs['X'], 0.5)
        b = frac_wave(sep.outputs['Z'], 0.5)
        col = mix(a, c1, tron(c1, c2, 0.5))
        col = mix(b, col, c2)
        both = N.new('ShaderNodeMath')
        both.operation = 'MULTIPLY'
        L.new(a, both.inputs[0])
        L.new(b, both.inputs[1])
        col = mix(both.outputs[0], col, c3 or tron(c2, '#000000', 0.25))
    elif kieu in ('cham', 'hoa'):
        vo = N.new('ShaderNodeTexVoronoi')
        vo.feature = 'F1'
        vo.inputs['Randomness'].default_value = 0.0 if kieu == 'cham' else 0.75
        L.new(v, vo.inputs['Vector'])
        d = vo.outputs['Distance']
        if kieu == 'cham':
            col = mix(step(d, 0.22, 0.03), c2, c1)
        else:
            # petal radius r(θ) = 0.2 + 0.12 cos(5θ), θ from the offset to the cell centre
            off = N.new('ShaderNodeVectorMath')
            off.operation = 'SUBTRACT'
            L.new(v, off.inputs[0])
            L.new(vo.outputs['Position'], off.inputs[1])
            so = N.new('ShaderNodeSeparateXYZ')
            L.new(off.outputs[0], so.inputs[0])
            at = N.new('ShaderNodeMath')
            at.operation = 'ARCTAN2'
            L.new(so.outputs['Z'], at.inputs[0])
            L.new(so.outputs['X'], at.inputs[1])
            r = N.new('ShaderNodeMath')
            r.operation = 'MULTIPLY'
            L.new(at.outputs[0], r.inputs[0])
            r.inputs[1].default_value = 5.0
            cs = N.new('ShaderNodeMath')
            cs.operation = 'COSINE'
            L.new(r.outputs[0], cs.inputs[0])
            rr = N.new('ShaderNodeMath')
            rr.operation = 'MULTIPLY_ADD'
            L.new(cs.outputs[0], rr.inputs[0])
            rr.inputs[1].default_value = 0.11
            rr.inputs[2].default_value = 0.2
            dd = N.new('ShaderNodeMath')
            dd.operation = 'SUBTRACT'
            L.new(d, dd.inputs[0])
            L.new(rr.outputs[0], dd.inputs[1])
            petal = step(dd.outputs[0], 0.0, 0.025)
            col = mix(petal, c2, c1)
            col = mix(step(d, 0.075, 0.02), c3 or '#F2C230', col)
    elif kieu == 'tho-cam':
        # diamonds from a checker on the 45° axes, kept inside a horizontal band; c3 = band edge lines
        ad = N.new('ShaderNodeMath')
        ad.operation = 'ADD'
        L.new(sep.outputs['X'], ad.inputs[0])
        L.new(sep.outputs['Z'], ad.inputs[1])
        sb = N.new('ShaderNodeMath')
        sb.operation = 'SUBTRACT'
        L.new(sep.outputs['X'], sb.inputs[0])
        L.new(sep.outputs['Z'], sb.inputs[1])
        a = frac_wave(ad.outputs[0], 0.5)
        b = frac_wave(sb.outputs[0], 0.5)
        x = N.new('ShaderNodeMath')
        x.operation = 'COMPARE'
        L.new(a, x.inputs[0])
        L.new(b, x.inputs[1])
        x.inputs[2].default_value = 0.5
        col = mix(x.outputs[0], c1, c2)
        if c3:
            band = frac_wave(sep.outputs['Z'], 0.12)
            col = mix(band, col, c3)
    elif kieu == 'van-go':
        # planks along X: dark seams every unit in Z, grain from stretched noise
        seam = frac_wave(sep.outputs['Z'], 0.06)
        nz = N.new('ShaderNodeTexWave')
        nz.wave_type = 'BANDS'
        nz.bands_direction = 'Z'
        nz.inputs['Scale'].default_value = 3.0
        nz.inputs['Distortion'].default_value = 6.0
        nz.inputs['Detail'].default_value = 2.0
        L.new(v, nz.inputs['Vector'])
        col = mix(step(nz.outputs['Fac'], 0.75, 0.08), c1, tron(c1, '#000000', 0.18))
        col = mix(seam, col, c2)
    elif kieu == 'cat':
        col = _cat_ve(N, L, v, mix, step, c1, c2, c3)
    elif kieu == 'cat-chan':
        # 'cat' plus footprints: oval dents (about 13 x 6 cm per metre of co) in loose trails, only where a slow noise
        # says people walked, half of the cells left empty so they read as steps, not as a pattern
        col = _cat_ve(N, L, v, mix, step, c1, c2, c3)
        mp2 = N.new('ShaderNodeMapping')
        mp2.inputs['Scale'].default_value = (4.5, 2.2, 1.0)
        L.new(v, mp2.inputs['Vector'])
        vo = N.new('ShaderNodeTexVoronoi')
        vo.inputs['Randomness'].default_value = 0.5
        L.new(mp2.outputs[0], vo.inputs['Vector'])
        dent = step(vo.outputs['Distance'], 0.28, 0.04)  # 1 outside the oval
        lay = N.new('ShaderNodeSeparateColor')
        L.new(vo.outputs['Color'], lay.inputs[0])
        nz = N.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 0.18
        L.new(v, nz.inputs['Vector'])
        co_dau = N.new('ShaderNodeMath')
        co_dau.operation = 'MULTIPLY'
        L.new(step(nz.outputs['Fac'], 0.56, 0.02), co_dau.inputs[0])
        L.new(step(lay.outputs[0], 0.45, 0.01), co_dau.inputs[1])
        an = N.new('ShaderNodeMath')
        an.operation = 'MULTIPLY'
        inv = N.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        L.new(dent, inv.inputs[1])
        L.new(inv.outputs[0], an.inputs[0])
        L.new(co_dau.outputs[0], an.inputs[1])
        col = mix(an.outputs[0], col, tron(c1, '#5A4060', 0.24))
    elif kieu == 'vai-bat':
        # canvas: a fine two-tone weave, darker seams every unit, soft weather stains
        a = frac_wave(_nhan(N, L, sep.outputs['X'], 14.0), 0.5)
        b = frac_wave(_nhan(N, L, sep.outputs['Z'], 14.0), 0.5)
        x = N.new('ShaderNodeMath')
        x.operation = 'COMPARE'
        L.new(a, x.inputs[0])
        L.new(b, x.inputs[1])
        x.inputs[2].default_value = 0.5
        col = mix(x.outputs[0], tron(c1, '#000000', 0.06), c1)
        nz = N.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 1.6
        L.new(v, nz.inputs['Vector'])
        col = mix(step(nz.outputs['Fac'], 0.62, 0.08), col, tron(c1, c3 or '#6A5040', 0.25))
        col = mix(frac_wave(sep.outputs['X'], 0.05), col, c2)
    elif kieu == 'da':
        # rock: flat facets in two tones (Voronoi cells) and dark cracks along the cell edges
        vo = N.new('ShaderNodeTexVoronoi')
        L.new(v, vo.inputs['Vector'])
        lay = N.new('ShaderNodeSeparateColor')
        L.new(vo.outputs['Color'], lay.inputs[0])
        col = mix(step(lay.outputs[0], 0.5, 0.02), c1, c3 or tron(c1, '#FFFFFF', 0.18))
        ed = N.new('ShaderNodeTexVoronoi')
        ed.feature = 'DISTANCE_TO_EDGE'
        L.new(v, ed.inputs['Vector'])
        col = mix(step(ed.outputs['Distance'], 0.045, 0.015), c2, col)
    elif kieu == 'nuoc':
        # water: a flat colour with sparse painted ripple strokes of c2 (thin bright crests of distorted bands)
        w = N.new('ShaderNodeTexWave')
        w.wave_type = 'BANDS'
        w.bands_direction = 'X'
        w.inputs['Scale'].default_value = 2.0
        w.inputs['Distortion'].default_value = 9.0
        w.inputs['Detail'].default_value = 2.0
        L.new(v, w.inputs['Vector'])
        nz = N.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 0.6
        L.new(v, nz.inputs['Vector'])
        crest = N.new('ShaderNodeMath')
        crest.operation = 'MULTIPLY'
        L.new(step(w.outputs['Fac'], 0.93, 0.02), crest.inputs[0])
        L.new(step(nz.outputs['Fac'], 0.55, 0.05), crest.inputs[1])
        col = mix(crest.outputs[0], c1, tron(c1, c2, 0.55))
    elif kieu == 'rung':
        # a jungle canopy seen from afar: round leaf clumps in two greens with dark gaps
        vo = N.new('ShaderNodeTexVoronoi')
        L.new(v, vo.inputs['Vector'])
        lay = N.new('ShaderNodeSeparateColor')
        L.new(vo.outputs['Color'], lay.inputs[0])
        col = mix(step(lay.outputs[0], 0.5, 0.02), c1, c3 or tron(c1, '#FFFFFF', 0.15))
        col = mix(step(vo.outputs['Distance'], 0.62, 0.05), col, c2)
    elif kieu == 'dan':
        # woven bamboo: a basket weave, alternating horizontal and vertical slats in two tones with dark gaps
        a = frac_wave(sep.outputs['X'], 0.5)
        b = frac_wave(sep.outputs['Z'], 0.5)
        x = N.new('ShaderNodeMath')
        x.operation = 'COMPARE'
        L.new(a, x.inputs[0])
        L.new(b, x.inputs[1])
        x.inputs[2].default_value = 0.5
        col = mix(x.outputs[0], c1, c2)
        sx = N.new('ShaderNodeMath')
        sx.operation = 'MULTIPLY'
        L.new(sep.outputs['X'], sx.inputs[0])
        sx.inputs[1].default_value = 4.0
        g = frac_wave(sx.outputs[0], 0.12)
        col = mix(g, col, c3 or tron(c1, '#000000', 0.4))
    elif kieu == 'la':
        # thatch: overlapping rows of leaf tips (a saw wave in Z offset by a triangle in X)
        tri = N.new('ShaderNodeMath')
        tri.operation = 'PINGPONG'
        xs = N.new('ShaderNodeMath')
        xs.operation = 'MULTIPLY'
        L.new(sep.outputs['X'], xs.inputs[0])
        xs.inputs[1].default_value = 3.0
        L.new(xs.outputs[0], tri.inputs[0])
        tri.inputs[1].default_value = 0.5
        zz = N.new('ShaderNodeMath')
        zz.operation = 'ADD'
        L.new(sep.outputs['Z'], zz.inputs[0])
        L.new(tri.outputs[0], zz.inputs[1])
        fr = N.new('ShaderNodeMath')
        fr.operation = 'FRACT'
        L.new(zz.outputs[0], fr.inputs[0])
        col = mix(step(fr.outputs[0], 0.82, 0.05), mix(step(fr.outputs[0], 0.4, 0.4), tron(c1, '#000000', 0.15), c1), c2)
    else:
        col = None
        gn.inputs['Color'].default_value = hexrgb(c1)
    if col is not None:
        L.new(col, gn.inputs['Color'])
    m['toon'] = True
    _TOON[key] = m
    return m

# ------------------------------------------------------------------ mesh helpers
def _obj(ten, bm, m, smooth=True, col=None):
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(ten, me)
    (col or bpy.context.scene.collection).objects.link(o)
    if m is not None:
        o.data.materials.append(m)
    return o


def hop(ten, size, loc, m, bevel=0.02, rot=(0, 0, 0), seg=2, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = _obj(ten, bm, m, smooth=False)
    if bevel:
        b = o.modifiers.new('bv', 'BEVEL')
        b.width = min(bevel, min(size) * 0.45)
        b.segments = seg
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o


def tru(ten, r, h, loc, m, r2=None, rot=(0, 0, 0), seg=16, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = _obj(ten, bm, m, smooth=True)
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o


def cau(ten, r, loc, m, scale=(1, 1, 1), seg=16, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = _obj(ten, bm, m)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def ban_nguyet(ten, r, loc, m, day=0.02, seg=16, parent=None):
    """A half disc with its flat edge on top (scalloped valance, bunting): stands in the XZ plane facing -Y."""
    bm = bmesh.new()
    pts = [(r * math.cos(math.pi + math.pi * k / seg), r * math.sin(math.pi + math.pi * k / seg)) for k in range(seg + 1)]
    f = [bm.verts.new((x, -day / 2, z)) for x, z in pts]
    b = [bm.verts.new((x, day / 2, z)) for x, z in pts]
    bm.faces.new(f)
    bm.faces.new(list(reversed(b)))
    n = len(f)
    for i in range(n):
        bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(ten, bm, m, smooth=False)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def rong(ten, loc=(0, 0, 0)):
    e = bpy.data.objects.new(ten, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    return e


def chu(ten, body, loc, size, m, rot=(math.radians(90), 0, 0), day=0.004, parent=None, can='CENTER'):
    """In-world text (Be Vietnam Pro ExtraBold): stands upright facing -Y by default."""
    cu = bpy.data.curves.new(ten, 'FONT')
    cu.body = body
    cu.font = chung.font_dam()
    cu.size = size
    cu.align_x = can
    cu.align_y = 'CENTER'
    cu.extrude = day
    cu.space_line = 0.9
    o = bpy.data.objects.new(ten, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o

# ------------------------------------------------------------------ fire and smoke
def _luoi_lua(ten, h, r, cong, xoay, m, seg=14, rings=12):
    """One flame tongue: a teardrop lathe, round at the bottom, a pointed tip that curls sideways."""
    bm = bmesh.new()
    rows = []
    for i in range(rings + 1):
        t = i / rings
        rad = r * (math.sin(min(1.0, t / 0.28) * math.pi / 2) if t < 0.28 else ((1 - t) / 0.72) ** 1.15)
        z = h * t
        ox = cong * h * t * t
        row = [bm.verts.new((ox + rad * math.cos(2 * math.pi * k / seg), rad * math.sin(2 * math.pi * k / seg), z))
               for k in range(seg)]
        rows.append(row)
    for i in range(rings):
        for k in range(seg):
            bm.faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
    bm.faces.new(list(reversed(rows[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(ten, bm, m)
    o.rotation_euler.z = xoay
    o.visible_shadow = False
    return o


def lua(ten, loc, to=1.0, seed=1, den=True, khoi_cao=0.0, tro=True, nang=1.0, bong=True):
    """A stylised campfire: stone ring, crossed logs, three nested layers of curling flame tongues (red-orange,
    amber, pale core), a few embers, an optional rising smoke plume and a warm point light."""
    rng = random.Random(seed)
    root = rong(ten, loc)
    m_da = toon('#5A5266', 'da-lua')
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.1, 0.1)
        cau(f'{ten}-da{k}', 0.12 * to, (math.cos(a) * 0.5 * to, math.sin(a) * 0.5 * to, 0.05 * to), m_da,
            (1.2, 1.0, 0.7), 8, parent=root).rotation_euler.z = a
    m_go = hoa_van('van-go', '#7A4A2E', '#4A2A1A', co=6.0)
    for k in range(4):
        a = math.pi * k / 4 + 0.3
        tru(f'{ten}-go{k}', 0.06 * to, 0.95 * to, (0, 0, 0.1 * to), m_go, rot=(math.radians(78), 0, a), seg=10, parent=root)
    if tro:
        cau(f'{ten}-loi', 0.32 * to, (0, 0, 0.02), phat_sang('#FF5A1A', 2.5 * nang, 'than-hong'), (1, 1, 0.18), 12, parent=root)
    lop = (('#FF4E14', 6.0 * nang, 1.0, 0.24, 6), ('#FFA02A', 8.0 * nang, 0.72, 0.17, 5), ('#FFE7A0', 10.0 * nang, 0.45, 0.1, 3))
    for li, (c, e, hk, rk, n) in enumerate(lop):
        m = phat_sang(c, e, f'lua{li}')
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.4, 0.4) + li
            d = (0.16 - 0.05 * li) * to * (1 if n > 1 else 0)
            h = to * hk * rng.uniform(0.75, 1.15) * (1.25 if k == 0 else 1.0)
            o = _luoi_lua(f'{ten}-ngon{li}{k}', h, rk * to * rng.uniform(0.8, 1.1), rng.uniform(-0.35, 0.35), a, m)
            o.parent = root
            o.location = (math.cos(a) * d, math.sin(a) * d, 0.12 * to + li * 0.01)
    m_t = phat_sang('#FFC060', 14.0 * nang, 'tan-lua')
    for k in range(10):
        cau(f'{ten}-tan{k}', 0.018 * to, (rng.uniform(-0.4, 0.4) * to, rng.uniform(-0.4, 0.4) * to, rng.uniform(1.0, 2.0) * to),
            m_t, seg=6, parent=root).visible_shadow = False
    if khoi_cao:
        khoi(f'{ten}-khoi', (0, 0, 1.1 * to), khoi_cao * to, seed=seed, parent=root)
    if den:
        d = chung.den('POINT', (loc[0], loc[1], loc[2] + 0.75 * to), '#FF8A3A', 520 * to * to * nang, 0.25 * to, bong=bong)
        d.name = f'{ten}-den'
    return root


def toon_mo(col, alpha, ten='mo'):
    """A see-through toon material (smoke, mist): the toon colour mixed with transparency, blended."""
    key = (col, ten, 'mo', round(alpha, 2))
    if key in _TOON:
        return _TOON[key]
    m = bpy.data.materials.new(f'{ten}-{col}-{alpha:.2f}')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    gn = _toon_nut(nt)
    gn.inputs['Color'].default_value = hexrgb(col)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gn.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    m.use_transparency_overlap = False
    m['toon'] = True
    _TOON[key] = m
    return m


def khoi(ten, loc, cao=3.0, seed=1, parent=None, mau='#5A4E72', n=6, gio=(0.9, 0.2)):
    """A toon smoke plume: a few soft puffs that widen, fade and drift downwind as they rise."""
    rng = random.Random(seed + 77)
    for k in range(n):
        t = (k + rng.uniform(-0.2, 0.2)) / (n - 1)
        r = (0.12 + 0.42 * t) * cao / 3.0
        dx, dy = gio[0] * t * t * cao / 3.0, gio[1] * t * t * cao / 3.0
        o = cau(f'{ten}{k}', r, (loc[0] + dx, loc[1] + dy, loc[2] + 0.2 + t * cao), toon_mo(tron(mau, '#B8B0CC', t * 0.5), 0.7 - 0.5 * t, 'khoi'),
                (1.15, 1.0, 0.8), 16, parent=parent)
        o.rotation_euler.z = rng.uniform(0, 3)
        o.visible_shadow = False

# ------------------------------------------------------------------ signs
def vua_chu(body, size, rong):
    """Letter size for a line that fits a board `rong` m wide (ExtraBold caps are about 0.62 em a letter): unchanged
    when it fits, so the Vietnamese boards keep their size; a longer line (English) shrinks instead of overhanging."""
    w = 0.62 * size * max(1, len(body))
    return size if w <= rong else size * rong / w


def bang_go(ten, loc, rz, dong, rong_m=1.4, cao_m=None, co_chu=0.22, cot=True, cao_cot=1.0, mau_go='#9A6A42',
            mau_chu='#F6E7C8', son=None, nghieng=0.0):
    """A plank board on two posts with painted text lines (list of strings). son = a painted background colour."""
    root = rong(ten, loc)
    root.rotation_euler = (0, nghieng, rz)
    n = len(dong)
    cao_m = cao_m or (n * co_chu * 1.35 + co_chu * 0.9)
    m_go = hoa_van('van-go', mau_go, tron(mau_go, '#000000', 0.45), co=1.0 / max(0.12, cao_m / max(2, round(cao_m / 0.16))))
    tam_z = (cao_cot if cot else 0) + cao_m / 2
    hop(f'{ten}-mat', (rong_m, 0.05, cao_m), (0, 0, tam_z), m_go, 0.015, parent=root)
    if son:
        hop(f'{ten}-son', (rong_m * 0.9, 0.01, cao_m * 0.82), (0, -0.028, tam_z), toon(son, 'son'), 0.005, parent=root)
    if cot:
        m_cot = toon(tron(mau_go, '#000000', 0.3), 'cot')
        for s in (-1, 1):
            hop(f'{ten}-cot{s}', (0.07, 0.07, cao_cot + cao_m + 0.1), (s * rong_m * 0.38, 0.04, (cao_cot + cao_m + 0.1) / 2 - 0.05),
                m_cot, 0.01, parent=root)
    m_chu = toon(mau_chu, 'chu')
    for i, s in enumerate(dong):
        z = tam_z + (n - 1) * co_chu * 0.675 - i * co_chu * 1.35
        chu(f'{ten}-chu{i}', s, (0, -0.035, z), vua_chu(s, co_chu * (1.0 if i == 0 else 0.85), rong_m), m_chu, parent=root)
    return root


def vach_dem(ten, loc, rz, so=7, cao=0.5):
    """Tally marks carved on a short post (groups of five with the slash)."""
    root = rong(ten, loc)
    root.rotation_euler.z = rz
    hop(f'{ten}-coc', (0.5, 0.06, cao + 0.6), (0, 0, (cao + 0.6) / 2), hoa_van('van-go', '#B07A4A', '#6A4228', co=4), 0.01, parent=root)
    m = toon('#2A1A14', 'vach')
    for i in range(so):
        g, k = divmod(i, 5)
        if k == 4:
            hop(f'{ten}-g{i}', (0.2, 0.012, 0.02), (-0.12 + g * 0.24 + 0.04, -0.035, 0.6 + cao * 0.5), m, 0, rot=(0, math.radians(-35), 0), parent=root)
        else:
            hop(f'{ten}-v{i}', (0.018, 0.012, cao * 0.5), (-0.17 + g * 0.24 + k * 0.045, -0.035, 0.6 + cao * 0.5), m, 0, parent=root)
    return root

# ------------------------------------------------------------------ Kenney props (CC0)
_KEN = {}


def _nhuom(m, mau, k):
    """Pull a material's base colour (a texture or a flat colour) toward a palette colour."""
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p is None:
        return
    base = p.inputs['Base Color']
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'COLOR'
    mx.name = 'nhuom'
    mx.inputs[0].default_value = k
    if base.is_linked:
        nt.links.new(base.links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = _lin4(base.default_value)
    mx.inputs[7].default_value = hexrgb(mau)
    nt.links.new(mx.outputs[2], base)


def kenney(goi, ten, loc, rz=0.0, s=1.0, mau=None, bang=None, nhuom=0.35, vl=None):
    """Place a Kenney GLB model, instanced: the file is imported once per (pack, model, colour) and every further call
    only adds an instance. Colour follows the frame's palette: mau = one flat toon colour instead of the kit's colour
    atlas; bang = a palette hex the atlas colours are pulled toward by `nhuom` (0..1), so a crate or a barrel keeps its
    painted detail but sits in the warm south or the cool north family; vl = one material for the whole model
    (a painted pattern, e.g. canvas on a tent)."""
    key = (goi, ten, mau, bang, nhuom, vl.name if vl else None)
    if key not in _KEN:
        p = KENNEY / goi / 'Models' / 'GLB format' / f'{ten}.glb'
        if not p.exists():
            raise FileNotFoundError(f'Kenney model missing: {p}')
        truoc = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(p))
        moi_obj = [o for o in bpy.data.objects if o not in truoc]
        col = bpy.data.collections.new(f'ken-{goi}-{ten}-{mau}-{bang}')
        for o in moi_obj:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            if o.type != 'MESH':
                continue
            if mau or vl:
                o.data.materials.clear()
                o.data.materials.append(vl or toon(mau, 'ken'))
                continue
            for ms in o.material_slots:
                if bang and ms.material is not None and not ms.material.get('toon'):
                    _nhuom(ms.material, bang, nhuom)
                toon_hoa(ms.material)
        _KEN[key] = col
    e = bpy.data.objects.new(f'k-{ten}-{len(bpy.data.objects)}', None)
    e.instance_type = 'COLLECTION'
    e.instance_collection = _KEN[key]
    e.location = loc
    e.rotation_euler.z = rz
    e.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    return e

# ------------------------------------------------------------------ render + compositor
def cai_render(samples=64, w=1920, h=1080, view='Standard'):
    sc = chung.cai_render(samples=samples, w=w, h=h)
    sc.view_settings.view_transform = view
    sc.view_settings.look = 'None'
    sc.render.film_transparent = False
    vl_ = sc.view_layers[0]
    vl_.use_pass_cryptomatte_asset = True
    return sc


def hau_ky(sc, ten_vai=(), vien_mau='#FFE2A8', vien_px=7, vien_manh=0.9, bloom=0.7, nguong=1.05, toi_goc=0.35):
    """Compositor: halo around the named characters (Cryptomatte asset matte, dilated and blurred, outside the
    silhouette only), bloom on lights, a soft vignette."""
    nt = bpy.data.node_groups.new('hau-ky', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    N, L = nt.nodes, nt.links
    rl = N.new('CompositorNodeRLayers')
    img = rl.outputs['Image']

    def mathn(op, a, b):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mixc(blend, fac, a, b):
        n = N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = blend
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            L.new(fac, n.inputs[0])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, tuple):
                n.inputs[i].default_value = c
            else:
                L.new(c, n.inputs[i])
        return n.outputs[2]

    if ten_vai:
        cm = N.new('CompositorNodeCryptomatteV2')
        cm.source = 'RENDER'
        cm.scene = sc
        try:
            cm.layer_name = f'{sc.view_layers[0].name}.CryptoAsset'
        except (TypeError, AttributeError) as e:
            print(f'CANH-BAO hau_ky: layer Cryptomatte asset không đặt được ({e})', flush=True)
        cm.matte_id = ','.join(ten_vai)
        L.new(img, cm.inputs['Image'])
        mask = cm.outputs['Matte']
        de = N.new('CompositorNodeDilateErode')
        de.inputs['Size'].default_value = vien_px
        try:
            de.inputs['Type'].default_value = 'Distance'
        except (TypeError, KeyError) as e:
            print(f'CANH-BAO hau_ky: DilateErode không có kiểu Distance ({e})', flush=True)
        L.new(mask, de.inputs['Mask'])
        bl = N.new('CompositorNodeBlur')
        bl.inputs['Size'].default_value = (vien_px * 2.2, vien_px * 2.2)
        L.new(de.outputs[0], bl.inputs['Image'])
        ngoai = mathn('MULTIPLY', bl.outputs[0], mathn('SUBTRACT', 1.0, mask))
        halo = mathn('MULTIPLY', ngoai, vien_manh)
        halo.node.name = 'halo-manh'  # a shot can fade the halo (e.g. on whip-pan frames, where the matte is not blurred)
        img = mixc('ADD', halo, img, hexrgb(vien_mau))
    g = N.new('CompositorNodeGlare')
    for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
        g.inputs[k].default_value = v
    g.inputs['Threshold'].default_value = nguong
    g.inputs['Strength'].default_value = bloom
    g.inputs['Size'].default_value = 0.55
    L.new(img, g.inputs['Image'])
    img = g.outputs['Image']
    if toi_goc:
        el = N.new('CompositorNodeEllipseMask')
        el.inputs['Size'].default_value = (1.25, 1.25)
        bl2 = N.new('CompositorNodeBlur')
        k = sc.render.resolution_percentage / 100
        bl2.inputs['Size'].default_value = (420 * k, 420 * k)
        L.new(el.outputs[0], bl2.inputs['Image'])
        f = mathn('MULTIPLY', mathn('SUBTRACT', 1.0, bl2.outputs[0]), toi_goc)
        img = mixc('MIX', f, img, (0.02, 0.01, 0.05, 1))
    ra = nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = N.new('NodeGroupOutput')
    L.new(img, out.inputs[0])
    del ra
    return nt


def khung_vai(sc, path):
    """Write the screen boxes (pixels, origin top-left) of the named characters next to the render, for the
    brightness check of character vs. background."""
    import json
    from bpy_extras.object_utils import world_to_camera_view
    dg = bpy.context.evaluated_depsgraph_get()
    k = sc.render.resolution_percentage / 100
    W, H = round(sc.render.resolution_x * k), round(sc.render.resolution_y * k)
    hop_ = {}
    for o in sc.objects:
        ten = o.get('nv')
        if not ten or o.type != 'MESH':
            continue
        oe = o.evaluated_get(dg)
        mw = oe.matrix_world
        keys = [ten]
        if o.name.endswith('.dauda'):
            keys.append(ten + '/dau')
        if o.name.endswith('.than'):
            keys.append(ten + '/than')
        for v in oe.data.vertices:
            c = world_to_camera_view(sc, sc.camera, mw @ v.co)
            if c.z <= 0:
                continue
            x, y = c.x * W, (1 - c.y) * H
            for k in keys:
                b = hop_.setdefault(k, [1e9, 1e9, -1e9, -1e9])
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)
    hop_ = {k: [max(0, round(v[0])), max(0, round(v[1])), min(W, round(v[2])), min(H, round(v[3]))] for k, v in hop_.items()}
    with open(str(path) + '.json', 'w', encoding='utf-8') as f:
        json.dump(hop_, f, ensure_ascii=False, indent=1)


def render(sc, path):
    sc.render.filepath = str(path)
    bpy.context.view_layer.update()
    khung_vai(sc, path)
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ characters (called by nhan_vat.tao in toon mode)
def _vao_bo(o, a):
    """Move a new part into the character's collection (crowd prototypes live in a hidden one)."""
    for c in list(o.users_collection):
        c.objects.unlink(o)
    a['col'].objects.link(o)
    a['parts'].append(o)
    return o


def mac_vai(a, lod=0):
    """Dress a character built by nhan_vat.tao for the toon look: the painted pattern of its top (look['hv']), mitten
    hands with a thumb (hero only) and the identity props named in look['phu_kien']."""
    L = a['look']
    hv = L.get('hv')
    if hv:
        kieu, c1, c2, c3, co = hv
        m_hv = hoa_van(kieu, c1, c2, c3, co)
        for o in a['parts']:
            n = o.name.split('.', 1)[1] if '.' in o.name else ''
            vai_ao = o.active_material is not None and o.active_material.name.startswith('vai-' + L['ao'])
            if n.startswith(('than', 'tayao', 'lai')) or (n.startswith(('taytren', 'tayduoi')) and vai_ao):
                o.data.materials.clear()
                o.data.materials.append(m_hv)
    if lod == 0:
        _ngon_cai(a)
    for ten in L.get('phu_kien') or []:
        PHU_KIEN[ten](a, lod)


def _ngon_cai(a):
    """Mitten hands: the ball hand flattened a little and a thumb on its inner front side, so a hand reads as a hand at
    close range (not a ball or a brick)."""
    H = a['H']
    r = 0.045 * H / 1.72
    for sd, sx in (('L', 1), ('R', -1)):
        ban = next((o for o in a['parts'] if o.name.endswith(f'.bantay.{sd}')), None)
        if ban is None:
            continue
        ban.scale = (0.8, 1.0, 1.15)
        ngon = cau(f'{a["ten"]}.ngon.{sd}', r * 0.42, (-sx * r * 0.62, -r * 0.45, r * 0.25), ban.active_material,
                   (1.0, 1.0, 1.7), 12, parent=a['j'][f'tay.{sd}'])
        ngon.rotation_euler = (math.radians(-25), math.radians(sx * 28), 0)
        _vao_bo(ngon, a)


def _non_la(a, lod):
    """The conical leaf hat: the strongest Vietnamese silhouette, seen from above it is a light disc, not a black one."""
    R = a['R']
    o = tru(f'{a["ten"]}.non', 0.34 if lod == 0 else 0.3, 0.24 if lod == 0 else 0.2, (0, 0, R * 0.95 + 0.09),
            hoa_van('la', '#E8CE8A', '#B8945A', co=7.0), r2=0.005, seg=32 if lod == 0 else 16, parent=a['j']['dau'])
    _vao_bo(o, a)


def _thuoc_day(a, lod):
    _vao_bo(hop(f'{a["ten"]}.thuoc', (0.09, 0.05, 0.09), (0, -0.04, -0.02), toon('#FFD23A', 'thuoc'), 0.02,
                parent=a['j']['tay.R']), a)


def _tap_de_la(a, lod):
    """A waist apron of overlapping leaves tied at the shirt hem, hanging to the knees."""
    k = a['H'] / 1.72
    j = a['j']
    _vao_bo(hop(f'{a["ten"]}.tapde', (0.34 * k, 0.03, 0.38 * k), (0, -0.128 * k, -0.25 * k),
                hoa_van('la', '#6AAE48', '#2E6A22', co=9.0), 0.05, seg=3, parent=j['hong']), a)
    _vao_bo(hop(f'{a["ten"]}.tapde-dai', (0.44 * k, 0.27 * k, 0.045), (0, 0, -0.075 * k), toon('#2E6A22', 'dai-la'), 0.02,
                parent=j['hong']), a)


def _coi(a, lod):
    """The red whistle on a cord at the chest (the island chief)."""
    H = a['H']
    _vao_bo(tru(f'{a["ten"]}.coi', 0.025, 0.07, (0.0, -0.13 * H / 1.72, 0.02 * H + 0.17), toon('#E8302A', 'coi'),
                rot=(0, math.radians(90), 0), seg=12, parent=a['j']['lung']), a)


def _khan_dai(a, lod):
    """The long aubergine scarf tail over the shoulder (the scarf ring at the neck comes from look['khan'])."""
    _vao_bo(hop(f'{a["ten"]}.khan-dai', (0.09, 0.03, 0.42), (-0.07, -0.11 * a['H'] / 1.72, -0.2),
                hoa_van('soc', '#8A2C78', '#C25AAE', co=14.0), 0.015, rot=(math.radians(-6), 0, math.radians(-6)),
                parent=a['j']['co']), a)


def _quai_ba_lo(a, lod):
    """Backpack straps over the hoodie: the issue backpack is the story prop of 'bạn'."""
    m = toon('#6A4A3A', 'quai')
    for s in (-1, 1):
        q = hop(f'{a["ten"]}.quai{s}', (0.04, 0.02, 0.36), (s * 0.1, -0.128, (0.70 - 0.40) * a['H'] - 0.2), m, 0.008,
                parent=a['j']['lung'])
        _vao_bo(q, a)


PHU_KIEN = {'non-la': _non_la, 'thuoc-day': _thuoc_day, 'tap-de-la': _tap_de_la, 'coi': _coi, 'khan-dai': _khan_dai,
            'quai-ba-lo': _quai_ba_lo}

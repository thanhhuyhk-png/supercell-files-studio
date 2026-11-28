"""Look "dam" for "Sinh tồn 365" (test look, 07/11/2026): built on the toon set-up (same cast, set kits, fires, camera),
then lit and shaded like the benchmark (awaken): real materials instead of flat toon, a dark or neutral set with the
strong colour kept on the characters, a few real light sources (fire, torches, lanterns, moon or sun) with darkness
around them, fog, bloom, AO and reflections, and extra props in the foreground and background.

Switched on by the environment: GOHA_LOOK=dam (GOHA_LOOK=toon and the old look are untouched).
    import dam
    if dam.BAT: dam.ap_dung(s, ghi, khung)      # once the scene and its lights are built, before the render
chung.cai_render calls dam.cai_render for the view transform, Eevee settings and the compositor.
Tone per time of day in TONG; GOHA_TONG=<key of TONG> forces one tone (look tests).
"""
import math
import os
import random

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

import chung
import dao
import kho
import toon

BAT = os.environ.get('GOHA_LOOK', '') == 'dam'

# Per tone: sky (top, horizon, strength), sun factor and colour, fire/lamp factor, camera key and face spots factor,
# fog (colour, density), set saturation and value, exposure, halo colour and strength, bloom, vignette.
TONG = {
    # night: deep blue set and moonlight, orange fire pools, mist that glows round the lights
    'dem': dict(troi=('#080C1E', '#26305A', 1.6), nang=2.4, mau_nang='#8296D8', lua=1.8, key=0.15, mat=0.3,
                suong=('#3A4670', 0.006), sat=0.5, val=0.85, nuoc='#0C1A38', expo=0.6, may='#121830',
                halo='#FFB27A', halo_manh=0.3, bloom=0.9, nguong=0.9, tuong_phan=6, toi_goc=0.55),
    # day: neutral set (pale sand, grey-blue sea and sky), warm sun as the key, the colour on people and props
    'ngay': dict(troi=('#36679E', '#C2D4E0', 0.8), nang=3.4, mau_nang='#FFE4C0', nang_goc=(38, -125), lua=1.0,
                 key=0.15, mat=0.25,
                 suong=('#C4D0DC', 0.0001), sat=0.6, val=0.95, nuoc='#1E4A5E', expo=-0.3, may='#F2F4F6',
                 halo='#FFF2DC', halo_manh=0.2, bloom=0.15, nguong=1.6, tuong_phan=14, toi_goc=0.35),
}
# midday in the shade (look test for a close-up): the sun high behind rims the head, the set falls into a cool teal
# shade, the face takes a warm key from the camera side, so warm skin and the violet scarf sit on teal
TONG['bong-mat'] = dict(troi=('#46709A', '#C4D2DA', 0.8), nang=3.0, mau_nang='#FFE2B8', nang_goc=(35, 165), lua=1.0,
                        key=0.18, mat=0.12, suong=('#7AA8C0', 0.0002), sat=0.4, val=0.55, nuoc='#1A4A5E', expo=0.0,
                        may='#EEF2F6', halo='#FFE6C0', halo_manh=0.4, bloom=0.3, nguong=1.4, tuong_phan=12, toi_goc=0.45)
TONG['binh-minh'] = TONG['ngay']
TONG['hoang-hon'] = TONG['ngay']
TONG['bao'] = TONG['dem']


def tong(gio):
    return TONG[os.environ.get('GOHA_TONG') or gio]


# ------------------------------------------------------------------ render settings
def cai_render(sc, res, vai):
    """Filmic view, Medium High Contrast (highlights roll off to warm white: AgX and Khronos Neutral turned the fire
    pink), ray-traced reflections and fast GI (AO), soft
    shadows, and the toon compositor (glow halo round the named characters, bloom, vignette) tuned per tone later."""
    ee = sc.eevee
    sc.view_settings.view_transform = os.environ.get('GOHA_VIEW', 'Filmic')
    try:
        sc.view_settings.look = os.environ.get('GOHA_VLOOK', 'Medium High Contrast')
    except TypeError as e:
        print(f'CANH-BAO dam.cai_render: look không có ({e})', flush=True)
    for k, v in (('use_fast_gi', True), ('fast_gi_distance', 2.0), ('fast_gi_resolution', '2'),
                 ('ray_tracing_method', 'SCREEN'), ('shadow_resolution_scale', 1.0), ('use_shadow_jitter_viewport', False),
                 ('shadow_ray_count', 2), ('shadow_step_count', 8), ('volumetric_light_clamp', 0.0)):
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except (TypeError, ValueError) as e:
                print(f'CANH-BAO dam.cai_render: {k} ({e})', flush=True)
    rt = getattr(ee, 'ray_tracing_options', None)
    if rt is not None:
        for k, v in (('resolution_scale', '2'), ('screen_trace_quality', 0.5), ('use_denoise', True)):
            if hasattr(rt, k):
                setattr(rt, k, v)
    try:
        ee.shadow_pool_size = '1024'
    except (AttributeError, TypeError) as e:
        print(f'CANH-BAO dam.cai_render: shadow_pool_size ({e})', flush=True)
    sc.render.use_compositing = True
    sc.view_layers[0].use_pass_cryptomatte_asset = True
    k = res / 100
    t = tong(_gio_hien())
    nt = toon.hau_ky(sc, ten_vai=list(vai), vien_mau=t['halo'], vien_px=max(2, round(5 * k)), vien_manh=t['halo_manh'],
                     bloom=t['bloom'], nguong=t['nguong'], toi_goc=t['toi_goc'])
    out = next(n for n in nt.nodes if n.type == 'GROUP_OUTPUT')
    lk = out.inputs[0].links[0]
    bc = nt.nodes.new('CompositorNodeBrightContrast')
    bc.inputs['Contrast'].default_value = t['tuong_phan']  # the benchmark's frames are crisper than a plain Filmic
    nt.links.new(lk.from_socket, bc.inputs['Image'])
    nt.links.new(bc.outputs['Image'], out.inputs[0])
    return sc


GIO = {'v': 'ngay'}  # time of day of the scene being built (set by ap_dung's caller through dat_gio)


def dat_gio(gio):
    GIO['v'] = gio


def _gio_hien():
    return GIO['v']


# ------------------------------------------------------------------ materials
def _nhom(ten, sat, val, rough, bump, var, rim=0.0, rim_mau='#FFE6C0', spec=0.5, coat=0.0):
    """A shader group with the toon group's sockets (Color, Vien, VienMau), so every toon material can be switched to
    it: Principled with the colour pulled by saturation and value, a two-scale noise that varies colour, roughness and
    bump (grain on sand, wood, cloth), and a Fresnel rim (rim = always, Vien = the material's own toon rim)."""
    g = bpy.data.node_groups.get(ten)
    if g:
        return g
    g = bpy.data.node_groups.new(ten, 'ShaderNodeTree')
    it = g.interface
    it.new_socket('Color', in_out='INPUT', socket_type='NodeSocketColor').default_value = (0.8, 0.8, 0.8, 1)
    it.new_socket('Vien', in_out='INPUT', socket_type='NodeSocketFloat').default_value = 0.0
    it.new_socket('VienMau', in_out='INPUT', socket_type='NodeSocketColor').default_value = (1, 0.85, 0.6, 1)
    it.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    N, L = g.nodes, g.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')

    def m(op, a, b=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    hsv = N.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value = sat
    hsv.inputs['Value'].default_value = val
    L.new(gi.outputs['Color'], hsv.inputs['Color'])
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 0.6
    n1.inputs['Detail'].default_value = 2.0
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 14.0
    n2.inputs['Detail'].default_value = 6.0
    n2.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    bien = m('ADD', m('ADD', m('MULTIPLY', m('SUBTRACT', n1.outputs['Fac'], 0.5), var * 1.6),
                      m('MULTIPLY', m('SUBTRACT', n2.outputs['Fac'], 0.5), var)), 1.0)
    mau = N.new('ShaderNodeVectorMath')
    mau.operation = 'SCALE'
    L.new(hsv.outputs['Color'], mau.inputs[0])
    L.new(bien, mau.inputs['Scale'])
    p = N.new('ShaderNodeBsdfPrincipled')
    L.new(mau.outputs[0], p.inputs['Base Color'])
    L.new(m('ADD', m('MULTIPLY', m('SUBTRACT', n2.outputs['Fac'], 0.5), 0.3), rough), p.inputs['Roughness'])
    p.inputs['Specular IOR Level'].default_value = spec
    if coat:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.08
    if bump:
        b = N.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.02
        L.new(n2.outputs['Fac'], b.inputs['Height'])
        L.new(b.outputs['Normal'], p.inputs['Normal'])
    lw = N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.4
    vien = m('MULTIPLY', m('POWER', lw.outputs['Facing'], 3.0), m('ADD', m('MULTIPLY', gi.outputs['Vien'], 0.5), rim))
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = toon.hexrgb(rim_mau)
    L.new(vien, em.inputs['Strength'])
    add = N.new('ShaderNodeAddShader')
    L.new(p.outputs[0], add.inputs[0])
    L.new(em.outputs[0], add.inputs[1])
    L.new(add.outputs[0], go.inputs['Shader'])
    return g


def _nuoc(t):
    """The sea and the lagoon: dark, glossy, rippled, so lights and the sky reflect in long streaks."""
    m = bpy.data.materials.new('dam-nuoc')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = toon.hexrgb(t['nuoc'])
    p.inputs['Roughness'].default_value = 0.12
    p.inputs['Specular IOR Level'].default_value = 0.8
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexNoise')
    w.inputs['Scale'].default_value = 0.8
    w.inputs['Detail'].default_value = 4.0
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 4.0, 1.0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs[0], w.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.5
    nt.links.new(w.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    m['toon'] = True
    return m


def _vat_lieu_cua(obs):
    """Every material used by these objects and, through collection instances, by what they instance."""
    ra = set()
    for o in obs:
        con = [o]
        if o.instance_type == 'COLLECTION' and o.instance_collection:
            con += list(o.instance_collection.all_objects)
        for c in con:
            for s in getattr(c, 'material_slots', ()):
                if s.material:
                    ra.add(s.material)
    return ra


def _doi_nhom(m, g):
    for n in m.node_tree.nodes if m.use_nodes else ():
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name == 'goha-toon':
            n.node_tree = g


def _tach(obs, g, ten):
    """Give these objects their own copies of the toon materials they use, switched to group g (the named cast and
    the crowd keep their saturation while the shared set materials are toned down)."""
    ban = {}
    for o in obs:
        con = [o]
        if o.instance_type == 'COLLECTION' and o.instance_collection:
            con += list(o.instance_collection.all_objects)
        for c in con:
            for s in getattr(c, 'material_slots', ()):
                m = s.material
                if m is None or not m.use_nodes or m.get('dam'):
                    continue
                if not any(n.type == 'GROUP' and n.node_tree and n.node_tree.name == 'goha-toon' for n in m.node_tree.nodes):
                    continue
                if m.name not in ban:
                    m2 = m.copy()
                    m2.name = f'{ten}-{m.name}'
                    m2['dam'] = ten
                    _doi_nhom(m2, g)
                    ban[m.name] = m2
                s.material = ban[m.name]
    return ban


NHAN = []  # the cast dicts of the scene (nhan_vat.tao): their face material is swapped per frame by dien.dat_mat


def doi_mat(ban):
    """The face swap per frame (dien.dat_mat) writes into the face material it was given: point it at the copies."""
    import dien
    for a in NHAN:
        m = a.get('mat_dau')
        if m is not None and m.name in ban:
            a['mat_dau'] = ban[m.name]
    for i, (m, mo, nham, lich) in enumerate(dien.CHOP_DD):
        if m.name in ban:
            dien.CHOP_DD[i] = (ban[m.name], mo, nham, lich)


def vat_lieu(t, nguoi_obs, dd_obs, dc_obs):
    """Switch every toon material to the dam groups: the cast (full colour, warm rim), the crowd (most of it), the
    props (most of their colour), the set (toned down by the tone's saturation and value), the sea (glossy)."""
    g_nv = _nhom('dam-nv', 1.08, 1.0, 0.68, 0.0, 0.0, rim=0.35, rim_mau=t['halo'], spec=0.3)
    g_dd = _nhom('dam-dd', 0.7, 0.9, 0.55, 0.05, 0.03, rim=0.15, rim_mau=t['halo'])
    g_nen = _nhom('dam-nen', t['sat'], t['val'], 0.62, 0.45, 0.14, spec=0.45)
    ban = _tach(nguoi_obs, g_nv, 'dam-nv')
    ban_dd = _tach(dd_obs, g_dd, 'dam-dd')
    ban_dc = _tach(dc_obs, _nhom('dam-dc', 0.9, 0.95, 0.5, 0.3, 0.08, spec=0.5), 'dam-dc')
    so = {'nv': len(ban), 'dd': len(ban_dd), 'dc': len(ban_dc)}
    doi_mat({**ban_dd, **ban})
    nuoc = _nuoc(t)
    may = bpy.data.materials.new('dam-may')
    may.use_nodes = True
    may.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = toon.hexrgb(t['may'])
    may.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.0
    may['dam'] = 'may'
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and (o.name == 'bien' or o.name.startswith('nuoc-nong')):
            o.data.materials.clear()
            o.data.materials.append(nuoc)
        elif o.type == 'MESH' and o.name.startswith('may') and '-' in o.name:  # the sky's clouds (chi_tiet.may_troi)
            o.data.materials.clear()
            o.data.materials.append(may)
    n = 0
    for m in list(bpy.data.materials):
        if m.use_nodes and not m.get('dam'):
            _doi_nhom(m, g_nen)
            n += 1
    so['nen'] = n
    return so


# ------------------------------------------------------------------ lights, sky, fog
MAU_LUA = {'lua0': '#FF6A0E', 'lua1': '#FFA82A', 'lua2': '#FFE9A8'}  # toon.lua's three flame layers, outer to core


def anh_sang(t, ghi):
    """Dim the sky and the ambient light, turn the sun or moon into the one key, push the fires and lamps up, fog."""
    sc = bpy.context.scene
    w = sc.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == 'VALTORGB':
                n.color_ramp.elements[0].color = toon.hexrgb(t['troi'][1])
                n.color_ramp.elements[-1].color = toon.hexrgb(t['troi'][0])
                n.color_ramp.elements[-1].position = 0.2  # the frame's sky is mostly low: the top colour comes in early
            if n.type == 'BACKGROUND':
                n.inputs['Strength'].default_value = t['troi'][2]
    key = ghi.get('key')
    cam = sc.camera.matrix_world
    tr = cam.to_quaternion() @ Vector((0, 0, -1))
    yaw = math.atan2(tr.x, tr.y)
    for o in sc.objects:
        if o.type != 'LIGHT':
            continue
        d = o.data
        if d.type == 'SUN':
            d.energy *= t['nang']
            d.color = toon.hexrgb(t['mau_nang'])[:3]
            if 'nang_goc' in t and d.energy > 0.5:  # the main sun only: placed relative to the lens (elev, deg off the view)
                el, az = math.radians(t['nang_goc'][0]), yaw + math.radians(t['nang_goc'][1])
                v = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
                o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
            d.angle = math.radians(1.0)
            d.use_shadow = True
        elif o is key:
            d.energy *= t['key']
        elif o.name.startswith('den-mat'):
            d.energy *= t['mat']
        elif d.type == 'POINT':
            d.energy *= t['lua']
            d.shadow_soft_size = max(d.shadow_soft_size, 0.15)
    s = sc.objects.get('suong')
    if s is not None and s.active_material:
        v = next((n for n in s.active_material.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME'), None)
        if v is not None:
            v.inputs['Color'].default_value = toon.hexrgb(t['suong'][0])
            v.inputs['Density'].default_value = t['suong'][1]
    sc.view_settings.exposure += t['expo']
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('dam-sang'):
            continue
        lua = m.name.startswith(('lua', 'tan-lua', 'than-hong'))
        k = float(os.environ.get('GOHA_LUA_K', '0.45')) if lua else 0.7
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION':
                n.inputs['Strength'].default_value *= k
                if lua:  # the toon flame read orange-yellow by clipping under Standard: give it those hues outright
                    c = MAU_LUA.get(m.name.split('-')[0])
                    if c:
                        n.inputs['Color'].default_value = toon.hexrgb(c)
            elif n.type == 'BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value > 0:
                n.inputs['Emission Strength'].default_value *= k
        m['dam-sang'] = True  # strong flames burn to white: keep them orange


# ------------------------------------------------------------------ extra props by the frame
GAN = (('survival-kit', 'barrel', 0.9, 0.5), ('pirate-kit', 'crate', 1.0, 0.6), ('survival-kit', 'bucket', 1.6, 0.3),
       ('survival-kit', 'box', 1.0, 0.5), ('pirate-kit', 'crate-bottles', 1.0, 0.6),
       ('survival-kit', 'resource-wood', 2.0, 0.6), ('food-kit', 'coconut', 3.0, 0.3), ('survival-kit', 'chest', 1.0, 0.5),
       ('survival-kit', 'bedroll-packed', 1.4, 0.4))
XA = (('pirate-kit', 'barrel', 1.0, 0.5), ('pirate-kit', 'crate', 1.0, 0.6), ('survival-kit', 'resource-planks', 2.0, 0.8),
      ('survival-kit', 'campfire-stand', 1.2, 0.6), ('survival-kit', 'tent-canvas', 2.0, 1.6),
      ('pirate-kit', 'chest', 1.0, 0.5),
      ('survival-kit', 'fence', 1.6, 0.9), ('survival-kit', 'barrel-open', 1.0, 0.5))


def _dat(x, y):
    """Ground height, the sandbar between the islands included (dao.do_cao only knows the islands)."""
    z = dao.do_cao(x, y)
    if abs(x - dao.DOI_X) < 5.6 and abs(y - 135) < 140:
        z = max(z, dao.BIEN_Z + 0.15)
    return z


def _chieu(sc, cam, p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return v.x, 1 - v.y, v.z


def _hop_nguoi(sc, cam, ds):
    """Screen boxes (x0, y0, x1, y1, depth) of the acting people, a little wider than their bodies."""
    ra = []
    for j in ds:
        d = _chieu(sc, cam, j['dau'].matrix_world.translation + Vector((0, 0, 0.3)))
        g = _chieu(sc, cam, j['root'].matrix_world.translation)
        if d[2] <= 0 or g[2] <= 0:
            continue
        w = max(0.04, abs(g[1] - d[1]) * 0.35)
        ra.append((min(d[0], g[0]) - w, d[1] - 0.03, max(d[0], g[0]) + w, g[1] + 0.03, g[2]))
    return ra


def them_dao_cu(s, ghi, gio, ds):
    """Fill the frame the way the benchmark does: two or three props blurred at the frame edges close to the lens,
    a few beside and behind the subject, more far back; at night lanterns on poles give the extra light pools.
    Nothing covers an acting person, stands in the sea or on another prop."""
    sc = bpy.context.scene
    cam = sc.camera
    pos = cam.matrix_world.translation.copy()
    tr = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    fw = Vector((tr.x, tr.y, 0))
    if fw.length < 0.2:  # looking straight down: no ground-level dressing to add
        return 0
    fw.normalize()
    chu = ghi.get('chu') or (ghi.get('may') or {}).get('aim') or (pos + fw * 6)
    sau = max(2.0, (Vector(chu) - pos).length)
    hop = _hop_nguoi(sc, cam, ds)
    nguoi_xy = [j['root'].matrix_world.translation.xy.copy() for j in ds]
    dat = [(p, r) for p, r in kho.DA_DAT]
    rng = random.Random(s['canh'] * 13 + 5)
    dem = gio in ('dem', 'bao')
    can = {'gan': 3, 'giua': 5, 'xa': 10, 'long': 4 if dem else 0}
    n = 0
    for _ in range(900):
        if not any(can.values()):
            break
        d = rng.uniform(2.6, 5.0) if can['gan'] and rng.random() < 0.35 else rng.uniform(2.6, min(60.0, sau * 6 + 10))
        a = math.radians(rng.uniform(-38, 38))
        v = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a)))
        q = pos.xy + v * d
        z = _dat(q.x, q.y)
        if z < dao.BIEN_Z + 0.08:
            continue
        x, y, zc = _chieu(sc, cam, (q.x, q.y, z + 0.3))
        if zc <= 0 or not (-0.04 < x < 1.04) or y < 0.25 or y > 1.15:
            continue
        if y - _chieu(sc, cam, (q.x, q.y, z + 1.0))[1] > 0.3:
            continue  # a metre-tall prop that would fill a third of the frame height: too close to the lens
        if d < sau * 0.7:
            vung = 'gan' if (x < 0.2 or x > 0.8) else None
        elif d < sau + 3:
            vung = 'giua'
        else:
            vung = 'xa'
        if vung is None:
            continue
        if vung == 'xa' and dem and can['long'] and d > max(sau + 5, 9):
            vung = 'long'
        if not can[vung]:
            continue
        if any(h[0] - 0.03 < x < h[2] + 0.03 and h[1] - 0.05 < y < h[3] + 0.1 and zc > h[4] - 1.0 for h in hop):
            continue  # it would stand on or in front of an acting person
        if any((q - g).length < 1.6 for g in nguoi_xy):
            continue
        if any((q - p).length < r + 0.8 for p, r in dat):
            continue
        if any(o.type == 'LIGHT' and o.data.type == 'POINT' and (o.location.xy - q).length < 2.2 for o in sc.objects):
            continue  # right beside a fire or a lamp it would burn white
        n += 1
        ten = f'dam-dc{n}'
        if vung == 'long':
            cao = rng.uniform(1.8, 2.4)
            go = toon.hoa_van('van-go', '#7A5A3A', '#4A3424', co=4)
            toon.tru(f'{ten}-cot', 0.04, cao, (q.x, q.y, z + cao / 2), go, seg=8)
            kho.den_long(ten, (q.x, q.y, z + cao + 0.1), True, 0.17)
            l = bpy.data.objects.get(f'{ten}-den')
            if l is not None:
                l.data.energy = 45  # anh_sang scales it with the other lamps
                l.data.shadow_soft_size = 0.2
            r = 0.4
        else:
            goi, mo, s_, r = rng.choice(GAN if vung == 'gan' else XA)
            try:
                toon.kenney(goi, mo, (q.x, q.y, z), rng.uniform(0, 6.28), s_ * rng.uniform(0.9, 1.15),
                            bang='#7A6A5A', nhuom=0.25)
            except FileNotFoundError as e:
                print(f'CANH-BAO dam.them_dao_cu: {e}', flush=True)
                continue
        can[vung] -= 1
        dat.append((q.copy(), r))
    return n


def lua_gan(s, gio, ds):
    """Night: a campfire on the ground beside the acting group when none burns within 6 m of them (a torch on a pole
    lights faces but leaves no pool of light on the sand; the campfire is the scene's key)."""
    if gio not in ('dem',) or not ds:
        return False
    sc = bpy.context.scene
    tam = sum((j['root'].matrix_world.translation for j in ds), Vector()) / len(ds)
    if any(o.name.endswith('-loi') and 'duoc' not in o.name and (o.matrix_world.translation.xy - tam.xy).length < 6
           for o in sc.objects):  # the glowing coal bed of a ground campfire (torches have none)
        return False
    cam = sc.camera.matrix_world.translation
    ve = Vector((cam.x - tam.x, cam.y - tam.y, 0)).normalized()
    ngang = ve.cross(Vector((0, 0, 1))) * (1 if s['canh'] % 2 else -1)
    for k in (2.4, 3.0, 3.6):
        q = tam + ve * 0.6 + ngang * k
        z = _dat(q.x, q.y)
        if z > dao.BIEN_Z + 0.1:
            toon.lua('dam-lua', (q.x, q.y, z), 0.6, seed=s['canh'], den=True, khoi_cao=0.0, bong=True)
            return True
    return False


def ap_dung(s, ghi, khung=1):
    """Apply the dam look to the scene just built (after the night lights and the per-scene trims), at the frame that
    will be rendered: extra props, a campfire by night, materials, lights, sky, fog."""
    sc = bpy.context.scene
    gio = s['gio']
    t = tong(gio)
    import cu_may
    sc.frame_set(khung)
    cu_may.dat(sc, khung)
    bpy.context.view_layer.update()
    ds = [v.j for v in ghi.get('dien') or []] or [a['j'] for a, _ in ghi.get('nv', [])]
    # GOHA_DAM_THEM=0: no extra props and no added campfire (they are placed for one camera, so a moving shot or a
    # cut can put them in front of an actor; the film keeps only the light and materials)
    them = os.environ.get('GOHA_DAM_THEM', '1') != '0'
    lua = lua_gan(s, gio, ds) if them else False
    n_dc = them_dao_cu(s, ghi, gio, ds) if them else 0
    NHAN[:] = [v.a for v in ghi.get('dien') or []] + [a for a, _ in ghi.get('nv', [])]
    nguoi_obs = [o for a in NHAN for o in a['parts']]
    dd_obs = [o for o in sc.objects if o.name.startswith('dd-')]
    vat = [o for _, v in ghi.get('vat', []) for o in [v] + list(v.children_recursive)]
    dc_obs = vat + [o for o in sc.objects if o.name.startswith(('k-', 'kho-', 'dam-dc'))]
    so = vat_lieu(t, nguoi_obs, dd_obs, dc_obs)
    anh_sang(t, ghi)
    if lua:
        l = sc.objects.get('dam-lua-den')
        if l is not None:
            l.data.energy = 260
    print('DAM ' + str({'canh': s['canh'], 'khung': khung, 'tong': os.environ.get('GOHA_TONG') or gio, 'dao_cu': n_dc,
                        'lua_moi': lua, 'vat_lieu': so}), flush=True)

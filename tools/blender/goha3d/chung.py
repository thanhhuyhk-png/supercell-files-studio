"""Shared setup for the goha3d shot scripts: Eevee render settings, camera with depth of field, lights, sky world."""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

from nhan_vat import hexrgb


def cai_render(res=100, samples=48, vol=64, w=1920, h=1080, vai=()):
    """Eevee settings. GOHA_LOOK=toon switches to the toon look: Standard view transform (toon colours are emission,
    shown as their hex), the Cryptomatte asset pass and the toon compositor with a glow halo around the named
    characters `vai` (their root object names). Any other GOHA_LOOK value is a view look, as before."""
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = res
    sc.render.fps = 30
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = '4'
    ee.volumetric_samples = vol
    ee.volumetric_end = 400
    # look-dev switches for A/B tests (environment): GOHA_VIEW, GOHA_LOOK, GOHA_EXPO
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.exposure = float(os.environ.get('GOHA_EXPO', '0'))
    if os.environ.get('GOHA_LOOK', '') == 'dam':  # the dam test look (dam.py): AgX, real materials, its own compositor
        import dam  # late import: dam builds on this module
        return dam.cai_render(sc, res, vai)
    if os.environ.get('GOHA_LOOK', '') == 'toon':
        sc.view_settings.view_transform = os.environ.get('GOHA_VIEW', 'Standard')
        sc.view_settings.look = 'None'
        try:  # a wide toon set has many shadowed lights and the sun over a big area: a bigger shadow pool (MB)
            ee.shadow_pool_size = '1024'
        except (AttributeError, TypeError) as e:
            print(f'CANH-BAO cai_render: không đặt được shadow_pool_size ({e})', flush=True)
        toa_sang(sc, nguong=1.1, do=float(os.environ.get('GOHA_GLARE', '0.45')), vai=vai, res=res)
        return sc
    sc.view_settings.view_transform = os.environ.get('GOHA_VIEW', 'Khronos PBR Neutral')
    sc.view_settings.look = os.environ.get('GOHA_LOOK', 'None')
    toa_sang(sc, nguong=1.6, do=float(os.environ.get('GOHA_GLARE', '0.8')))
    return sc


def toa_sang(sc, nguong=1.0, do=0.35, vai=None, res=100):
    """Compositor glare (fog glow) so fires, the sun, lamps and glowing text bloom like the benchmark's lights.
    vai (toon look): also a warm glow halo just outside the silhouettes of the named characters, read from the
    Cryptomatte asset matte (the asset is the top parent: the character's root, named in `vai`), plus a vignette."""
    sc.render.use_compositing = True
    if vai is not None:
        import toon  # late import: toon builds on this module
        sc.view_layers[0].use_pass_cryptomatte_asset = True
        k = res / 100
        return toon.hau_ky(sc, ten_vai=list(vai), vien_mau='#FFEAC0', vien_px=max(2, round(6 * k)), vien_manh=0.6,
                           bloom=do, nguong=nguong, toi_goc=0.3)
    nt = bpy.data.node_groups.new('toa-sang', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    vao = nt.nodes.new('CompositorNodeRLayers')
    g = nt.nodes.new('CompositorNodeGlare')
    for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
        try:
            g.inputs[k].default_value = v
        except (TypeError, KeyError):
            g.inputs[k].default_value = 'Fog Glow' if k == 'Type' else v
    if 'Threshold' in g.inputs:
        g.inputs['Threshold'].default_value = nguong
    if 'Strength' in g.inputs:
        g.inputs['Strength'].default_value = do
    if 'Size' in g.inputs:
        g.inputs['Size'].default_value = 0.6
    ra = nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = nt.nodes.new('NodeGroupOutput')
    nt.links.new(vao.outputs['Image'], g.inputs['Image'])
    nt.links.new(g.outputs['Image'], out.inputs[0])


def may(pos, nhin, lens=35, fstop=2.0, focus=None, ten='cam'):
    """A camera at pos looking at nhin; focus on an object or a point (defaults to the look-at point)."""
    cd = bpy.data.cameras.new(ten)
    cd.lens = lens
    cd.clip_end = 2000
    cd.dof.use_dof = fstop is not None
    if fstop:
        cd.dof.aperture_fstop = fstop
        cd.dof.aperture_blades = 7
        if focus is not None and hasattr(focus, 'location'):
            cd.dof.focus_object = focus
        else:
            cd.dof.focus_distance = (Vector(focus or nhin) - Vector(pos)).length
    co = bpy.data.objects.new(ten, cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (Vector(nhin) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = co
    return co


def den(kind, loc, col, power, size=0.1, nhin=None, spot=None, bong=True):
    d = bpy.data.lights.new(kind + '-l', kind)
    d.color = hexrgb(col)[:3]
    d.energy = power
    d.use_shadow = bong
    if kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    if kind == 'AREA':
        d.size = size
    if kind == 'SUN':
        d.angle = math.radians(size)
    if spot:
        d.spot_size = math.radians(spot)
        d.spot_blend = 0.6
    o = bpy.data.objects.new(kind + '-o', d)
    o.location = loc
    if nhin is not None:
        o.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def bau_troi(tren, chan, cuong_do=1.0, suong=None, suong_mau='#D8C0D0'):
    """Sky gradient from the horizon colour (chan) to the zenith colour (tren); optional world fog density."""
    w = bpy.data.worlds.new('troi')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hexrgb(chan)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = hexrgb(tren)
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = cuong_do
    bpy.context.scene.world = w
    if suong:
        khoi_suong(suong, suong_mau)
    return w


def khoi_suong(mat_do, mau, tam=(0, 0, 0), co=(900, 900, 90)):
    """Fog as a volume box around the set. A world volume in Eevee is infinite and swallows the sky and the sun, so
    open-air shots need a bounded box instead."""
    me = bpy.data.meshes.new('suong')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=co, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('suong', me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (tam[0], tam[1], tam[2] + co[2] / 2 - 5)
    m = bpy.data.materials.new('suong')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = hexrgb(mau)
    v.inputs['Density'].default_value = mat_do
    v.inputs['Anisotropy'].default_value = 0.4
    nt.links.new(v.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    me.materials.append(m)
    o.visible_shadow = False
    return o


def tat_bong_vat_sang():
    """Glowing things hold a light inside them: they must not block it."""
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.active_material or not o.active_material.use_nodes:
            continue
        p = o.active_material.node_tree.nodes.get('Principled BSDF')
        if p and p.inputs['Emission Strength'].default_value > 0.5:
            o.visible_shadow = False


def font_dam():
    """The bold display font for in-world text (signs, boards, labels): Be Vietnam Pro from the repo (OFL, full
    Vietnamese), so a render looks the same on this PC and on a rented Linux GPU."""
    p = Path(__file__).resolve().parents[3] / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'
    return bpy.data.fonts.load(str(p), check_existing=True)

"""Two test shots for the awaken benchmark: a real 3D set (soft toy-like blocks, light with a source in the set, volumetric
fog, camera depth of field) with Goha's 2D A·B characters pasted in as cards (PNG sequences from the Remotion
composition ThuCard, studio/src/thu-doi-chung.tsx). The cards sit inside the set, so they get the same focus blur, fog
and cast shadows as the blocks. Colours follow the Cà phê đêm palette (studio/src/engine/mau-ca-phe-dem.tsx).

Run headless:
  blender -b --factory-startup --python-exit-code 1 -P tools/blender/canh-thu-lai-3d.py -- <shot> <cards dir> <out dir> [--res 100] [--frames 1-120]
  shot: phong (night bedroom, a hold-push-hold on a seated character) | phongmay (brass engine room, a crane-down push
  through fog to a glowing lever). Cards dir holds you/, friend/, coach/ (element-000.png...). Writes <out>/<shot>-####.png.
Prints RESULT {...} with the frame range and the output pattern.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

PX_PER_M = 500  # the cards are drawn at 5 px per cm
CARD_W, CARD_H, FOOT_Y = 1920, 1080, 1040


def hexrgb(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def mat(name, col, rough=0.6, emit=None, strength=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(col)
    p.inputs['Roughness'].default_value = rough
    if sheen:
        p.inputs['Sheen Weight'].default_value = sheen
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(emit)
        p.inputs['Emission Strength'].default_value = strength
    return m


def block(name, size, loc, m, bevel=0.04, rot=(0, 0, 0)):
    """A soft-edged box: the toy look comes from the bevel catching light on every edge."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL')
        b.width = min(bevel, min(size) * 0.45)
        b.segments = 5
        b.harden_normals = True
        bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


def cyl(name, r, h, loc, m, r2=None, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width = min(0.02, r * 0.2)
    b.segments = 3
    b.harden_normals = True
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


def ball(name, r, loc, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    return o


def light(kind, loc, col, power, size=0.1, rot=(0, 0, 0), spot=None):
    d = bpy.data.lights.new(kind + '-l', kind)
    d.color = hexrgb(col)[:3]
    d.energy = power
    if kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    if kind == 'AREA':
        d.size = size
    if spot:
        d.spot_size = math.radians(spot)
        d.spot_blend = 0.6
    o = bpy.data.objects.new(kind + '-o', d)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    return o


def card(name, seq_dir, foot, face_to, frames, mirror=False, offset=0, scale=1.0):
    """A 2D character as a vertical plane standing on `foot`, turned toward `face_to` (the camera's side of the set)."""
    files = sorted(Path(seq_dir).glob('*.png'))
    if not files:
        raise SystemExit(f'no PNG frames in {seq_dir}')
    w, h = CARD_W / PX_PER_M * scale, CARD_H / PX_PER_M * scale
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w * (-1 if mirror else 1), h, 1)
    bpy.ops.object.transform_apply(scale=True)
    # the plane's local Y is the card's up; the foot pixel sits (FOOT_Y - CARD_H/2) px below the centre
    for v in o.data.vertices:
        v.co.y += (FOOT_Y - CARD_H / 2) / PX_PER_M * scale
    o.rotation_euler = (math.radians(90), 0, 0)
    d = Vector(face_to) - Vector(foot)
    o.rotation_euler.z = math.atan2(d.x, -d.y) if d.length else 0
    o.location = foot
    img = bpy.data.images.load(str(files[0]))
    img.source = 'SEQUENCE'
    img.alpha_mode = 'STRAIGHT'
    m = bpy.data.materials.new(name + '-m')
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    u = t.image_user
    u.frame_duration = len(files)
    u.frame_start = 1
    u.frame_offset = offset - 1  # Remotion numbers frames from 000, Blender's sequence from 1
    u.use_cyclic = True
    u.use_auto_refresh = True
    nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    # the drawing keeps its own shading (it is already lit in 2D); the set's light adds on top
    nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.3
    p.inputs['Roughness'].default_value = 0.9
    o.data.materials.append(m)
    return o


def ease(u):
    return u * u * (3 - 2 * u)


def camera(keys, focus_obj, fstop, lens=35):
    """Hold on each key, move only between keys (the hold-move-hold of the benchmark). keys: (frame, pos, look_at)."""
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.focus_object = focus_obj
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    co = bpy.data.objects.new('cam', cd)
    bpy.context.collection.objects.link(co)
    bpy.context.scene.camera = co
    sc = bpy.context.scene
    for f in range(sc.frame_start, sc.frame_end + 1):
        k0 = max([k for k in keys if k[0] <= f], key=lambda k: k[0], default=keys[0])
        k1 = min([k for k in keys if k[0] > f], key=lambda k: k[0], default=k0)
        u = 0 if k1 is k0 else ease((f - k0[0]) / (k1[0] - k0[0]))
        pos = Vector(k0[1]).lerp(Vector(k1[1]), u)
        at = Vector(k0[2]).lerp(Vector(k1[2]), u)
        co.location = pos
        co.rotation_euler = (at - pos).to_track_quat('-Z', 'Y').to_euler()
        co.keyframe_insert('location', frame=f)
        co.keyframe_insert('rotation_euler', frame=f)
    return co


def world_fog(col, density, amb='#120C12', amb_s=0.35):
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes['Background'].inputs['Color'].default_value = hexrgb(amb)
    nt.nodes['Background'].inputs['Strength'].default_value = amb_s
    v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = hexrgb(col)
    v.inputs['Density'].default_value = density
    v.inputs['Anisotropy'].default_value = 0.35
    nt.links.new(v.outputs['Volume'], nt.nodes['World Output'].inputs['Volume'])
    bpy.context.scene.world = w


# ------------------------------------------------------------------ shot 1: night bedroom
def set_phong(cards):
    floor = mat('san-go', '#3A2620', 0.55)
    wall = mat('tuong', '#2E1E2A', 0.85)
    block('san', (8, 7, 0.1), (0, 1, -0.05), floor, 0)
    block('tuong-sau', (8, 0.2, 3.2), (0, 2.6, 1.6), wall, 0)
    block('tuong-trai', (0.2, 7, 3.2), (-2.6, 0.5, 1.6), wall, 0)
    # window: cool violet night, a soft area light behind it pushes shafts through the fog
    block('khung-cua', (1.3, 0.12, 1.5), (-1.55, 2.5, 1.75), mat('khung', '#5A3C34', 0.5), 0.03)
    block('kinh', (1.1, 0.02, 1.3), (-1.55, 2.44, 1.75), mat('kinh', '#1A1430', 0.2, '#6A56A8', 0.7), 0)
    block('chan-song', (0.06, 0.03, 1.3), (-1.55, 2.42, 1.75), mat('song', '#5A3C34'), 0.01)
    # moonlight: a spot from the window down across the bed, its cone visible in the fog
    moon = light('SPOT', (-1.55, 2.3, 2.3), '#9C88E0', 700, 0.4, spot=34)
    moon.rotation_euler = (Vector((0.3, 0.2, 0.4)) - moon.location).to_track_quat('-Z', 'Y').to_euler()
    # bed: walnut frame, latte sheet, dusty violet duvet, pillows
    block('giuong-khung', (2.0, 2.3, 0.32), (0.25, 1.35, 0.18), mat('go-giuong', '#4A3028', 0.45), 0.05)
    block('dau-giuong', (2.1, 0.14, 0.95), (0.25, 2.45, 0.6), mat('go-giuong2', '#4A3028', 0.45), 0.06)
    block('nem', (1.9, 2.15, 0.2), (0.25, 1.38, 0.43), mat('ga', '#D9C2A8', 0.8, sheen=0.4), 0.08)
    block('chan', (1.95, 1.4, 0.16), (0.25, 1.0, 0.55), mat('chan', '#5E4A72', 0.85, sheen=0.6), 0.09, rot=(0.05, 0, 0))
    block('goi1', (0.7, 0.36, 0.2), (-0.15, 2.15, 0.62), mat('goi', '#E6D4BE', 0.8, sheen=0.4), 0.1, rot=(0.35, 0, 0.05))
    block('goi2', (0.7, 0.36, 0.2), (0.7, 2.15, 0.62), mat('goi', '#E6D4BE', 0.8), 0.1, rot=(0.35, 0, -0.06))
    # nightstand and lamp: the warm key of the shot
    block('tu-dau', (0.6, 0.5, 0.6), (1.75, 2.1, 0.3), mat('tu', '#6B4A3A', 0.5), 0.04)
    cyl('chan-den', 0.07, 0.35, (1.75, 2.1, 0.78), mat('chan-den', '#C08A5A', 0.3))
    cyl('chup-den', 0.24, 0.3, (1.75, 2.1, 1.05), mat('chup', '#F2D2A8', 0.7, '#FFB870', 3.0), r2=0.15)
    light('POINT', (1.75, 2.1, 1.0), '#FFB070', 220, 0.12)
    # a warm bounce off the lamp side so the room reads, as in the benchmark's soft fill
    light('AREA', (2.2, -0.8, 2.2), '#E8A070', 55, 2.5, rot=(math.radians(60), 0, math.radians(55)))
    cyl('coc', 0.06, 0.12, (1.55, 2.0, 0.66), mat('coc', '#8E6FCF', 0.35))
    # string of small bulbs along the back wall: they melt into bokeh behind the focus plane
    bulb = mat('bong', '#FFE2B8', 0.3, '#FFC98A', 14)
    for i in range(22):
        x = -2.3 + i * 0.22
        z = 1.95 - 0.22 * math.sin(math.pi * (i % 11) / 10)
        ball(f'bong{i}', 0.028, (x, 2.47, z), bulb, 12)
    # shelf with books, and a frame on the wall
    block('ke', (1.0, 0.25, 0.05), (1.6, 2.4, 1.85), mat('ke', '#5A3C34'), 0.01)
    for i, (w, h, c) in enumerate([(0.08, 0.3, '#B8865A'), (0.06, 0.26, '#7A5A8E'), (0.1, 0.32, '#D9C2A8'), (0.07, 0.24, '#8C5A4A')]):
        block(f'sach{i}', (w, 0.2, h), (1.25 + i * 0.12, 2.4, 1.88 + h / 2), mat(f'sach{i}', c, 0.6), 0.01)
    block('khung-anh', (0.5, 0.04, 0.4), (0.25, 2.48, 1.55), mat('khung-anh', '#C08A5A', 0.4), 0.02)
    # foreground: a stool with a mug and a plant right by the lens, always out of focus
    block('ghe-dau', (0.5, 0.5, 0.5), (-0.75, -1.25, 0.25), mat('ghe', '#5A3C34', 0.5), 0.05)
    cyl('coc-tien', 0.09, 0.17, (-0.65, -1.2, 0.6), mat('coc2', '#C08A5A', 0.3))
    cyl('chau', 0.13, 0.22, (-0.9, -1.3, 0.61), mat('chau', '#8C5A4A', 0.6), r2=0.1)
    leaf = mat('la', '#3E4A2E', 0.6)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        block(f'la{i}', (0.05, 0.2, 0.02), (-0.9 + 0.1 * math.cos(a), -1.3 + 0.1 * math.sin(a), 0.85), leaf, 0.008,
              rot=(0.9 * math.sin(a), 0.9 * math.cos(a), a))
    world_fog('#B9A6D6', 0.05, '#2A1C26', 0.35)
    you = card('you', cards / 'you', (0.15, -0.12, 0.0), (0.6, -4, 1.2), 120)
    # the phone glow: a small cool light in front of the chest
    light('POINT', (0.2, -0.32, 0.62), '#D8C4FF', 8, 0.04)
    focus = bpy.data.objects.new('focus', None)
    focus.location = (0.15, -0.12, 0.75)
    bpy.context.collection.objects.link(focus)
    keys = [(1, (1.0, -4.0, 1.35), (0.2, 0.9, 0.8)), (18, (1.0, -4.0, 1.35), (0.2, 0.9, 0.8)),
            (80, (0.55, -2.1, 1.05), (0.15, 0.6, 0.78))]
    camera(keys, focus, 1.1, 40)
    return [you]


# ------------------------------------------------------------------ shot 2: brass engine room
def set_phongmay(cards):
    block('san', (20, 20, 0.1), (0, 2, -0.05), mat('san', '#1E1418', 0.35), 0)
    block('tuong', (20, 0.3, 8), (0, 8, 4), mat('tuong', '#24161E', 0.9), 0)
    brass = mat('dong', '#B07A44', 0.28)
    brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.9
    dark = mat('vo-may', '#3A2A30', 0.45)
    # a half ring of tall pipes and gauges along the back
    gauge = mat('dong-ho', '#2A1C14', 0.3, '#FFB060', 2.4)
    for i in range(13):
        a = math.radians(-70 + i * (140 / 12))
        x, y = 6.2 * math.sin(a), 2.2 + 5.2 * math.cos(a)
        cyl(f'ong{i}', 0.18, 5.5, (x, y, 2.75), brass)
        block(f'tu-may{i}', (0.9, 0.5, 1.2), (x * 0.9, y - 0.5, 0.6), dark, 0.05, rot=(0, 0, -a))
        cyl(f'dongho{i}', 0.16, 0.05, (x * 0.9, y - 0.78, 1.0), gauge, rot=(math.radians(90), 0, -a))
    # the hero: a round pedestal with a giant brass lever and a glowing amber knob
    cyl('be', 0.85, 0.9, (0, 1.2, 0.45), dark)
    cyl('vanh', 0.9, 0.08, (0, 1.2, 0.92), brass)
    cyl('khe', 0.12, 0.25, (0, 1.2, 1.05), dark)
    cyl('can', 0.06, 1.3, (0, 0.95, 1.6), brass, rot=(math.radians(-22), 0, 0))
    ball('num', 0.22, (0, 0.72, 2.2), mat('num', '#FFC070', 0.2, '#FF9A3C', 2.5))
    light('POINT', (0, 0.6, 2.2), '#FF9A3C', 120, 0.2)
    # three hanging lamps: spots straight down, their cones carved out of the fog
    for i, x in enumerate((-3.2, 0, 3.2)):
        cyl(f'chao{i}', 0.45, 0.35, (x, 1.2 + abs(x) * 0.4, 3.9), mat(f'chao{i}', '#2A1C14', 0.4), r2=0.12)
        ball(f'bongden{i}', 0.12, (x, 1.2 + abs(x) * 0.4, 3.7), mat(f'bd{i}', '#FFF0D8', 0.3, '#FFD8A0', 20), 12)
        light('SPOT', (x, 1.2 + abs(x) * 0.4, 3.65), '#FFD2A0', 900 if x == 0 else 500, 0.15, spot=40)
    light('AREA', (0, 6, 6), '#6A5698', 40, 6, rot=(math.radians(35), 0, 0))
    world_fog('#C9B0D8', 0.03, '#1A1016', 0.6)
    crew = [
        card('friend', cards / 'friend', (-1.35, 0.6, 0), (0, -9, 2), 120),
        card('coach', cards / 'coach', (1.05, 0.05, 0), (0, -9, 2), 120, offset=29),
        card('friend2', cards / 'friend', (-3.0, 3.3, 0), (0, -9, 2), 120, mirror=True, offset=17),
        card('coach2', cards / 'coach', (2.9, 3.6, 0), (0, -9, 2), 120, mirror=True, offset=8),
    ]
    focus = bpy.data.objects.new('focus', None)
    focus.location = (0, 0.9, 1.6)
    bpy.context.collection.objects.link(focus)
    keys = [(1, (0.0, -10.0, 5.0), (0, 1.5, 1.6)), (12, (0.0, -10.0, 5.0), (0, 1.5, 1.6)),
            (96, (1.1, -3.6, 1.75), (0, 1.0, 1.55))]
    camera(keys, focus, 1.6, 32)
    return crew


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    if len(argv) < 3:
        raise SystemExit(__doc__)
    shot, cards, out = argv[0], Path(argv[1]).resolve(), Path(argv[2]).resolve()
    res = int(argv[argv.index('--res') + 1]) if '--res' in argv else 100
    fr = argv[argv.index('--frames') + 1] if '--frames' in argv else '1-120'
    a, b = (int(x) for x in fr.split('-'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 120
    {'phong': set_phong, 'phongmay': set_phongmay}[shot](cards)
    # glowing things (bulbs, shades, the knob) hold a light inside them: they must not block it
    for o in sc.objects:
        m = o.active_material
        p = m.node_tree.nodes.get('Principled BSDF') if (o.type == 'MESH' and m and m.use_nodes) else None
        if p and p.inputs['Emission Strength'].default_value > 0 and not o.name.startswith(('you', 'friend', 'coach')):
            o.visible_shadow = False
    sc.frame_start, sc.frame_end = a, b
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = res
    sc.render.fps = 30
    ee = sc.eevee
    ee.taa_render_samples = 64
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = '4'
    ee.volumetric_samples = 96
    ee.volumetric_end = 40
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = str(out / f'{shot}-')
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(animation=True)
    print('RESULT ' + json.dumps({'shot': shot, 'frames': [a, b], 'out': str(out / f'{shot}-####.png'), 'res': res}))


main()

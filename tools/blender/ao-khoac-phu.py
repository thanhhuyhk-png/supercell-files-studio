"""Mom's coat laid over you asleep on the sofa: a cloth simulation baked to a GLB for the 3D studio.

Simple shapes can't drape cloth, so Blender does that one thing and Three.js keeps the light, camera and tags.
Run headless (no window, no add-ons):
  blender -b --factory-startup --python-exit-code 1 -P tools/blender/ao-khoac-phu.py -- <out.glb>

The colliders stand in for the 3D rig sitting on the sofa (engine3d/person.tsx with sit=1, base 1) and are not
exported. Blender is Z-up; the glTF export turns it Y-up, so Blender -Y is the studio's +Z (toward the camera).
Prints one line: RESULT {...} with the vertex count and the coat's bounding box in studio units.
"""
import json
import math
import sys

import bpy
import bmesh

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "coat.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 90


def collider(obj, thick=0.006):
    m = obj.modifiers.new("Collision", "COLLISION")
    obj.collision.thickness_outer = thick
    obj.collision.cloth_friction = 8.0
    return m


def capsule(name, a, b, r):
    """A collider capsule from point a to point b (Blender coordinates)."""
    ax, ay, az = a
    bx, by, bz = b
    length = math.dist(a, b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=24, location=((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2))
    cyl = bpy.context.object
    cyl.name = name
    d = (bx - ax, by - ay, bz - az)
    cyl.rotation_mode = "QUATERNION"
    from mathutils import Vector
    cyl.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
    for p in (a, b):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=20, ring_count=12)
        collider(bpy.context.object)
    collider(cyl)


# the sofa seat and back (Sofa in engine3d/sets.tsx: seat top at 0.56 with cushions, back behind)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.0, 0.28))
seat = bpy.context.object
seat.scale = (1.9, 0.85, 0.56)
collider(seat)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.36, 0.7))
back = bpy.context.object
back.scale = (1.9, 0.2, 0.6)
collider(back)

# the sleeper: hips on the seat, torso leaning back into the sofa, head tipped, thighs forward (studio +Z = Blender -Y)
capsule("torso", (0, 0.05, 0.62), (0, 0.17, 1.05), 0.19)
capsule("head", (0.03, 0.2, 1.24), (0.03, 0.2, 1.25), 0.2)
for x in (-0.1, 0.1):
    capsule(f"thigh{x}", (x, 0.02, 0.58), (x, -0.4, 0.58), 0.075)
    capsule(f"shin{x}", (x, -0.42, 0.56), (x, -0.44, 0.1), 0.065)

# the coat: a sheet laid just above the chest and lap, stiff like wool so it folds instead of crumpling
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.02, 1.16))
coat = bpy.context.object
coat.name = "Coat"
coat.scale = (0.9, 1.15, 1)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new()
bm.from_mesh(coat.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=34, use_grid_fill=True)
bm.to_mesh(coat.data)
bm.free()
cloth = coat.modifiers.new("Cloth", "CLOTH")
s = cloth.settings
s.quality = 12
s.mass = 0.8
s.tension_stiffness = s.compression_stiffness = 40
s.bending_stiffness = 12.0
s.air_damping = 4.0
cloth.collision_settings.distance_min = 0.008
cloth.collision_settings.collision_quality = 4

# step the frames in order so the point cache simulates, then freeze frame 90
for f in range(1, 91):
    scene.frame_set(f)
deps = bpy.context.evaluated_depsgraph_get()
frozen = bpy.data.meshes.new_from_object(coat.evaluated_get(deps))
coat.modifiers.clear()
coat.data = frozen

# a little thickness and soft shading so it reads as felt, not paper
sol = coat.modifiers.new("Thick", "SOLIDIFY")
sol.thickness = 0.018
sol.offset = 1
for poly in coat.data.polygons:
    poly.use_smooth = True
mat = bpy.data.materials.new("CoatWool")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.36, 0.2, 0.14, 1)
bsdf.inputs["Roughness"].default_value = 0.95
coat.data.materials.append(mat)

bpy.ops.object.select_all(action="DESELECT")
coat.select_set(True)
bpy.context.view_layer.objects.active = coat
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_yup=True, export_apply=True, export_format="GLB")

xs = [v.co.x for v in coat.data.vertices]
ys = [v.co.y for v in coat.data.vertices]
zs = [v.co.z for v in coat.data.vertices]
print("RESULT " + json.dumps({
    "ok": True, "out": out, "verts": len(xs), "blender": bpy.app.version_string,
    # studio units: x, y = Blender z, z = -Blender y
    "x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(zs), 3), round(max(zs), 3)], "z": [round(-max(ys), 3), round(-min(ys), 3)],
}))

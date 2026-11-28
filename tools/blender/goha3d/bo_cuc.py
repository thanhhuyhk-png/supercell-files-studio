"""Composition rules for crowds (toon look): the named characters keep a clear space, the crowd stands back and thins
out with depth, it never hides more than 15 % of a storytelling prop, and nobody stands in front of a lead or right
behind their head on the frame (the lead must read apart from the background; the brightness gate checks the rest).

  bo_cuc.dam_dong(phe, n, neo, az, nguoi_xy, nguoi_y, spread, nhin, seed)   place a home crowd in the anchor frame
  bo_cuc.don(cams, nguoi, vat_hop)                                          after every camera is keyed: clear the
                                                                             frame at sample frames of every shot
The anchor frame is the set's: x to the right, y away from the camera (animatic.quay turns it by az).
"""
import math
import random

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

import dao

CHE_TOI_DA = 0.15  # the most of a prop's screen box the crowd may cover
LUOI = (64, 36)  # raster used to measure how much of a box is covered


def _quay(v, deg):
    a = math.radians(deg)
    return Vector((v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)))


def dam_dong(phe, n, neo, az, nguoi, spread, nhin, seed, dong=False):
    """n people of one side behind the named characters. nguoi: [(x, y) in the anchor frame] of the leads. The crowd
    starts 4 m (more for wide shots) behind the deepest lead, widens with depth like the view, and its density falls
    off with depth (accept with exp(-depth / L)). A clear disc around each lead and a corridor straight behind them
    keep the lead apart from the people behind. dong = a beach packed with people (wider, deeper)."""
    if n <= 0:
        return 0
    rng = random.Random(seed)
    y_nv = max((y for _, y in nguoi), default=0.0)
    y0 = y_nv + max(4.0, 1.6 * spread)
    sau = (34.0 if dong else max(12.0, 6.0 * spread))
    rong0 = (26.0 if dong else max(10.0, 7.0 * spread))
    L = sau * 0.5
    cols = [dao._mau_dam_dong(phe, k) for k in range(8)]
    dat = 0
    thu = 0
    while dat < n and thu < n * 40:
        thu += 1
        dy = rng.uniform(0, sau)
        if rng.random() > math.exp(-dy / L):
            continue
        y = y0 + dy
        x = rng.uniform(-0.5, 0.5) * (rong0 + 1.2 * dy)
        if any((Vector((x, y)) - Vector(q)).length < max(1.8, 0.8 * spread) for q in nguoi):
            continue
        if any(abs(x - q[0]) < 0.9 and q[1] < y < q[1] + 6.0 for q in nguoi):
            continue  # the corridor straight behind a lead: their head reads against the set, not a face
        p = Vector(neo) + _quay((x, y), az)
        z = dao.do_cao(p.x, p.y)
        if z < dao.BIEN_Z + 0.05:
            continue
        e = bpy.data.objects.new(f'dd-{phe}-{dat}', None)
        e.instance_type = 'COLLECTION'
        e.instance_collection = cols[rng.randrange(8)]
        e.location = (p.x, p.y, z)
        d = Vector(nhin[:2]) - p
        e.rotation_euler.z = math.atan2(d.x, -d.y) + rng.uniform(-0.5, 0.5)
        s = rng.uniform(0.94, 1.06)
        e.scale = (s, s, s)
        bpy.context.scene.collection.objects.link(e)
        dat += 1
    return dat


def _hop_nguoi(sc, cam, o):
    """Screen box [x0, y0, x1, y1] (0..1 from the top-left) and depth (m) of a crowd member, or None off-frame."""
    g = o.location
    s = o.scale.z
    a = world_to_camera_view(sc, cam, g)
    b = world_to_camera_view(sc, cam, g + Vector((0, 0, 1.75 * s)))
    if a.z <= 0.2 or b.z <= 0.2:
        return None
    w = 0.3 * s * abs(b.y - a.y) / 1.75 * (sc.render.resolution_y / sc.render.resolution_x) * 1.0
    w = max(w, 0.003)
    x = (a.x + b.x) / 2
    box = [x - w, 1 - b.y, x + w, 1 - a.y]
    if box[2] < 0 or box[0] > 1 or box[3] < 0 or box[1] > 1:
        return None
    return box, a.z


def _cat(b, c):
    return max(0.0, min(b[2], c[2]) - max(b[0], c[0])) * max(0.0, min(b[3], c[3]) - max(b[1], c[1]))


def _phu(hop_vat, hops):
    """Share of the prop box hop_vat covered by the union of the boxes hops (rasterised)."""
    x0, y0, x1, y1 = hop_vat
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4:
        return 0.0
    nx, ny = LUOI
    phu = 0
    for i in range(nx):
        x = x0 + (i + 0.5) * (x1 - x0) / nx
        for j in range(ny):
            y = y0 + (j + 0.5) * (y1 - y0) / ny
            if any(h[0] <= x <= h[2] and h[1] <= y <= h[3] for h in hops):
                phu += 1
    return phu / (nx * ny)


def don(cac_khung, nguoi_fn, vat_fn):
    """Clear the frame for the leads and the props at the given frames (frame, camera) — a few per shot.
    nguoi_fn(cam) -> [(box, depth)] of the named characters (box grown around the whole figure);
    vat_fn(cam) -> [(box, depth)] of the storytelling props. A crowd member goes when, on any sampled frame, it stands
    in front of a lead's box, or within 5 m behind a lead and inside the lead's box grown by half; then members in
    front of a prop are removed, the most covering first, until the prop is at most 15 % covered."""
    sc = bpy.context.scene
    dd = [o for o in sc.objects if o.name.startswith('dd-') and o.instance_type == 'COLLECTION']
    bo = set()
    for f, cam in cac_khung:
        sc.frame_set(f)
        bpy.context.view_layer.update()
        hop = {o.name: _hop_nguoi(sc, cam, o) for o in dd if o.name not in bo}
        for (b, z) in nguoi_fn(cam):
            mo = [b[0] - (b[2] - b[0]) * 0.5, b[1] - (b[3] - b[1]) * 0.25, b[2] + (b[2] - b[0]) * 0.5, b[3]]
            for ten, h in hop.items():
                if h is None or ten in bo:
                    continue
                hb, hz = h
                if (hz < z and _cat(hb, b) > 0) or (hz < z + 5.0 and _cat(hb, mo) > 0):
                    bo.add(ten)
        for (vb, vz) in vat_fn(cam):
            truoc = [(ten, h[0]) for ten, h in hop.items() if h is not None and ten not in bo and h[1] < vz and _cat(h[0], vb) > 0]
            while truoc and _phu(vb, [h for _, h in truoc]) > CHE_TOI_DA:
                truoc.sort(key=lambda t: _cat(t[1], vb))
                bo.add(truoc.pop()[0])
    for o in dd:
        if o.name in bo:
            bpy.data.objects.remove(o)
    return len(bo), len(dd)

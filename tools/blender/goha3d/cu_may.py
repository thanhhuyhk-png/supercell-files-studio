"""Shot breakdown of one scene (toon look): a scene longer than one beat is cut into 2–3 camera set-ups the way the
approved scene #129 v2 is (wide, medium tracking, detail, face close-up, low angle; straight cuts and two-frame whip
pans), each set-up moving all through its frames. The first set-up is the scene's own camera (may_chay); the cuts land
where the benchmark cuts at the same seconds, else a long scene is cut in the middle (see moc_cat).

  cu_may.reset()
  t_cat = cu_may.moc_cat(s, cat_mau)                     cut times (s from the scene start)
  ...main camera keyed over frames 1..f1 (animatic.may_chay_canh)...
  cu_may.dung(s, n, fps, cam0, ds, ghi)                  the other set-ups, keyed, bound to timeline markers
  cu_may.dat(sc, f)                                      after frame_set: the camera of frame f is the scene camera

A set-up is aimed by what the shot is about (ghi_chu keywords and the shot size of the scene): the first named
character's face, chest, hands or feet; the prop in focus; the crowd. A set-up on the lead stands in front of the way the lead
faces at the middle of the shot (a walker is led, a face is seen), turned 18–35 deg off it; a wide set-up keeps to the
main camera's side, so the designed backdrop (kho.hau_canh) stays behind the people.
"""
import math

import bpy
from mathutils import Vector, noise

import dao

CAT = []  # [(first frame, camera)] of the scene being built, in order
SHOT = []  # [(f0, f1, kind)] for the report
QUET = set()  # frames of the whip pans (the halo is faded there: its matte is not blurred)
GAN = ('CM', 'CC')
TU = {  # keyword in the note -> set-up kind
    'can-tay': ('tay', 'cầm', 'đếm', 'vạch', 'buộc', 'đổ', 'rót', 'xé', 'nắm', 'bẻ', 'gói', 'đưa', 'trao', 'nhặt'),
    'goc-thap': ('trời', 'ngước', 'nhìn lên', 'bảng', 'mây', 'trực thăng', 'đứng dậy', 'vươn'),
    'rong': ('cả đảo', 'đám', 'hàng người', 'mừng', 'hò', 'cả trại', 'mọi người', 'đông'),
    'can-mat': ('mặt', 'sốc', 'cười', 'khóc', 'lo', 'sợ', 'ngạc', 'nhăn', 'mắt', 'há'),
}


def reset():
    CAT.clear()
    SHOT.clear()
    QUET.clear()


def moc_cat(s, cat_mau, le=0.6, dai_cat=6.0):
    """Cut times inside scene s (seconds from its start): the benchmark's own cuts at the same seconds (at least
    `le` s from the scene's ends and from each other, at most 2), else one cut in the middle of a scene of `dai_cat`
    s or more. The benchmark holds long shots too (0-cut 10 s windows): it is followed, not outrun."""
    a, dai = s['bat_dau'], s['dai']
    ra = []
    for g in sorted(cat_mau or ()):
        t = g - a
        if le <= t <= dai - le and all(abs(t - x) >= le for x in ra):
            ra.append(round(t, 3))
    if not ra and dai >= dai_cat:
        ra = [round(dai / 2, 3)]
    return ra[:2]


def cam_tai(f):
    cam = None
    for f0, c in CAT:
        if f0 <= f:
            cam = c
    return cam


def dat(sc, f):
    """Make the camera of frame f the scene camera (markers do it on frame change; this keeps it explicit)."""
    c = cam_tai(f)
    if c is not None and sc.camera is not c:
        sc.camera = c


def _kieu(s, ds, nguoi, so):
    """Pick `so` set-up kinds for the new shots of scene s."""
    co = s['co'].split('>')[0]
    ghi = (s.get('ghi_chu') or '').lower()
    if not nguoi:
        ds_ = ['rong', 'gan'] if co in GAN or s['bo_canh'] == 'can-vat' else ['gan', 'goc-thap']
        return (ds_ * 2)[:so]
    thich = []
    if any(v.di for v in ds if v.vai == 'chinh'):
        thich.append('trung')
    for k, tu in TU.items():
        if any(w in ghi for w in tu):
            thich.append(k)
    mac = {'CM': ['rong', 'can-tay'], 'CC': ['rong', 'goc-thap'], 'TR': ['can-mat', 'rong'], 'T': ['can-mat', 'goc-thap'],
           'X': ['can-mat', 'trung'], 'TC': ['can-mat', 'trung']}.get(co, ['can-mat', 'goc-thap'])
    if s['bo_canh'] == 'troi':
        mac = ['can-mat', 'goc-thap']
    ra = []
    for k in thich + mac + ['trung', 'can-mat', 'rong']:
        if k in ra or (k == 'can-mat' and co == 'CM') or (k == 'rong' and co in ('X', 'TC')):
            continue
        ra.append(k)
    return ra[:so]


def _diem(a, kind):
    """World point a set-up of this kind looks at, on the current (evaluated) frame, for a named character a."""
    j = a['j']
    dau = j['dau'].matrix_world.translation.copy()
    hong = j['hong'].matrix_world.translation.copy()
    goc = j['root'].matrix_world.translation.copy()
    tay = (j['tay.R'].matrix_world.translation + j['tay.L'].matrix_world.translation) / 2
    return {'can-mat': dau, 'trung': dau.lerp(hong, 0.45), 'goc-thap': dau.lerp(hong, 0.3), 'can-tay': tay,
            'rong': goc + Vector((0, 0, 1.0)), 'goc': goc}[kind if kind != 'gan' else 'trung']


# kind -> (distance m, height over the target m, yaw off the main camera deg, lens, f-stop, push share, drift m)
DANG = {
    'can-mat': (1.8, 0.0, 28, 50, 2.0, 0.10, 0.10),
    'trung': (2.6, 0.12, 22, 40, 2.4, 0.06, 0.35),
    'goc-thap': (3.0, None, 18, 28, 2.8, 0.08, 0.25),
    'can-tay': (0.95, 0.28, 35, 50, 1.8, 0.07, 0.08),
    'rong': (11.0, 2.8, 14, 28, 5.6, -0.10, 0.6),
    'gan': (None, 0.4, 25, 45, 2.4, 0.08, 0.2),
}


def _muc_tieu(kind, nguoi, chu):
    """A function giving the target point on the current frame: the first named character's face, chest, hands or
    feet (the group's middle for a wide shot of several), else the shot's subject point."""
    if nguoi:
        a = nguoi[0][0]
        if kind == 'rong' and len(nguoi) > 1:
            return lambda: sum((b['j']['root'].matrix_world.translation for b, _ in nguoi), Vector()) / len(nguoi) + Vector((0, 0, 1.0))
        return lambda: _diem(a, kind)
    c = chu.copy()
    return lambda: c


def _dat_shot(sc, cam, kind, f0, f1, fps, muc, v0, ben, d_chu, Hk, quet_vao):
    """Key one set-up over frames f0-1..f1+1: placed off the main camera's direction v0 (horizontal, target to main
    camera) by the kind's yaw on side `ben`, following the target every frame, pushing or pulling a little and
    drifting sideways so it never parks; a whip pan into it over its first two frames when quet_vao (deg)."""
    d, h, yaw, lens, fs, day, troi = DANG[kind]
    if kind == 'gan':
        d = max(1.2, 0.5 * d_chu)
    d *= Hk if kind in ('can-mat', 'trung', 'goc-thap', 'can-tay') else 1.0
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fs
    cam.data.dof.aperture_blades = 7
    a = math.radians(yaw * ben)
    v = Vector((v0.x * math.cos(a) - v0.y * math.sin(a), v0.x * math.sin(a) + v0.y * math.cos(a), 0)).normalized()
    phai = Vector((v.y, -v.x, 0))
    n = max(1, f1 - f0)
    for f in range(f0 - 1, f1 + 2):
        sc.frame_set(f)
        t = min(1.0, max(0.0, (f - f0) / n))
        q = muc()
        dd = d * (1 - day * t)
        if kind == 'goc-thap':
            p = Vector((q.x, q.y, 0)) + v * dd
            p.z = dao.do_cao(p.x, p.y) + 0.45
            nhin = q + Vector((0, 0, 0.35))
        else:
            p = q + v * dd + Vector((0, 0, h))
            nhin = q.copy()
        p += phai * (troi * ben * (t - 0.5))
        k = f / fps * 1.3
        p += Vector((noise.noise(Vector((k, 0.3, 2.1))), noise.noise(Vector((1.9, k, 0.4))), noise.noise(Vector((0.7, 2.6, k))))) * 0.012
        san = max(dao.do_cao(p.x, p.y) + 0.25, dao.BIEN_Z + 0.35)
        p.z = max(p.z, san)
        huong = nhin - p
        if quet_vao and f - f0 < 2:
            g = math.radians(quet_vao * (1 - (f - f0 + 1) / 2.5) ** 2)
            huong = Vector((huong.x * math.cos(g) - huong.y * math.sin(g), huong.x * math.sin(g) + huong.y * math.cos(g), huong.z))
        cam.location = p
        cam.rotation_euler = huong.to_track_quat('-Z', 'Y').to_euler('XYZ', cam.rotation_euler)
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.dof.focus_distance = (q - p).length
        cam.data.dof.keyframe_insert('focus_distance', frame=f)


def quet_ra(sc, cam, f1, goc):
    """A whip pan out of a set-up over its last two frames: add yaw (deg) to its keyed rotation."""
    for k, f in enumerate((f1 - 1, f1, f1 + 1)):
        sc.frame_set(f)
        cam.rotation_euler.z += math.radians(goc * ((k + 0.5) / 2.5) ** 2)
        cam.keyframe_insert('rotation_euler', frame=f)


def _xoa(ten):
    """Remove the objects named (and everything parented under them) once, whatever the order."""
    for t in ten:
        o = bpy.data.objects.get(t)
        if o is None:
            continue
        for ch in list(o.children_recursive):
            bpy.data.objects.remove(ch)
        bpy.data.objects.remove(o)


def don_ong_kinh(cams_pos):
    """Remove crowd members, set-kit props and scattered plants standing within 1.3 m of any new camera position."""
    sc = bpy.context.scene
    bo = []
    for o in list(sc.objects):
        if o.parent is not None or not (o.name.startswith(('dd-', 'kho-', 'i-', 'k-'))):
            continue
        g = o.matrix_world.translation
        if any((Vector((g.x, g.y)) - Vector((p.x, p.y))).length < 1.3 and g.z < p.z + 0.5 for p in cams_pos):
            bo.append(o.name)
    _xoa(bo)


BO_QUA = ('nv', 'cam', 'dia', 'bien', 'troi', 'mat-troi', 'bot-', 'dao', 'den', 'ghe', 'dd-', 'bang', 'coc-tay', 'may')


def don_duong_ngam(ds, giu):
    """Remove set-dressing (kit props, Kenney pieces, bushes, rocks, litter: loose objects under 3.5 m) standing in
    the line of sight between a new camera and its target, in the first 85 % of the way and within 0.5 m (+ a little
    with distance) of the line. The scene's own props (giu) and anything within 0.8 m of the target stay."""
    sc = bpy.context.scene
    giu = set(giu)
    bo = []
    for o in list(sc.objects):
        if o.parent is not None or o in giu or o.type not in ('MESH', 'EMPTY') or o.name.startswith(BO_QUA):
            continue
        if o.type == 'MESH' and max(o.dimensions) > 3.5:
            continue
        g = o.matrix_world.translation + Vector((0, 0, 0.3))
        for p, q in ds:
            v = q - p
            L2 = max(1e-6, v.length_squared)
            u = (g - p).dot(v) / L2
            if 0.0 < u < 0.85 and (g - (p + v * u)).length < 0.5 + 0.06 * u * v.length and (g - q).length > 0.8:
                bo.append(o.name)
                break
    _xoa(bo)


def dung(s, n, fps, cam0, ds, ghi, t_cat, chu):
    """Build the set-ups after the first for the cut times t_cat, bind every camera to a timeline marker. Returns
    [(f0, f1, kind)] including the first set-up as 'chinh'."""
    sc = bpy.context.scene
    fs = [1] + [1 + round(t * fps) for t in t_cat] + [n + 1]
    nguoi = ghi.get('nv', [])
    kinds = _kieu(s, ds, nguoi, len(t_cat))
    sc.frame_set(1)
    bpy.context.view_layer.update()
    p0 = cam0.matrix_world.translation.copy()
    q0 = chu.copy()
    v0 = Vector((p0.x - q0.x, p0.y - q0.y, 0))
    v0 = v0.normalized() if v0.length > 1e-3 else Vector((0, -1, 0))
    d_chu = (p0 - q0).length
    Hk = nguoi[0][0]['H'] / 1.72 if nguoi else 1.0
    CAT.append((1, cam0))
    SHOT.append((1, fs[1] - 1, 'chinh'))
    vi_tri = []
    duong_ngam = []  # (camera, target) of the new set-ups: the line of sight is cleared of props and bushes
    ben0 = 1 if s['canh'] % 2 else -1
    for k, kind in enumerate(kinds):
        f0, f1 = fs[k + 1], fs[k + 2] - 1
        cam = bpy.data.objects.new(f'cam-{k + 1}-{kind}', bpy.data.cameras.new(f'cam-{k + 1}'))
        sc.collection.objects.link(cam)
        cam.data.clip_end = 2000
        quet = 0
        if k % 2 == 0 and f1 - f0 >= 12:  # every other cut is a whip pan (the benchmark's and #129's mix)
            quet = 34 * (1 if (k + s['canh']) % 2 else -1)
            prev = CAT[-1][1]
            quet_ra(sc, prev, f0 - 1, quet)
            QUET.update(range(f0 - 2, f0 + 2))
        muc = _muc_tieu(kind, nguoi, chu)
        v = v0
        if nguoi and kind != 'rong':  # a set-up on the lead looks at their face: in front of the way they face
            sc.frame_set((f0 + f1) // 2)
            r = nguoi[0][0]['j']['root'].matrix_world.to_quaternion() @ Vector((0, -1, 0))
            if Vector((r.x, r.y)).length > 1e-3:
                v = Vector((r.x, r.y, 0)).normalized()
        if not nguoi and s['bo_canh'] == 'troi':  # people looking up at the sky board: see their faces, from the front
            v = -v0
        _dat_shot(sc, cam, kind, f0, f1, fps, muc, v, ben0 * (-1) ** k, d_chu, Hk, -quet)
        for f in (f0, (f0 + f1) // 2, f1):
            sc.frame_set(f)
            vi_tri.append(cam.matrix_world.translation.copy())
            duong_ngam.append((cam.matrix_world.translation.copy(), muc()))
        CAT.append((f0, cam))
        SHOT.append((f0, f1, kind))
    don_ong_kinh(vi_tri)
    don_duong_ngam(duong_ngam, [v for _, v in ghi.get('vat', [])] + [v.j['root'] for v in ds])  # actors stay
    sc.timeline_markers.clear()
    for f0, cam in CAT:
        m = sc.timeline_markers.new(f'shot-{f0}', frame=f0)
        m.camera = cam
    sc.frame_set(1)
    dat(sc, 1)
    return list(SHOT)

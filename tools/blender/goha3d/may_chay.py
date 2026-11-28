"""Camera moves for the animatic: the hand-placed still camera becomes one end of a move, keyed every frame.

Focus follows the aim; on a pan to another point (lia-sang) it pulls to that point.
Moves (the benchmark's vocabulary: its camera is moving ~72 % of the time, slow pushes, ease-out pull-backs, pans,
crane, small orbits, handheld shake in action):
  day      push in toward the aim (the designed still is the START frame)
  keo-lui  pull back, fast then slow (the designed still is the END frame: a reveal)
  lia      truck sideways, camera and look-at move together (parallax)
  lia-sang pan: the camera stays, the look-at slides to another point (e.g. from one character to another)
  cau      crane up, the look-at rises half as much
  vong     orbit around the aim by a few degrees
  tinh     the slow deliberate move of a "still" shot, never a dead camera: it becomes a push-in (close and emotional
           shots), an orbit (two or more people) or a sideways drift with a little crane (wide shots); see tinh_thanh.
           Its size comes from the distance to the subject (the person or prop the shot is about), not to the look-at
           point, so a shot that looks at a far sky board no longer flies the camera through the people under it.
Options: bien (amount), huong (+1/-1 side), rung (handheld shake, metres), em ('vao-ra' | 'ra' | 'deu'), cau (extra crane).
'tinh' ignores bien and takes loai ('day' | 'vong' | 'troi', to force the variant) and toc (speed multiplier).
"""
import math

from mathutils import Vector, noise

import dao
from nhan_vat import TOON

MAC_DINH = {'day': 0.16, 'keo-lui': 0.32, 'lia': 0.28, 'lia-sang': 1.0, 'cau': 0.3, 'vong': 12.0, 'tinh': 0.05}
# 'tinh' per second of shot: share of the subject distance pushed in or drifted sideways, degrees orbited; and the cap
TOC_TINH = {'day': 0.04, 'troi': 0.035, 'vong': 2.8}
TRAN_TINH = {'day': 0.14, 'troi': 0.14, 'vong': 11.0}
T_MIN = 2.0  # a shot shorter than this still moves as much as a 2 s one, so the move reads


def tinh_thanh(cfg, pos, aim, d_chu, giay, loai):
    """Turn a 'tinh' shot into a concrete slow move: (kind, cfg) for khung_may. d_chu: camera-to-subject distance (m);
    loai: 'day' push-in, 'vong' orbit, 'troi' sideways drift with a crane of a third of it. Even speed all through
    the shot (the benchmark's camera never parks)."""
    loai = cfg.get('loai', loai)
    if loai not in TOC_TINH:
        raise ValueError(f"chay.loai '{loai}': day | vong | troi")
    # toon look: a 'still' drifts half again as fast (the benchmark's in-shot change at 0.25 s is about twice ours)
    k = cfg.get('toc', 1.0) * (1.5 if TOON else 1.0) * max(giay, T_MIN)
    d_aim = max(0.01, (Vector(aim) - Vector(pos)).length)
    ra = {key: v for key, v in cfg.items() if key in ('huong', 'rung')}
    ra['em'] = 'deu'
    if loai == 'vong':
        ra['bien'] = min(TRAN_TINH['vong'], TOC_TINH['vong'] * k)
        return 'vong', ra
    m = min(TRAN_TINH[loai], TOC_TINH[loai] * k) * d_chu  # metres moved over the shot
    if loai == 'day':
        ra['bien'] = m / d_aim
        return 'day', ra
    ra['bien'] = m / d_aim
    ra['cau_deu'] = m / 3  # rise a third of the drift, evenly (a crane drifting up while it trucks)
    return 'lia', ra


def em(t, kieu):
    """Easing: hold a beat at each end, then move. 'ra' = fast then slow (pull-backs), 'deu' = even drift."""
    if kieu == 'deu':
        return t
    if kieu == 'ra':
        return 1 - (1 - t) ** 3
    u = min(1.0, max(0.0, (t - 0.06) / 0.88))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def khung_may(pos, nhin, aim, kieu, cfg, t, den=None):
    """Camera position and look-at at progress t (0..1) for a move."""
    pos, nhin, aim = Vector(pos), Vector(nhin), Vector(aim)
    b = cfg.get('bien', MAC_DINH.get(kieu, 0.15))
    s = cfg.get('huong', 1)
    trai = (nhin - pos).normalized().cross(Vector((0, 0, 1))).normalized()  # camera right on the ground plane
    d = (aim - pos).length
    # toon look: moves run at an even speed by default (the benchmark's camera never parks at a shot's ends)
    e = em(t, cfg.get('em', 'ra' if kieu == 'keo-lui' else 'deu' if kieu == 'tinh' or TOON else 'vao-ra'))
    p, n = pos.copy(), nhin.copy()
    if kieu == 'day':
        p = pos.lerp(aim, b * e)
    elif kieu == 'keo-lui':
        p = pos.lerp(aim, b * (1 - e))
    elif kieu == 'lia':
        dx = trai * (s * d * b * (e - 0.5))
        p, n = pos + dx, nhin + dx
    elif kieu == 'lia-sang' and den is not None:
        n = nhin.lerp(Vector(den), e * b)
    elif kieu == 'cau':
        up = Vector((0, 0, d * b * (e - 0.5)))
        p, n = pos + up, nhin + up * 0.5
    elif kieu == 'vong':
        a = math.radians(s * b * (e - 0.5))
        v = pos - aim
        p = aim + Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z))
    elif kieu == 'tinh':
        p = pos.lerp(aim, b * e) + trai * (s * d * b * 0.4 * (e - 0.5))
    if cfg.get('cau'):
        up = Vector((0, 0, d * cfg['cau'] * em(t, 'vao-ra')))
        p, n = p + up, n + up * 0.6
    if cfg.get('cau_deu'):  # metres, even speed, centred on the designed frame
        up = Vector((0, 0, cfg['cau_deu'] * (e - 0.5)))
        p, n = p + up, n + up * 0.6
    return p, n


def chay(cam, pos, nhin, aim, n_khung, kieu, cfg=None, den=None, fps=30):
    """Key the camera on every frame 1..n_khung (linear between keys, the easing is computed here). Focus follows the
    aim; 'rung' adds a smooth handheld shake."""
    cfg = cfg or {}
    rung = cfg.get('rung', 0.0)
    cd = cam.data
    ket = 0
    if cd.dof.use_dof:
        cd.dof.focus_object = None
    # toon look: one more key each side (frames 0 and n+1), so motion blur at the first and last frame stays in the shot
    for f in (range(0, n_khung + 2) if TOON else range(1, n_khung + 1)):
        t = 0.0 if n_khung == 1 else (f - 1) / (n_khung - 1)
        p, n = khung_may(pos, nhin, aim, kieu, cfg, t, den)
        if rung:
            q = f / fps * 1.7
            p = p + Vector((noise.noise(Vector((q, 0.3, 1.1))), noise.noise(Vector((1.7, q, 0.2))), noise.noise(Vector((0.4, 2.2, q))))) * rung
            n = n + Vector((noise.noise(Vector((q, 5.1, 0.7))), 0, noise.noise(Vector((3.3, q, 4.4))))) * rung * 0.6
        san = max(dao.do_cao(p.x, p.y) + 0.08, dao.BIEN_Z + 0.3)  # never under the sand or the sea
        if p.z < san:
            ket += 1
            p = Vector((p.x, p.y, san))
        cam.location = p
        # the Euler closest to the last frame's: no 360-degree flip between keys (it would smear the motion blur)
        cam.rotation_euler = (n - p).to_track_quat('-Z', 'Y').to_euler('XYZ', cam.rotation_euler)
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        if cd.dof.use_dof:
            net = Vector(aim) if den is None else Vector(aim).lerp(Vector(den), em(t, 'vao-ra'))  # pan = rack focus too
            cd.dof.focus_distance = (net - p).length
            cd.dof.keyframe_insert('focus_distance', frame=f)
    if ket:
        print(f'MAY-KEP {ket} khung: máy chạm cát hoặc mặt biển, đã nâng lên', flush=True)

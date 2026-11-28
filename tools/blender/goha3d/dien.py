"""Acting for the animatic's moving shots (animatic.py --chay): the named characters change pose and face over the shot,
breathe, blink and walk; the crowds sway. Poses are computed here for every frame and keyed (linear between keys).

Rules taken from the benchmark (awaken XbX, 1 s and 10 fps sampling) and the acting notes of @jiivadurai:
  - the eyes change first, in one frame (no in-between face); the head follows ~2 frames later, the body ~4 frames later;
  - nobody bobs for no reason: only walking and running move the hips up and down;
  - something moves in every second (breathing, a hand, a blink), so no character is a statue;
  - crowds sway and bob a little, each person on their own phase.

Spec per named character, in may-tay.json "nv"[i]["dien"] (all times in seconds from the start of the shot):
  "khoa": [{"t": 0.4, "tu": "vay" | {joint: [x, y, z]}, "mat": "laugh", "quay": -110, "dai": 0.3}, ...]
      a key: pose (name in nhan_vat.TU_THE or a dict, merged over the named pose given in "nen"), face, turn of the whole
      body (deg added to the heading), and how long the body takes to get there ("dai", default 0.3 s).
  "nen": "cam-vat"   named pose a dict pose is merged over (default: the scene's pose)
  "tu0", "mat0", "quay0"   how the shot opens (default: the scene's pose and face, no turn)
  "di": [t0, t1, m, "di" | "chay", A]   walk or run m metres straight ahead between t0 and t1 (m null = what the stride
      covers), legs swinging A degrees (default 18 walking, 34 running), arms counter-swinging
  "lap": [{"khop": "khuyu.R", "truc": 2, "bien": 14, "chu_ky": 0.4, "t0": 0, "t1": 2}, ...]
      a repeated motion on one joint axis (waving, laughing shake, pulling a rope): sine, fades in and out over 0.15 s
  "song": 0   turn off breathing and the small head drift (default on)
Limits: the lying poses ('nam', 'ngu') turn the root; that turn is not blended, so a shot cannot go from lying to standing.
Every named character blinks every 2–4.5 s (3 frames), never across a face change.

Toon look (GOHA_LOOK=toon) adds, from the approved moving shot #129 v2:
  - walks and runs lock the standing foot to the ground: the distance comes from the stride (buoc_khoa, chan_truoc,
    tich_phan_buoc), the hips sit on the lower foot, so nothing slides; a run has a flight phase;
  - the acting library DONG_TAC (strong named poses and moves) and chon_dien(), which reads the scene's note and the
    character's pose and gives each named character its strongest fitting move (a hand-made may-tay spec keeps its
    timing; its first plain named pose is replaced by the strong one);
  - the rooster steps on two hinged legs (ga_dien) and pecks; crowd prototypes blink (chop_dam_dong);
  - every animated transform is keyed one frame before and after the shot, so Eevee's motion blur stays inside the
    shot and the first and last frames blur like the others.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector, noise

import dao
import nhan_vat as nv

TOON = nv.TOON

TRE_DAU, TRE_THAN = 2, 4  # frames the head and the body wait after the eyes
CHOP = 3  # frames a blink lasts


def _pose(p, nen=None):
    """A pose as {joint: (x, y, z) deg, '_ha': m}: a TU_THE name or a dict merged over the named base pose."""
    if p is None:
        return None
    if isinstance(p, str):
        return dict(nv.TU_THE[p])
    base = dict(nv.TU_THE[nen]) if isinstance(nen, str) else {}
    base.update({k: tuple(v) if isinstance(v, list) else v for k, v in p.items()})
    return base


def _mix(p0, p1, u, khop):
    """Blend two poses joint by joint (missing joints are at rest, as in nhan_vat.tu_the)."""
    r = {}
    for k in khop:
        a, b = p0.get(k, (0, 0, 0)), p1.get(k, (0, 0, 0))
        r[k] = tuple(x + (y - x) * u for x, y in zip(a, b))
    r['_ha'] = p0.get('_ha', 0.0) + (p1.get('_ha', 0.0) - p0.get('_ha', 0.0)) * u
    return r


def _em(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def khung(n):
    """Frames to key for a shot of n frames: 1..n, plus 0 and n+1 in the toon look (motion blur at both ends)."""
    return range(0, n + 2) if TOON else range(1, n + 1)


def _ramp(t, a, b):
    return _em((t - a) / max(1e-6, b - a))


# ------------------------------------------------------------------ walking with a locked standing foot
def buoc_khoa(t, A, T, L, pha=0.0, goi=40.0):
    """Walk cycle at time t for a leg of length L (hip to ankle): hips swing ±A, the swinging knee folds up to `goi`
    degrees, the standing knee stays a little bent, the hips drop exactly as much as the standing leg is shorter (so
    that foot touches the ground), the body shifts its weight from side to side. Returns (pose, s), s = sin(phase):
    s > 0 left leg forward."""
    w = 2 * math.pi * (t / T) + pha
    s, c = math.sin(w), math.cos(w)
    knee_L = 8 + goi * max(0.0, c) ** 1.5 if A else 0.0
    knee_R = 8 + goi * max(0.0, -c) ** 1.5 if A else 0.0
    th_L, th_R = math.radians(-A * s), math.radians(A * s)
    l1 = l2 = L / 2
    cao = max(l1 * math.cos(th_L) + l2 * math.cos(th_L + math.radians(knee_L)),
              l1 * math.cos(th_R) + l2 * math.cos(th_R + math.radians(knee_R)))
    p = {'dui.L': (-A * s, 0, 0), 'dui.R': (A * s, 0, 0), 'goi.L': (knee_L, 0, 0), 'goi.R': (knee_R, 0, 0),
         '_ha': L - cao, 'lung': (0, 3.0 * s * (A > 0), 0), 'dau': (0, -2.0 * s * (A > 0), 0)}
    return p, s


def chan_truoc(t, A, T, L, goi=40.0, pha=0.0):
    """Forward offset (m, along the facing) of the left and right ankle from the hip at time t, with the angles of
    buoc_khoa(); and which foot stands (True = left)."""
    w = 2 * math.pi * (t / T) + pha
    s, c = math.sin(w), math.cos(w)
    kL = 8 + goi * max(0.0, c) ** 1.5 if A else 0.0
    kR = 8 + goi * max(0.0, -c) ** 1.5 if A else 0.0
    out = []
    for phi, k in ((math.radians(-A * s), math.radians(kL)), (math.radians(A * s), math.radians(kR))):
        out.append(-(L / 2) * (math.sin(phi) + math.sin(phi + k)))
    return out[0], out[1], c < 0  # the left foot stands while the left leg sweeps back


def tich_phan_buoc(A_fn, T_fn, L, goi=40.0, t0=0.0, dt=1 / 240, tmax=10.05):
    """Distance travelled when the standing foot is locked to the ground: each moment the body moves exactly as far as
    the standing ankle swings back under the hip. Returns a lookup t -> metres (no foot slide by construction)."""
    n = int(tmax / dt) + 2
    q = [0.0] * n
    for k in range(1, n):
        t, tp = k * dt, (k - 1) * dt
        A, Ap = A_fn(t), A_fn(tp)
        if A == 0 and Ap == 0:
            q[k] = q[k - 1]
            continue
        fl, fr, trai = chan_truoc(t - t0, A, T_fn(t), L, goi)
        pl, pr, _ = chan_truoc(tp - t0, Ap, T_fn(t), L, goi)
        q[k] = q[k - 1] - ((fl - pl) if trai else (fr - pr))

    def tra(t):
        x = max(0.0, min((n - 2) * dt, t)) / dt
        i = int(x)
        return q[i] + (q[i + 1] - q[i]) * (x - i)
    return tra


def chan_dai(a):
    """Leg length hip to ankle of a nhan_vat character."""
    return 0.40 * a['H'] - 0.075


class Vai:
    """One named character's performance over the shot."""

    def __init__(self, a, c, spec, n, fps, seed, vai='chinh'):
        self.a, self.n, self.fps = a, n, fps
        self.vai = vai  # 'chinh' = a named character of the shot, 'nen' = background (the acting gate reports them apart)
        self.j = a['j']
        self.khop = [k for k in self.j if k != 'root']
        nen = spec.get('nen', c.get('tu_the', 'dung'))
        p0 = _pose(spec.get('tu0'), nen) or _pose(nen)
        mat0 = spec.get('mat0', c.get('bieu_cam', 'smile'))
        # (frame, pose, face, turn deg, body duration frames); tu0 / mat0 / quay0 = how the shot opens
        self.khoa = [(0.0, p0, mat0, spec.get('quay0', 0.0), 0.0)]
        for k in sorted(spec.get('khoa', []), key=lambda k: k['t']):
            prev = self.khoa[-1]
            self.khoa.append((k['t'] * fps, _pose(k.get('tu'), nen) or prev[1], k.get('mat', prev[2]),
                              k.get('quay', prev[3]), k.get('dai', 0.3) * fps))
        self.di = spec.get('di')
        if self.di and TOON:
            self._dat_buoc(n)
        self.lap = spec.get('lap', [])
        self.song = spec.get('song', 1)
        self.rng = random.Random(seed)
        self.pha = self.rng.uniform(0, 6.28)
        self.goc = self.j['root'].location.copy()
        self.nang = self.goc.z - dao.do_cao(self.goc.x, self.goc.y)  # how far the root sits above the ground
        self.huong = self.j['root'].rotation_euler.z
        self.chop = self._lich_chop()
        self.ghi = []  # one acting sample per keyed frame (see dat)

    def _lich_chop(self):
        """Blink start frames: every 2–4.5 s, not within 6 frames of a face change."""
        doi = [k[0] for k in self.khoa[1:]]
        f, ra = self.rng.uniform(0.4, 1.6) * self.fps, []
        while f < self.n:
            if all(abs(f - d) > 6 for d in doi):
                ra.append(int(f))
            f += self.rng.uniform(2.0, 4.5) * self.fps
        return ra

    def mat(self, f):
        """Face name and whether the eyes are shut on frame f."""
        ten = [k for k in self.khoa if k[0] <= f][-1][2]
        return ten, any(c <= f < c + CHOP for c in self.chop)

    def _tu_the(self, f):
        """Pose at frame f: each key blends in after its delay; the head leads the body."""
        p, quay = self.khoa[0][1], self.khoa[0][3]
        for i in range(1, len(self.khoa)):
            t0, pk, _, qk, dai = self.khoa[i]
            prev = p
            u_than = _em((f - t0 - TRE_THAN) / max(1.0, dai))
            u_dau = _em((f - t0 - TRE_DAU) / max(1.0, dai * 0.7))
            if u_than <= 0 and u_dau <= 0:
                break
            p = _mix(prev, pk, u_than, self.khop)
            p['dau'] = _mix(prev, pk, u_dau, ['dau'])['dau']
            quay = quay + (qk - quay) * _em((f - t0 - TRE_DAU) / max(1.0, dai * 1.4))
        p = {k: list(p.get(k, (0, 0, 0))) for k in self.khop} | {'_ha': p.get('_ha', 0.0)}
        return p, quay

    def _dat_buoc(self, n):
        """Toon gait: precompute the locked-foot distance of the walk or run. Given a distance m, the cycle time is
        stretched so the strides cover it (clamped to a natural cadence; the feet never slide, the distance may end a
        little short or long)."""
        d = self.di
        t0, m = d[0], d[2]
        chay = (d[3] if len(d) > 3 else 'di') == 'chay'
        A = d[4] if len(d) > 4 else (30.0 if chay else 22.0)
        L = chan_dai(self.a)
        goi = 70.0 if chay else 42.0
        T = 0.62 if chay else 1.0
        tmax = self.n / self.fps + 0.2

        def lam(T_, A_):
            return tich_phan_buoc(lambda t: A_ * self._co_di(t), lambda t: T_, L, goi, t0, tmax=tmax)
        q = lam(T, A)
        if m:  # shorter strides first (half the correction), then the cadence
            r = q(tmax) / max(0.05, m)
            A = min(34.0, max(14.0 if chay else 10.0, A / r ** 0.5))
            q = lam(T, A)
            T = min(1.3 if not chay else 0.9, max(0.42 if chay else 0.6, T * q(tmax) / max(0.05, m)))
            q = lam(T, A)
        self.buoc = dict(A=A, T=T, L=L, goi=goi, chay=chay, q=q, t0=t0)

    def _co_di(self, t):
        """0..1: how much the character is walking at time t (eases in over 0.25 s and out over 0.3 s)."""
        t0, t1 = self.di[0], self.di[1]
        return _ramp(t, t0, t0 + 0.25) * (1 - _ramp(t, t1 - 0.3, t1))

    def _buoc_khoa(self, f, p):
        """Toon gait at frame f: the locked-foot cycle on the legs and hips, arms counter-swinging, a running body
        leaning in with a flight phase (both feet off the ground at mid-stride). Returns the distance travelled."""
        b = self.buoc
        t = f / self.fps
        k = self._co_di(t)
        leg, sn = buoc_khoa(t - b['t0'], b['A'] * k, b['T'], b['L'], goi=b['goi'])
        # the legs and hips follow the cycle exactly while walking (the distance integral assumes these angles): the
        # scene's own leg pose (a running crouch, a seat) only shows where the walk eases in or out
        for ten in ('dui.L', 'dui.R', 'goi.L', 'goi.R'):
            p[ten] = [x * (1 - k) + y for x, y in zip(p[ten], leg[ten])]
        for ten in ('lung', 'dau'):
            p[ten] = [x + y for x, y in zip(p[ten], leg[ten])]
        p['_ha'] = p['_ha'] * (1 - k) + leg['_ha']
        tay = (1.1 if b['chay'] else 0.8) * b['A'] * k
        p['vai.L'][0] += tay * sn
        p['vai.R'][0] -= tay * sn
        if b['chay']:
            w = 2 * math.pi * (t - b['t0']) / b['T']
            p['lung'][0] -= 12 * k
            p['khuyu.L'][0] -= 70 * k
            p['khuyu.R'][0] -= 70 * k
            p['_ha'] -= 0.05 * k * max(0.0, math.sin(2 * w)) ** 2  # flight: the body rises, both feet leave the sand
        return b['q'](t)

    def _buoc(self, f, p):
        """Walking or running: root slides forward, legs and arms swing, hips bob twice per cycle. Returns the
        forward distance travelled (m)."""
        t0, t1, m, kieu = self.di[0] * self.fps, self.di[1] * self.fps, self.di[2], self.di[3] if len(self.di) > 3 else 'di'
        if f <= t0:
            return 0.0
        chay = kieu == 'chay'
        ck = (0.66 if chay else 1.1) * self.fps  # frames per gait cycle (two steps)
        A = self.di[4] if len(self.di) > 4 else (34 if chay else 18)
        if m is None:  # the distance the stride covers, so the planted foot barely slides
            m = 0.4 * self.a['H'] * math.radians(A) * (2 * math.pi / ck) * 0.75 * max(0.0, (t1 - t0) - ck)
        # ease in over the first step and out over the last, constant in between
        ra = min(1.0, (f - t0) / ck, max(0.0, (t1 - f) / ck)) if f < t1 else 0.0
        w = 2 * math.pi * (f - t0) / ck
        s = math.sin(w) * ra
        p['dui.L'][0] += -A * s
        p['dui.R'][0] += A * s
        p['goi.L'][0] += (A * 1.3) * max(0.0, math.sin(w + 1.2)) * ra
        p['goi.R'][0] += (A * 1.3) * max(0.0, -math.sin(w + 1.2)) * ra
        p['vai.L'][0] += A * 0.8 * s
        p['vai.R'][0] += -A * 0.8 * s
        p['lung'][2] += 4 * s
        p['_ha'] += (0.03 if chay else 0.015) * abs(math.sin(w)) * ra
        # distance with the same easing: constant speed between the first and last step
        v_tb = m / max(1.0, (t1 - t0) - ck)
        if f >= t1:
            return m
        di_duoc = sum(min(1.0, g / ck, max(0.0, (t1 - t0 - g) / ck)) for g in range(int(f - t0))) * v_tb
        return min(m, di_duoc)

    def dat(self, f):
        """Key every joint for frame f."""
        p, quay = self._tu_the(f)
        t = f / self.fps
        di = (self._buoc_khoa(f, p) if TOON else self._buoc(f, p)) if self.di else 0.0
        for l in self.lap:
            if not (l.get('t0', 0) * self.fps <= f <= l.get('t1', 1e9) * self.fps):
                continue
            mo = min(1.0, (f - l.get('t0', 0) * self.fps) / (0.15 * self.fps),
                     (l.get('t1', 1e9) * self.fps - f) / (0.15 * self.fps))
            v = l['bien'] * mo * math.sin(2 * math.pi * t / l['chu_ky'] + l.get('pha', 0))
            if l['khop'] == '_ha':  # hips: a hop (negative lifts the whole body) or a bounce
                p['_ha'] += v
            else:
                p[l['khop']][l.get('truc', 0)] += v
        # the acting alone (no breath, no blink, no camera) for the acting gate tools/kiem/kiem-dien-xuat.py: joint
        # angles in degrees, distance walked and body turn; the face without the blink
        if 1 <= f <= self.n:  # frames 0 and n+1 exist only for the motion blur
            self.ghi.append({'kind': 'person', 'role': self.vai, 'face': self.mat(f)[0],
                             'v': [round(x, 2) for k in self.khop for x in p[k]] + [round(di * 100, 1), round(quay, 1)]})
        if self.song:
            p['lung'][0] += 1.4 * math.sin(2 * math.pi * t / 3.4 + self.pha)  # breath
            p['vai.L'][1] += -1.2 * math.sin(2 * math.pi * t / 3.4 + self.pha)
            p['vai.R'][1] += 1.2 * math.sin(2 * math.pi * t / 3.4 + self.pha)
            p['dau'][2] += 4.0 * noise.noise(Vector((t * 0.35, self.pha, 0.5)))  # the head drifts, looks around a little
            p['dau'][0] += 2.0 * noise.noise(Vector((self.pha, t * 0.3, 1.7)))
        j = self.j
        for k in self.khop:
            j[k].rotation_euler = tuple(math.radians(x) for x in p[k])
        j['hong'].location.z = 0.40 * self.a['H'] - p['_ha']
        huong = self.huong + math.radians(quay)
        j['root'].rotation_euler.z = huong
        if self.di:
            # walk where the body faces now (facing -Y turned by the heading), feet kept on the terrain
            fw = Vector((math.sin(huong), -math.cos(huong), 0))
            q = (self._di_truoc + fw * (di - self._di_cu)) if hasattr(self, '_di_truoc') else self.goc + fw * di
            self._di_truoc, self._di_cu = q.copy(), di
            q.z = dao.do_cao(q.x, q.y) + self.nang
            j['root'].location = q
        for e in j.values():
            e.keyframe_insert('rotation_euler', frame=f)
            e.keyframe_insert('location', frame=f)


def dung_vai(nguoi, MT_canh, n, fps, seed):
    """Build and key every named character's performance. Returns the Vai list (for the faces at render time)."""
    ov = MT_canh.get('nv') or []
    ds = []
    for i, (a, c) in enumerate(nguoi):
        spec = (ov[i] if i < len(ov) else {}).get('dien', {})
        if a['j']['root'].rotation_euler.x and 'root' in (nv.TU_THE.get(c['tu_the'], {}) if isinstance(c.get('tu_the'), str) else {}):
            spec = {**spec, 'song': 0}  # lying down: the breath on the spine would roll the whole body
        if TOON:
            spec = chon_spec(spec, CHON.get(i))
        v = Vai(a, c, spec, n, fps, seed * 7 + i)
        for f in khung(n):
            v.dat(f)
        ds.append(v)
    for ob in (e for v in ds for e in v.j.values()):  # keys are per frame already: linear keeps them exact
        ad = ob.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    return ds


def _fcurves(action):
    """F-curves of an action (Blender 4.4+ layered actions keep them in channelbags)."""
    if hasattr(action, 'fcurves') and len(action.fcurves):
        return list(action.fcurves)
    ra = []
    for layer in getattr(action, 'layers', []):
        for strip in layer.strips:
            for bag in getattr(strip, 'channelbags', []):
                ra.extend(bag.fcurves)
    return ra


def dat_mat(ds, f):
    """Swap each named character's face image for frame f (open or blinking), and blink the crowd prototypes."""
    for m, mo, nham, lich in CHOP_DD:
        tex = m.node_tree.nodes.get('mat')
        if tex is not None:
            tex.image = bpy.data.images.load(str(nham if any(c <= f < c + CHOP for c in lich) else mo), check_existing=True)
    for v in ds:
        ten, nham = v.mat(f)
        ai = v.a['look']['mat']
        p = nv.tim_mat(ai, ten)
        if nham:
            q = p.with_name(p.stem + '-chop.png')
            p = q if q.exists() else p
        nv.bieu_cam(v.a, ten, p)


def song_dam_dong(kieu, seed=5):
    """Crowd life through drivers (simple expressions, so no Python runs at render): each person sways about Z and
    bobs a little on their own phase. kieu: 'dung' (standing, chatting), 'bao' (leaning into the wind, shaking),
    'xi-xao' (heads turning toward each other), 'ngu' (asleep: nothing)."""
    if kieu == 'ngu':
        return 0
    rng = random.Random(seed)
    n = 0
    for ob in bpy.context.scene.objects:
        if not ob.name.startswith('dd-') or ob.instance_type != 'COLLECTION':
            continue
        pha, w = rng.uniform(0, 6.28), rng.uniform(0.7, 1.3)
        if kieu == 'bao':
            muc = [('rotation_euler', 0, 0.07, 0.55 * w), ('rotation_euler', 1, 0.05, 0.8 * w), ('location', 2, 0.015, 0.9 * w)]
        elif kieu == 'xi-xao':
            muc = [('rotation_euler', 2, 0.22, 0.12 * w), ('location', 2, 0.012, 0.25 * w)]
        else:
            muc = [('rotation_euler', 2, 0.1, 0.08 * w), ('location', 2, 0.018, 0.2 * w), ('rotation_euler', 1, 0.03, 0.1 * w)]
        for path, i, A, toc in muc:
            goc = getattr(ob, path)[i]
            fc = ob.driver_add(path, i)
            fc.driver.type = 'SCRIPTED'
            fc.driver.expression = f'{goc:.5f}+{A:.4f}*sin(frame*{toc:.4f}+{pha:.3f})'
            pha += 1.7
        n += 1
    return n


# ------------------------------------------------------------------ the world around the named characters
def _dat(x, y):
    return Vector((x, y, dao.do_cao(x, y)))


def _quay(v, deg):
    a = math.radians(deg)
    return Vector((v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)))


def vat_bay(vat, cfg, n):
    """Props that move over the shot ("vat_dien": {"truc-thang": {"di": [dx, dy, dz]}}, world metres, even speed), and
    every helicopter's rotor spinning (a driver, so it costs nothing)."""
    for ten, ob in vat:
        if ten == 'truc-thang':
            for c in ob.children:
                if c.name.endswith('-canh'):
                    c.driver_add('rotation_euler', 2).driver.expression = 'frame*0.9'
        d = (cfg.get(ten) or {}).get('di')
        if not d:
            continue
        if TOON and ten == 'ga':
            continue  # the rooster walks on its own legs (ga_dien)
        p0 = ob.location.copy()
        for f in khung(n):
            u = (f - 1) / max(1, n - 1)
            ob.location = p0 + Vector(d) * u
            ob.keyframe_insert('location', frame=f)


def _lech(sp, rng):
    """A copy of an acting spec moved a little in time and phase, so a group does not move as one body: keys, the
    start and end of each repeated motion and of a walk all shift by the same delay; each repeat gets its own phase and
    a slightly different period."""
    d = rng.uniform(0, 0.35)
    r = dict(sp)
    r['khoa'] = [{**k, 't': k['t'] + d} for k in sp.get('khoa', [])]
    r['lap'] = [{**l, 't0': l.get('t0', 0) + d, 't1': l.get('t1', 1e9) + d, 'pha': l.get('pha', 0) + rng.uniform(0, 6.28),
                 'chu_ky': l['chu_ky'] * rng.uniform(0.9, 1.12)} for l in sp.get('lap', [])]
    if sp.get('di'):
        r['di'] = [sp['di'][0] + d, sp['di'][1] + d, *sp['di'][2:]]
    return r


def nguoi_nen(ds_spec, neo, az, n, fps, seed):
    """Background people who really walk (legs on the gait cycle, no sliding): "nen_di": [{"phe": "nam" | "nu" | "ca",
    "n": 6, "vung": [x, y, width, depth] in the anchor frame (like dd nam_o), "huong": [0, 180] headings to pick from
    (0 = toward the camera), "A": stride degrees, "cam": share carrying something}].
    With "dien": {an acting spec as for a named character} they act in place instead of walking (cheer, wave, laugh,
    clap), each a little off the others' beat."""
    rng = random.Random(seed * 13 + 1)
    ra = []
    k = 0
    for sp in ds_spec:
        x0, y0, rong, sau = sp['vung']
        for _ in range(sp.get('n', 4)):
            for _thu in range(20):
                q = Vector(neo) + _quay((x0 + rng.uniform(-rong / 2, rong / 2), y0 + rng.uniform(-sau / 2, sau / 2)), az)
                if dao.do_cao(q.x, q.y) > dao.BIEN_Z + 0.1:
                    break
            else:
                continue
            phe = sp.get('phe', 'nam')
            phe = rng.choice(('nam', 'nu')) if phe == 'ca' else phe
            nen = 'cam-vat' if rng.random() < sp.get('cam', 0.0) else 'dung'
            nen = sp.get('dien', {}).get('nen', nen)
            a = nv.tao(f'nen{k}', tuple(_dat(q.x, q.y)), az + rng.choice(sp.get('huong', [0, 180])) + rng.uniform(-8, 8),
                       look=nv.dam_dong_look(phe, 20 + k), lod=1, bieu='smile')
            nv.tu_the(a, nen)
            spec = {'nen': nen, 'mat0': rng.choice(('smile', 'determined', 'tender', 'laugh'))}
            if 'dien' in sp:
                spec.update(_lech(sp['dien'], rng))
            else:
                spec['di'] = [rng.uniform(0, 0.5), n / fps + 1, None, 'di', sp.get('A', 16) * rng.uniform(0.85, 1.15)]
            v = Vai(a, {'tu_the': nen}, spec, n, fps, seed * 31 + k, vai='nen')
            for f in khung(n):
                v.dat(f)
            ra.append(v)
            k += 1
    return ra


def roi_nguoi(cfg, vat, n, fps, seed):
    """People dropped from a helicopter ("roi": {"vat": "truc-thang", "n": 6, "t0": 0.4, "cach": 0.35, "phe": "nam"}):
    each appears under the hull at its turn, falls under gravity with some of the hull's drift, lands, and stands up."""
    goc = dict(vat).get(cfg.get('vat', 'truc-thang'))
    if goc is None:
        return []
    rng = random.Random(seed * 17 + 3)
    sc = bpy.context.scene
    ra = []
    g = 9.8
    for k in range(cfg.get('n', 5)):
        fd = max(2, round((cfg.get('t0', 0.4) + k * cfg.get('cach', 0.35)) * fps))
        if fd >= n:
            break
        sc.frame_set(fd)
        than = goc.matrix_world.translation.copy()
        p0 = than + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), -1.4))
        sc.frame_set(min(n, fd + 1))
        troi = (goc.matrix_world.translation - than) * fps * 0.6
        t_roi = math.sqrt(max(0.1, 2 * (p0.z - dao.do_cao(p0.x, p0.y)) / g))
        a = nv.tao(f'roi{k}', tuple(p0), rng.uniform(-60, 60), look=nv.dam_dong_look(cfg.get('phe', 'nam'), 40 + k), lod=1)
        tl = fd / fps + t_roi
        v = Vai(a, {'tu_the': 'vac'}, {'mat0': 'shock', 'khoa': [{'t': tl, 'tu': 'ngoi', 'dai': 0.08},
                                                                   {'t': tl + 0.35, 'tu': 'dung', 'mat': 'laugh', 'dai': 0.3}]},
                n, fps, seed * 37 + k, vai='nen')
        r = a['j']['root']
        for f in khung(n):
            v.dat(f)
            t = max(0.0, (f - fd) / fps)
            q = p0 + troi * min(t, t_roi)
            q.z = max(dao.do_cao(q.x, q.y), p0.z - 0.5 * g * t * t)
            r.location = q
            r.keyframe_insert('location', frame=f)
        for o in a['parts']:  # hidden until it leaves the hull
            o.hide_render = True
            o.keyframe_insert('hide_render', frame=1)
            o.hide_render = False
            o.keyframe_insert('hide_render', frame=fd)
        ra.append(v)
    sc.frame_set(1)
    return ra


# ------------------------------------------------------------------ crowd blinks (toon look)
CHOP_DD = []  # (head material, open face png, shut face png, blink start frames) of the crowd prototypes


def chop_dam_dong(n, fps, seed):
    """Every crowd prototype blinks on its own schedule (all instances of one prototype blink together; there are
    eight per side, so a crowd never blinks as one). Read at render time by dat_mat()."""
    CHOP_DD.clear()
    rng = random.Random(seed * 41 + 7)
    for m in bpy.data.materials:
        if not m.name.startswith('dau-m') or not m.use_nodes:
            continue
        tex = m.node_tree.nodes.get('mat')
        if tex is None or tex.image is None:
            continue
        mo = Path(bpy.path.abspath(tex.image.filepath))
        nham = mo.with_name(mo.stem + '-chop.png')
        if not nham.exists():
            continue
        f, lich = rng.uniform(0.2, 1.8) * fps, []
        while f < n + 2:
            lich.append(int(f))
            f += rng.uniform(1.8, 3.8) * fps
        CHOP_DD.append((m, mo, nham, lich))
    return len(CHOP_DD)


# ------------------------------------------------------------------ the rooster's legs (toon look)
def ga_dien(ga, n, fps, cfg=None, seed=1):
    """The rooster acts: the kit's stiff legs are hidden and two hinged legs step under it; it pecks while it stands
    and, with cfg {"di": [dx, dy] metres in the world, "t": [t0, t1] seconds}, dashes there on stepping legs whose
    standing foot is locked to the ground (distance integrated from the stride, as for people)."""
    import toon
    rng = random.Random(seed)
    for o in ga.children:
        if '-chan' in o.name or '-ngon' in o.name:
            o.hide_render = True
    m = toon.toon('#E8A830', 'chan-ga')
    hong = []
    for s_ in (-1, 1):
        h = bpy.data.objects.new(f'{ga.name}-hong{s_}', None)
        bpy.context.scene.collection.objects.link(h)
        h.parent = ga
        h.location = (s_ * 0.06, 0.02, 0.16)
        toon.tru(f'{ga.name}-ong{s_}', 0.013, 0.16, (0, 0, -0.08), m, seg=6, parent=h)
        toon.hop(f'{ga.name}-ban{s_}', (0.05, 0.09, 0.014), (0, -0.02, -0.16), m, 0.004, parent=h)
        hong.append(h)
    cfg = cfg or {}
    p0 = ga.location.copy()
    d = Vector(cfg['di'][:2]) if cfg.get('di') else Vector((0.0, 0.0))
    t0, t1 = cfg.get('t', (0.3, n / fps - 0.3))
    S = ga.scale.x
    L, A = 0.16 * S, 34.0
    di = d.length > 0.05
    T = 4 * L * math.sin(math.radians(A)) / max(0.1, d.length / max(0.2, t1 - t0)) if di else 0.4
    T = min(0.6, max(0.16, T))
    huong = math.atan2(d.x, -d.y) if di else ga.rotation_euler.z
    dt = 1 / 240
    N = int((n / fps + 0.2) / dt) + 2
    q = [0.0] * N

    def ofs(t):
        k = _ramp(t, t0, t0 + 0.15) * (1 - _ramp(t, t1 - 0.15, t1)) if di else 0.0
        th = math.radians(A * k * math.sin(2 * math.pi * (t - t0) / T))
        return -L * math.sin(th), L * math.sin(th), math.cos(2 * math.pi * (t - t0) / T) > 0, k
    for i in range(1, N):
        a0, a1, dung, _ = ofs(i * dt)
        b0, b1, _, _ = ofs((i - 1) * dt)
        q[i] = q[i - 1] - ((a0 - b0) if dung else (a1 - b1))
    tt = (d.normalized() if di else Vector((0, 0)))
    pha = rng.uniform(0, 6.28)
    for f in khung(n):
        t = f / fps
        _, _, _, k = ofs(t)
        th = [math.radians(A * k * math.sin(2 * math.pi * (t - t0) / T)), 0.0]
        th[1] = -th[0]
        xy = p0.xy + tt * q[min(N - 1, max(0, round(t / dt)))]
        dung_cao = max(math.cos(th[0]), math.cos(th[1]))
        ga.location = (xy.x, xy.y, dao.do_cao(xy.x, xy.y) - L * (1 - dung_cao))
        mo = (1 - k) * max(0.0, math.sin(t * 5.0 + pha)) ** 4 * 0.35  # pecking dips while it stands
        ga.rotation_euler = (mo, 0, huong)
        ga.keyframe_insert('location', frame=f)
        ga.keyframe_insert('rotation_euler', frame=f)
        for h, a in zip(hong, th):
            h.rotation_euler = (a, 0, 0)
            h.keyframe_insert('rotation_euler', frame=f)
    return hong


# ------------------------------------------------------------------ the acting library (toon look)
def _khoa(t, tu, mat=None, dai=0.25):
    k = {'t': t, 'tu': tu, 'dai': dai}
    if mat:
        k['mat'] = mat
    return k


def dong_tac(ten, t=0.4, ket=None):
    """A named move as an acting spec (khoa, lap, di) starting at t seconds; `ket` = shot end (s), for moves that
    repeat until the cut. Static strong poses come from nhan_vat.TU_THE."""
    ket = ket or t + 4.0
    if ten == 'om-dau':
        return {'khoa': [_khoa(t, 'om-dau', 'shock', 0.22)],
                'lap': [{'khop': 'dau', 'truc': 2, 'bien': 12, 'chu_ky': 0.55, 't0': t + 0.3, 't1': ket}]}
    if ten == 'gio-hai-tay':
        return {'khoa': [_khoa(t, 'gio-hai-tay', 'laugh', 0.2)],
                'lap': [{'khop': 'vai.L', 'truc': 1, 'bien': 12, 'chu_ky': 0.45, 't0': t + 0.25, 't1': ket},
                        {'khop': 'vai.R', 'truc': 1, 'bien': -12, 'chu_ky': 0.45, 't0': t + 0.25, 't1': ket, 'pha': 0.4},
                        {'khop': '_ha', 'bien': -0.06, 'chu_ky': 0.45, 't0': t + 0.25, 't1': ket}]}
    if ten == 'chi-manh':
        return {'khoa': [_khoa(t, 'chi-manh', 'determined', 0.2)],
                'lap': [{'khop': 'khuyu.R', 'truc': 0, 'bien': 7, 'chu_ky': 0.6, 't0': t + 0.3, 't1': ket}]}
    if ten == 'khoanh-tay':
        return {'khoa': [_khoa(t, 'khoanh-tay', 'determined', 0.35)],
                'lap': [{'khop': 'dau', 'truc': 2, 'bien': 8, 'chu_ky': 1.6, 't0': t + 0.5, 't1': ket}]}
    if ten == 'chong-nanh':
        return {'khoa': [_khoa(t, 'chong-nanh', 'determined', 0.3)],
                'lap': [{'khop': 'lung', 'truc': 2, 'bien': 5, 'chu_ky': 2.0, 't0': t + 0.4, 't1': ket}]}
    if ten == 'ngoi-phich':
        return {'khoa': [_khoa(t, {'vai.L': (-120, -30, 0), 'vai.R': (-120, 30, 0), 'dui.L': (-30, 0, 0),
                                   'dui.R': (-30, 0, 0), 'goi.L': (50, 0, 0), 'goi.R': (50, 0, 0), '_ha': 0.15}, 'shock', 0.1),
                         _khoa(t + 0.14, 'ngoi-phich', None, 0.14)]}
    if ten == 'quy':
        return {'khoa': [_khoa(t, 'quy', 'tender', 0.5)],
                'lap': [{'khop': 'lung', 'truc': 0, 'bien': 3, 'chu_ky': 1.1, 't0': t + 0.6, 't1': ket}]}
    if ten == 'nga':
        return {'khoa': [_khoa(t, {'vai.L': (-150, -40, 0), 'vai.R': (-150, 40, 0), 'lung': (14, 0, 0), '_ha': 0.1},
                               'shock', 0.1), _khoa(t + 0.12, 'nga-ngua', None, 0.16)]}
    if ten == 'vay-tay':
        return {'khoa': [_khoa(t, 'vay', 'laugh', 0.2)],
                'lap': [{'khop': 'khuyu.R', 'truc': 1, 'bien': 26, 'chu_ky': 0.36, 't0': t + 0.2, 't1': ket}]}
    if ten == 'nhun-vai':
        return {'khoa': [_khoa(t, 'nhun-vai', 'tender', 0.25), _khoa(t + 1.1, 'dung', None, 0.4)]}
    if ten == 'om-nhau':
        return {'khoa': [_khoa(t, 'om-nhau', 'tender', 0.4)],
                'lap': [{'khop': 'lung', 'truc': 2, 'bien': 4, 'chu_ky': 1.4, 't0': t + 0.5, 't1': ket}]}
    if ten == 'dap-tay':
        return {'khoa': [_khoa(t, 'dap-tay', 'laugh', 0.18), _khoa(t + 0.5, 'gio-hai-tay', None, 0.2)]}
    if ten == 'chay-that':
        return {'di': [t, ket, None, 'chay']}
    raise KeyError(ten)


DONG_TAC = ('om-dau', 'gio-hai-tay', 'chi-manh', 'khoanh-tay', 'chong-nanh', 'ngoi-phich', 'quy', 'nga', 'vay-tay',
            'nhun-vai', 'om-nhau', 'dap-tay', 'chay-that')
# words of the scene note (ghi_chu) -> move; the first match in a clause wins
TU_KHOA = [(('ôm đầu', 'tuyệt vọng', 'hoảng hốt'), 'om-dau'), (('đập tay',), 'dap-tay'), (('ôm nhau',), 'om-nhau'),
           (('hò', 'hô', 'reo', 'ăn mừng', 'giơ tay'), 'gio-hai-tay'), (('khoanh tay',), 'khoanh-tay'),
           (('chống nạnh', 'vênh mặt'), 'chong-nanh'), (('ngồi bệt', 'ngồi phịch'), 'ngoi-phich'), (('quỳ',), 'quy'),
           (('trượt chân', 'văng', 'ngã'), 'nga'), (('vẫy',), 'vay-tay'), (('nhún vai', 'phẩy tay'), 'nhun-vai'),
           (('chạy',), 'chay-that'), (('chỉ',), 'chi-manh')]
TEN_GOI = [('chị trưởng', 'chi-truong'), ('chị thợ', 'chi-tho'), ('anh gym', 'anh-gym'), ('anh bếp', 'anh-bep'),
           ('bạn', 'ban'), ('cô', 'co-ay')]
# a pose of the scene table that maps straight to a stronger move when the note says nothing
TU_MANH = {'chi-tay': 'chi-manh', 'vay': 'vay-tay', 'chay': 'chay-that'}
CHON = {}  # character index -> move picked for the scene being built (set by chon_dien)


def chon_dien(s):
    """Pick a move for each named character of scene s from its note and its pose. A clause of the note that names a
    character ("anh gym khoanh tay") gives that character the move; a clause without a name goes to the character
    named last, else to the first one. A cheering clause also makes the crowd cheer (dao.DD_DIEN = 'mung')."""
    CHON.clear()
    ds = s.get('nv') or []
    ghi = (s.get('ghi_chu') or '').lower().replace(';', ',').replace(':', ',')
    ai = 0
    for cau in ghi.split(','):
        for goi, vai in TEN_GOI:
            if goi in cau:
                ai = next((i for i, c in enumerate(ds) if c['vai'] == vai), ai)
                break
        for tu, ten in TU_KHOA:
            if any(w in cau for w in tu):
                if ten == 'gio-hai-tay' and ('đảo' in cau or 'đám' in cau or 'hàng người' in cau):
                    dao.DD_DIEN = 'mung'
                if ds and ai not in CHON and ten != 'chay-that':
                    CHON[ai] = ten
                break
        if 'gà' in cau and any(w in cau for w in ('chạy', 'vọt', 'đi ngang', 'phóng')):
            CHON['ga'] = 'chay'  # the rooster dashes across the frame (ga_dien)
    for i, c in enumerate(ds):
        if i not in CHON and c.get('tu_the') in TU_MANH and TU_MANH[c['tu_the']] != 'chay-that':
            CHON[i] = TU_MANH[c['tu_the']]
    return dict(CHON)


def tu_the_tinh(ten):
    """The pose a still frame shows for a move: the last named pose of its spec."""
    sp = dong_tac(ten)
    tu = [k['tu'] for k in sp.get('khoa', []) if isinstance(k['tu'], str) and k['tu'] != 'dung']
    return tu[-1] if tu else None


def chon_spec(spec, ten):
    """Merge a picked move into a may-tay acting spec. No spec: the move alone (from 0.4 s). A hand-made spec keeps its
    timing and repeats: its first plain named pose (or, without one, a new key at 0.4 s) becomes the strong pose."""
    if not ten or ten == 'chay-that':
        return spec
    mv = dong_tac(ten)
    if not spec.get('khoa'):
        r = dict(spec)
        r['khoa'] = mv['khoa']
        r['lap'] = list(spec.get('lap', [])) + mv.get('lap', [])
        return r
    r = dict(spec)
    r['khoa'] = [dict(k) for k in spec['khoa']]
    for k in r['khoa']:
        if isinstance(k.get('tu'), str) and k['tu'] in ('ban-phao', 'vay', 'dung', 'cam-vat', 'chi-tay', 'cuoi', 'ngoc-len'):
            k['tu'] = mv['khoa'][0]['tu']
            k.setdefault('mat', mv['khoa'][0].get('mat'))
            return r
    r['khoa'] = sorted(r['khoa'] + [dict(mv['khoa'][0], t=0.4)], key=lambda k: k['t'])
    return r

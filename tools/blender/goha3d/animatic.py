"""Animatic for "Sinh tồn 365": one still per scene from the shot table animatic-canh.json (set, time of day, shot
size, camera move, named characters with pose and face, crowd, props, counter board). Every scene is rebuilt from an
empty file, so scenes never leak into each other.

  blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/animatic.py -- <animatic-canh.json> <out dir>
          [--canh 1-151 | --canh 1,7,13] [--res 50] [--samples 24] [--lop-phu] [--toa-do]
Writes <out>/c###.png and prints one RESULT line per scene, then RESULT-ALL with the total time.
Also writes <out>/c###.json: where the named characters' heads and hands, the props and the counter board land on the
frame (0..1 from the top-left), so the Remotion overlay layer (studio/src/lop-phu/) can pin icons and labels to them.
  --lop-phu  leave the text off the counter board and the graphic-scene cards (Remotion writes it, animated)
  --toa-do   write the .json only, skip the render (a few seconds for all 151 scenes)
  --chay     moving camera: render every frame of the scene into <out>/c###/####.png (30 fps) with the move from
             may-tay.json "chay" (else the scene's "may": day | keo-lui | lia | tinh); c###.json then holds the
             coordinates of every frame under "khung" (see may_chay.py for the moves); the named characters act
             (pose, face, blink, walk) from may-tay.json "nv"[i]["dien"] and the crowds sway (dien.py)
  --dai-max <s>  cap every scene's length (s), for short moving tests
  --khung <f>    with --chay: build the moving scene but render only frame f (look tests on the film's own frame)

GOHA_LOOK=toon renders the approved toon look (toon.py): the cast re-dressed in accent colours and patterns, painted
textures on the big surfaces, the set kit of each set with its in-world text from "chu_canh" (kho.py), three-layer
fire, a glow halo around the named characters, the acting library picked from the scene's note (dien.chon_dien), the
locked-foot gait, the rooster's legs, crowd blinks and motion blur in moving shots. A still also writes
<out>/c###.png.json (screen boxes of the named characters, for `so_khung.py sang-vai`). Without GOHA_LOOK the old look
renders exactly as before (A/B).

GOHA_LOOK=dam renders the dam test look (dam.py) on top of the toon set-up: real materials, a dark or neutral set with
the colour on the characters, real light sources with darkness round them, fog, AO, reflections, extra props.
"""
import json
import os
import math
import random
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

import chung  # noqa: E402
import chi_tiet as ct  # noqa: E402
import dao  # noqa: E402
import dien  # noqa: E402
import may_chay  # noqa: E402
import nhan_vat as nv  # noqa: E402
import toon  # noqa: E402
import kho  # noqa: E402
import bo_cuc  # noqa: E402
import cu_may  # noqa: E402
import dam  # noqa: E402

TOON = nv.TOON
CHAY = False  # --chay: the scene is a moving shot (set by main)
CAT_MAU = []  # --cat-mau: the benchmark's cut times (s), from tools/kiem/dem-cat-canh.py; toon moving shots cut there
# toon look: the sun and the sky are softer than for the old Principled look (the toon level saturates early)
TOON_NANG = {'ngay': 0.6, 'binh-minh': 0.7, 'hoang-hon': 0.7, 'dem': 1.0, 'bao': 0.8}

# set anchors: ground point, the direction the camera looks (deg, 0 = toward +Y), which island side is "home"
NEO = {
    'bai-nam': ((0.0, -6.0), 0, 'nam'), 'bai-nu': ((0.0, 276.0), 180, 'nu'), 'doi-cat': ((dao.DOI_X, 120.0), 0, 'nam'),
    'trai': ((-22.0, -30.0), 15, 'nam'), 'rung-dua': ((28.0, -34.0), 0, 'nam'), 'troi': ((0.0, -8.0), 0, 'nam'),
    'can-vat': ((6.0, -9.0), 0, 'nam'), 'eo-bien': ((0.0, -4.0), 0, 'nam'), 'do-hoa': ((0.0, -6.0), 0, 'nam'),
}
# shot size: camera distance, camera height above the aim, lens, f-stop, aim height (fraction of a person), spread
CO = {
    'CM': (0.95, 0.02, 55, 2.0, 0.86, 0.35), 'CC': (1.5, 0.05, 50, 2.0, 0.82, 0.45), 'TR': (2.6, 0.15, 40, 2.4, 0.7, 0.7),
    'T': (4.6, 0.5, 35, 3.2, 0.5, 1.0), 'X': (14.0, 3.0, 28, 6.0, 0.4, 2.6), 'TC': (46.0, 40.0, 26, None, 0.0, 7.0),
    'DH': (8.0, 0.0, 50, None, 0.0, 1.0),
}
VAI = {'ban': 'ban', 'co-ay': 'co-ay', 'anh-gym': 'anh-gym', 'anh-bep': 'anh-bep', 'chi-truong': 'chi-truong', 'chi-tho': 'chi-tho'}
MT = {}  # hand-placed cameras by scene number, loaded from may-tay.json
GHI = {}  # what the overlay layer needs from the scene just built: named characters, props
LOP_PHU = False  # --lop-phu: no text on boards, the overlay layer writes it
MOT_KHUNG = None  # --khung: render only this frame of a moving scene
DAM_TRAN = {'CM': 10, 'CC': 14, 'TR': 26, 'T': 60, 'X': 300, 'TC': 600, 'DH': 0}
PALM = [(-38, -18, 7.5, (0.08, 0.05)), (-30, -10, 6.5, (0.1, 0.12)), (18, -15, 8.0, (-0.1, 0.06)), (34, -24, 7.0, (-0.06, 0.1)),
        (-12, -28, 7.5, (0.05, -0.04)), (52, -12, 6.0, (0.12, 0.1)), (-58, -20, 7.0, (0.1, 0.0)), (8, -40, 8.0, (0.0, 0.08)),
        (24, -38, 7.0, (0.06, 0.0)), (36, -42, 7.5, (-0.08, 0.04)), (-24, -46, 6.5, (0.04, 0.06)), (70, -26, 6.8, (-0.1, 0.1)),
        (-6, 286, 7.0, (0.06, -0.1)), (22, 290, 7.5, (-0.08, -0.06)), (-30, 288, 6.5, (0.1, -0.08)), (44, 296, 7.0, (-0.06, -0.1)),
        (-52, 294, 7.5, (0.08, -0.04)), (60, 288, 6.0, (-0.1, -0.12)), (4, 300, 8.0, (0.0, -0.06)), (-14, 304, 7.0, (0.05, -0.05))]


def quay(v, deg):
    a = math.radians(deg)
    return Vector((v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)))


def dung_dat(xy):
    return Vector((xy[0], xy[1], dao.do_cao(xy[0], xy[1])))


def canh_dao(gio, gan, s, az=0.0):
    """Dress the world: palms near the camera, rocks, huts and fires for camp and night shots, the sandbar handrail.
    The hammock hangs to the left of the frame and across the view (seen end-on behind a person it read as arms)."""
    for i, (x, y, h, lean) in enumerate(PALM):
        if (Vector((x, y)) - Vector(gan)).length < 160:
            dao.dua_inst(tuple(dung_dat((x, y))), i % 3, 0, h / 7.4, lean)
    rng = random.Random(s['canh'])
    for i in range(10):
        p = Vector(gan) + Vector((rng.uniform(-14, 14), rng.uniform(-6, 12)))
        if dao.do_cao(p.x, p.y) > dao.BIEN_Z + 0.1 and (p - Vector(gan)).length > 2.5:
            dao.da(f'da{i}', tuple(dung_dat(p) - Vector((0, 0, 0.15))), rng.uniform(0.25, 0.7))
    if s['bo_canh'] == 'trai' or (gio == 'dem' and s['bo_canh'] in ('bai-nam', 'trai')):
        for i, (dx, dy, hg) in enumerate(((-6, 6, 10), (5, 8, -20), (-12, 12, 30), (12, 14, -5))):
            dao.leu(f'leu{i}', tuple(dung_dat((gan[0] + dx, gan[1] + dy))), hg)
        leu = [Vector(gan) + Vector((dx, dy)) for dx, dy, _ in ((-6, 6, 10), (5, 8, -20), (-12, 12, 30), (12, 14, -5))]
        for a_, b_ in (((-8.5, 7.0), (-5.8, 7.6)), ((-8.0, 2.6), (-5.4, 3.2)), ((7.6, 3.4), (10.2, 4.0))):
            va, vb = Vector(gan) + quay(a_, az), Vector(gan) + quay(b_, az)
            if all(min((t - q).length for q in (va, vb, (va + vb) / 2)) > 2.8 for t in leu):  # clear of the huts
                dao.vong('vong0', tuple(dung_dat(va)), tuple(dung_dat(vb)))
                break
    if gio == 'dem' and s['bo_canh'] in ('bai-nam', 'bai-nu', 'trai', 'eo-bien'):
        for i, (dx, dy) in enumerate(((3, 4), (-8, 10), (14, 18), (-20, 26), (30, 30))):
            dao.lua(f'luanen{i}', tuple(dung_dat((gan[0] + dx, gan[1] + dy))))
    if s['bo_canh'] == 'doi-cat' and (s['canh'] >= 115 or 'coc-tay-vin' in s['dao_cu']):
        dut = (114, 138) if 129 <= s['canh'] <= 141 else None
        dao.coc_tay_vin(0, 270, 6, dut)


def them_chi_tiet(s, gio, bo, neo, nha, az, tranh):
    """Set dressing by set type (chi_tiet.py): sky life, beach litter, camp life, things at sea."""
    seed = s['canh']
    if bo in ('bai-nam', 'bai-nu', 'trai', 'doi-cat', 'rung-dua', 'eo-bien', 'can-vat', 'troi'):
        ct.may_troi(gio, neo, NEO[bo][1], seed=seed)
        if gio in ('ngay', 'binh-minh', 'hoang-hon'):
            ct.chim(neo, NEO[bo][1], seed=seed)
    if bo in ('bai-nam', 'bai-nu', 'trai', 'rung-dua', 'can-vat'):
        n = 260 if bo == 'can-vat' else 170
        ct.rac_bai(neo, 10 if bo == 'can-vat' else 24, n, seed, tranh)
    if bo == 'doi-cat':
        ct.rac_bai(neo, 14, 60, seed, tranh)
    if bo == 'trai' and not TOON:
        ct.trai_them(neo, nha, gio, az, seed)
        ct.cot_khoi('khoitrai', (neo[0] - 6, neo[1] + 18, dao.do_cao(neo[0] - 6, neo[1] + 18)), 16)
    if bo in ('bai-nam', 'bai-nu'):
        # along the shore on both sides of the frame: torches, the side's flag, a wreck, buoys out at sea
        sang = gio in ('dem', 'hoang-hon', 'bao', 'binh-minh')
        hb = 1 if bo == 'bai-nam' else -1
        for i, dx in enumerate((-9.0, 8.5)):
            x, y = neo[0] + dx, neo[1] + hb * 2.5
            ct.duoc(f'duocbo{i}', (x, y, dao.do_cao(x, y)), sang)
        ct.bo_bien(neo, nha, gio, hb, seed)
        x, y = neo[0] - 14, neo[1] + hb * 1.0
        ct.co_phe('cobo', (x, y, dao.do_cao(x, y)), nha, math.radians(30))
        x, y = neo[0] + 17, neo[1] + hb * 4.0
        ct.thuyen_dam('xacthuyen', (x, y, dao.do_cao(x, y) - 0.2), math.radians(35 * hb))
        for i, (dx, dy) in enumerate(((-12, 30), (10, 48), (26, 22))):
            ct.phao_noi(f'phao{i}', (neo[0] + dx, neo[1] + hb * dy), ['#C8442A', '#E0A030', '#C8442A'][i])


def don_duong_ngam(cam_pos, aim, ban_kinh=1.6):
    """Remove scattered litter and plants that sit on the line of sight close to the lens (they block the subject)."""
    v = aim - cam_pos
    L = v.length
    for ob in list(bpy.context.scene.objects):
        if ob.instance_type != 'COLLECTION' or not ob.name.startswith('i-'):
            continue
        w = ob.location - cam_pos
        u = w.dot(v) / (L * L)
        if 0 < u < 0.85 and (w - v * u).length < ban_kinh + 0.4 * u * L * 0.1:
            bpy.data.objects.remove(ob)


CAM_DUOC = ('phao-do', 'day-thung', 'dua', 'can-nuoc', 'ba-lo', 'khan-tim', 'non-la', 'am-nhom', 'ca-kho', 'go', 'lich',
            'thuoc-do-luc', 'bat', 'dao', 'muoi')


def cam_tay(nguoi, s):
    """Hand-held props: when the first character holds something (a holding pose or a hands close-up), move the
    scene's first holdable prop into the right hand and the second into the left, scaled to fit a hand."""
    if not nguoi:
        return
    a0, c0 = nguoi[0]
    if c0.get('phan') != 'tay' and c0.get('tu_the') not in ('cam-vat', 'buoc-nut', 'om', 'ban-phao'):
        return
    goc = [ob for ob in bpy.context.scene.objects if ob.type == 'EMPTY' and 'co' in ob.keys()
           and any(ob.name.startswith(t) for t in CAM_DUOC)]
    for ob, ben in zip(goc, ('R', 'L')):
        tay = a0['j'][f'tay.{ben}']
        ob.parent = tay
        ob.location = (0, -0.02, -0.04)
        ob.rotation_euler = (0, 0, 0)
        s_ = min(1.0, 0.32 / max(ob['co'], 0.01))
        ob.scale = (s_, s_, s_)


def tien_canh(k, t, cam_pos, aim, az, d):
    """A hand-placed foreground layer between camera and subject: a palm frond, a grass tuft or a blurred shoulder.
    t: {"loai": "la-dua"|"co"|"vai", "t": fraction of the way to the subject, "ben": -1 left / 1 right}."""
    u = t.get('t', 0.25)
    ben = quay((t.get('ben', 1) * (cam_pos - aim).length * t.get('rong', 0.3), 0), az)
    p = cam_pos.lerp(aim, u) + Vector((ben.x, ben.y, 0))
    loai = t.get('loai', 'co')
    if loai == 'la-dua':
        f = dao.khoi(f'latc{k}', (2.2, 0.5, 0.04), (p.x, p.y, p.z + t.get('cao', 0.6)), dao.vl(dao.LA, 0.7, ten='latc'),
                     0.02, (0, math.radians(t.get('nghieng', 20)), math.radians(az + 90 * t.get('ben', 1))))
        b = f.modifiers.new('cong', 'SIMPLE_DEFORM')
        b.deform_method, b.angle, b.deform_axis = 'BEND', math.radians(-60), 'Y'
    elif loai == 'vai':
        a = nv.tao(f'vaitc{k}', tuple(dung_dat((p.x, p.y))), az + 180, look=nv.dam_dong_look(t.get('phe', 'nam'), 5 + k), lod=1)
        nv.tu_the(a, 'dung')
    else:
        dao.bui_co(f'cotc{k}', tuple(dung_dat((p.x, p.y))), t.get('to', 1.0))


def mua(cam, n=500):
    """Rain for storm shots: thin pale streaks around the camera."""
    rng = random.Random(3)
    m = dao.vl('#C8C4D8', 0.3, 0.6, 'mua')
    for i in range(n):
        p = cam.location + Vector((rng.uniform(-12, 12), rng.uniform(1, 30), rng.uniform(-3, 9)))
        o = dao.tru(f'mua{i}', 0.006, 0.7, tuple(p), m, rot=(math.radians(12), 0, 0), seg=4)
        o.visible_shadow = False


def mot_canh(s):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dao.reset()
    ct.reset()
    toon.reset()
    cu_may.reset()
    dao.DD_DIEN = None
    dien.CHOP_DD.clear()
    gio, bo = s['gio'], s['bo_canh']
    if TOON:
        toon.cau_hinh(**toon.TOON_GIO[gio])
        dien.chon_dien(s)
    co = s['co'].split('>')[0]
    neo, huong_may, nha = NEO[bo]
    d, h, lens, fstop, aim_f, spread = CO.get(co, CO['T'])
    if co == 'TC' and s['nv']:
        d, h, spread = 16.0, 13.0, 2.6  # a high angle that still reads the named characters
    rng = random.Random(s['canh'] * 31)
    o = MT.get(s['canh'], {})  # hand-placed camera for this scene (may-tay.json), overrides the automatic placement
    d, h, lens = o.get('d', d), o.get('h', h), o.get('lens', lens)
    fstop = o['fstop'] if 'fstop' in o else fstop
    GHI.clear()
    GHI.update(nv=[], vat=[])
    if bo == 'do-hoa':
        return do_hoa(s)
    dao.dia_hinh(gio)
    dao.troi(gio)
    P = dung_dat(neo)
    lech = o.get('az', rng.choice((-22, -12, 14, 24)))  # a 3/4 angle, never dead-on
    az = huong_may + lech
    GHI['neo'], GHI['az'] = neo, az
    # named characters, placed in the frame by position and depth, turned toward the camera
    nguoi = []
    nv_xy = []
    for i, c in enumerate(s['nv'][:4]):
        x = {'trai': -1, 'giua': 0, 'phai': 1}.get(c.get('vi_tri', 'giua'), 0) * spread * 0.9
        y = [0, 2.4, 6.0][min(2, c.get('xa', 0))] * spread
        ov = (o.get('nv') or [])[i] if i < len(o.get('nv') or []) else {}
        x, y = ov.get('dx', x), ov.get('dy', y)
        nv_xy.append((x, y))
        c = {**c, **{k: ov[k] for k in ('tu_the', 'bieu_cam') if k in ov}}
        if TOON and not CHAY and i in dien.CHON and c.get('tu_the') not in ('nam', 'ngu'):
            c['tu_the'] = dien.tu_the_tinh(dien.CHON[i]) or c.get('tu_the', 'dung')  # a still shows the strong pose
        xy = Vector(neo) + quay((x, y), az)
        look = nv.look_vai(VAI[c['vai']]) if c['vai'] in VAI else nv.dam_dong_look('nu' if c['vai'] == 'nu' else 'nam', 3 + i)
        quay_mat = ov.get('huong', rng.uniform(-18, 18))  # 0 = facing the camera, 180 = back to it
        a = nv.tao(f'nv{i}', tuple(dung_dat(xy)), az + quay_mat, look=look, bieu=c.get('bieu_cam', 'smile'))
        nv.tu_the(a, c.get('tu_the', 'dung'))
        nguoi.append((a, c))
    GHI['nv'] = nguoi
    if TOON:
        ghe_ngoi(nguoi)
    # props: in a prop close-up the first prop is the subject at the anchor, else they sit beside the people
    focus = None
    for i, ten in enumerate(s['dao_cu']):
        if ten == 'phao-do' and gio in ('dem', 'bao') and co in ('X', 'TC', 'T', 'TR'):
            dao.phao(f'phaobay{i}', tuple(P + Vector((6, 40, 34))), bay=True)
            continue
        if bo == 'can-vat' or (co in ('CC', 'CM') and not s['nv']):
            off = quay(((i - (len(s['dao_cu']) - 1) / 2) * 0.55, 0.15 * i), az)
        elif not s['nv']:  # a wide shot with no one in it: the props are the subject, grouped at the centre
            off = quay(((i - (len(s['dao_cu']) - 1) / 2) * 2.2, 1.5), az)
        else:
            off = quay((1.2 * spread + 0.4 * i, 0.8 + 0.3 * i), az)
        vat = dao.dao_cu(ten, tuple(dung_dat(Vector(neo) + off)), i, nha, math.radians(az + 20 * i))
        if vat is not None:
            GHI['vat'].append((ten, vat))
        if focus is None and vat is not None and not nguoi:
            focus = vat
    cam_tay(nguoi, s)
    if s.get('bang_dem') or bo == 'troi':
        dao.bang_dem('' if LOP_PHU else (s.get('bang_dem') or s.get('chu') or ''), (P.x + 0, P.y + 90, 42), 40)
    canh_dao(gio, neo, s, az)
    them_chi_tiet(s, gio, bo, neo, nha, az, [tuple(a['j']['root'].location) for a, _ in nguoi])
    # crowds: the home side behind the characters, the other side on the far island's shore
    dd = o.get('dd', {})
    for phe in ('nam', 'nu'):
        n = min(dd.get(phe, s['dam_dong'].get(phe, 0)), DAM_TRAN.get(co, 60) if phe not in dd else 900)
        if not n:
            continue
        if phe == nha or bo == 'doi-cat':
            sau = max(6, 3 * spread)
            tam = Vector(neo) + quay((0, sau * 0.6 + 1.5), az)
            rong = max(8, 6 * spread)
            if n > 100:  # "a beach packed with people": spread the crowd over the whole beach behind the anchor
                tam = Vector(neo) + quay((0, -10), az)
                rong, sau = 70, 26
        else:
            tam = Vector((0, 268 if phe == 'nu' else 2))
            rong, sau = 60, 8
        if f'{phe}_o' in dd:  # hand-placed crowd: [dx, dy, width, depth] in the anchor frame
            q = dd[f'{phe}_o']
            tam, rong, sau = Vector(neo) + quay((q[0], q[1]), az), q[2], q[3]
        elif TOON and (phe == nha or bo == 'doi-cat'):
            # composition rules: a clear space round the leads, the crowd back and thinning with depth (bo_cuc.py)
            bo_cuc.dam_dong(phe, n, neo, az, nv_xy, spread, tuple(P), s['canh'] + (0 if phe == 'nam' else 99), dong=n > 100)
            continue
        dao.dam_dong(phe, n, tuple(tam), rong, sau, tuple(P), seed=s['canh'] + (0 if phe == 'nam' else 99),
                     tranh=[tuple(a['j']['root'].location) for a, _ in nguoi])
    dao.an_mau_dam_dong()
    # camera
    if nguoi:
        bpy.context.view_layer.update()
        a0, c0 = nguoi[0]
        j = a0['j']
        dau = j['dau'].matrix_world.translation.copy() + Vector((0, 0, 0.1 * a0['R']))
        hong = j['hong'].matrix_world.translation.copy()
        goc = j['root'].matrix_world.translation.copy()
        if c0.get('phan') == 'chan':
            aim = goc + Vector((0, 0, 0.12))
        elif c0.get('phan') == 'tay':
            aim = (j['tay.R'].matrix_world.translation + j['tay.L'].matrix_world.translation) / 2
        else:
            aim = {'CM': dau, 'CC': dau.lerp(hong, 0.12), 'TR': dau.lerp(hong, 0.45), 'T': dau.lerp(goc, 0.5)}.get(
                co, goc + Vector((0, 0, 1.0)))
        if len(nguoi) > 1 and co in ('TR', 'T', 'X'):
            mid = sum((a['j']['root'].location for a, _ in nguoi), Vector()) / len(nguoi)
            aim = Vector((mid.x, mid.y, aim.z))
        if isinstance(o.get('aim'), str):
            aim = {'dau': dau, 'hong': hong, 'goc': goc + Vector((0, 0, 0.1)), 'nguc': dau.lerp(hong, 0.35),
                   'tay': (j['tay.R'].matrix_world.translation + j['tay.L'].matrix_world.translation) / 2}[o['aim']]
    elif focus is not None and (co in ('CC', 'CM') or bo == 'can-vat'):
        kich = focus['co'] if 'co' in focus.keys() else max(focus.dimensions)
        aim = focus.location.copy() + Vector((0, 0, 0.35 * kich))
        # frame the prop by its size; may-tay d, h, lens, fstop override (a low camera shows the people behind)
        d, h = o.get('d', max(1.1, 2.4 * kich)), o.get('h', 0.3 * kich + 0.2)
        lens, fstop = o.get('lens', 50), o.get('fstop', 1.8)
    else:
        aim = P + Vector((0, 0, 1.2))
    if isinstance(o.get('aim'), list):
        q = quay((o['aim'][0], o['aim'][1]), az)
        aim = P + Vector((q.x, q.y, o['aim'][2]))
    nhin_tay = None
    if 'cam' in o:
        cam_pos, aim = Vector(o['cam']), Vector(o['nhin'])
    elif bo == 'troi':
        cam_pos = P + Vector((0, -3, 1.6))
        aim = P + Vector(o.get('troi_nhin', (0, 90, 42)))  # lower it to keep people looking up in the bottom of the frame
        lens, fstop = o.get('lens', 35), None
    elif nguoi and nguoi[0][1].get('phan') == 'tay' and not any(k in o for k in ('d', 'h', 'aim')):
        # level with the head, turned 38 deg off the face: the hands work in front of the body, the face reads above
        a0 = nguoi[0][0]
        dau0 = a0['j']['dau'].matrix_world.translation.copy()
        h0 = a0['j']['root'].rotation_euler.z
        ben = o.get('ben_tay', -1 if nguoi[0][1].get('vi_tri') == 'phai' else 1)
        v = quay((math.sin(h0), -math.cos(h0)), 38 * ben)
        xa = (1.45 if co == 'CM' else 1.7) * a0['H'] / 1.72
        cam_pos = Vector((aim.x + v.x * xa, aim.y + v.y * xa, dau0.z - 0.05))
        nhin_tay = aim.lerp(dau0, 0.5)
        lens = 35 if co == 'CM' else 32
    elif co == 'TC' and (bo == 'eo-bien' or not nguoi):
        cam_pos = Vector((-430, 135, 300))  # high and side-on: both islands and the strait between them in one frame
        aim = Vector((0, 135, -20))
        lens, fstop = 24, None
    else:
        back = quay((0, -d), az)
        cam_pos = aim + Vector((back.x, back.y, h))
        cam_pos.z = max(cam_pos.z, dao.do_cao(cam_pos.x, cam_pos.y) + 0.25)
        if nguoi and nguoi[0][1].get('tu_the') in ('nam', 'ngu'):
            cam_pos.z += 0.9  # someone lying down: look down at them, not along the sand
    # rule of thirds: look a little beside the subject so it sits on the left (-1) or right (+1) third
    nhin = nhin_tay if nhin_tay is not None else aim.copy()
    if o.get('ba'):
        phai = Vector((*quay((1, 0), az), 0))
        nhin = nhin + phai * ((cam_pos - aim).length * (18 / lens) * 0.33 * o['ba'])
    cam = chung.may(tuple(cam_pos), tuple(nhin), lens, fstop, focus=tuple(aim))
    GHI['may'] = {'cam': cam, 'pos': cam_pos.copy(), 'nhin': nhin.copy(), 'aim': aim.copy()}
    don_duong_ngam(cam_pos, aim)
    if os.environ.get('GOHA_DEBUG'):
        bpy.context.view_layer.update()
        gan = sorted((round((ob.matrix_world.translation - cam_pos).length, 2), ob.name) for ob in bpy.context.scene.objects
                     if ob.type in ('MESH', 'EMPTY') and (ob.matrix_world.translation - cam_pos).length < 4.0)
        print('DEBUG cam', tuple(round(x, 2) for x in cam_pos), 'aim', tuple(round(x, 2) for x in aim), gan[:25])
    for k, t in enumerate(o.get('tien_canh', [])):
        tien_canh(k, t, cam_pos, aim, az, d)
    for k, bb in enumerate(o.get('bien', [])):
        q = Vector(neo) + quay((bb['dx'], bb['dy']), az)
        ct.bien_go(f'bientay{k}', tuple(dung_dat(q)), bb['chu'], math.radians(az))
    if o.get('vong_sang') and nguoi:
        g = nguoi[0][0]['j']['root'].location
        chung.den('SPOT', (g.x, g.y, g.z + 9), '#FFE6B0', 2600, 0.2, nhin=(g.x, g.y, g.z), spot=9)
    if fstop and co in ('CM', 'CC', 'TR', 'T', 'X') and bo not in ('troi',) and not o.get('tien_canh'):
        # soft foreground at a frame edge (grass tuft or a rock), the benchmark's near layer of blur
        side = rng.choice((-1, 1))
        t = 0.28
        o2 = quay((side * d * 0.32, 0), az)
        fg = cam_pos.lerp(aim, t) + Vector((o2.x, o2.y, 0))
        g = dung_dat((fg.x, fg.y))
        if g.z > dao.BIEN_Z:
            dao.bui_co('coTC', tuple(g), max(0.6, d * 0.12))
    if gio == 'bao':
        mua(cam)
    # a soft key that rides with the camera so faces never go flat-black (the benchmark always reads its faces)
    key = quay((-0.6, -1.0), az)
    GHI['key'] = chung.den('AREA', tuple(aim + Vector((key.x * 3, key.y * 3, 2.5))), '#FFE2C4' if gio != 'dem' else '#FFB070',
                           22 if gio != 'dem' else 30, 2.0, nhin=tuple(aim), bong=False)
    rim = quay((0.8, 1.2), az)
    # violet rim from behind: separates the warm characters from a warm background (the palette's accent colour)
    chung.den('SPOT', tuple(aim + Vector((rim.x * 3, rim.y * 3, 1.6))), '#A07CF0', 700 if gio != 'dem' else 450, 0.3, nhin=tuple(aim), spot=22, bong=False)
    chung.tat_bong_vat_sang()
    if TOON:
        dung_toon(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim)


def ghe_ngoi(nguoi):
    """A seated named character (pose 'ngoi') gets a sawn stump under the hips: a seat must hold them, not the air."""
    bpy.context.view_layer.update()
    for i, (a, c) in enumerate(nguoi):
        if c.get('tu_the') != 'ngoi':
            continue
        h = a['j']['hong'].matrix_world.translation
        z = dao.do_cao(h.x, h.y)
        cao = h.z - z - 0.06
        if cao > 0.12:  # a sawn stump: narrow, so the shins hang in front of it
            toon.tru(f'ghe{i}', 0.2, cao, (h.x, h.y, z + cao / 2), toon.hoa_van('van-go', '#8A6040', '#4A3020', co=5), seg=14)


def dung_toon(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim):
    """Toon look, once the camera stands: the set kit with the scene's text and the footprints (kho.py), shadows only
    for the fires near the lens, the softer sun and sky, every material converted to toon, and the named characters
    tagged for the brightness gate."""
    kho.dung(s, gio, bo, neo, az, nha, nguoi, cam_pos, aim)
    bong_lua_gan(cam_pos)
    sc = bpy.context.scene
    for ob in sc.objects:
        if ob.type == 'LIGHT' and ob.data.type == 'SUN':
            ob.data.energy *= TOON_NANG.get(gio, 1.0)
    if GHI.get('key') is not None:  # the camera's soft key carries the faces above the set (brightness gate +10)
        GHI['key'].data.energy *= 2.5
    w = sc.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == 'VALTORGB':
                for el in n.color_ramp.elements:
                    el.color = toon._lin4(el.color)
                n.color_ramp.elements[1].position = 0.22  # the violet top starts lower: the frame's sky is not all horizon
    den_mat(nguoi, cam_pos, gio)
    dem = {}
    for a, c in nguoi:
        k = c['vai']
        dem[k] = dem.get(k, 0) + 1
        ten = k if dem[k] == 1 else f'{k}{dem[k]}'
        for o in a['parts']:
            o['nv'] = ten
    toon.toon_tat_ca()


def den_mat(nguoi, cam_pos, gio):
    """A soft spot per named character from the camera side, aimed at the head: the benchmark always reads its faces,
    and a face must stand out from the set behind it (brightness gate: head at least +10 over the background)."""
    w0 = {'dem': 50, 'bao': 70}.get(gio, 220)
    for i, (a, c) in enumerate(nguoi):
        da = toon.hexrgb(a['look']['da'])
        w = w0 * min(2.5, max(1.0, 0.62 / max(0.05, 0.2126 * da[0] + 0.7152 * da[1] + 0.0722 * da[2])))  # darker skin, more light
        h = a['j']['dau'].matrix_world.translation.copy()
        v = Vector((cam_pos.x - h.x, cam_pos.y - h.y, 0))
        v = v.normalized() if v.length > 1e-3 else Vector((0, -1, 0))
        ben = Vector((v.y, -v.x, 0)) * 0.6
        p = h + v * 2.4 + ben + Vector((0, 0, 0.9))
        d = chung.den('SPOT', tuple(p), '#FFE8CC', w, 0.4, nhin=tuple(h - Vector((0, 0, 0.25))), spot=24, bong=False)
        d.name = f'den-mat{i}'
        d.data.spot_blend = 0.9


def bong_lua_gan(cam_pos, xa=14.0, toi_da=3):
    """Point lights (fires, torches, lanterns) cast shadows only near the lens (the three nearest within xa metres):
    far ones light the set without filling Eevee's shadow buffer."""
    lua = sorted((o for o in bpy.context.scene.objects if o.type == 'LIGHT' and o.data.type == 'POINT'),
                 key=lambda o: (o.location - cam_pos).length)
    for k, o in enumerate(lua):
        o.data.use_shadow = k < toi_da and (o.location - cam_pos).length < xa


def do_hoa(s):
    """A graphics scene: a dark board with the caption. The final cut redraws these in Remotion."""
    chung.bau_troi('#140D10', '#2A1A24', 0.5)
    dao.bang_dem('' if LOP_PHU else (s.get('chu') or ''), (0, 0, 0), 12)
    chung.may((0, -14, 0), (0, 0, 0), 50, None)
    chung.den('AREA', (0, -8, 6), '#EAD4BA', 300, 6, nhin=(0, 0, 0))


def chieu(sc, cam, p):
    """World point -> [x, y] on the frame (0..1 from the top-left) and depth in metres (negative = behind the camera)."""
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)]


def hop_man(sc, cam, ob):
    """Screen box [x0, y0, x1, y1] of an object and everything parented under it, clipped to the frame; None if off."""
    xs, ys = [], []
    for o in [ob, *ob.children_recursive]:
        if o.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        for c in o.bound_box:
            x, y, z = chieu(sc, cam, o.matrix_world @ Vector(c))
            if z > 0:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    b = [max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys))]
    return [round(v, 4) for v in b] if b[2] > b[0] and b[3] > b[1] else None


def xuat_toa_do(s, out, n_khung=0):
    """Write c###.json for the overlay layer. A moving shot (n_khung > 0) also gets one entry per frame under "khung"."""
    if n_khung:
        bpy.context.scene.frame_set(1)
    ra = toa_do_khung(s)
    if n_khung:
        sc = bpy.context.scene
        ra['khung'] = []
        for f in range(1, n_khung + 1):
            sc.frame_set(f)
            cu_may.dat(sc, f)
            GHI['mat'] = {v.a['ten']: v.mat(f)[0] for v in GHI.get('dien', [])}
            k = toa_do_khung(s)
            ra['khung'].append({key: k[key] for key in ('nv', 'vat', 'bang')})
        sc.frame_set(1)
        cu_may.dat(sc, 1)
        GHI.pop('mat', None)
    (out / f"c{s['canh']:03d}.json").write_text(json.dumps(ra, ensure_ascii=False), encoding='utf-8')


def toa_do_khung(s):
    """Where things land on the current frame: head centre, head top and screen radius, both hands and the feet of each
    named character; each prop's screen box; the counter board's box."""
    sc = bpy.context.scene
    cam = sc.camera
    bpy.context.view_layer.update()
    up = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    ra = {'canh': s['canh'], 'nv': [], 'vat': [], 'bang': None}
    for a, c in GHI.get('nv', []):
        j = a['j']
        tam = j['dau'].matrix_world.translation
        p0, p1 = chieu(sc, cam, tam), chieu(sc, cam, tam + up * a['R'] * 1.06)
        ra['nv'].append({'vai': c['vai'], 'bieu_cam': c.get('bieu_cam'), 'mat': GHI.get('mat', {}).get(a['ten']), 'tu_the': c.get('tu_the'), 'dau': p0,
                         'dinh': p1, 'r': round(abs(p0[1] - p1[1]), 4),
                         'tay_p': chieu(sc, cam, j['tay.R'].matrix_world.translation),
                         'tay_t': chieu(sc, cam, j['tay.L'].matrix_world.translation),
                         'chan': chieu(sc, cam, j['root'].matrix_world.translation)})
    for ten, vat in GHI.get('vat', []):
        h = hop_man(sc, cam, vat)
        if h:
            ra['vat'].append({'ten': ten, 'hop': h})
    # props built as loose parts with no root to return (campfire, a flare in the sky): measure them by name
    for i, ten in enumerate(s.get('dao_cu', [])):
        tien_to = {'lua': f'lua{i}-', 'phao-do': f'phaobay{i}'}.get(ten)
        if not tien_to or any(v['ten'] == ten for v in ra['vat']):
            continue
        hops = [h for h in (hop_man(sc, cam, o) for o in sc.objects if o.name.startswith(tien_to) and o.parent is None) if h]
        if hops:
            ra['vat'].append({'ten': ten, 'hop': [min(h[0] for h in hops), min(h[1] for h in hops),
                                                  max(h[2] for h in hops), max(h[3] for h in hops)]})
    b = bpy.data.objects.get('bang')
    if b is not None:
        ra['bang'] = hop_man(sc, cam, b)
    return ra


def chu_the(s, ds):
    """The point a slow camera move is sized by: the first named character's chest, else the prop in focus, else the
    acting person (or crowd member) nearest the camera in front of it, else the look-at point (at most 15 m away)."""
    m = GHI['may']
    pos, aim = m['pos'], m['aim']
    bpy.context.scene.frame_set(1)  # the background people were just built and keyed: evaluate them before reading
    bpy.context.view_layer.update()
    if GHI.get('nv'):
        j = GHI['nv'][0][0]['j']
        return j['dau'].matrix_world.translation.lerp(j['hong'].matrix_world.translation, 0.35)
    if s['bo_canh'] == 'can-vat' or s['co'].split('>')[0] in ('CC', 'CM'):
        return aim.copy()
    tr = (m['nhin'] - pos).normalized()
    ung = [v.j['root'].matrix_world.translation + Vector((0, 0, 1.0)) for v in ds]
    ung += [o.location + Vector((0, 0, 1.0)) for o in bpy.context.scene.objects
            if o.name.startswith('dd-') and o.instance_type == 'COLLECTION']
    ung = [q for q in ung if (q - pos).dot(tr) > 0.5]
    if ung:
        return min(ung, key=lambda q: (q - pos).length)
    return pos + (aim - pos).normalized() * min(15.0, (aim - pos).length)


def may_chay_canh(s, fps, ds=(), n_may=None):
    """Animate the camera of the scene just built (after the acting, which sizes a 'tinh' move). Returns the frame
    count. n_may: key the move over frames 1..n_may only (the first set-up of a scene cut into several, cu_may.py)."""
    m = GHI.get('may')
    n = max(1, round(s['dai'] * fps))
    n_m = n_may or n
    if not m:
        return n
    cfg = dict(MT.get(s['canh'], {}).get('chay', {}))
    kieu = cfg.pop('kieu', s['may'] if s['may'] in may_chay.MAC_DINH else 'tinh')
    chu = chu_the(s, ds)
    GHI['chu'] = chu
    if kieu == 'tinh':
        co = s['co'].split('>')[0]
        tay = bool(s['nv']) and s['nv'][0].get('phan') == 'tay'  # hands: orbit them, a push would tip the face out
        loai = ('troi' if s['bo_canh'] == 'troi' else 'vong' if tay
                else 'day' if co in ('CM', 'CC') or (co == 'TR' and len(s['nv']) < 2)
                else 'vong' if len(s['nv']) >= 2 and co in ('TR', 'T', 'X') else 'troi')
        kieu, cfg = may_chay.tinh_thanh(cfg, m['pos'], m['aim'], (chu - m['pos']).length, n_m / fps, loai)
        cfg.setdefault('huong', 1 if s['canh'] % 2 else -1)
    GHI['kieu_may'] = kieu
    den = None
    if kieu == 'lia-sang':
        k = int(str(cfg.pop('den', 'nv1'))[2:])
        nv_ = GHI.get('nv', [])
        if k < len(nv_):
            den = nv_[k][0]['j']['dau'].matrix_world.translation.copy()
    may_chay.chay(m['cam'], m['pos'], m['nhin'], m['aim'], n_m, kieu, cfg, den, fps)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, n
    return n


def dien_canh(s, n, fps):
    """Key the acting of the scene just built (named characters and crowds). Returns the Vai list."""
    o = MT.get(s['canh'], {})
    ds = dien.dung_vai(GHI.get('nv', []), o, n, fps, s['canh'])
    dien.vat_bay(GHI.get('vat', []), o.get('vat_dien', {}), n)
    if o.get('roi'):
        ds += dien.roi_nguoi(o['roi'], GHI.get('vat', []), n, fps, s['canh'])
    if o.get('nen_di'):
        ds += dien.nguoi_nen(o['nen_di'], GHI['neo'], GHI['az'], n, fps, s['canh'])
    kieu = o.get('dd_dien', 'bao' if s['gio'] == 'bao' else 'dung')
    dien.song_dam_dong(kieu, s['canh'])
    if TOON:
        for ten, vat in GHI.get('vat', []):
            if ten == 'ga':
                cfg = o.get('vat_dien', {}).get('ga')
                if cfg is None and dien.CHON.get('ga') == 'chay':
                    # the note says it runs: ahead of the first walker on their way (the rooster leads the chase),
                    # else across the frame in front of the first character
                    di = next((v for v in ds if v.di), None)
                    if di is not None:
                        h = di.huong
                        fw = Vector((math.sin(h), -math.cos(h), 0))
                        g = di.goc + fw * 1.1
                        vat.location = (g.x, g.y, dao.do_cao(g.x, g.y))
                        q = fw * 5.0
                    else:
                        if GHI.get('nv'):
                            g = GHI['nv'][0][0]['j']['root'].location + Vector((*quay((-1.6, -0.8), GHI['az']), 0))
                            vat.location = (g.x, g.y, dao.do_cao(g.x, g.y))
                        q = quay((3.5, 0.3), GHI['az'])
                    cfg = {'di': [q.x, q.y], 't': [0.15, n / fps - 0.2]}
                dien.ga_dien(vat, n, fps, cfg, s['canh'])
        dien.chop_dam_dong(n, fps, s['canh'])
    GHI['dien'] = ds
    return ds


def do_may(s, n):
    """How much the camera's move shows, printed as MAY-CHAY before any render: metres travelled, degrees the view
    turned, and on the frame (fraction of the width) how far the subject and a point 60 m beyond it slide, plus the
    subject's change of size. A move reads when one of those passes 3 %."""
    sc = bpy.context.scene
    cam = sc.camera
    chu = GHI.get('chu')
    if chu is None:
        return None
    ra, xa = [], None
    for f in (1, n):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        p = cam.matrix_world.translation.copy()
        tr = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        if xa is None:  # fixed in the world from the first frame
            xa = chu + (chu - p).normalized() * 60
        ra.append((p, tr, chieu(sc, cam, chu), chieu(sc, cam, xa)))
    sc.frame_set(1)
    (p0, t0, c0, x0), (p1, t1, c1, x1) = ra
    goc = math.degrees(t0.angle(t1)) if t0.length and t1.length else 0.0
    dich = ((c1[0] - c0[0]) ** 2 + (c1[1] - c0[1]) ** 2) ** 0.5
    nen = ((x1[0] - x0[0]) ** 2 + (x1[1] - x0[1]) ** 2) ** 0.5
    zoom = (c0[2] / c1[2] - 1) if c1[2] > 0 else 0.0
    kq = {'canh': s['canh'], 'kieu': GHI.get('kieu_may'), 'met': round((p1 - p0).length, 2), 'goc': round(goc, 1),
          'chu_m': round((chu - p0).length, 1), 'dich': round(dich, 3), 'nen': round(nen, 3), 'zoom': round(zoom, 3)}
    kq['thay'] = max(dich, nen, abs(zoom)) >= 0.03
    print('MAY-CHAY ' + json.dumps(kq, ensure_ascii=False), flush=True)
    return kq


VIEN = {'dem': ('#D4C2FF', 260), 'bao': ('#CCC6DE', 170)}  # rim colour and spot power by time of day


def vien_sang(s, ds):
    """Night and storm: people must read against a dark set. The moon goes low behind the subject (its disc in the
    upper frame when there is no counter board) and motivates a rim spot behind every acting person and the eight crowd
    members nearest the camera; rims follow walkers (Copy Location). At night a warm firelight key from the camera side
    lights the people rather than the empty sand at the look-at point. Returns the number of rims."""
    gio = s['gio']
    if gio not in VIEN or not GHI.get('may'):
        return 0
    sc = bpy.context.scene
    cam = sc.camera
    sc.frame_set(1)
    bpy.context.view_layer.update()
    pos = cam.matrix_world.translation.copy()
    tr = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    ung = [(v.j['root'], v.j['root'].matrix_world.translation.copy(), v.a['H'], bool(v.di)) for v in ds]
    dd = sorted((o for o in sc.objects if o.name.startswith('dd-') and o.instance_type == 'COLLECTION'),
                key=lambda o: (o.location - pos).length)
    ung += [(None, o.location.copy(), 1.7, False) for o in dd if (o.location - pos).dot(tr) > 0][:8]

    def trong_khung(q):
        c = chieu(sc, cam, q + Vector((0, 0, 1)))
        return c[2] > 0 and -0.15 <= c[0] <= 1.15

    ung = sorted((u for u in ung if trong_khung(u[1])), key=lambda u: (u[1] - pos).length)[:18]
    mau, w = VIEN[gio]
    for i, (goc, q, H, di) in enumerate(ung):
        f = Vector((q.x - pos.x, q.y - pos.y, 0)).normalized()
        k = H / 1.7
        lech = Vector((0, 0, 2.1 * k)) + f * (1.5 * k)
        den = chung.den('SPOT', tuple(q + lech), mau, w * k, 0.25, nhin=tuple(q + Vector((0, 0, 0.7 * H))), spot=32,
                        bong=False)
        den.name = f'vien{i}'
        den.data.volume_factor = 0.0  # in the night mist a beam toward the lens would glow like a lamp
        if di:  # a walker: the rim walks with them
            c = den.constraints.new('COPY_LOCATION')
            c.target, c.use_offset = goc, True
            den.location = lech
    if gio == 'dem':
        # the moon low behind the subject, a little to one side: its light backs the scene, its disc sits in the sky
        fh = Vector((tr.x, tr.y, 0)).normalized()
        nua_d = math.atan(18 / cam.data.lens)
        nua_c = math.atan(10.125 / cam.data.lens)
        doc = math.asin(max(-1.0, min(1.0, tr.z))) + 0.62 * nua_c
        ben = 1 if s['canh'] % 2 else -1
        ngang = quay((fh.x, fh.y), math.degrees(0.55 * nua_d) * ben)
        doc = max(doc, math.radians(6))
        hg = Vector((ngang.x * math.cos(doc), ngang.y * math.cos(doc), math.sin(doc)))
        # the moon's own light stays where it was (it fills the faces from the camera side); a second, dimmer moonlight
        # from the disc backs the scene and edges every shape
        nguoc = chung.den('SUN', tuple(pos + hg * 50), '#B8A4F0', 0.4, 1.5, nhin=tuple(pos), bong=False)
        nguoc.data.specular_factor = 0.03  # low behind the subject its glint on the sea would bloom into a blob
        nguoc.data.volume_factor = 0.0
        dia = bpy.data.objects.get('mat-troi')
        if dia is not None and not (s.get('bang_dem') or s['bo_canh'] == 'troi'):
            dia.location = pos + hg * 900
        if ung and not GHI.get('nv'):
            # no named character to carry the camera's key: a bamboo torch planted beside the group lights them warm
            tam = sum((u[1] for u in ung[:6]), Vector()) / len(ung[:6])
            if GHI.get('key') is not None:  # the camera's key lit the empty sand at the look-at point: move it onto them
                GHI['key'].location += Vector((tam.x, tam.y, tam.z + 1.0)) - GHI['may']['aim']
            ve = Vector((pos.x - tam.x, pos.y - tam.y, 0)).normalized()
            ngang = ve.cross(Vector((0, 0, 1))) * (1 if s['canh'] % 2 else -1)
            rong = max((u[1] - tam).length for u in ung[:6])
            q = tam + ve * 0.8 + ngang * (rong + 1.1)
            if dao.do_cao(q.x, q.y) > dao.BIEN_Z + 0.1:  # never a torch standing in the sea
                truoc = set(sc.objects)
                ct.duoc('duocdem', (q.x, q.y, dao.do_cao(q.x, q.y)), True)
                for o in set(sc.objects) - truoc:
                    if o.type == 'LIGHT':
                        o.data.energy *= 2.2
    return len(ung)


def chinh_den(s):
    """Per-scene light trims from may-tay.json, applied once the set and the night lights are built: lua_sang scales
    every campfire and torch light (a face next to the fire burns out), phoi offsets the exposure in stops. In daylight
    the helicopter's searchlight is switched off: it only painted a white ellipse on the sea."""
    o = MT.get(s['canh'], {})
    sc = bpy.context.scene
    if 'lua_sang' in o:
        for ob in sc.objects:
            if ob.type == 'LIGHT' and '-den' in ob.name:
                ob.data.energy *= o['lua_sang']
    if 'phoi' in o:
        sc.view_settings.exposure += o['phoi']
    if s['gio'] not in ('dem', 'bao'):
        for ten, vat in GHI.get('vat', []):
            if ten == 'truc-thang':
                for ch in vat.children_recursive:
                    if ch.type == 'LIGHT':
                        ch.hide_render = True


def _bo_bien(sc):
    """World points along both islands' waterline (the foam rings), four between each pair of ring vertices."""
    ra = []
    for ten in ('bot-nam', 'bot-nu'):
        ob = sc.objects.get(ten)
        if ob is None:
            continue
        vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ra += [a.lerp(b, k / 4) for k in range(4)]
    return ra


def _bi_che(p0, p1):
    """True when the island ground rises over the straight line from the camera p0 to the point p1 (sampled)."""
    for k in range(1, 12):
        q = p0.lerp(p1, k / 12)
        if (p1 - q).length < 1.5:
            break
        if dao.do_cao(q.x, q.y) > q.z + 0.05:
            return True
    return False


def xuat_hieu(s, ds, out, n):
    """Where the overlay layer's particle effects start, per frame, written as c###-hieu.json next to c###.json:
      lua  every campfire and torch on the frame: [x, y, depth m, flame height (fraction of the frame height)]
      bo   up to 10 visible waterline points within 70 m: [x, y, depth m, index of the point along the shore]
      chan every acting person's feet: [x, y, depth m, ground speed m/s, vertical speed m/s, body height on the frame,
           index of the person in the acting list]
      tt   the helicopter: [x, y of the ground under it, depth m, height above the ground m]
    Screen x, y run 0..1 from the top-left like c###.json. Only points in front of the camera and near the frame."""
    sc = bpy.context.scene
    cam = sc.camera
    fps = sc.render.fps
    lua = [o for o in sc.objects if o.type == 'MESH' and o.name.split('.')[0].endswith(('-loi', '-lua0'))]
    bo = _bo_bien(sc)
    tt = [v for t, v in GHI.get('vat', []) if t == 'truc-thang']
    truoc = {}
    ra = []

    def tren(c, le=0.1):
        return c[2] > 0.3 and -le <= c[0] <= 1 + le and -le <= c[1] <= 1 + le

    for f in range(1, n + 1):
        sc.frame_set(f)
        cu_may.dat(sc, f)
        cam = sc.camera
        pos = cam.matrix_world.translation.copy()
        k = {'lua': [], 'bo': [], 'chan': [], 'tt': []}
        for o in lua:
            q = o.matrix_world.translation
            c = chieu(sc, cam, q)
            if tren(c):
                h = abs(chieu(sc, cam, q + Vector((0, 0, 0.6)))[1] - c[1])
                k['lua'].append([c[0], c[1], c[2], round(h, 4)])
        thay = [(i, q, chieu(sc, cam, q)) for i, q in enumerate(bo)]
        thay = [t for t in thay if tren(t[2], 0.02) and t[2][2] < 70]
        for i, q, c in [thay[j * len(thay) // 10] for j in range(min(10, len(thay)))]:  # spread over the whole shore
            if not _bi_che(pos, q):
                k['bo'].append([*c, i])  # i: the point's index on the shore, stable from frame to frame
        for i, v in enumerate(ds):
            q = v.j['root'].matrix_world.translation.copy()
            c = chieu(sc, cam, q)
            p0 = truoc.get(v.a['ten'])
            truoc[v.a['ten']] = q
            if not tren(c):
                continue
            vt = ((q - p0) * fps) if p0 is not None else Vector()
            cao = abs(chieu(sc, cam, v.j['dau'].matrix_world.translation)[1] - c[1])
            k['chan'].append([c[0], c[1], c[2], round(vt.xy.length, 2), round(vt.z, 2), round(cao, 4), i])
        for v in tt:
            q = v.matrix_world.translation
            g = Vector((q.x, q.y, max(dao.do_cao(q.x, q.y), dao.BIEN_Z)))
            c = chieu(sc, cam, g)
            if tren(c, 0.3):
                k['tt'].append([c[0], c[1], c[2], round(q.z - g.z, 2)])
        ra.append(k)
    sc.frame_set(1)
    (out / f"c{s['canh']:03d}-hieu.json").write_text(json.dumps({'canh': s['canh'], 'khung': ra}), encoding='utf-8')


def tren_hinh(s, ds, n):
    """How each acting person reads on screen, printed as TREN-HINH before any render: share of sampled frames with the
    head inside the frame, and the median height feet-to-head in pixels at the render size. The acting gate reads the
    pose dump only, so an actor walking off-screen would still pass it; this line catches that."""
    sc = bpy.context.scene
    cam = sc.camera
    H = sc.render.resolution_y * sc.render.resolution_percentage / 100
    mau = sorted(set(range(1, n + 1, 6)) | {n})
    vao, cao = [0] * len(ds), [[] for _ in ds]
    for f in mau:
        sc.frame_set(f)
        cu_may.dat(sc, f)
        cam = sc.camera
        for i, v in enumerate(ds):
            x, y, z = chieu(sc, cam, v.j['dau'].matrix_world.translation)
            if z > 0 and 0 <= x <= 1 and 0 <= y <= 1:
                vao[i] += 1
            y0 = chieu(sc, cam, v.j['root'].matrix_world.translation)[1]
            cao[i].append(abs(y0 - y) * H)
    sc.frame_set(1)
    ra = [[v.a['ten'], round(vao[i] / len(mau), 2), round(sorted(cao[i])[len(cao[i]) // 2])] for i, v in enumerate(ds)]
    print('TREN-HINH ' + json.dumps({'canh': s['canh'], 'vai': ra}, ensure_ascii=False), flush=True)


def kiem_chan(s, out, n):
    """Foot-slide check of a moving shot, no render (c###-chan.json): for each walker (named, background walkers, the
    rooster) both feet are tracked on every frame; while it walks (the faster foot moves more than 5 mm/frame) the
    slower foot is the standing one and should be still. Median and 90th percentile of its speed (mm/frame), against
    the body's own speed."""
    sc = bpy.context.scene
    cap = {}
    for o in sc.objects:
        if '.cochan.' in o.name:
            cap.setdefault(o.name.split('.cochan.')[0], []).append(o)
        elif '-ban' in o.name and o.name.split('-ban')[0].startswith('ga'):
            cap.setdefault(o.name.split('-ban')[0], []).append(o)
    cap = {k: v for k, v in cap.items() if len(v) == 2}
    vt = {k: [[], []] for k in cap}
    for f in range(1, n + 1):
        sc.frame_set(f)
        for k, (a, b) in cap.items():
            vt[k][0].append(a.matrix_world.translation.xy.copy())
            vt[k][1].append(b.matrix_world.translation.xy.copy())
    sc.frame_set(1)
    kq = {}
    for k, (pa, pb) in vt.items():
        va = [1000 * (q - p).length for p, q in zip(pa, pa[1:])]
        vb = [1000 * (q - p).length for p, q in zip(pb, pb[1:])]
        st, than = [], []
        for x, y in zip(va, vb):
            if max(x, y) > 5:
                st.append(min(x, y))
                than.append((x + y) / 2)
        if not st:
            continue
        st.sort()
        than.sort()
        kq[k] = {'so_khung_di': len(st), 'chan_tru_trung_vi_mm': round(st[len(st) // 2], 1),
                 'chan_tru_p90_mm': round(st[int(len(st) * 0.9)], 1), 'toc_do_than_trung_vi_mm': round(than[len(than) // 2], 1)}
    (out / f"c{s['canh']:03d}-chan.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')
    print('CHAN ' + json.dumps({'canh': s['canh'], **kq}, ensure_ascii=False), flush=True)


def png_nguyen(p):
    """True when p is a whole PNG file: the signature at the start and the IEND chunk at the end (a render cut off
    half-way leaves a short or truncated file)."""
    try:
        if p.stat().st_size < 1000:
            return False
        with open(p, 'rb') as f:
            dau = f.read(8)
            f.seek(-12, 2)
            cuoi = f.read(12)
        return dau == bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A)) and cuoi[4:8] == b'IEND'
    except OSError:
        return False


def render_khung(ds, out, n):
    """Render frames 1..n one by one so each frame gets its faces (an image swap cannot be keyframed). A frame already
    on disk as a whole PNG is kept (a render that stopped can be run again). Toon look: the first frame of every
    set-up also writes the screen boxes of the named characters (####.png.json, for so_khung.py sang-vai)."""
    sc = bpy.context.scene
    out.mkdir(parents=True, exist_ok=True)
    dau_shot = {f0 for f0, _ in cu_may.CAT} | {1}
    cay = getattr(sc, 'compositing_node_group', None) or getattr(sc, 'node_tree', None)
    halo = cay.nodes.get('halo-manh') if cay else None
    halo0 = halo.inputs[1].default_value if halo else None
    for f in range(1, n + 1):
        if MOT_KHUNG and f != MOT_KHUNG:
            continue
        p = out / f'{f:04d}.png'
        if png_nguyen(p) and (not TOON or f not in dau_shot or Path(str(p) + '.json').exists()):
            continue
        sc.frame_set(f)
        cu_may.dat(sc, f)
        dien.dat_mat(ds, f)
        if halo:
            halo.inputs[1].default_value = 0.0 if f in cu_may.QUET else halo0
        sc.render.filepath = str(p)
        if TOON and f in dau_shot:
            bpy.context.view_layer.update()
            toon.khung_vai(sc, p)
        bpy.ops.render.render(write_still=True)


def bam_nguoi_di(s, ds, n_m, theo=0.9):
    """Toon look: a close or medium first set-up on a walking lead travels with them (the keyed move plus 90 % of the
    lead's own ground travel since frame 1), so feet or a face walking through the shot are not left behind."""
    co = s['co'].split('>')[0]
    m = GHI.get('may')
    if not m or not ds or not getattr(ds[0], 'di', None) or ds[0].vai != 'chinh' or co not in ('CM', 'CC', 'TR'):
        return
    sc = bpy.context.scene
    cam, goc = m['cam'], ds[0].j['root']
    sc.frame_set(1)
    g0 = goc.matrix_world.translation.copy()
    for f in range(0, n_m + 2):
        sc.frame_set(f)
        d = goc.matrix_world.translation - g0
        cam.location = cam.location + Vector((d.x, d.y, 0)) * theo
        cam.keyframe_insert('location', frame=f)
    sc.frame_set(1)


def da_xong(s, out, fps=30):
    """A moving shot already complete on disk: its coordinates, its effect points and every frame a whole PNG."""
    k = f"c{s['canh']:03d}"
    n = max(1, round(s['dai'] * fps))
    d = out / k
    return ((out / f'{k}.json').exists() and (out / f'{k}-hieu.json').exists() and (out / f'{k}-tu-the.json').exists()
            and all(png_nguyen(d / f'{f:04d}.png') for f in range(1, n + 1)))


VAT_KE = ('kho-bang', 'kho-sap', 'kho-gia', 'kho-vach', 'kho-vat', 'kho-the')  # not the backdrop's houses


def bo_cuc_khung(n):
    """Composition rules on the frame (bo_cuc.don), sampled at the start, middle and end of every set-up: the leads
    keep clear of the crowd, the storytelling props (the scene's own and the set kit's boards, stalls, tags, houses)
    are never more than 15 % hidden by it (the backdrop's houses and boats may be)."""
    sc = bpy.context.scene
    W, H = sc.render.resolution_x, sc.render.resolution_y
    khung = []
    for f0, f1, _ in cu_may.SHOT:
        for f in sorted({f0, (f0 + f1) // 2, f1}):
            khung.append((f, cu_may.cam_tai(f)))

    def nguoi_fn(cam):
        ra = []
        for a, _ in GHI.get('nv', []):
            j = a['j']
            d = chieu(sc, cam, j['dau'].matrix_world.translation + Vector((0, 0, 0.12 * a['H'])))
            g = chieu(sc, cam, j['root'].matrix_world.translation)
            if d[2] <= 0 or g[2] <= 0:
                continue
            w = abs(g[1] - d[1]) * 0.28 * H / W
            x = (d[0] + g[0]) / 2
            ra.append(([x - w, d[1], x + w, g[1]], d[2]))
        return ra

    goc = [v for _, v in GHI.get('vat', [])] + [o for o in sc.objects if o.parent is None and o.name.startswith(VAT_KE)]

    def vat_fn(cam):
        ra = []
        for o in goc:
            try:
                h = hop_man(sc, cam, o)
            except ReferenceError:
                continue
            z = chieu(sc, cam, o.matrix_world.translation)[2]
            if h and z > 0:
                ra.append((h, z))
        return ra

    bo, tong = bo_cuc.don(khung, nguoi_fn, vat_fn)
    print('BO-CUC ' + json.dumps({'bo': bo, 'dam_dong': tong}), flush=True)
    sc.frame_set(1)
    cu_may.dat(sc, 1)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    if len(argv) < 2:
        raise SystemExit(__doc__)
    bang = json.loads(Path(argv[0]).read_text(encoding='utf-8'))
    out = Path(argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    res = int(argv[argv.index('--res') + 1]) if '--res' in argv else 50
    samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else 24
    global LOP_PHU
    LOP_PHU = '--lop-phu' in argv
    chi_toa_do = '--toa-do' in argv
    chay = '--chay' in argv
    global CHAY
    CHAY = chay
    dai_max = float(argv[argv.index('--dai-max') + 1]) if '--dai-max' in argv else None
    global MOT_KHUNG
    MOT_KHUNG = int(argv[argv.index('--khung') + 1]) if '--khung' in argv else None
    chon = None
    if '--canh' in argv:
        v = argv[argv.index('--canh') + 1]
        if '-' in v:
            a, b = (int(x) for x in v.split('-'))
            chon = set(range(a, b + 1))
        else:
            chon = {int(x) for x in v.split(',')}
    if '--cat-mau' in argv:
        CAT_MAU[:] = json.loads(Path(argv[argv.index('--cat-mau') + 1]).read_text(encoding='utf-8'))['giay_cat']
    mt = Path(argv[argv.index('--may-tay') + 1]) if '--may-tay' in argv else Path(argv[0]).with_name('may-tay.json')
    if mt.exists():
        MT.update({int(k): v for k, v in json.loads(mt.read_text(encoding='utf-8')).items() if not k.startswith('_')})
    t0 = time.time()
    loi = []
    for s in bang:
        if chon and s['canh'] not in chon:
            continue
        t = time.time()
        try:
            if dai_max:
                s = {**s, 'dai': min(s['dai'], dai_max)}
            if chay and TOON and s['bo_canh'] == 'do-hoa':
                continue  # graphic scenes are drawn by Remotion (studio/src/lop-phu/do-hoa.tsx)
            if chay and not chi_toa_do and not MOT_KHUNG and da_xong(s, out):
                print('SKIP ' + json.dumps({'canh': s['canh']}), flush=True)
                continue
            mot_canh(s)
            dam.dat_gio(s['gio'])
            sc = chung.cai_render(res, samples, 32, vai=[a['ten'] for a, _ in GHI.get('nv', [])])
            n = max(1, round(s['dai'] * sc.render.fps)) if chay else 0
            ds = dien_canh(s, n, sc.render.fps) if chay else []
            if chay and TOON:
                sc.render.use_motion_blur = True
                sc.render.motion_blur_shutter = 0.5
            if chay:
                fps = sc.render.fps
                t_cat = cu_may.moc_cat(s, CAT_MAU) if TOON and GHI.get('may') else []
                n1 = min(n, round(t_cat[0] * fps)) if t_cat else None
                may_chay_canh(s, fps, ds, n1)
                if TOON:
                    bam_nguoi_di(s, ds, n1 or n)
                do_may(s, n1 or n)
                if t_cat:
                    cu_may.dung(s, n, fps, GHI['may']['cam'], ds, GHI, t_cat, GHI['chu'])
                elif GHI.get('may'):
                    cu_may.CAT.append((1, GHI['may']['cam']))
                    cu_may.SHOT.append((1, n, 'chinh'))
                if TOON:
                    bo_cuc_khung(n)
                (out / f"c{s['canh']:03d}-shot.json").write_text(json.dumps({'canh': s['canh'], 'shot': cu_may.SHOT}), encoding='utf-8')
                print('SHOT ' + json.dumps({'canh': s['canh'], 'shot': cu_may.SHOT}), flush=True)
            vien_sang(s, ds)
            chinh_den(s)
            if dam.BAT:
                dam.ap_dung(s, GHI, min(MOT_KHUNG or 1, max(n, 1)))
            if chay:  # the acting alone, per frame, for the acting gate (tools/kiem/kiem-dien-xuat.py)
                (out / f"c{s['canh']:03d}-tu-the.json").write_text(
                    json.dumps({'frames': [[v.ghi[f] for v in ds] for f in range(n)]}), encoding='utf-8')
            xuat_toa_do(s, out, n)
            if chay:
                xuat_hieu(s, ds, out, n)
            if chay and ds:
                tren_hinh(s, ds, n)
            if chay and TOON:
                kiem_chan(s, out, n)
            if chi_toa_do:
                pass
            elif chay:
                render_khung(ds, out / f"c{s['canh']:03d}", n)
            else:
                sc.render.filepath = str(out / f"c{s['canh']:03d}.png")
                if TOON:
                    bpy.context.view_layer.update()
                    toon.khung_vai(sc, out / f"c{s['canh']:03d}.png")
                bpy.ops.render.render(write_still=True)
            print('RESULT ' + json.dumps({'canh': s['canh'], 'giay': round(time.time() - t, 1)}), flush=True)
        except Exception as e:  # one broken scene must not stop the other 150; it is reported at the end
            traceback.print_exc()
            loi.append((s['canh'], repr(e)))
            print('LOI ' + json.dumps({'canh': s['canh'], 'loi': repr(e)}), flush=True)
    print('RESULT-ALL ' + json.dumps({'giay': round(time.time() - t0), 'loi': loi}, ensure_ascii=False))
    if loi:
        sys.exit(1)


main()

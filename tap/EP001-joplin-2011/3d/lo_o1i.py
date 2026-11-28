"""EP001 cảnh O1i (3D): 5:34 PM, Chủ nhật 22/5/2011 — lốc vừa chạm đất ngay phía tây Joplin, bị mưa bọc kín [#11, #54].
Nhìn từ rìa khu dân cư về phía tây: đường, cột điện, nhà gỗ, cây còn lá, xe đỗ; xa xa là chân mây bão, phễu lốc mờ trong
màn mưa, đám bụi xoáy ở chân. Không người, không chữ, không logo. Kiểu toon goha3d, màu theo bảng P của phim.
Lốc xoay ngược chiều kim đồng hồ nhìn từ trên (bán cầu bắc), trôi chậm về phía đông (lại gần máy quay).

Chạy (từ gốc dự án), GOHA_LOOK=toon:
  blender -b --factory-startup --python-exit-code 1 -P tap/EP001-joplin-2011/3d/lo_o1i.py -- <thư mục ra> [--khung 1-110] [--res 100]
  Ra <thư mục>/####.png (khung 1..N). --khung 55 = một ảnh thử. In RESULT {...}.
"""
import json
import math
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dao_cu_ep001 as dc  # noqa: E402  (đặt lại cảnh trống, nạp goha3d/toon, hàm xe()/cay())

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

chung, toon, P = dc.chung, dc.toon, dc.P
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = Path(arg[0]) if arg else dc.GOC / '_tam' / '3d' / 'lo-o1i'
KH = arg[arg.index('--khung') + 1] if '--khung' in arg else '1-110'
K0, K1 = (int(KH.split('-')[0]), int(KH.split('-')[-1]))
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100
N = 110  # độ dài cảnh (O1i 104 khung + đệm)

LO = Vector((22, 230, 0))  # vị trí chân lốc lúc đầu cảnh (xa, ngoài rìa thị trấn phía tây)
CAO = 46  # chân mây (đơn vị cục bộ của lốc)
S = 2.8  # tỉ lệ cả cụm lốc


def _hex(h):
    return toon.hexrgb(h)


def vl_mo(ten, mau, alpha, sang=1.0, bang=6.0, nhieu=3.0, sau_chan=0.0):
    """Vật liệu toon trong suốt cho phễu: alpha theo dải xoắn (wave chéo, tọa độ vật thể nên xoay theo phễu) + nhiễu,
    mờ dần ở đỉnh nối mây; sau_chan > 0 làm chân phễu mờ đi (bụi che)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    N_, L = nt.nodes, nt.links
    N_.remove(N_['Principled BSDF'])
    tc = N_.new('ShaderNodeTexCoord')
    wv = N_.new('ShaderNodeTexWave'); wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = bang * 0.022; wv.inputs['Distortion'].default_value = 1.6
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = nhieu * 0.04
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N_.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
    if bang > 0:
        L.new(wv.outputs['Fac'], mx.inputs[0])
    else:  # bang = 0: chỉ nhiễu mềm (phễu trong), tránh hai lớp dải xoắn chồng nhau thành sọc caro
        mx.inputs[0].default_value = 0.7
    L.new(nz.outputs['Fac'], mx.inputs[1])
    rp = N_.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.05, 0.45
    rp.color_ramp.elements[0].color = (alpha * 0.45,) * 3 + (1,)
    rp.color_ramp.elements[1].color = (alpha,) * 3 + (1,)
    L.new(mx.outputs[0], rp.inputs[0])
    # mờ theo chiều cao (Generated Z: 0 chân → 1 đỉnh)
    sp = N_.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    hr = N_.new('ShaderNodeValToRGB')
    e = hr.color_ramp.elements
    e[0].position, e[0].color = 0.0, ((1 - sau_chan),) * 3 + (1,)
    e[1].position, e[1].color = 1.0, (0.15,) * 3 + (1,)
    mid = e.new(0.12); mid.color = (1, 1, 1, 1)
    mid2 = e.new(0.78); mid2.color = (1, 1, 1, 1)
    L.new(sp.outputs['Z'], hr.inputs[0])
    a = N_.new('ShaderNodeMath'); a.operation = 'MULTIPLY'
    L.new(rp.outputs['Color'], a.inputs[0]); L.new(hr.outputs['Color'], a.inputs[1])
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = _hex(mau); em.inputs['Strength'].default_value = sang
    tr = N_.new('ShaderNodeBsdfTransparent')
    mix = N_.new('ShaderNodeMixShader')
    L.new(a.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N_['Material Output'].inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except (AttributeError, TypeError):
        pass
    m.use_backface_culling = True  # chỉ mặt trước: tránh sọc caro do dải chéo mặt trước + mặt sau chồng nhau
    return m


def vl_khoi(ten, mau, mat_do, nhieu=0.35, tuong_phan=2.0):
    """Vật liệu thể tích có nhiễu (bụi chân lốc, màn mưa)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    N_, L = nt.nodes, nt.links
    N_.remove(N_['Principled BSDF'])
    tc = N_.new('ShaderNodeTexCoord')
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = nhieu; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    # cầu mềm: mật độ giảm dần ra rìa khối (Generated tâm 0.5)
    sub = N_.new('ShaderNodeVectorMath'); sub.operation = 'DISTANCE'
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    L.new(tc.outputs['Generated'], sub.inputs[0])
    rim = N_.new('ShaderNodeMapRange')
    rim.inputs['From Min'].default_value, rim.inputs['From Max'].default_value = 0.5, 0.02
    L.new(sub.outputs['Value'], rim.inputs['Value'])
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = tuong_phan
    L.new(nz.outputs['Fac'], pw.inputs[0])
    mul = N_.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(pw.outputs[0], mul.inputs[0]); L.new(rim.outputs['Result'], mul.inputs[1])
    mul2 = N_.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = mat_do * 4
    L.new(mul.outputs[0], mul2.inputs[0])
    pv = N_.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = _hex(mau)
    L.new(mul2.outputs[0], pv.inputs['Density'])
    L.new(pv.outputs['Volume'], N_['Material Output'].inputs['Volume'])
    return m


def tien(ten, prof, m, seg=48):
    """Khối tròn xoay (tiện) từ biên dạng [(r, z)...], hở hai đầu."""
    me = bpy.data.meshes.new(ten)
    vs, fs = [], []
    for r, z in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    o = bpy.data.objects.new(ten, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def hop_khoi(ten, co, loc, m):
    o = toon.hop(ten, co, loc, m, bevel=0.0)
    o.visible_shadow = False
    return o


def nha(ten, loc, rz, mau, mai='#3A3036', w=8, d=10, h=3.0):
    """Nhà gỗ một tầng mái dốc hai phía (kiểu ranch Missouri), cửa sổ tối."""
    goc = toon.rong(ten, loc)
    goc.rotation_euler.z = rz
    toon.hop(ten + '-tuong', (w, d, h), (0, 0, h / 2), toon.toon(mau, 'tuong'), bevel=0.04, parent=goc)
    r = toon.hop(ten + '-mai', (w * 1.08, d * 1.1, 1.6), (0, 0, h + 0.8), toon.toon(mai, 'mai'), bevel=0.0, parent=goc)
    for v in r.data.vertices:  # mái dốc: kéo mép trên vào giữa theo x
        if v.co.z > 0:
            v.co.x *= 0.04
    ks = toon.toon('#1A262B', 'cua-so')
    for y in (-d * 0.28, d * 0.12):
        for s in (-1, 1):
            toon.hop(ten + f'-cs{y}{s}', (0.06, 1.3, 1.0), (s * (w / 2 + 0.02), y, 1.7), ks, bevel=0.0, parent=goc)
    return goc


def cay_la(ten, loc, s=1.0, seed=1):
    rng = random.Random(seed)
    goc = toon.rong(ten, loc)
    toon.tru(ten + '-than', 0.28 * s, 3.2 * s, (0, 0, 1.6 * s), toon.toon('#4A3A2E', 'than'), r2=0.18 * s, parent=goc)
    la = toon.toon('#2F4A3A', 'la')
    for k in range(6):
        toon.cau(ten + f'-la{k}', rng.uniform(1.4, 2.1) * s, (rng.uniform(-1.3, 1.3) * s, rng.uniform(-1.3, 1.3) * s,
                 (3.6 + rng.uniform(0, 1.8)) * s), la, scale=(1, 1, 0.8), seg=12, parent=goc)
    return goc


# ------------------------------------------------------------------ dựng cảnh
t0 = time.time()
sc = toon.cai_render(samples=48, w=1920, h=1080)
sc.render.resolution_percentage = RES
sc.eevee.volumetric_end = 700
sc.frame_start, sc.frame_end = 1, N
chung.bau_troi(P['toi'], '#2C4650', cuong_do=1.0)
toon.hop('dat', (600, 600, 0.2), (0, 150, -0.1), toon.toon(P['dat'], 'dat'), bevel=0.0)
# đồng cỏ xa sáng hơn một chút (tách lớp cảnh) và hàng cây viền chân trời
toon.hop('co-xa', (600, 400, 0.05), (0, 260, 0.01), toon.toon('#33463C', 'co'), bevel=0.0)
rng = random.Random(5)
for k in range(40):
    toon.cau(f'hang-cay{k}', rng.uniform(2.5, 5), (rng.uniform(-160, 160), rng.uniform(120, 160), 1.5),
             toon.toon('#22342C', 'hang-cay'), scale=(1.6, 1, 0.7), seg=10)

# đường nhựa chạy ngang trước mặt + vạch
toon.hop('duong', (400, 9, 0.04), (0, 9, 0.02), toon.toon('#262D31', 'nhua'), bevel=0.0)
vach = toon.toon('#B8A15A', 'vach')
for k in range(-20, 21):
    toon.hop(f'vach{k}', (2.6, 0.18, 0.05), (k * 6, 9, 0.04), vach, bevel=0.0)

# cột điện dọc đường + dây
mc = toon.toon('#3B3029', 'cot')
cots = []
for k in range(-4, 6):
    x = k * 22 - 6
    toon.tru(f'cot{k}', 0.16, 9, (x, 14.5, 4.5), mc, seg=8)
    toon.hop(f'xa{k}', (0.15, 2.4, 0.15), (x, 14.5, 8.4), mc, bevel=0.0)
    cots.append(x)
day = toon.toon('#11181B', 'day')
for a, b in zip(cots, cots[1:]):
    for s in (-1, 1):
        n = 10
        pts = [(a + (b - a) * i / n, 14.5 + s * 1.0, 8.4 - 0.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i in range(n):
            p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
            o = toon.tru(f'day{a}{s}{i}', 0.025, (p1 - p0).length, tuple((p0 + p1) / 2), day, seg=4)
            o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()

# nhà, cây, xe ở tiền cảnh
nha('nha-trai', (-15, 26, 0), 0.08, '#8FA7AE')
nha('nha-phai', (17, 30, 0), -0.12, '#B9A88E', mai='#4A3C38')
nha('nha-xa', (-34, 40, 0), 0.2, '#7E8E90')
cay_la('cay-a', (-7, 22, 0), 1.0, 1)
cay_la('cay-b', (26, 24, 0), 1.15, 2)
cay_la('cay-c', (-24, 33, 0), 0.9, 3)
xe = dc.xe('xe-do', dc.VO_XE[2], seed=4)
xe.location, xe.rotation_euler = (-8.5, 12.6, 0), (0, 0, math.radians(2))

# ------------------------------------------------------------------ chân mây, mây tường, lốc
may_toi = toon.toon('#16262D', 'chan-may')
may_vua = toon.toon('#1E3A44', 'may')
for k in range(26):
    toon.cau(f'chan-may{k}', rng.uniform(40, 80), (rng.uniform(-420, 460), rng.uniform(170, 520), CAO * S + rng.uniform(4, 30)),
             may_toi if k % 3 else may_vua, scale=(1.6, 1.2, 0.3), seg=16)
# mây tường hạ thấp trên lốc
wall = toon.cau('may-tuong', 22 * S, (LO.x, LO.y + 6, (CAO - 3) * S), may_toi, scale=(1.15, 1.0, 0.3), seg=24)

lo = toon.rong('lo', tuple(LO))
lo.scale = (S, S, S)
# phễu: biên dạng loe dần lên mây (lốc lớn, hình nêm)
prof_ngoai = [(7.5 + (z / CAO) ** 1.7 * 15, z) for z in [0, 2, 5, 9, 14, 20, 27, 34, 40, CAO - 2]]
prof_trong = [(5.0 + (z / CAO) ** 1.9 * 10, z) for z in [0, 3, 8, 15, 23, 31, 38, CAO - 4]]
f1 = tien('pheu-ngoai', prof_ngoai, vl_mo('pheu-ngoai', '#8C9EA3', 0.7, bang=5, nhieu=3, sau_chan=0.3))
f2 = tien('pheu-trong', prof_trong, vl_mo('pheu-trong', '#55666C', 0.95, bang=0, nhieu=4))
for o in (f1, f2):
    o.parent = lo
    o.visible_shadow = False
# đám bụi xoáy ở chân + mảnh vụn bay vòng
bui = toon.cau('bui', 1, (0, 0, 3.5), vl_khoi('bui', '#5C4A3A', 0.5, nhieu=0.35), scale=(14, 14, 6), seg=16)
bui.parent = lo
bui.visible_shadow = False
mv = toon.toon(P['go'], 'manh')
mv2 = toon.toon('#3A3036', 'manh2')
quay = []
for k in range(70):
    e = toon.rong(f'quy{k}', (0, 0, 0))
    e.parent = lo
    r = rng.uniform(6, 16)
    z = rng.uniform(0.5, 16) ** 1.0
    b = toon.hop(f'manh{k}', (rng.uniform(0.3, 1.1), rng.uniform(0.1, 0.4), 0.06), (r, 0, z), mv if k % 3 else mv2,
                 bevel=0.0, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
    b.parent = e
    e.rotation_euler.z = rng.uniform(0, 2 * math.pi)
    quay.append((e, b, 1.2 * 16 / r))  # gần tâm quay nhanh hơn
# màn mưa bọc lốc [#54]: khối thể tích rộng hơn phễu, đặc hơn phía nam-tây (bên phải khung)
mua = toon.cau('man-mua', 1, (5, -2, 20), vl_khoi('mua', '#8FA7AE', 0.09, nhieu=0.09, tuong_phan=1.4),
               scale=(30, 20, 26), seg=16)
mua.parent = lo
mua.visible_shadow = False
mua2 = toon.cau('man-mua2', 1, (24, 6, 18), vl_khoi('mua2', '#7E929A', 0.13, nhieu=0.07, tuong_phan=1.2),
                scale=(28, 22, 24), seg=16)  # phía nam-tây (phải khung) dày hơn: lốc bị mưa bọc [#54]
mua2.parent = lo
mua2.visible_shadow = False
# không khí xa (phối cảnh khí quyển)
chung.khoi_suong(0.0022, '#2C4650', tam=(0, 300, 0), co=(1200, 600, 220))

# ------------------------------------------------------------------ ánh sáng: trời bão, viền teal từ phía tây (sau lốc)
chung.den('SUN', (0, 200, 60), '#9FC7C9', 1.4, size=10, nhin=(0, 0, 0))
chung.den('SUN', (-40, -60, 50), '#7E929A', 0.9, size=20, nhin=(0, 30, 0), bong=False)

# ------------------------------------------------------------------ chuyển động
def kf(obj, path, pairs):
    for f, v in pairs:
        setattr(obj, path, v) if not isinstance(v, tuple) else None
        if isinstance(v, tuple):
            getattr(obj, path)[:] = v
        obj.keyframe_insert(path, frame=f)
    if obj.animation_data and obj.animation_data.action:
        for fc in _fcurves(obj.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'


def _fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:  # Blender 4.4+/5.x action phân lớp
        out = []
        for ly in act.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out


# lốc trôi chậm về phía đông-đông bắc, lại gần máy quay; xoay ngược chiều kim đồng hồ
kf(lo, 'location', [(1, tuple(LO)), (N, (LO.x - 9, LO.y - 14, 0))])
kf(f1, 'rotation_euler', [(1, (0, 0, 0)), (N, (0, 0, 2 * math.pi * 0.55))])
kf(f2, 'rotation_euler', [(1, (0, 0, 0)), (N, (0, 0, 2 * math.pi * 0.85))])
kf(bui, 'rotation_euler', [(1, (0, 0, 0)), (N, (0, 0, 2 * math.pi * 0.7))])
for e, b, w in quay:
    z0 = e.rotation_euler.z
    kf(e, 'rotation_euler', [(1, (0, 0, z0)), (N, (0, 0, z0 + 2 * math.pi * 0.6 * w))])
    r0 = tuple(b.rotation_euler)
    kf(b, 'rotation_euler', [(1, r0), (N, (r0[0] + 9, r0[1] + 6, r0[2]))])
# máy quay: đẩy chậm vào, hơi nâng, lắc nhẹ (không đứng hình)
cam = chung.may((0, -4, 1.9), (10, 220, 48), lens=26, fstop=None)
for f in range(1, N + 1, 6):
    p = (f - 1) / (N - 1)
    cam.location = (0.6 * math.sin(f / 23), -4 + 5.5 * p, 1.9 + 0.5 * p + 0.06 * math.sin(f / 9))
    cam.keyframe_insert('location', frame=f)
for fc in _fcurves(cam.animation_data.action):
    for k in fc.keyframe_points:
        k.interpolation = 'BEZIER'

# ------------------------------------------------------------------ render
OUT.mkdir(parents=True, exist_ok=True)
tg = []
for f in range(K0, K1 + 1):
    sc.frame_set(f)
    sc.render.filepath = str(OUT / f'{f:04d}.png')
    a = time.time()
    bpy.ops.render.render(write_still=True)
    tg.append(time.time() - a)
print('RESULT ' + json.dumps({'ra': str(OUT), 'khung': [K0, K1], 'giay_dung': round(t0 and (time.time() - t0) - sum(tg), 1),
                              'giay_moi_khung': [round(min(tg), 2), round(sum(tg) / len(tg), 2), round(max(tg), 2)]}), flush=True)

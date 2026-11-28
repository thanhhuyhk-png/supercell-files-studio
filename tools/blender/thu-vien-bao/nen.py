"""Thư viện 3D bão dùng chung (kênh Supercell Files) — phần nền: khởi tạo cảnh, bảng màu, vật liệu khối/trong suốt,
khối tiện, gom mesh, khóa hình, 4 kiểu ánh sáng bão, chuyển động máy quay.

Dùng trong script cảnh của từng tập (chạy bằng Blender, GOHA_LOOK=toon):
    import sys; sys.path.insert(0, '<gốc dự án>/tools/blender/thu-vien-bao')
    import nen, loc, nha, pho, sa_ban
    sc = nen.khoi_tao(samples=48)          # cảnh trống + toon + Eevee 1920x1080
    nen.anh_sang('bao_chieu')              # trời, nắng, sương
    ...
Hệ trục: X ngang (phải), Y vào sâu (xa máy quay), Z lên; 1 đơn vị = 1 m. Mọi đạo cụ có chân ở z = 0.
"""
import math
import os
import random
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.append(str(GOC / 'tools' / 'blender' / 'goha3d'))  # append: không để module goha3d (vd dao_cu) che module thư viện
os.environ.setdefault('GOHA_LOOK', 'toon')

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import chung  # noqa: E402,F401  (xuất lại cho script cảnh)
import toon  # noqa: E402,F401

# Bảng màu kênh (khớp studio/src/episodes/*/kit.tsx P và Kenh/01-supercell-files/01-Brand/thuong-hieu.json)
P = dict(bg='#0D1F26', may='#1E3A44', teal='#3FD1C7', amber='#F2A93B', trang='#F2F5F4', mo='#8FA7AE', toi='#08141A',
         do='#C8553D', dat='#2A3A33', co='#33463C', go='#B98B5E', betong='#9AA4A6', kinh='#7FB7C9',
         chan_may='#16262D', hang_cay='#22342C', nhua='#262D31', dat_cat='#3A2E26')


def khoi_tao(samples=48, w=1920, h=1080, res=100, gio='bao'):
    """Cảnh trống, toon theo giờ (bao | ngay | hoang-hon | dem | binh-minh), Eevee. Trả scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    toon.reset()
    toon.cau_hinh(**toon.TOON_GIO[gio])
    sc = toon.cai_render(samples=samples, w=w, h=h)
    sc.render.resolution_percentage = res
    sc.eevee.volumetric_end = 900
    return sc


def hex_(h):
    return toon.hexrgb(h)


# ------------------------------------------------------------------ vật liệu
def vl_mo(ten, mau, alpha, sang=1.0, bang=6.0, nhieu=3.0, sau_chan=0.0):
    """Toon trong suốt cho phễu lốc: alpha theo dải xoắn chéo (tọa độ vật thể, xoay theo phễu) nhân nhiễu, mờ dần ở đỉnh
    nối mây; sau_chan > 0 làm chân mờ (bụi che). bang = 0: chỉ nhiễu (lớp phễu trong, tránh sọc caro hai lớp)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    N_, L = m.node_tree.nodes, m.node_tree.links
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
    else:
        mx.inputs[0].default_value = 0.7
    L.new(nz.outputs['Fac'], mx.inputs[1])
    rp = N_.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.05, 0.45
    rp.color_ramp.elements[0].color = (alpha * 0.45,) * 3 + (1,)
    rp.color_ramp.elements[1].color = (alpha,) * 3 + (1,)
    L.new(mx.outputs[0], rp.inputs[0])
    sp = N_.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    hr = N_.new('ShaderNodeValToRGB')
    e = hr.color_ramp.elements
    e[0].position, e[0].color = 0.0, ((1 - sau_chan),) * 3 + (1,)
    e[1].position, e[1].color = 1.0, (0.15,) * 3 + (1,)
    e.new(0.12).color = (1, 1, 1, 1)
    e.new(0.78).color = (1, 1, 1, 1)
    L.new(sp.outputs['Z'], hr.inputs[0])
    a = N_.new('ShaderNodeMath'); a.operation = 'MULTIPLY'
    L.new(rp.outputs['Color'], a.inputs[0]); L.new(hr.outputs['Color'], a.inputs[1])
    em = N_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hex_(mau); em.inputs['Strength'].default_value = sang
    tr = N_.new('ShaderNodeBsdfTransparent')
    mix = N_.new('ShaderNodeMixShader')
    L.new(a.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N_['Material Output'].inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except (AttributeError, TypeError):
        pass
    m.use_backface_culling = True
    return m


def vl_khoi(ten, mau, mat_do, nhieu=0.35, tuong_phan=2.0):
    """Thể tích có nhiễu, mềm dần ra rìa khối (bụi chân lốc, màn mưa, mây thấp)."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    N_, L = m.node_tree.nodes, m.node_tree.links
    N_.remove(N_['Principled BSDF'])
    tc = N_.new('ShaderNodeTexCoord')
    nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = nhieu; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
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
    pv = N_.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = hex_(mau)
    L.new(mul2.outputs[0], pv.inputs['Density'])
    L.new(pv.outputs['Volume'], N_['Material Output'].inputs['Volume'])
    return m


# ------------------------------------------------------------------ hình khối
def tien(ten, prof, m, seg=48, lech=None):
    """Khối tròn xoay hở hai đầu từ biên dạng [(r, z), ...]. lech: hàm z -> (dx, dy) để uốn trục (lốc dây thừng)."""
    me = bpy.data.meshes.new(ten)
    vs, fs = [], []
    for r, z in prof:
        dx, dy = lech(z) if lech else (0.0, 0.0)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append((dx + r * math.cos(a), dy + r * math.sin(a), z))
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


def khoi(ten, x0, x1, y0, y1, z0, z1, m, parent=None):
    """Hộp theo biên (dễ ghép mặt cắt, tường, sàn)."""
    return toon.hop(ten, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=0.0,
                    parent=parent)


def gom(ten, objs):
    """Ghép các khối thành một mesh (giữ vật liệu), gốc tọa độ ở (0,0,0) thế giới = chân đạo cụ."""
    objs = [o for o in objs if o is not None]
    for o in objs:
        for md in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    o.name = ten
    o['dao_cu'] = ten
    return o


def dat_vao(obj, loc=(0, 0, 0), rz_deg=0.0, s=1.0):
    obj.location = loc
    obj.rotation_euler.z = math.radians(rz_deg)
    obj.scale = (s, s, s)
    return obj


# ------------------------------------------------------------------ khóa hình
def _fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:  # Blender 4.4+/5.x: action phân lớp
        out = []
        for ly in act.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out


def kf(obj, path, pairs, kieu='LINEAR'):
    """Khóa hình [(khung, giá trị/tuple), ...] cho obj.path; nội suy LINEAR (đều) hoặc BEZIER (êm)."""
    for f, v in pairs:
        if isinstance(v, tuple):
            getattr(obj, path)[:] = v
        else:
            setattr(obj, path, v)
        obj.keyframe_insert(path, frame=f)
    for fc in _fcurves(obj.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = kieu
    return obj


# ------------------------------------------------------------------ ánh sáng
ANH_SANG = {
    # trời bão chiều (EP001 O1i): xanh xám, viền teal từ phía sau lốc
    'bao_chieu': dict(tren=P['toi'], chan='#2C4650', suong=('#2C4650', 0.0022),
                      den=[('SUN', (0, 200, 60), '#9FC7C9', 1.4, 10, (0, 0, 0), True),
                           ('SUN', (-40, -60, 50), '#7E929A', 0.9, 20, (0, 30, 0), False)]),
    # hoàng hôn dưới chân mây: nắng vàng thấp chiếu ngang từ phía tây, mây tối phía trên — cảnh đẹp, kịch tính
    'hoang_hon': dict(tren='#0E1A22', chan='#B8774A', suong=('#6A5048', 0.0018),
                      den=[('SUN', (-300, 120, 18), '#F2A35B', 2.6, 4, (0, 0, 0), True),
                           ('SUN', (40, -60, 60), '#5E7480', 0.6, 20, (0, 30, 0), False)]),
    # đêm có chớp: trời gần đen, ánh tím xanh; dùng chop() để thêm tia sáng chớp theo khung
    'dem_set': dict(tren='#04080C', chan='#16222C', suong=('#18242E', 0.0026),
                    den=[('SUN', (0, 200, 80), '#5C6E8A', 0.5, 15, (0, 0, 0), True),
                         ('SUN', (-40, -60, 50), '#2C3A48', 0.4, 20, (0, 30, 0), False)]),
    # sáng hôm sau: trời xám đục phẳng, bóng mềm — cảnh hậu quả, tưởng niệm
    'sau_bao': dict(tren='#56646A', chan='#9AA6A8', suong=('#8A969A', 0.0016),
                    den=[('SUN', (-60, -80, 120), '#D8DEE0', 1.6, 25, (0, 0, 0), True),
                         ('SUN', (60, 80, 60), '#8A969A', 0.6, 30, (0, 0, 0), False)]),
}


def anh_sang(kieu='bao_chieu', suong=True):
    """Đặt trời + đèn + sương khí quyển theo 4 kiểu: bao_chieu | hoang_hon | dem_set | sau_bao."""
    c = ANH_SANG[kieu]
    chung.bau_troi(c['tren'], c['chan'], cuong_do=1.0)
    for kind, loc, col, w, size, nhin, bong in c['den']:
        chung.den(kind, loc, col, w, size=size, nhin=nhin, bong=bong)
    if suong:
        chung.khoi_suong(c['suong'][1], c['suong'][0], tam=(0, 300, 0), co=(1400, 700, 240))
    return c


def chop(khung_list, loc=(40, 180, 140), manh=6000):
    """Tia chớp: đèn điểm rất mạnh bật 2 khung rồi tắt ở mỗi khung trong khung_list."""
    d = chung.den('POINT', loc, '#DCE6FF', 0, size=30, bong=False)
    pairs = []
    for f in khung_list:
        pairs += [(f - 1, 0.0), (f, manh), (f + 1, manh * 0.4), (f + 2, 0.0)]
    kf(d.data, 'energy', pairs, 'CONSTANT')
    return d


# ------------------------------------------------------------------ máy quay
def may_quay(kieu, n, tu, nhin, lens=28, **kw):
    """Camera có chuyển động sẵn (n khung):
    'day_vao'    đẩy chậm vào theo hướng nhìn (kw: quang=6 m)
    'lia'        lia ngang (kw: rong=8 m)
    'quay_quanh' quay quanh điểm nhìn (kw: goc=25 độ)
    'nang'       nâng dần lên (kw: cao=4 m)
    Thêm kw rung=0.06 để rung tay nhẹ (cảnh cú đánh). Trả camera."""
    cam = chung.may(tu, nhin, lens=lens, fstop=None)
    tu, nhin = Vector(tu), Vector(nhin)
    huong = (nhin - tu).normalized()
    ngang = huong.cross(Vector((0, 0, 1))).normalized()
    rung = kw.get('rung', 0.0)
    rng = random.Random(5)
    buoc = 4 if rung else 10
    for f in list(range(1, n + 1, buoc)) + [n]:
        p = (f - 1) / max(1, n - 1)
        e = p * p * (3 - 2 * p)
        if kieu == 'day_vao':
            pos = tu + huong * kw.get('quang', 6) * e
        elif kieu == 'lia':
            pos = tu + ngang * kw.get('rong', 8) * (e - 0.5)
        elif kieu == 'quay_quanh':
            a = math.radians(kw.get('goc', 25)) * (e - 0.5)
            v = tu - nhin
            pos = nhin + Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z))
        elif kieu == 'nang':
            pos = tu + Vector((0, 0, kw.get('cao', 4) * e))
        else:
            pos = tu
        if rung:
            pos = pos + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * rung
        cam.location = pos
        cam.rotation_euler = (nhin - pos).to_track_quat('-Z', 'Y').to_euler()
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
    for fc in _fcurves(cam.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
    return cam


def render_anh(sc, duong_dan, khung=1):
    sc.frame_set(khung)
    Path(duong_dan).parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(duong_dan)
    bpy.ops.render.render(write_still=True)
    return duong_dan


def render_khung(sc, thu_muc, k0, k1):
    """Render khung k0..k1 thành <thu_muc>/####.png (ghép vào Remotion như cảnh O1i của EP001)."""
    Path(thu_muc).mkdir(parents=True, exist_ok=True)
    for f in range(k0, k1 + 1):
        sc.frame_set(f)
        sc.render.filepath = str(Path(thu_muc) / f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)

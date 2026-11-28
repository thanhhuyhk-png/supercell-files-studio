"""EP001 — đạo cụ 3D dựng bằng code (không AI, không tài sản ngoài): xe con 4 cửa không logo và cây trơ cành sau lốc.
Kiểu toon màu phẳng của goha3d, màu theo bảng P của phim (studio/src/episodes/EP001-joplin-2011/kit.tsx).

Chạy không cửa sổ (từ gốc dự án):
  set GOHA_LOOK=toon
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 ^
      -P tap/EP001-joplin-2011/3d/dao_cu_ep001.py -- <anh.png> [--blend <tep.blend>] [--res 100]
Ghi ảnh thử (xe đứng, xe lật, 2 cây trơ cành, ván gỗ vụn trên nền đất dưới trời bão) và (tùy chọn) tệp .blend để tái dùng.
In một dòng RESULT {...}.
"""
import json
import math
import os
import random
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / 'tools' / 'blender' / 'goha3d'))
os.environ.setdefault('GOHA_LOOK', 'toon')

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import chung  # noqa: E402
import toon  # noqa: E402

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = Path(arg[0]) if arg else GOC / '_tam' / '3d' / 'thu-dao-cu.png'
BLEND = Path(arg[arg.index('--blend') + 1]) if '--blend' in arg else None
RES = int(arg[arg.index('--res') + 1]) if '--res' in arg else 100

# bảng màu phim (kit.tsx P) + vài sắc phụ cùng họ
P = dict(bg='#0D1F26', may='#1E3A44', teal='#3FD1C7', amber='#F2A93B', trang='#F2F5F4', mo='#8FA7AE', toi='#08141A',
         do='#C8553D', dat='#2A3A33', go='#B98B5E', betong='#9AA4A6', kinh='#7FB7C9')
VO_XE = ['#C8553D', '#8FA7AE', '#3A6A7A']  # đỏ gạch, xám bạc, xanh rêu — không màu hãng nào

bpy.ops.wm.read_factory_settings(use_empty=True)
toon.reset()
toon.cau_hinh(**toon.TOON_GIO['bao'])


def _gom(ten, objs):
    """Ghép các khối của một đạo cụ thành một mesh (giữ vật liệu), gốc tọa độ ở chân."""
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
    # gốc tọa độ về (0,0,0) của thế giới = chân đạo cụ, để đặt location z = 0 là chạm đất
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    o.name = ten
    o['dao_cu'] = ten
    return o


# ------------------------------------------------------------------ xe con 4 cửa (không logo, không chữ)
def xe(ten, mau, seed=1):
    """Sedan ~4,8 x 1,8 x 1,45 m, mũi xe hướng +X, chân ở z = 0."""
    random.seed(seed)
    vo, kinh, den_t, den_d = toon.toon(mau, 'vo'), toon.toon(P['kinh'], 'kinh'), toon.toon(P['trang'], 'den'), toon.toon(P['do'], 'den-sau')
    lop, mam, can = toon.toon('#151B1E', 'lop'), toon.toon(P['betong'], 'mam'), toon.toon('#2B3236', 'can')
    p = []
    p.append(toon.hop(ten + '-than', (4.8, 1.8, 0.62), (0, 0, 0.66), vo, bevel=0.12, seg=3))
    # ca-bin hình thang: hộp rồi thu mép trên vào
    cb = toon.hop(ten + '-cabin', (2.5, 1.62, 0.55), (-0.25, 0, 1.24), vo, bevel=0.0)
    for v in cb.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.72
            v.co.y *= 0.88
    b = cb.modifiers.new('bv', 'BEVEL'); b.width = 0.07; b.segments = 3
    p.append(cb)
    # kính: dải mỏng hai bên + kính trước/sau nghiêng
    for s in (-1, 1):
        k = toon.hop(ten + f'-kinh{s}', (2.0, 0.03, 0.38), (-0.25, 0, 1.25), kinh, bevel=0.0)
        for v in k.data.vertices:  # bám theo mặt hông ca-bin (thu vào ở trên), nhô ra 1 cm
            v.co.y += s * (0.82 if v.co.z < 0 else 0.73)
            if v.co.z > 0:
                v.co.x *= 0.74
        p.append(toon.hop(ten + f'-tru{s}', (0.07, 0.06, 0.42), (-0.2, s * 0.79, 1.25), vo, bevel=0.0))  # trụ giữa hai cửa
        p.append(k)
    p.append(toon.hop(ten + '-kinh-truoc', (0.03, 1.36, 0.5), (0.72, 0, 1.24), kinh, bevel=0.0, rot=(0, math.radians(-38), 0)))
    p.append(toon.hop(ten + '-kinh-sau', (0.03, 1.36, 0.46), (-1.22, 0, 1.24), kinh, bevel=0.0, rot=(0, math.radians(40), 0)))
    # khe cửa (vạch tối), cản trước/sau, đèn
    for x in (0.25, -0.75):
        for s in (-1, 1):
            p.append(toon.hop(ten + f'-khe{x}{s}', (0.03, 0.015, 0.55), (x, s * 0.905, 0.78), can, bevel=0.0))
    for x in (2.42, -2.42):
        p.append(toon.hop(ten + f'-can{x}', (0.1, 1.82, 0.22), (x, 0, 0.45), can, bevel=0.05))
    for s in (-1, 1):
        p.append(toon.hop(ten + f'-dt{s}', (0.06, 0.38, 0.14), (2.41, s * 0.62, 0.78), den_t, bevel=0.03))
        p.append(toon.hop(ten + f'-ds{s}', (0.06, 0.38, 0.14), (-2.41, s * 0.62, 0.8), den_d, bevel=0.03))
    # bánh xe
    for x in (1.5, -1.5):
        for s in (-1, 1):
            p.append(toon.tru(ten + f'-lop{x}{s}', 0.34, 0.24, (x, s * 0.84, 0.34), lop, rot=(math.pi / 2, 0, 0), seg=24))
            p.append(toon.tru(ten + f'-mam{x}{s}', 0.19, 0.26, (x, s * 0.84, 0.34), mam, rot=(math.pi / 2, 0, 0), seg=16))
    return _gom(ten, p)


# ------------------------------------------------------------------ cây trơ cành (lá và vỏ bị tước)
def _canh(ten, goc, huong, dai, r, cap, m, out, rng):
    """Một đoạn cành hình nón cụt từ goc theo huong; đệ quy tách 2–3 nhánh, ngọn gãy cụt (không có lá)."""
    huong = huong.normalized()
    r2 = r * rng.uniform(0.55, 0.7)
    giua = goc + huong * (dai / 2)
    o = toon.tru(f'{ten}-c{len(out)}', r, dai, tuple(giua), m, r2=r2, seg=max(6, 12 - cap * 2))
    o.rotation_euler = huong.to_track_quat('Z', 'Y').to_euler()
    out.append(o)
    ngon = goc + huong * dai
    # mẩu cành gãy mọc ngang dọc đoạn này (cây Joplin sau lốc: thân trơ, đầy mấu cụt)
    for _ in range(rng.randint(1, 3) if cap <= 1 else 0):
        t = rng.uniform(0.3, 0.85)
        a = rng.uniform(0, 2 * math.pi)
        hm = (Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.5)))).normalized()
        dm = dai * rng.uniform(0.15, 0.3)
        g = goc + huong * (dai * t)
        om = toon.tru(f'{ten}-m{len(out)}', r * 0.45, dm, tuple(g + hm * dm / 2), m, r2=r * 0.3, seg=6)
        om.rotation_euler = hm.to_track_quat('Z', 'Y').to_euler()
        out.append(om)
    if cap >= 4 or (cap >= 2 and rng.random() < 0.3):  # gãy cụt: dừng sớm, để lại mẩu cành tù
        return
    for _ in range(rng.choice((2, 3, 3))):
        lech = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.1, 0.6)))
        h2 = (huong * 0.8 + lech * 1.1).normalized()
        if h2.z < 0.05:
            h2.z = 0.05
            h2.normalize()
        _canh(ten, ngon, h2, dai * rng.uniform(0.5, 0.72), r2 * 0.95, cap + 1, m, out, rng)


def cay(ten, seed=3, cao=4.2):
    rng = random.Random(seed)
    go_tuoc = toon.toon('#C9B79C', 'go-tuoc')  # gỗ trần nhạt (vỏ bị tước) — chi tiết thật của Joplin sau lốc
    goc_cay = toon.toon('#5C4A3A', 'goc-cay')
    out = []
    than = cao * 0.45
    out.append(toon.tru(ten + '-goc', 0.34, 0.5, (0, 0, 0.25), goc_cay, r2=0.26, seg=12))
    _canh(ten, Vector((0, 0, 0.45)), Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1)), than, 0.26, 0, go_tuoc, out, rng)
    # rễ nổi
    for k in range(5):
        a = k * 2 * math.pi / 5 + rng.uniform(-0.3, 0.3)
        h = Vector((math.cos(a), math.sin(a), -0.35)).normalized()
        o = toon.tru(ten + f'-re{k}', 0.12, 0.9, tuple(Vector((0, 0, 0.12)) + h * 0.45), goc_cay, r2=0.03, seg=8)
        o.rotation_euler = h.to_track_quat('Z', 'Y').to_euler()
        out.append(o)
    return _gom(ten, out)


# ------------------------------------------------------------------ cảnh thử
if __name__ == '__main__':  # import từ script cảnh khác thì chỉ lấy hàm xe()/cay()
    t0 = time.time()
    sc = toon.cai_render(samples=48, w=1920, h=1080)
    sc.render.resolution_percentage = RES
    chung.bau_troi(P['toi'], P['may'], cuong_do=1.0)
    dat = toon.hop('dat', (80, 80, 0.2), (0, 0, -0.1), toon.toon(P['dat'], 'dat'), bevel=0.0)

    x1 = xe('xe-dung', VO_XE[1], seed=1)
    x1.location, x1.rotation_euler = (1.2, 1.0, 0), (0, 0, math.radians(-18))
    x2 = xe('xe-lat', VO_XE[0], seed=2)
    x2.location, x2.rotation_euler = (-5.2, 6.0, 1.52), (math.radians(180), 0, math.radians(32))  # nằm ngửa, nóc chạm đất
    c1 = cay('cay-1', seed=3, cao=5.0)
    c1.location = (4.8, 6.5, 0)
    c2 = cay('cay-2', seed=11, cao=4.0)
    c2.location = (-7.5, 9.5, 0)
    # ván gỗ vụn
    rng = random.Random(7)
    mv = toon.toon(P['go'], 'van')
    for k in range(26):
        toon.hop(f'van{k}', (rng.uniform(0.8, 2.6), 0.16, 0.04), (rng.uniform(-9, 9), rng.uniform(-1, 11), 0.03),
                 mv, bevel=0.0, rot=(0, rng.uniform(-0.2, 0.2), rng.uniform(0, math.pi)))

    chung.den('SUN', (-10, -8, 14), '#C9D6DC', 2.2, size=6, nhin=(0, 4, 0))
    chung.den('AREA', (8, -4, 3), P['amber'], 180, size=6, nhin=(0, 3, 1))  # viền ấm phía phải
    chung.may((-1.2, -9.5, 1.7), (0.4, 3.5, 1.6), lens=30, fstop=None)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(OUT)
    bpy.ops.render.render(write_still=True)
    if BLEND:
        BLEND.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (x1, c1, c2)}
    print('RESULT ' + json.dumps({'anh': str(OUT), 'blend': str(BLEND) if BLEND else None, 'giay': round(time.time() - t0, 1),
                                  'tam_giac': tri}, ensure_ascii=False), flush=True)

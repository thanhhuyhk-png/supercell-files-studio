"""Cuộn thử 12 s: render MỘT cảnh (shot) của cuộn ra chuỗi PNG 1920x1080.

    blender -b --factory-startup --python-exit-code 1 -P cuon.py -- --shot s1 [--bac thu|chot|nhap] [--res 50] [--samples 32]
        [--tu 0 --den 65] (dải khung cục bộ, mặc định cả cảnh) [--out <thư mục>] [--tag <hậu tố tên thư mục>] [--cam-j '<json ghi đè máy>']
        [--ghi-de '<json ghi đè tham số cảnh>']

Mỗi shot là một mục của SHOTS (thế giới B + preset D + đường máy + chuyển động nền). Máy được đặt keyframe cả đoạn nên nhoè
chuyển động thật (cú lia) dùng được. Chỉ ĐỌC the_gioi / anh_sang / canh_thu; không sửa chúng.
Khung ra: <out>/<shot><tag>/f_NNNN.png với NNNN là khung cục bộ (0 = khung đầu của cảnh).
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import anh_sang as AS  # noqa: E402
import the_gioi  # noqa: E402
from the_gioi import loi  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


EN = arg('--ngon-ngu', 'vi') == 'en'
TEXD = GOC / 'studio' / 'out' / 'goha-moi' / ('cuon-thu' if EN else 'ui') / ('tex-en' if EN else 'tex')
TEX_CHU = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex'
THE_DIR = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'the'
OUT = Path(arg('--out', str(GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'render')))
SO_KHUNG_TEX = {'cot': 60, 'radar': 90, 'song': 60, 'danh-sach': 120, 'dong-ho': 60}
MAN_HINH = {
    'man-hinh-ban': ('cot', 16 / 9), 'man-dien-thoai': ('danh-sach', 540 / 1170), 'mat-radar': ('radar', 1.0), 'mat-cot': ('cot', 1.0),
    'man-hinh-quiz': ('danh-sach', 16 / 9), 'tivi': ('danh-sach', 1920 / 800),
}

# ----------------------------------------------------------------------------- định nghĩa cảnh
# may: danh sách điểm mốc (t 0..1) -> (vị trí máy, điểm nhìn); nội suy tuyến tính rồi áp `ease`.
# net: (điểm nét đầu, điểm nét cuối). whip_vao/whip_ra: (số khung, góc quay trục Z độ) của cú lia nhanh đầu/cuối cảnh.
_TUYEN10 = (('BOSTON', '8:00 AM'), ('CHICAGO', '8:15 AM'), ('DENVER', '8:30 AM'), ('PHOENIX', '8:45 AM'), ('SEATTLE', '9:00 AM'),
            ('AUSTIN', '9:15 AM'), ('MIAMI', '9:30 AM'))
_TT10 = ('LATE 15 MIN', 'LATE 40 MIN', 'ON TIME', 'LATE 5 MIN', 'SOLD OUT', 'LATE 25 MIN', 'CANCELED')
BANG10 = dict(tu=[' TOMORROW  MORNING'] + [f' {t:<8}{g:>7} {"ON TIME":<11} ' for t, g in _TUYEN10],
              sang=[' TOMORROW  MORNING'] + [f' {t:<8}{g:>7} {s_:<11} ' for (t, g), s_ in zip(_TUYEN10, _TT10)])
PHONG = dict(gioi='phong_ngu_viet', preset='dem-mot-den', phat=0.55, den_that=0.1, vien=0.45, co=1.0, muc=-0.8, bo_dt_phong=True)
SHOTS = {
    # 1. phòng ngủ: Đèn Lồng 3D ngồi giường bấm điện thoại, ngẩng nhìn rồi cúi lại; máy đẩy chậm. Nhân vật ~50 % chiều cao khung
    's1': dict(PHONG, n=54, f0=1, tieu_cu=32,
               may=[(0, ('H', 0.4, -2.2, 0.16), ('H', 0.0, 0.0, -0.13)), (1, ('H', 0.15, -1.72, 0.14), ('H', 0.0, 0.0, -0.15))],
               ease='out', nv='s1', net=(('H', 0, 0, 0), ('H', 0, 0, 0))),
    # 1b. chèn cận đồng hồ 02:47
    's1b': dict(PHONG, n=18, f0=60, tieu_cu=55, den_that=0.04, vien=0.0, muc=-1.0, nhoe=10, phat=0.25,
                ghi_de_preset={'den': [dict(ten='den-ban', kind='POINT', vi=(-1.4, 0.3, 0.7), mau='am', nang=30, size=0.06, nguon=True),
                                       dict(ten='trang', kind='AREA', vi=(1.4, -0.6, 1.4), mau='#6F84D8', nang=420, size=1.5),
                                       dict(ten='vien-lanh', kind='SPOT', vi=(1.0, 1.2, 1.4), mau='#A8C0F0', nang=300, size=0.1, spot=50, blend=0.6)]},
                may=[(0, (0.30, 3.62, 0.66), (0.06, 4.28, 0.55)), (1, (0.22, 3.72, 0.64), (0.06, 4.28, 0.55))],
                ease='out', net=((0.06, 4.28, 0.55), (0.06, 4.28, 0.55))),
    # 2. cận tay bấm: máy ở phía màn hình (nhìn từ mắt nhân vật) đẩy vào màn hình sáng cho tới khi màn hình lấp đầy khung
    's2': dict(PHONG, n=30, f0=1, tieu_cu=float(arg('--s2-tc', 35, float)), man_hinh='nho', man_phat=0.55, may=[(0, (0, 0, 0), (0, 0, 0)), (1, (0, 0, 0), (0, 0, 0))], ease='lin', nv='s2', dt_pov=True,
               net=((0, 0, 0), (0, 0, 0)), nhoe=18),
    # 3a. tổng đài trong đầu: máy đẩy nhanh qua sương (nối từ màn hình điện thoại bằng phủ phóng to ở khâu dựng)
    's3a': dict(gioi='tram_nao', preset='phong-lon-suong', n=38, f0=1, tieu_cu=24,
                may=[(0, (0.0, -5.2, 2.0), (0.0, 2.8, 1.8)), (1, (0.0, -2.4, 1.75), (0.0, 2.8, 1.8))],
                ease='out', net=((0.0, 1.8, 1.4), (0.0, 1.8, 1.4)), phat=0.6, den_that=0.6, co=1.6, muc=0.0),
    # 3b. cận cầu dao lớn
    's3b': dict(gioi='tram_nao', preset='phong-lon-suong', n=22, f0=40, tieu_cu=40, cau_dao=(5, 12),
                may=[(0, (2.2, -0.5, 1.3), (3.5, 2.0, 1.05)), (1, (2.45, -0.2, 1.3), (3.5, 2.0, 1.05))],
                ease='lin', net=((3.5, 2.0, 1.2), (3.5, 2.0, 1.2)), phat=0.5, den_that=0.3, co=1.6, muc=-1.0, den_nhan=True),
    # 4. bến xe: bảng lật, người đi lại có phản ứng, xe lăn vào, máy trôi
    's4': dict(gioi='bang_lat', preset='ngoai-troi-dem', n=66, f0=1, tieu_cu=28,
               may=[(0, (-0.6, -3.7, 1.55), (-0.1, 5.5, 2.3)), (1, (0.2, -1.7, 1.98), (1.7, 2.9, 2.35))],
               ease='out', net=((-1.0, 0.6, 1.0), (1.7, 2.9, 2.6)), net_khung=(10, 50), song_ymin=0.7,
               bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8, **(BANG10 if EN else {})), phat=0.65, den_that=0.4, co=1.5, muc=-0.7, song=True,
               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(8, -14), so=22, mo=(1.0, 0.82))),
    # 5. bến xe góc thấp sau người đi ngang tiền cảnh
    's5': dict(gioi='bang_lat', preset='ngoai-troi-dem', n=36, f0=67, tieu_cu=30,
               may=[(0, (-0.9, -2.2, 1.1), (1.4, 2.9, 1.9)), (1, (0.1, -1.7, 1.15), (1.7, 2.9, 2.0))],
               ease='lin', net=((0.35, 0.5, 1.2), (0.35, 0.5, 1.2)),
               bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8, **(BANG10 if EN else {})), phat=0.65, den_that=0.4, co=1.5, muc=-0.7, song=True, nhoe=16, song_ymin=0.9,
               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(0, -14), so_dau=True, quay_nguoi=(4, 24, 35), mo=(0.82, 0.66))),
    # 6. về phòng ngủ: cận mặt đèn lồng, ngẩng lên, chớp mắt đổi nét mặt, ánh đèn đổi theo cảm xúc
    's6': dict(PHONG, n=54, f0=1, tieu_cu=50,
               may=[(0, ('H', 0.2, -2.1, 0.0), ('H', 0.0, 0.0, 0.0)), (1, ('H', 0.1, -1.75, 0.0), ('H', 0.0, 0.0, 0.0))],
               ease='out', nv='s6', den_ngu_tat=True, mo=(0.66, 0.5), net=(('H', 0, 0, 0), ('H', 0, 0, 0))),
    # 7. phòng ngủ cỡ trung: thở dài, buồn, đặt điện thoại xuống, ôm gối
    's7': dict(PHONG, n=42, f0=1, tieu_cu=28,
               may=[(0, ('H', 0.3, -2.0, 0.12), ('H', 0.0, 0.0, -0.22)), (1, ('H', 0.1, -1.7, 0.1), ('H', 0.0, 0.0, -0.24))],
               ease='lin', nv='s7', mo=(0.5, 0.42), net=(('H', 0, 0, 0), ('H', 0, 0, 0))),
}

BAC = arg('--bac', 'thu')
SHOT = arg('--shot')
CFG = SHOTS[SHOT]
CFG.update(json.loads(arg('--ghi-de', '{}')))


def ease(t, kieu):
    t = max(0.0, min(1.0, t))
    if kieu == 'out':
        return 1 - (1 - t) ** 2.2
    if kieu == 'in':
        return t ** 1.7
    if kieu == 'smooth':
        return t * t * (3 - 2 * t)
    return t


def gan_tex_dong(ten_vl, loai, ti_le):
    thu_muc = TEXD / f'{loai}-ham'
    dau = thu_muc / f'{loai}-ham_0000.png'
    for m in bpy.data.materials:
        if not (m.name == ten_vl or m.name.startswith(ten_vl + '.')) or not m.use_nodes:
            continue
        for nd in list(m.node_tree.nodes):
            if nd.type != 'TEX_IMAGE':
                continue
            img = bpy.data.images.load(str(dau), check_existing=False)
            img.source = 'SEQUENCE'
            img.colorspace_settings.name = 'sRGB'
            nd.image = img
            iu = nd.image_user
            iu.frame_duration = SO_KHUNG_TEX[loai]
            iu.frame_start = 1
            iu.frame_offset = -1
            iu.use_cyclic = True
            iu.use_auto_refresh = True
            ti = ti_le / (16 / 9)
            sx, sy = (min(1.0, ti), min(1.0, 1 / ti))
            tc = m.node_tree.nodes.new('ShaderNodeTexCoord')
            mp = m.node_tree.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (sx, sy, 1)
            mp.inputs['Location'].default_value = ((1 - sx) / 2, (1 - sy) / 2, 0)
            m.node_tree.links.new(tc.outputs['UV'], mp.inputs['Vector'])
            m.node_tree.links.new(mp.outputs['Vector'], nd.inputs['Vector'])


def nhan_phat(he_so):
    if abs(he_so - 1) < 1e-6:
        return
    for m in bpy.data.materials:
        if m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p and p.inputs['Emission Strength'].default_value > 0:
                p.inputs['Emission Strength'].default_value *= he_so


import nhan_vat as NV  # noqa: E402  (goha-moi đứng trước goha3d trong sys.path)
from nhan_vat import dien as NVD  # noqa: E402
NVD.DT_NUA_RONG = 0.051
if arg('--shot') in ('s1', 's2'):
    from nhan_vat import ve_mat as _VM
    _VM.BUON_GIOT = False  # hai lòng găng ôm sát mép máy hơn (mặc định 0,058)


DT_LUI = float(arg('--dt-lui', 0.02, float))  # dời máy về phía mặt màn hình (m) để lòng găng ôm cạnh máy
OM_SAU = float(arg('--om-sau', 0.022, float))  # đầu ngón cách tâm bề dày máy, về phía lưng (m); lưng máy ở 0,0065
OM_TRONG = float(arg('--om-trong', 0.025, float))  # đầu ngón cách tâm máy theo bề ngang (m); mép máy ở 0,04
CAI_TRONG = float(arg('--cai-trong', 0.03, float))  # đầu ngón cái đặt trên màn hình, cách tâm máy theo bề ngang (m)
CAI_NOI = float(arg('--cai-noi', 0.02, float))  # trục ngón cái cách tâm bề dày máy về phía màn hình (m); mặt kính ở 0,0065
CAI_GAP = float(arg('--cai-gap', 22.0, float))  # góc ngón cái gập vào màn hình mỗi nhịp bấm (độ)


def _xoay_khop_toi(r, ten, f, huong_moi):
    # xoay trục `ten` (khoá ở khung f) để hướng -Z cục bộ của nó trùng `huong_moi` (thế giới); trả về góc độ đã khoá
    o = r.x[ten]
    R0 = o.matrix_world.to_3x3().normalized()
    d0 = (R0 @ Vector((0, 0, -1))).normalized()
    R1 = d0.rotation_difference(huong_moi.normalized()).to_matrix() @ R0
    Rp = o.parent.matrix_world.to_3x3().normalized()
    e = (Rp.inverted() @ R1).to_euler('XYZ')
    g = tuple(math.degrees(x) for x in e)
    r.xoay(ten, f, *g)
    return g


def nhip_bam(f0, f1, seed=3):
    # lặp lại đúng chuỗi nhịp của NV.bam_dien_thoai (cùng seed): [(khung, bên)]
    import random as _r
    rr = _r.Random(seed)
    f, ben, out = f0 + rr.randint(2, 6), 'P', []
    while f + 4 < f1:
        out.append((f, ben))
        f += rr.randint(5, 11)
        ben = 'T' if ben == 'P' else 'P'
    return out


def om_may(r, dt, f0, f1, nhip=()):
    sc = bpy.context.scene
    # máy đang nằm lệch ra sau lòng găng (cổ tay ở phía mặt màn hình ~6,8 cm): dời máy về phía mặt màn hình DT_LUI m,
    # để lòng găng ôm đúng cạnh máy; máy vẫn gắn cứng theo tay (dời theo trục của chính máy ở từng khung đã khoá)
    for kf in range(f0, f1 + 1):  # gan_dien_thoai khoá máy ở mọi khung f0..f1
        sc.frame_set(kf)
        dt.location = dt.location + dt.rotation_quaternion.to_matrix() @ Vector((0, -DT_LUI, 0))
        dt.keyframe_insert('location', frame=kf)
    sc.frame_set(f0)
    bpy.context.view_layer.update()
    M = dt.matrix_world
    C = M.translation
    X = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()  # lưng máy
    goc_cai = {}
    for b in ('T', 'P'):
        kn = r.x['ngon_' + b]
        Pk = kn.matrix_world.translation
        dau = 1 if (Pk - C).dot(X) > 0 else -1
        doc = (Pk - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        dich = C + doc + X * dau * OM_TRONG + Y * OM_SAU
        _xoay_khop_toi(r, 'ngon_' + b, f0, dich - Pk)
        bpy.context.view_layer.update()
        if 'omin' in arg('--dbg', '').split(','):
            Mi = M.inverted()
            print('OM-DBG khop', b, 'ngon', tuple(round(x, 4) for x in Mi @ Pk), 'cai', tuple(round(x, 4) for x in Mi @ r.x['cai_' + b].matrix_world.translation),
                  'tay', tuple(round(x, 4) for x in Mi @ r.x['tay_' + b].matrix_world.translation), 'dt', tuple(round(x, 4) for x in dt.dimensions), flush=True)
            for o in bpy.data.objects:
                if o.name.endswith(('ngon-gop-' + b, 'long-' + b, 'ngon-cai-' + b)):
                    ps = [Mi @ (o.matrix_world @ Vector(cn)) for cn in o.bound_box]
                    print('OM-DBG', o.name, *(f'{t} {min(getattr(q, t) for q in ps):.4f}..{max(getattr(q, t) for q in ps):.4f}' for t in 'xyz'), flush=True)
        kc = r.x['cai_' + b]
        Pc = kc.matrix_world.translation
        doc_c = (Pc - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        _xoay_khop_toi(r, 'cai_' + b, f0, C + doc_c + Vector((0, 0, 0)) + X * dau * CAI_TRONG - Y * CAI_NOI - Pc)  # đặt hờ trên mặt kính
        bpy.context.view_layer.update()
        goc_cai[b] = (kc, tuple(math.degrees(x) for x in kc.rotation_euler))
    for f, b in nhip:
        kc, g0 = goc_cai[b]
        # gập ngón cái về phía mặt màn hình (-Y của máy): quay quanh trục vuông góc giữa hướng ngón và pháp tuyến màn hình
        sc.frame_set(f)
        bpy.context.view_layer.update()
        R0 = kc.matrix_world.to_3x3().normalized()
        d0 = (R0 @ Vector((0, 0, -1))).normalized()
        nor = (dt.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()  # ngón cái ở trên mặt kính, nhấn về phía thân máy
        truc_ = d0.cross(nor)
        if truc_.length < 1e-4:
            continue
        from mathutils import Matrix as _M
        R1 = _M.Rotation(math.radians(CAI_GAP), 3, truc_.normalized()) @ R0
        Rp = kc.parent.matrix_world.to_3x3().normalized()
        g1 = tuple(math.degrees(x) for x in (Rp.inverted() @ R1).to_euler('XYZ', kc.rotation_euler))
        r.xoay('cai_' + b, f - 1, *g0, 'LINEAR')
        r.xoay('cai_' + b, f + 1, *g1, 'LINEAR')
        r.xoay('cai_' + b, f + 3, *g0, 'LINEAR')


def trang_tri_phong():
    B = loi.bm_mau(None)
    am = loi.sang('#FFC27A', 7.0, ten='bong-day-sau')
    day_toi = loi.vl('#0A0810', 0.5, ten='day-sau')
    pts = []
    for i in range(15):
        t = i / 14
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t)
        pts.append((x, 5.17, z))
        loi.cau(f'bong-day-sau{i}', 0.017, (x, 5.15, z - 0.02), am, seg=10)
    loi.duong_cong('day-den-sau', pts, 0.003, day_toi)
    for i, x in enumerate((-1.3, -0.62)):
        loi.den('POINT', (x, 5.0, 1.68), '#FFB870', 5.0, 0.15, bong=False, ten=f'day-sau-den{i}', that=False)
    trang = loi.vl('#EDE6DA', 0.7, ten='polaroid')
    for i, (t, c, g) in enumerate(((0.16, B['tim'], 6), (0.33, B['am'], -5), (0.67, B['lanh'], 4), (0.84, B['xanh_la'], -7))):
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t) - 0.1
        loi.hop(f'polaroid{i}', (0.1, 0.006, 0.12), (x, 5.185, z), trang, bo=0.004, xoay=(0, math.radians(g), 0))
        loi.hop(f'polaroid-anh{i}', (0.08, 0.004, 0.08), (x, 5.18, z + 0.012), loi.vl(loi.tron(c, B['nen'], 0.25), 0.8), bo=0.002,
                xoay=(0, math.radians(g), 0))
    # laptop mở trên giường, màn hình quay về nhân vật, sáng mờ
    vo = loi.vl('#3A3646', 0.4, kim=0.5, ten='laptop-vo')
    loi.hop('laptop-de', (0.32, 0.22, 0.014), (-1.32, 3.55, 0.56), vo, bo=0.006, xoay=(0, 0, math.radians(-28)))
    nap = loi.hop('laptop-nap', (0.32, 0.012, 0.21), (-1.37, 3.46, 0.665), vo, bo=0.006, xoay=(math.radians(-14), 0, math.radians(-28)))
    loi.hop('laptop-man', (0.29, 0.004, 0.18), (-1.366, 3.468, 0.665), loi.sang('#7FA6FF', 1.6, ten='laptop-man'), bo=0.002,
            xoay=(math.radians(-14), 0, math.radians(-28)))
    loi.den('AREA', (-1.35, 3.5, 0.68), '#8FB0FF', 2.5, 0.25, nhin=(-1.1, 3.9, 0.7), bong=False, ten='laptop-den', that=False)
    # chồng sách + kính trên tủ đầu giường
    for i, (h_, c, g) in enumerate(((0.035, B['tim'], 0), (0.03, B['am'], 8), (0.028, B['lanh'], -5))):
        loi.hop(f'sach{i}', (0.16, 0.11, h_), (0.34, 4.55, 0.5 + 0.035 * i + h_ / 2), loi.vl(c, 0.7), bo=0.004, xoay=(0, 0, math.radians(g)))
    # #106: đồng hồ dựng lại bo tròn mượt (bản cũ bậc thang), đặt chạm mặt tủ (mặt tủ z 0,50); ly nước vào khung cận đồng hồ
    cu = bpy.data.objects.get('dong-ho')
    if cu is not None:
        m_ = cu.active_material
        bpy.data.objects.remove(cu)
        import bmesh as _bm
        me = bpy.data.meshes.new('dong-ho')
        bm = _bm.new()
        _bm.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(loi.vl(arg('--dh-mau'), 0.35, ten='dong-ho-vo') if arg('--dh-mau') else m_)
        o = bpy.data.objects.new('dong-ho', me)
        o.scale = (0.13, 0.065, 0.075)
        o.location = (0.06, 4.3, 0.5375)
        loi.link(o)
        bpy.context.view_layer.objects.active = o
        bv = o.modifiers.new('bo', 'BEVEL')
        bv.width, bv.segments, bv.use_clamp_overlap = 0.016, 5, True
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True) if False else None
        for poly in me.polygons:
            poly.use_smooth = True
    so_ = bpy.data.objects.get('dong-ho-so')
    if so_ is not None:
        so_.location.z = 0.5375
        so_.location.y = 4.3 - 0.0335
    ly = bpy.data.objects.get('ly-nuoc')
    if ly is not None:
        ly.location.x, ly.location.y = 0.25, 4.27
    loi.den('POINT', (0.08, 4.16, 0.6), '#FFB070', float(arg('--dh-am', 4.0, float)), 0.05, bong=False, ten='dong-ho-am', that=False)
    if so_ is not None:  # số đồng hồ phát sáng làm nguồn (v10 hồng đục)
        for m in so_.data.materials:
            p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
            if p_ is not None:
                p_.inputs['Emission Strength'].default_value = max(p_.inputs['Emission Strength'].default_value, 1.0) * 3.0


def lam_dep_dt(dt):
    # lưng máy: màu hơi sáng hơn, bóng hơn, viền Fresnel xanh nhạt bắt sáng; cụm camera nhô ra ở lưng (lưng máy là +Y cục bộ)
    for m in bpy.data.materials:
        if m.name.startswith('dt-vo') and m.use_nodes:
            nt = m.node_tree
            p = nt.nodes.get('Principled BSDF')
            if p is None:
                continue
            p.inputs['Base Color'].default_value = (0.075, 0.068, 0.11, 1.0)
            p.inputs['Roughness'].default_value = 0.28
            lw = nt.nodes.new('ShaderNodeLayerWeight')
            lw.inputs['Blend'].default_value = 0.3
            mu = nt.nodes.new('ShaderNodeMath')
            mu.operation = 'MULTIPLY_ADD'  # viền Fresnel + ánh nền rất nhẹ: lưng máy không còn là lỗ đen
            mu.inputs[1].default_value = 1.6
            mu.inputs[2].default_value = 0.22
            nt.links.new(lw.outputs['Fresnel'], mu.inputs[0])
            nt.links.new(mu.outputs[0], p.inputs['Emission Strength'])
            p.inputs['Emission Color'].default_value = (0.45, 0.58, 1.0, 1.0)
    import bmesh as _bm
    ma = bpy.data.materials.new('dt-cam')
    ma.use_nodes = True
    ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.03, 1)
    ma.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.15
    ma2 = bpy.data.materials.new('dt-cam-vien')
    ma2.use_nodes = True
    ma2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.26, 1)
    ma2.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    ma2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
    for ten, vt, r, mat in (('dt-cum-cam', (-0.022, 0.0074, 0.060), 0.013, ma2), ('dt-kinh-1', (-0.022, 0.0092, 0.066), 0.0046, ma), ('dt-kinh-2', (-0.022, 0.0092, 0.054), 0.0046, ma)):
        bm = _bm.new()
        _bm.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=0.003)
        me = bpy.data.meshes.new(ten)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.materials.append(mat)
        o = bpy.data.objects.new(ten, me)
        o.parent = dt
        o.location = vt
        o.rotation_euler = (1.5708, 0, 0)
        loi.link(o)



def nhin_len(r, dau, than=(-3, 0, 0), vai=0.012):
    # tư thế ngồi cầm máy (IK, hai găng ôm máy) nhưng đầu ngẩng: tay giữ nguyên nên máy không trôi
    return dict(NVD.tu_the_cam_may(r, ngoi=True), dau=dau, than=than, vai=vai)

TEX_DT = TEXD / ('dt' if EN else 'danh-sach-ham-doc')
CHO_NGOI = (-0.85, 4.0, 0.51)  # mặt ga giường, sát đầu giường, nhìn -Y


def rs(v, h):
    """Điểm (x,y,z) hoặc ('H', dx, dy, dz) tương đối đầu nhân vật tại khung đầu cảnh."""
    return Vector(h) + Vector(v[1:]) if v and v[0] == 'H' else Vector(v)


def tao_nv_dam(c):
    """Đèn Lồng 3D đứng giữa đám đông bến xe (trong đầu), ngước nhìn bảng lật; `so` = khung đổi sang nét sợ, `quay` = (khung, độ) quay đầu nhìn máy."""
    d = c['nv_dam']
    f0, n = c['f0'], c['n']
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(d['vt'][0], d['vt'][1], 0.0), xoay_z=d['xoay'], ti_le=1.25)
    NV.dat_tu_the(r, 'dung', f0, dai=0)
    NV.dat_bieu_cam(r, 'so' if d.get('so_dau') else 'binh-thuong', f0, chop=False)
    NV.tho(r, f0, f0 + n + 4, chu_ky=3.4)
    NV.tu_chop(r, f0, f0 + n + 4, seed=9)
    NV.doi_trong_tam(r, f0, f0 + n)
    NV.quay_dau(r, f0 + d['cao'][0] + 4, ngang=0, cui=d['cao'][1])
    if d.get('so'):
        NV.dat_bieu_cam(r, 'so', f0 + d['so'])
    if d.get('quay_nguoi'):  # quay cả người từ hướng bảng sang hướng máy
        a, b, goc_dich = d['quay_nguoi']
        g = r.x['goc']
        for f, deg in ((f0, d['xoay']), (f0 + a, d['xoay']), (f0 + b, goc_dich)):
            g.rotation_euler[2] = math.radians(deg)
            g.keyframe_insert('rotation_euler', index=2, frame=f)
    if d.get('mo'):
        lam_mo_den(r, f0, n, *d['mo'])
    return r


def tat_den_ngu():
    """Đèn ngủ đầu giường tắt: hậu quả của việc gạt cầu dao trong phòng trực."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('den-ngu'):
            o.data.energy = 0.0
        if o.name.startswith('den-chao'):
            for m in o.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'EMISSION':
                        nd.inputs['Strength'].default_value *= 0.02
                    elif nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Emission Strength'].default_value *= 0.02


def doi_man_hinh(ten, phat):
    """Thay ảnh màn hình điện thoại bằng ảnh tiếng Việt của cuộn và hạ độ phát (không cháy trắng)."""
    img = bpy.data.images.load(str(GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex' / f'man-hinh-{ten}.png'), check_existing=True)
    for m in bpy.data.materials:
        if m.name.startswith('dt-man-hinh') and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    nd.image = img
                    nd.extension = 'CLIP'
                elif nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Emission Strength'].default_value = phat
                    nd.inputs['Roughness'].default_value = 1.0
                    nd.inputs['Specular IOR Level'].default_value = 0.0


class CauDao:
    """Gạt cầu dao lớn: tay gạt, hai lưỡi đồng và thanh nối xoay quanh trục ngang ở chân; đèn phòng trực tối dần sau cú gạt."""

    def __init__(self, f0, f1):
        bpy.context.view_layer.update()
        self.vat = [o for o in bpy.data.objects if o.name.startswith(('luoi-dao', 'thanh-noi', 'tay-cam'))]
        self.mw = {o.name: o.matrix_world.copy() for o in self.vat}
        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and o.name != 'cd-nhan']
        self.nhan = bpy.data.objects.get('cd-nhan')
        self.nhan0 = (self.nhan.data.energy, self.nhan.data.spot_size) if self.nhan else None
        w = bpy.context.scene.world
        self.nen = [(nd.inputs['Strength'], nd.inputs['Strength'].default_value) for nd in w.node_tree.nodes
                    if nd.type == 'BACKGROUND'] if w and w.use_nodes else []
        self.vol = [(nd.inputs['Density'], nd.inputs['Density'].default_value) for m in bpy.data.materials if m.use_nodes
                    for nd in m.node_tree.nodes if nd.type in ('PRINCIPLED_VOLUME', 'VOLUME_SCATTER') and 'Density' in nd.inputs]
        self.phat = []
        for m in bpy.data.materials:
            p_ = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            if p_ is not None and p_.inputs['Emission Strength'].default_value > 0:
                self.phat.append((p_.inputs['Emission Strength'], p_.inputs['Emission Strength'].default_value))
        self.f0, self.f1 = f0, f1

    def dat(self, i):
        from mathutils import Matrix
        t = max(0.0, min(1.0, (i - self.f0) / (self.f1 - self.f0)))
        t = t * t * (3 - 2 * t)
        piv = Vector((3.5, 2.02, 0.5))
        M = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(24 * t), 4, 'X') @ Matrix.Translation(-piv)
        for o in self.vat:
            o.matrix_world = M @ self.mw[o.name]
        u = max(0.0, min(1.0, (i - self.f1) / 4.0))
        k = 1.0 - 0.95 * u * u * (3 - 2 * u)
        for o, e in self.den:
            o.data.energy = e * k
        for inp, e in self.nen:
            inp.default_value = e * k
        for inp, e in self.vol:
            inp.default_value = e * (0.35 + 0.65 * k)
        if self.nhan0:  # đèn rọi: hẹp lại chỉ còn núm đỏ, bớt vệt trên tường
            self.nhan.data.energy = self.nhan0[0] * (1.0 - 0.55 * (1.0 - k) / 0.95)
            self.nhan.data.spot_size = self.nhan0[1] - (self.nhan0[1] - math.radians(9)) * (1.0 - k) / 0.95
        for inp, e in self.phat:
            inp.default_value = e * (1.0 - 0.9 * (1.0 - k) / 0.95)


S2_FIN = float(arg('--s2-fin', 0.12, float))
S2_MAT = tuple(float(x) for x in arg('--s2-mat', '0.30,0.24').split(','))  # (xa màn hình theo pháp tuyến, nâng cao) m ở khung đầu
S2_EASE = arg('--s2-ease', 'out')
S2_CONG = float(arg('--s2-cong', 0.34, float))
S2_P0 = tuple(float(x) for x in arg('--s2-p0', '0.62,0.34,0.20').split(','))
MANH_DT = float(arg('--manh-dt', 70.0, float))
MAT_PHU = float(arg('--mat-phu', 11.0, float))
VIEN6 = float(arg('--vien6', 10.0, float))


def tao_nv(c):
    """Đèn Lồng 3D (phần A) ngồi giường thật của phòng ngủ; tư thế theo cảnh. Trả (rig, đối tượng gối)."""
    f0, n = c['f0'], c['n']
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=CHO_NGOI, xoay_z=0)
    goi = next((o for o in bpy.data.objects if o.name.startswith('goi0')), None)
    k = c['nv']
    NV.dat_tu_the(r, 'ngoi-cam-may', f0, dai=0)
    NV.dat_bieu_cam(r, {'s6': 'so', 's7': 'buon', 's1': 'buon', 's2': 'buon'}.get(k, 'binh-thuong'), f0, chop=False)
    NV.tho(r, f0, f0 + n + 6, chu_ky=3.4)
    NV.tu_chop(r, f0, f0 + n + 6, seed=5)
    if k in ('s1', 's2'):
        NV.bam_dien_thoai(r, f0, f0 + n, seed=3)
        if k == 's1':
            NV.dat_tu_the(r, nhin_len(r, (-4, 4, 10)), f0 + 20, dai=17, da=0.10, vuot=0.05)
            NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 39, dai=15, da=0.05, vuot=0.03)
            r.chop = [c_ for c_ in r.chop if not (f0 + 16 <= c_[0] <= f0 + 44)] + [(f0 + 39, 3)]  # chớp sau khi đầu tới đỉnh
            r.ghi_mat()
    elif k == 's6':
        NV.bam_dien_thoai(r, f0, f0 + 14, seed=3)
        NV.dat_tu_the(r, nhin_len(r, (-6, 0, 0)), f0 + 6, dai=18)
        NV.dat_bieu_cam(r, 'buon', f0 + 34, dau=False)
        r.chop = [c_ for c_ in r.chop if not (f0 + 24 <= c_[0] <= f0 + 44)] + [(f0 + 31, 6)]
        r.ghi_mat()
        NV.tho_dai(r, f0 + 42, toc=0.62)
    elif k == 's7':
        NV.dat_tu_the(r, nhin_len(r, (-8, 6, 0)), f0, dai=0)
        NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 6, dai=16)  # buồn, cúi lại nhìn điện thoại (giữ máy trong tay)
        NV.tho_dai(r, f0 + 26, toc=0.62)  # thở dài sau khi đã cúi xong, không chồng lên chuyển tư thế
    bpy.context.scene.frame_set(f0)
    bpy.context.view_layer.update()
    if k == 's7':  # #92 viền lạnh từ cửa sổ cho thân và tay đỡ chìm
        AS.den(bpy.context.scene, 'vien-cua-so', 'AREA', (-1.7, 4.5, 1.3), '#7FA6FF', 22.0, size=0.7, nhin=(-0.85, 4.0, 0.9), bong=False, vol=0.0)
    if k in ('s1', 's7'):
        for o in bpy.data.objects:
            if o.name.startswith('led-tim'):
                if o.type == 'LIGHT':
                    o.data.energy *= 0.15
                elif o.type == 'MESH':
                    for m in o.data.materials:
                        p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
                        if p_ is not None:
                            p_.inputs['Emission Strength'].default_value *= 0.25
            if o.name.startswith('den-chao') and o.type == 'MESH':
                for m in o.data.materials:
                    for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                        if nd.type == 'BSDF_PRINCIPLED':
                            nd.inputs['Emission Strength'].default_value *= 0.45
                        elif nd.type == 'EMISSION':
                            nd.inputs['Strength'].default_value *= 0.45
    if k == 's6':  # #90 hạ dải đèn tím xuống sau vai, không cắt ngang má
        for o in bpy.data.objects:
            if o.name.startswith('led-tim') and o.type == 'MESH':
                o.location.z -= 0.45
    if k == 's6':  # #97 đèn phụ mềm cho mặt, giữ ánh đầu giảm dần
        hd = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
        AS.den(bpy.context.scene, 'mat-phu', 'AREA', tuple(hd + Vector((-0.9, -1.5, 0.55))), '#FFD9BC', MAT_PHU, size=0.9, nhin=tuple(hd), bong=False, vol=0.0)
        AS.den(bpy.context.scene, 'vien-cua-so6', 'AREA', (-1.7, 4.5, 1.3), '#7FA6FF', VIEN6, size=0.9, nhin=tuple(hd), bong=False, vol=0.0)
    for ten_, a_ in (('ngon', arg('--ngon', '')), ('cai', arg('--cai', ''))):
        if a_ and k in ('s1', 's2', 's7'):
            g_ = [float(x) for x in a_.split(',')]
            for b_, s_ in (('T', 1), ('P', -1)):
                r.xoay(f'{ten_}_{b_}', f0, g_[0], s_ * g_[1], s_ * g_[2])
    if c.get('mo'):
        lam_mo_den(r, f0, n, *c['mo'])
    return r


def bo_dien_thoai_phong():
    """Bỏ điện thoại đạo cụ trên đùi (thẻ 2D có điện thoại riêng trong tay) và hai đèn của nó."""
    for o in list(bpy.data.objects):
        if o.name.startswith('dien-thoai') or o.name.startswith('dt-'):
            bpy.data.objects.remove(o)


def them_den_dt(he_so):
    """Ánh màn hình điện thoại hắt lên mặt/ngực thẻ: đèn vùng lạnh nhỏ ngay trước ngực thẻ, nghiêng lên mặt."""
    if he_so <= 0:
        return
    sc = bpy.context.scene
    AS.den(sc, 'dt-sang', 'AREA', (-0.85, 3.72, 0.68), '#BFE8FF', 6.0 * he_so, size=0.14, nhin=(-0.85, 3.98, 1.08), bong=False, vol=0.0)
    AS.den(sc, 'dt-hat', 'POINT', (-0.85, 3.80, 0.62), '#A8E4FF', 2.0 * he_so, size=0.08, vol=0.0)


# ----------------------------------------------------------------------------- nền sống động (bến xe)
from song8 import Song  # noqa: E402
from tram11 import TayCauDao, TrucDem  # noqa: E402  (người phụ có dáng/mặt, phản ứng: ngáp, nhìn bảng, xem đồng hồ)


# ----------------------------------------------------------------------------- chạy
def goc_quay_z(v, deg):
    r = math.radians(deg)
    return Vector((v.x * math.cos(r) - v.y * math.sin(r), v.x * math.sin(r) + v.y * math.cos(r), v.z))


def dat_may_keyframe(cam, c):
    n = c['n']
    ma = c['may']
    p0, n0 = Vector(ma[0][1]), Vector(ma[0][2])
    p1, n1 = Vector(ma[-1][1]), Vector(ma[-1][2])
    wv = c.get('whip_vao')
    wr = c.get('whip_ra')
    sc = bpy.context.scene
    for i in range(n):
        t = ease(i / max(1, n - 1), c.get('ease', 'lin'))
        p = p0.lerp(p1, t)
        nh = n0.lerp(n1, t)
        d = nh - p
        yaw = 0.0
        if wv and i < wv[0]:
            u = (wv[0] - i) / wv[0]
            yaw = wv[1] * (u ** 1.6)
        if wr and i >= n - wr[0]:
            u = (i - (n - wr[0]) + 1) / wr[0]
            yaw = wr[1] * (u ** 1.6)
        if yaw:
            d = goc_quay_z(d, yaw)
        cam.location = p
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        k = c['f0'] + i
        cam.keyframe_insert('location', frame=k)
        cam.keyframe_insert('rotation_euler', frame=k)
        a, b = Vector(c['net'][0]), Vector(c['net'][1])
        ka, kb = c.get('net_khung', (0, n - 1))
        tn = ease((i - ka) / max(1, kb - ka), 'smooth')
        pn = a.lerp(b, tn)
        cam.data.dof.focus_distance = (pn - p).length
        cam.data.dof.keyframe_insert('focus_distance', frame=k)


def dat_may_pov(cam, dt, c):
    # góc qua vai phải nhân vật (thấy hai găng ôm máy) đẩy vào màn hình tới khi màn hình lấp đầy khung; máy đứng yên trong tay
    from mathutils import Matrix
    sc = bpy.context.scene
    n = c['n']
    luu = []
    for i in range(n):
        sc.frame_set(c['f0'] + i)
        bpy.context.view_layer.update()
        mw = dt.matrix_world
        luu.append((mw.translation.copy(), mw.to_quaternion()))
    # làm mượt vị trí/hướng máy theo cửa sổ 11 khung: ngón cái bấm làm máy rung nhẹ, máy quay không bám theo từng cú rung
    def lam_muot(i, w=5):
        ks = range(max(0, i - w), min(n, i + w + 1))
        Pm = sum((luu[j][0] for j in ks), Vector()) / len(ks)
        from mathutils import Quaternion
        q0 = luu[i][1]
        qs = [luu[j][1] if luu[j][1].dot(q0) >= 0 else -luu[j][1] for j in ks]
        qm = Quaternion((sum(x.w for x in qs), sum(x.x for x in qs), sum(x.y for x in qs), sum(x.z for x in qs))).normalized()
        return Pm, qm
    truoc = None
    sc.frame_set(c['f0'])
    bpy.context.view_layer.update()
    R = c['_rig']
    giu = {R.x[k_] for k_ in ('khuyu_T', 'khuyu_P', 'chan_T', 'chan_P') if k_ in R.x}
    for o in bpy.data.objects:  # góc nhìn thứ nhất: đầu, cổ, thân không hiện với máy quay (vẫn đổ bóng, vẫn hắt sáng); giữ cẳng tay, găng, chân
        p_, thay_tay = o, False
        while p_ is not None and p_ != R.x['goc']:
            thay_tay = thay_tay or p_ in giu
            p_ = p_.parent
        if p_ is not None and not thay_tay:
            o.visible_camera = False
            o.visible_shadow = False
        elif p_ is not None and thay_tay and o.type == 'MESH' and '-cang-' in o.name:
            sd = o.modifiers.new('min', 'SUBSURF')
            sd.levels = sd.render_levels = 2
            for poly in o.data.polygons:
                poly.use_smooth = True
    for i in range(n):
        k = c['f0'] + i
        P, q = lam_muot(i)
        nor = (q @ Vector((0, -1, 0))).normalized()
        len_ = (q @ Vector((0, 0, 1))).normalized()
        t = ease(i / max(1, n - 1), S2_EASE)
        cam.location = (P + nor * S2_MAT[0] + Vector((0, 0, S2_MAT[1]))).lerp(P + nor * S2_FIN, t)  # trên trục màn hình, đẩy vào
        fw = (P - cam.location).normalized()
        up = Vector((0, 0, 1)).lerp(len_, ease(t * 1.4, 'smooth')).normalized()
        z = -fw
        x = up.cross(z).normalized()
        y = z.cross(x)
        M = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
        cam.rotation_euler = M.to_euler('XYZ', truoc) if truoc is not None else M.to_euler()
        truoc = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=k)
        cam.keyframe_insert('rotation_euler', frame=k)
        cam.data.dof.focus_distance = (cam.location - P).length
        cam.data.dof.keyframe_insert('focus_distance', frame=k)


def chan_doan(r, f0, n):
    """In bước nhảy lớn nhất giữa hai khung liền của các điểm chính của rig (bắt nhảy tư thế 1 khung)."""
    sc = bpy.context.scene
    ten = ('tay_T', 'tay_P', 'dau_bc', 'khuyu_T', 'khuyu_P', 'vai_T', 'vai_P')
    truoc = None
    kq = []
    for f in range(f0, f0 + n):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        cur = {k: r.x[k].matrix_world.translation.copy() for k in ten}
        if truoc:
            kq.append((max((cur[k] - truoc[k]).length for k in ten), f))
        truoc = cur
    kq.sort(reverse=True)
    print('NHAY-TU-THE', [(round(a, 4), f) for a, f in kq[:6]], flush=True)


def lam_mo_den(r, f0, n, k0, k1):
    """Ánh đầu đèn lồng mờ dần từ k0 tới k1 (nhân hệ số tuyến tính theo khung) qua mọi khung của cảnh: đọc giá trị đã khoá rồi khoá lại
    từng khung nên mượt, không xung."""
    sc = bpy.context.scene
    nut = []
    for m in r.mat_mat:
        N = m.node_tree.nodes
        if 'den' in N:
            nut.append(N['den'].outputs[0])
    dl = r.den.data if r.den is not None else None
    luu = []
    for i in range(n):
        sc.frame_set(f0 + i)
        luu.append(([s_.default_value for s_ in nut], dl.energy if dl else 0.0))
    for i in range(n):
        h = k0 + (k1 - k0) * i / max(1, n - 1)
        vs, e = luu[i]
        for s_, v in zip(nut, vs):
            s_.default_value = v * h
            s_.keyframe_insert('default_value', frame=f0 + i)
        if dl:
            dl.energy = e * h
            dl.keyframe_insert('energy', frame=f0 + i)
    sc.frame_set(f0)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    c = CFG
    kw = dict(res=arg('--res', None, int), samples=arg('--samples', None, int))
    AS.cai_render(sc, BAC, **{k: v for k, v in kw.items() if v})
    loi.NGON_NGU = 'en' if EN else 'vi'
    kq = the_gioi.dung(c['gioi'], bien_the=c.get('bien_the'), tex={'led_tuyen': str(TEX_CHU / 'led-tuyen-en.png')} if EN else None)
    for vl, (loai, tl) in MAN_HINH.items():
        gan_tex_dong(vl, loai, tl)
    DBG = arg('--dbg', '').split(',')
    if 'quat' in DBG:
        for o in bpy.data.objects:
            if o.name.startswith('quat-'):
                o.hide_render = True
    nhan_phat(c.get('phat', 1.0))
    if c['gioi'] == 'phong_ngu_viet':
        trang_tri_phong()
    if SHOT == 's1b':
        for o in bpy.data.objects:
            if o.name.startswith('den-chao') and o.type == 'MESH':
                for m in o.data.materials:
                    for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                        if nd.type == 'BSDF_PRINCIPLED':
                            nd.inputs['Emission Strength'].default_value *= 0.12
                        elif nd.type == 'EMISSION':
                            nd.inputs['Strength'].default_value *= 0.12
    for o in bpy.data.objects:
        if o.name.startswith('quat-'):
            o.visible_shadow = False  # #100: cánh quạt không đổ bóng (bóng chớp theo từng khung)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.get('den_that'):
            o.data.energy *= c.get('den_that', 1.0)
    loi.bat_dau('cuon-' + SHOT) if False else None
    if c.get('bo_dt_phong'):
        bo_dien_thoai_phong()
    # nhân vật 3D (nếu cảnh có) rồi máy theo vị trí đầu
    r = tao_nv(c) if c.get('nv') else (tao_nv_dam(c) if c.get('nv_dam') else None)
    if c.get('den_ngu_tat'):
        tat_den_ngu()
    if c.get('den_nhan'):
        AS.den(sc, 'cd-nhan', 'SPOT', (3.0, 0.2, 2.4), '#FFB070', 900.0, size=0.08, nhin=(3.5, 1.85, 1.25), spot=24, blend=0.6, bong=True, vol=0.0)
    cd = CauDao(*[c['f0'] + x for x in c['cau_dao']]) if c.get('cau_dao') else None
    mano = None
    truc = None
    if cd:
        mano = TayCauDao(next(o for o in bpy.data.objects if o.name.startswith('tay-cam-nut')), c['f0'], vao=4, ra_tu=14, n=c['n'])
    elif c['gioi'] == 'tram_nao':
        truc = TrucDem()
    H = tuple(r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))) if r and c.get('nv') else (0, 0, 0)
    c = dict(c)
    c['may'] = [(t, tuple(rs(p, H)), tuple(rs(q, H))) for t, p, q in c['may']]
    c['net'] = (tuple(rs(c['net'][0], H)), tuple(rs(c['net'][1], H)))
    ma0 = c['may'][0]
    g = dict(vi_tri=ma0[1], nhin=ma0[2], tieu_cu=c['tieu_cu'], f=2.8, lay_net=c['net'][0])
    g.update(json.loads(arg('--cam-j', '{}')))
    cam = loi.may_theo_goi_y(g, ten='cam-' + SHOT)
    cam.data.clip_start = 0.01
    tam = Vector(H) if (r and c.get('nv')) else Vector(c['net'][0])
    dt = None
    if r and c.get('nv'):
        k = c['nv']
        f0, n = c['f0'], c['n']
        if k == 's7':
            vi = (r.x['tay_T'].matrix_world.translation + r.x['tay_P'].matrix_world.translation) / 2
            dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, manh_den=MANH_DT * (0.2 if k == 's2' else 1.0), khung_bam=f0)
        else:
            dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, manh_den=MANH_DT * (0.2 if k == 's2' else 1.0), khung_bam=f0)
            if c.get('man_hinh'):
                doi_man_hinh(c['man_hinh'], c.get('man_phat', 0.6))
    if dt is not None and (EN or c.get('man_hinh')):
        doi_man_hinh('nho-en11' if EN else c['man_hinh'], c.get('man_phat', 0.55))
    if dt is not None:
        lam_dep_dt(dt)
        if 'om' not in arg('--dbg', '').split(','):
            k_ = c['nv']
            nh_ = nhip_bam(c['f0'], c['f0'] + c['n']) if k_ in ('s1', 's2') else (nhip_bam(c['f0'], c['f0'] + 14) if k_ == 's6' else ())
            om_may(r, dt, c['f0'], c['f0'] + c['n'] + 4, nh_)
    song = Song(kq, c.get('song_ymin', -9.0)) if c.get('song') else None
    kqd = AS.ap_preset(sc, c['preset'], tam=tuple(tam), cam=cam, co=c.get('co', 1.0), muc=c.get('muc', 0.0),
                       suong=True, vien=c.get('vien', 0.0), vat_vien=[r.x['goc']] if r else None, ghi_de=c.get('ghi_de_preset'))
    AS.dof(cam, tuple(c['net'][0]), nhoe_px=c.get('nhoe', kqd['cfg']['nhoe_px']))
    cam.data.dof.use_dof = True
    ng = sc.compositing_node_group
    if ng is not None and ng.nodes.get('hat-w') is not None:
        w = ng.nodes['hat-w']
        for l1 in ng.links:
            if l1.from_node == w:
                sub = l1.to_node
                for l2 in ng.links:
                    if l2.from_node == sub and l2.to_node.bl_idname == 'ShaderNodeMath':
                        l2.to_node.inputs[1].default_value = 0.0
                        print('HAT-TAT', flush=True)
    if c.get('dt_pov'):
        c['_rig'] = r
        dat_may_pov(cam, dt, c)
    else:
        dat_may_keyframe(cam, c)
    if c.get('whip_vao') or c.get('whip_ra'):
        try:
            sc.render.use_motion_blur = True
            sc.render.motion_blur_shutter = c.get('shutter', 0.8)
        except AttributeError as e:
            print(f'CANH-BAO motion blur: {e}', flush=True)
    if '--dbg' in argv and r:
        chan_doan(r, c['f0'], c['n'])
    sc.frame_start, sc.frame_end = c['f0'], c['f0'] + c['n'] - 1
    tag = arg('--tag', '')
    d = OUT / (SHOT + tag)
    d.mkdir(parents=True, exist_ok=True)
    i0, i1 = arg('--tu', 0, int), arg('--den', c['n'] - 1, int)
    t0 = time.perf_counter()
    for i in range(i0, i1 + 1):
        k = c['f0'] + i
        sc.frame_set(k)
        if song:
            song.dat(k)
        if cd:
            cd.dat(k)
            mano.dat(i)
        if truc:
            truc.dat(k)
        if 'hat' not in arg('--dbg', '').split(','):
            AS.dat_khung_hat(sc, k)
        t = AS.render_khung(sc, d / f'f_{i:04d}.png', k)
        if (i - i0) % 10 == 0:
            print(f'KHUNG {SHOT} {i}/{c["n"]} {t:.2f}s', flush=True)
    print(f'THOI-GIAN {SHOT}: {(time.perf_counter() - t0) / (i1 - i0 + 1):.2f}s mỗi khung, {i1 - i0 + 1} khung, tổng {time.perf_counter() - t0:.0f}s '
          f'({sc.render.resolution_percentage}%, {sc.eevee.taa_render_samples} mẫu)', flush=True)


main()

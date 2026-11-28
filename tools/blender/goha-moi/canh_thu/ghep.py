"""Ghép thử: thế giới (B) + ánh sáng/hậu kỳ (D) + texture màn hình (C) + ma-nơ-canh giữ chỗ.

    blender -b --factory-startup --python-exit-code 1 -P ghep.py -- --gioi phong_ngu_viet --preset dem-mot-den --may trung
        [--bac thu|chot|nhap] [--res 50] [--samples 32] [--tag v1] [--out <thư mục>] [--cap ham|tim]
        [--muc 0] [--co 1] [--phat 1] [--den-that 1] [--nhoe 14] [--net ma-nom|lay-net|x,y,z]
        [--tam-z 0.9] [--nguon <tên đèn thật>] [--ghi-de '<json>'] [--may-json '<json>' ghi đè vi_tri/nhin/tieu_cu]
        [--khung 12] [--troi N --troi-tu-den] [--keo-net a,b] [--bo-tex]

Chỉ ĐỌC module the_gioi và anh_sang (không sửa). Đèn tạm của B không được gọi; đèn thật (den_that) giữ nguyên, có thể nhân
bằng --den-that; --nguon là tên đèn thật mà đèn "nguon" của preset gắn vào.
"""
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
GOC = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
import anh_sang as AS  # noqa: E402
import the_gioi  # noqa: E402
from the_gioi import loi  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


GIOI = arg('--gioi')
PRESET = arg('--preset')
MAY = arg('--may', 'trung')
BAC = arg('--bac', 'thu')
TAG = arg('--tag', 'v1')
OUT = Path(arg('--out', str(GOC / 'studio' / 'out' / 'goha-moi' / 'canh-thu' / 'render'))) / GIOI
CAP = arg('--cap', 'ham')
TEXD = GOC / 'studio' / 'out' / 'goha-moi' / 'ui' / 'tex'
KW = dict(res=arg('--res', None, int), samples=arg('--samples', None, int))

# (tên vật liệu của B) -> (loại texture C, tỉ lệ w/h của màn hình B)
MAN_HINH = {
    'man-hinh-ban': ('cot', 16 / 9),
    'man-dien-thoai': ('danh-sach', 540 / 1170, '-doc'),  # texture dọc của C, không cắt
    'man-hinh-nao': ('radar', 12 / 5),
    'mat-radar': ('radar', 1.0),
    'mat-cot': ('cot', 1.0),
    'man-hinh-quiz': ('danh-sach', 16 / 9),
    'tivi': ('danh-sach', 1920 / 800),
}
SO_KHUNG = {'cot': 60, 'radar': 90, 'song': 60, 'danh-sach': 120, 'dong-ho': 60}


def gan_tex_dong(ten_vl, loai, ti_le, hau=''):
    """Thay ảnh giữ chỗ của vật liệu `ten_vl` bằng chuỗi ảnh của C (cắt giữa cho đúng tỉ lệ), lặp liền."""
    thu_muc = TEXD / f'{loai}-{CAP}{hau}'
    dau = thu_muc / f'{loai}-{CAP}{hau}_0000.png'
    n = 0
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
            iu.frame_duration = SO_KHUNG[loai]
            iu.frame_start = 1
            iu.frame_offset = -1
            iu.use_cyclic = True
            iu.use_auto_refresh = True
            ti = ti_le / (16 / 9)  # màn hình / nguồn
            sx, sy = (min(1.0, ti), min(1.0, 1 / ti))
            tc = m.node_tree.nodes.new('ShaderNodeTexCoord')
            mp = m.node_tree.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (sx, sy, 1)
            mp.inputs['Location'].default_value = ((1 - sx) / 2, (1 - sy) / 2, 0)
            m.node_tree.links.new(tc.outputs['UV'], mp.inputs['Vector'])
            m.node_tree.links.new(mp.outputs['Vector'], nd.inputs['Vector'])
            n += 1
    return n


def tao_nv(huong, gioi, look, vi_tri, xoay_z, dz, ti_le, khung):
    """Nhân vật 3D của phần A (hướng `huong`) ở chỗ đứng của ma-nơ-canh, cầm điện thoại sáng (logic điện thoại chép từ nhan_vat/thu.py)."""
    from nhan_vat import khoi as K
    from nhan_vat import tao_nhan_vat, tho, tu_chop, tu_the, dat_bieu_cam
    rig = tao_nhan_vat(huong, gioi, look=look, vi_tri=(vi_tri[0], vi_tri[1], vi_tri[2] + dz), xoay_z=xoay_z, ti_le=ti_le)
    tu_the(rig, 'cam-dt', 1)
    dat_bieu_cam(rig, 'binh-thuong', 1, chop=False)
    tho(rig, 1, khung + 60)
    tu_chop(rig, 1, khung + 60, seed=7)
    bpy.context.scene.frame_set(khung)
    bpy.context.view_layer.update()
    pt = (rig.x['tay_T'].matrix_world.translation + rig.x['tay_P'].matrix_world.translation) / 2
    dau = rig.x['dau_bc'].matrix_world.translation
    vo = K.vuong_bo('dt', (0.045, 0.006, 0.08), K.mat_phat('dt-v', '#9C90C8', 0.6), n=5)
    mh = K.vuong_bo('dt-mh', (0.047, 0.002, 0.083), K.mat_phat('dt-mh-m', '#BFEFFF', 2.5), n=6)
    vo.location = pt + Vector((0, -0.045, 0.06)) * ti_le
    huong_v = (dau - vo.location).normalized()
    cam = bpy.context.scene.camera
    mat_mh = (huong_v * 0.45 + (cam.location - vo.location).normalized() * 0.55).normalized()
    q = (-mat_mh).to_track_quat('-Y', 'Z')
    vo.rotation_mode = mh.rotation_mode = 'QUATERNION'
    vo.rotation_quaternion = mh.rotation_quaternion = q
    mh.location = vo.location + mat_mh * 0.007
    mh.visible_shadow = False
    AS.den(bpy.context.scene, 'dt-sang', 'AREA', tuple(vo.location + huong_v * 0.02), '#BFEFFF', 14.0, size=0.09, nhin=tuple(dau), bong=True, vol=0.0)
    AS.den(bpy.context.scene, 'dt-hat', 'POINT', tuple(vo.location + mat_mh * 0.05 + Vector((0, -0.04, -0.02))), '#A8E4FF', 10.0, size=0.08, vol=0.0)
    return rig, dau


PX_M = 500  # thẻ 2D vẽ 5 px/cm, khung 1920x1080, chân x 960, đế y 1040
THE_W, THE_H, THE_CHAN = 1920, 1080, 1040


def tao_the(thu_muc, chan, nhin_ve, scale=1.0, phat=0.45):
    """Thẻ 2D (chuỗi PNG RGBA của the-2d/) dựng thành tấm phẳng đứng ở `chan`, quay về phía máy; nhận DOF, sương, bóng, đèn như vật 3D
    (logic chép từ tools/blender/canh-thu-lai-3d.py: alpha DITHERED, ảnh chuỗi lặp liền, màu ảnh cộng phát sáng nhẹ)."""
    import math
    files = sorted(Path(thu_muc).glob('*.png'))
    if not files:
        raise SystemExit(f'không có PNG trong {thu_muc}')
    w, h = THE_W / PX_M * scale, THE_H / PX_M * scale
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.name = 'the-2d'
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:
        v.co.y += (THE_CHAN - THE_H / 2) / PX_M * scale
    o.rotation_euler = (math.radians(90), 0, 0)
    d = Vector(nhin_ve) - Vector(chan)
    o.rotation_euler.z = math.atan2(d.x, -d.y)
    o.location = chan
    img = bpy.data.images.load(str(files[0]))
    img.source = 'SEQUENCE'
    img.alpha_mode = 'STRAIGHT'
    m = bpy.data.materials.new('the-2d-m')
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    u = t.image_user
    u.frame_duration, u.frame_start, u.frame_offset = len(files), 1, -1
    u.use_cyclic = True
    u.use_auto_refresh = True
    nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = phat
    p.inputs['Roughness'].default_value = 0.9
    o.data.materials.append(m)
    return o


def dien_thoai_cua_the_gioi(an, sang=1.0):
    """Điện thoại đạo cụ của B (`dien-thoai`: dt-man + dt-than). an=True: ẩn khỏi ảnh (khi nhân vật tự cầm điện thoại hay dán thẻ, tránh hộp lơ lửng).
    an=False: màn hình phát sáng mạnh + đèn nhỏ ngay mặt màn hình (điện thoại là ngọn đèn chính như s001)."""
    goc = bpy.data.objects.get('dien-thoai')
    if goc is None:
        return
    ds = [goc] + list(goc.children_recursive)
    if an:
        for o in ds:
            o.hide_render = True
            o.hide_viewport = True
        return
    for o in ds:
        for sl in o.material_slots:
            m = sl.material
            if m and m.name.startswith('man-dien-thoai') and m.use_nodes:
                m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5.0 * sang
    man = bpy.data.objects.get('dt-man')
    cam = bpy.context.scene.camera
    if man is None or cam is None:
        return
    bpy.context.view_layer.update()
    phap = (man.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    p0 = man.matrix_world.translation
    if phap.dot((cam.location - p0)) < 0:
        phap = -phap
    AS.den(bpy.context.scene, 'dt-sang-mat', 'POINT', tuple(p0 + phap * 0.04), '#BFEFFF', 9.0 * sang, size=0.04, vol=0.0)


def nhan_phat(he_so):
    if abs(he_so - 1) < 1e-6:
        return
    for m in bpy.data.materials:
        if m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p and p.inputs['Emission Strength'].default_value > 0:
                p.inputs['Emission Strength'].default_value *= he_so


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    AS.cai_render(sc, BAC, **{k: v for k, v in KW.items() if v})
    kq = the_gioi.dung(GIOI)
    tg = {}
    if '--bo-tex' not in argv:
        for vl, (loai, tl, *hau) in MAN_HINH.items():
            tg[vl] = gan_tex_dong(vl, loai, tl, *hau)
    nhan_phat(arg('--phat', 1.0, float))
    hs = arg('--den-that', 1.0, float)
    dthat = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT' and o.get('den_that')}
    for o in dthat.values():
        o.data.energy *= hs
    loi.bat_dau('canh-thu-' + GIOI)
    nv = arg('--nv')
    if nv or arg('--the'):
        nom = []
    else:
        nom = [loi.ma_nom(c['ten'], c['vi_tri'], c.get('xoay_z', 0), tu_the=c.get('tu_the', 'dung')) for c in kq['cho_dung'][:arg('--nom', 1, int)]]
    g = dict(kq['may'][MAY] if MAY in kq['may'] else kq['may']['troi']['tu'])
    g.update(json.loads(arg('--may-json', '{}')))
    cam = loi.may_theo_goi_y(g, ten='cam-' + MAY)
    dien_thoai_cua_the_gioi(bool(nv or arg('--the') or '--an-dt' in argv), arg('--dt-sang', 1.0, float))
    tam = Vector(kq['cho_dung'][0]['vi_tri']) + Vector((0, 0, arg('--tam-z', 0.9, float)))
    if nv:
        c0 = kq['cho_dung'][0]
        rig, dau_nv = tao_nv(nv, arg('--nv-gioi', 'nam'), arg('--nv-look'), c0['vi_tri'], c0.get('xoay_z', 0), arg('--nv-dz', 0.0, float),
                             arg('--nv-ti-le', 1.0, float), arg('--khung', g.get('khung') or kq.get('khung_chup', 1), int))
        nom = [rig.x['goc']]
        tam = Vector(dau_nv)
    the = arg('--the')
    if the:
        c0 = kq['cho_dung'][0]
        sc_the = arg('--the-ti-le', 0.8, float)
        chan = (c0['vi_tri'][0], c0['vi_tri'][1], c0['vi_tri'][2] + arg('--nv-dz', -0.3, float))
        tao_the(GOC / 'studio' / 'out' / 'goha-moi' / 'the-2d' / the, chan, tuple(cam.location), sc_the, arg('--the-phat', 0.45, float))
        tam = Vector(chan) + Vector((0, 0, 1.2 * sc_the))
        nom = []
    ten_nguon = arg('--nguon')
    nguon = dthat[ten_nguon] if ten_nguon else None
    if nguon is None:
        nguon = None  # preset tự đặt đèn nguồn theo vị trí tương đối
    ghi_de = json.loads(arg('--ghi-de', '{}')) or None
    kqd = AS.ap_preset(sc, PRESET, tam=tuple(tam), cam=cam, nguon=nguon, co=arg('--co', 1.0, float),
                       muc=arg('--muc', 0.0, float), suong=('--khong-suong' not in argv), ghi_de=ghi_de,
                       vien=arg('--vien', 0.0, float), vat_vien=nom or None)
    nt = arg('--net', 'lay-net')
    if nt == 'ma-nom':
        net = tuple(tam)
    elif nt == 'lay-net':
        net = tuple(g['lay_net'])
    else:
        net = tuple(float(x) for x in nt.split(','))
    nhoe = arg('--nhoe', kqd['cfg']['nhoe_px'], float)
    if '--khong-dof' not in argv:
        AS.dof(cam, net, nhoe_px=nhoe)
    OUT.mkdir(parents=True, exist_ok=True)
    if '--luu-blend' in argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f'{TAG}.blend'))
    nk = arg('--troi', 0, int)
    if not nk:
        kh = arg('--khung', g.get('khung') or kq.get('khung_chup', 1), int)
        for i in range(int(arg('--so-khung', 1, int))):
            AS.dat_khung_hat(sc, kh + i)
            t = AS.render_khung(sc, OUT / (f'{TAG}-{MAY}.png' if arg('--so-khung', 1, int) == 1 else f'{TAG}-{MAY}-{i}.png'), kh + i)
            print(f'THOI-GIAN {GIOI}/{PRESET}/{MAY} khung {kh + i}: {t:.2f}s ({sc.render.resolution_percentage}%, {sc.eevee.taa_render_samples} mẫu)', flush=True)
        return
    # máy trôi + kéo nét: từ góc `MAY` tới điểm `--den-vt x,y,z --den-nhin x,y,z`
    p0, n0 = Vector(g['vi_tri']), Vector(g['nhin'])
    p1 = Vector(float(x) for x in arg('--den-vt').split(','))
    n1 = Vector(float(x) for x in arg('--den-nhin').split(','))
    kh0 = arg('--khung', 1, int)
    vat_a = Vector(float(x) for x in arg('--net-a').split(','))
    vat_b = Vector(float(x) for x in arg('--net-b').split(','))
    ka, kb = (int(x) for x in arg('--keo-net', f'{kh0 + 40},{kh0 + 90}').split(','))
    sc.frame_start, sc.frame_end = kh0, kh0 + nk - 1
    cam.animation_data_clear()
    loi.may_troi(cam, tuple(p0), tuple(p1), nk - 1, kh0, tuple(n0), tuple(n1))
    cam.data.dof.focus_distance = 1.0
    # kéo nét theo khung: khoảng cách từ máy (đang trôi) tới vật tại từng khung
    cam.data.dof.focus_object = None
    for k in range(kh0, kh0 + nk):
        sc.frame_set(k)
        AS.net_tai_khung(cam, k, vat_a, vat_b, ka, kb)
        cam.data.dof.keyframe_insert('focus_distance', frame=k)
    d = OUT / f'video-{TAG}'
    d.mkdir(exist_ok=True)
    t0 = time.perf_counter()
    for k in range(kh0, kh0 + nk):
        AS.dat_khung_hat(sc, k)
        AS.render_khung(sc, d / f'f_{k:04d}.png', k)
        if (k - kh0) % 10 == 0:
            print(f'KHUNG {k - kh0}/{nk} {time.perf_counter() - t0:.0f}s', flush=True)
    print(f'THOI-GIAN video {nk} khung: {(time.perf_counter() - t0) / nk:.2f}s mỗi khung', flush=True)


main()

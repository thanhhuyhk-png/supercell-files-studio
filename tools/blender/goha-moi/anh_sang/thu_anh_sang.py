"""Cảnh thử trung tính cho bộ ánh sáng: một phòng hở (sàn + 2 tường, không trần) có vài khối đạo cụ nhẵn, một màn hình phát
sáng, đèn bàn, nút phát sáng, ô cửa sổ ấm và một ma-nơ-canh xám ~1,1 m. Áp từng preset và render.

Chạy:
  <THU_MUC_TOOLS>/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P thu_anh_sang.py -- \
      --preset dem-mot-den|phong-lon-suong|san-khau|ngoai-troi-dem|can-mat|all --out <thư mục> [--bac thu|chot|nhap]
      [--tag vong1] [--muc 0] [--khong-suong] [--khong-dof] [--thoi-gian 3] [--tuy 'json ghi đè preset']
Ghi: <out>/<tag>-<preset>.png và <out>/<tag>-<preset>.json (số giây render). --thoi-gian N: render thêm N khung chuyển động
(máy đi chậm) để đo thời gian trung bình mỗi khung sau khung đầu (khung đầu có biên dịch shader).
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import anh_sang as AS  # noqa: E402
from anh_sang.nen import hexrgb  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


# ------------------------------------------------------------------ dựng khối
def vl(ten, mau, rough=0.7, phat=None, manh=0.0):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(mau)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.3
    if phat:
        p.inputs['Emission Color'].default_value = hexrgb(phat)
        p.inputs['Emission Strength'].default_value = manh
    return m


def them(sc, ten, me, m, loc, rot=(0, 0, 0), bevel=0.0, mem=True, cha=None):
    me.materials.append(m)
    o = bpy.data.objects.new(ten, me)
    o.location, o.rotation_euler = loc, rot
    sc.collection.objects.link(o)
    if mem:
        me.shade_smooth()
    if bevel:
        b = o.modifiers.new('bv', 'BEVEL')
        b.width, b.segments = bevel, 3
    if cha is not None:
        o.parent = cha
    return o


def khoi(sc, ten, size, loc, m, bevel=0.02, rot=(0, 0, 0), cha=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return them(sc, ten, me, m, loc, rot, bevel, mem=False, cha=cha)


def cau(sc, ten, r, loc, m, cha=None, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=r)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    o = them(sc, ten, me, m, loc, cha=cha)
    o.scale = scale
    return o


def tru(sc, ten, r, h, loc, m, r2=None, rot=(0, 0, 0), cha=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    return them(sc, ten, me, m, loc, rot, bevel, cha=cha)


def ma_no_canh(sc):
    """Ma-nơ-canh xám ~1,1 m; trả về đối tượng đầu (để lấy nét)."""
    # ma-nơ-canh xám ~1,1 m
    xam = vl('xam', '#8E8E94', 0.55)
    goc = bpy.data.objects.new('ma-no-canh', None)
    sc.collection.objects.link(goc)
    goc.location, goc.rotation_euler = (0.3, -0.3, 0), (0, 0, math.radians(-12))
    for dx in (-0.07, 0.07):
        tru(sc, 'chan', 0.055, 0.46, (dx, 0, 0.23), xam, cha=goc)
    tru(sc, 'than', 0.16, 0.42, (0, 0, 0.66), xam, r2=0.13, cha=goc)
    cau(sc, 'vai', 0.17, (0, 0, 0.84), xam, cha=goc, scale=(1.05, 0.62, 0.4))
    for dx in (-0.2, 0.2):
        tru(sc, 'tay', 0.04, 0.4, (dx, 0, 0.64), xam, cha=goc)
    return cau(sc, 'dau', 0.12, (0, 0, 0.98), xam, cha=goc, scale=(0.9, 0.95, 1.08))


def dung_canh(sc):
    """Trả về dict các đối tượng cần dùng: nv (đầu ma-nơ-canh), den_ban, nut, cua_so, man_hinh (vật liệu để bật/tắt)."""
    kq = {}
    san = vl('san', '#2E2C40', 0.75)
    tuong = vl('tuong', '#3C3048', 0.8)
    khoi(sc, 'san', (12, 12, 0.2), (0, 1, -0.1), san, 0.0)
    khoi(sc, 'tuong-sau', (12, 0.2, 4.2), (0, 4.6, 2.1), tuong, 0.0)
    khoi(sc, 'tuong-trai', (0.2, 12, 4.2), (-4.6, 1, 2.1), tuong, 0.0)
    khoi(sc, 'tuong-phai', (0.2, 12, 4.2), (4.6, 1, 2.1), tuong, 0.0)
    # giường + gối
    khoi(sc, 'giuong', (2.0, 1.1, 0.45), (-2.8, 3.8, 0.22), vl('giuong', '#5A6AA8', 0.8), 0.08)
    khoi(sc, 'goi', (0.7, 0.4, 0.14), (-3.2, 4.0, 0.52), vl('goi', '#E0C0B0', 0.8), 0.06)
    # bàn + đèn bàn
    ban = vl('ban', '#8A6A58', 0.6)
    khoi(sc, 'mat-ban', (1.3, 0.7, 0.06), (-1.6, 1.3, 0.74), ban, 0.02)
    for i, (x, y) in enumerate(((-0.55, -0.28), (0.55, -0.28), (-0.55, 0.28), (0.55, 0.28))):
        khoi(sc, f'chan-ban{i}', (0.06, 0.06, 0.72), (-1.6 + x, 1.3 + y, 0.36), ban, 0.01)
    metal = vl('de-den', '#2A2A32', 0.4)
    tru(sc, 'de-den', 0.12, 0.03, (-1.6, 1.3, 0.79), metal)
    tru(sc, 'than-den', 0.015, 0.3, (-1.6, 1.3, 0.94), metal)
    bong = vl('bong', '#FFD9A0', 1.0, '#FFB870', 0.0)
    kq['bong'] = cau(sc, 'bong-den', 0.05, (-1.6, 1.3, 1.12), bong)
    tru(sc, 'chup-den', 0.16, 0.2, (-1.6, 1.3, 1.16), vl('chup', '#C0584A', 0.7), r2=0.07).visible_shadow = False
    kq['den_ban'] = kq['bong']
    kq['bong'].visible_shadow = False  # vật phát sáng chứa đèn bên trong: không được chặn ánh sáng của chính nó
    # màn hình
    khoi(sc, 'khung-man-hinh', (1.0, 0.06, 0.62), (1.9, 3.3, 1.35), vl('khung-mh', '#1A1A22', 0.4), 0.02)
    khoi(sc, 'chan-mh', (0.12, 0.1, 0.45), (1.9, 3.35, 0.78), vl('chan-mh', '#1A1A22', 0.4), 0.01)
    m = bpy.data.materials.new('man-hinh')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = hexrgb('#35D7C8')
    br.inputs['Color2'].default_value = hexrgb('#0A2A5A')
    br.inputs['Mortar'].default_value = hexrgb('#06101E')
    br.inputs['Scale'].default_value = 9.0
    br.inputs['Mortar Size'].default_value = 0.06
    br.inputs['Brick Width'].default_value = 0.9
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 1.2
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(0.9, 0.5, 1.0), verts=bm.verts)
    me = bpy.data.meshes.new('man-hinh')
    bm.to_mesh(me)
    bm.free()
    kq['man_hinh'] = them(sc, 'man-hinh', me, m, (1.9, 3.26, 1.35), rot=(math.pi / 2, 0, 0), mem=False)
    kq['mh_vl'] = m
    # nút phát sáng (như nút bấm đỏ-cam của phòng điều khiển)
    khoi(sc, 'bap-nut', (0.5, 0.5, 0.45), (1.0, -1.1, 0.22), vl('bap-nut', '#2A2A32', 0.5), 0.04)
    kq['nut'] = cau(sc, 'nut', 0.2, (1.0, -1.1, 0.5), vl('nut', '#FF9060', 0.6, '#FF7A45', 0.0), scale=(1, 1, 0.55))
    kq['nut'].visible_shadow = False
    # cửa sổ ấm trên tường sau
    kq['cua_so'] = khoi(sc, 'cua-so', (0.9, 0.04, 1.1), (-0.2, 4.47, 1.7), vl('cua-so', '#FFD090', 1.0, '#FFB070', 0.0), 0.0)
    kq['cua_so'].visible_shadow = False
    # đạo cụ nhẵn khác
    cau(sc, 'bong-tron', 0.3, (-0.9, -0.5, 0.3), vl('bong-tron', '#6B8AA8', 0.55))
    tru(sc, 'non', 0.28, 0.6, (-2.2, -0.1, 0.3), vl('non', '#A86B7A', 0.6), r2=0.0)
    khoi(sc, 'hop', (0.5, 0.5, 0.5), (2.7, -0.2, 0.25), vl('hop', '#7AA89A', 0.6), 0.04, rot=(0, 0, 0.5))
    tru(sc, 'tham', 1.5, 0.03, (0.5, 0.9, 0.015), vl('tham', '#6A2A3C', 0.9))
    khoi(sc, 'ke-1', (1.6, 0.4, 0.9), (3.4, 4.3, 0.45), vl('ke', '#5A4A64', 0.7), 0.03)
    khoi(sc, 'ke-2', (0.4, 0.4, 0.4), (3.0, 4.3, 1.1), vl('ke2', '#E0A858', 0.6), 0.04)
    cau(sc, 'cay-la', 0.28, (3.8, 3.5, 1.0), vl('la', '#4A8A5A', 0.7))
    tru(sc, 'chau', 0.2, 0.4, (3.8, 3.5, 0.2), vl('chau', '#B0604A', 0.7), r2=0.15)
    kq['nv'] = ma_no_canh(sc)
    # điện thoại phát sáng trong tay ma-nơ-canh (nguồn sáng của preset can-mat)
    kq['phone'] = khoi(sc, 'dien-thoai', (0.09, 0.012, 0.17), (0.3, -0.58, 0.72), vl('phone', '#5FC8BC', 0.5, '#35D7C8', 0.0), 0.006,
                       rot=(-0.55, 0, math.radians(-12)))
    kq['phone'].visible_shadow = False
    return kq


def vl_cua_so(ten, quy_mo):
    """Mặt toà nhà: nền tối + lưới cửa sổ vàng ấm, mỗi ô sáng ngẫu nhiên (Brick: màu mỗi viên khác nhau), phát sáng."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb('#1A2030')
    p.inputs['Roughness'].default_value = 0.8
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = hexrgb('#FFC878')
    br.inputs['Color2'].default_value = (0, 0, 0, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    br.inputs['Scale'].default_value = quy_mo * 0.6
    br.inputs['Mortar Size'].default_value = 0.15
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Bias'].default_value = 0.35
    br.inputs['Brick Width'].default_value = 0.5
    br.inputs['Row Height'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)  # lưới cửa sổ nằm trên mặt hướng -Y (trục X–Z)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 4.0
    return m


def dung_ngoai(sc):
    """Cảnh ngoài trời đêm tối giản: mặt đất, 6 khối nhà có cửa sổ sáng, cột đèn ấm, ma-nơ-canh. Trời do preset đặt."""
    kq = {}
    khoi(sc, 'dat', (80, 80, 0.2), (0, 20, -0.1), vl('dat', '#1C2230', 0.85), 0.0)
    nha = ((-9, 12, 5.0, 4.0), (-3.5, 15, 8.5, 3.5), (2.5, 13, 6.0, 4.5), (8.5, 16, 10.0, 4.0), (14, 12, 4.5, 4.0), (-15, 14, 7.0, 4.5))
    for i, (x, y, h, w) in enumerate(nha):
        khoi(sc, f'nha{i}', (w, 3.0, h), (x, y, h / 2), vl_cua_so(f'nha{i}', 7 + i), 0.0)
    # cột đèn + bóng ấm (nguồn thật)
    metal = vl('cot', '#202028', 0.5)
    tru(sc, 'cot-den', 0.04, 2.4, (-1.6, 1.0, 1.2), metal)
    kq['bong'] = cau(sc, 'bong-cot', 0.1, (-1.6, 1.0, 2.5), vl('bong-cot', '#FFD9A0', 1.0, '#FFB870', 30.0))
    kq['bong'].visible_shadow = False
    kq['den_ban'] = kq['bong']
    kq['nv'] = ma_no_canh(sc)
    cau(sc, 'bong-tron', 0.3, (-0.9, -0.5, 0.3), vl('bong-tron', '#6B8AA8', 0.55))
    khoi(sc, 'hop', (0.5, 0.5, 0.5), (2.7, -0.2, 0.25), vl('hop', '#7AA89A', 0.6), 0.04, rot=(0, 0, 0.5))
    return kq


def may(sc, kieu):
    cd = bpy.data.cameras.new('cam')
    cd.clip_end = 500
    o = bpy.data.objects.new('cam', cd)
    sc.collection.objects.link(o)
    sc.camera = o
    if kieu == 'ngoai':  # nhìn hơi ngẩng để thấy trời, nhà phía sau
        cd.lens = 24
        o.location, nhin = Vector((0.0, -5.0, 1.2)), Vector((0.0, 9.0, 3.2))
    elif kieu == 'can':  # cận nhân vật: đầu + vai
        cd.lens = 55
        o.location, nhin = Vector((0.9, -3.4, 1.05)), Vector((0.3, -0.3, 0.8))
    else:
        cd.lens = 26
        o.location, nhin = Vector((0.0, -4.4, 1.5)), Vector((0.1, 0.8, 0.95))
    o.rotation_euler = (nhin - o.location).to_track_quat('-Z', 'Y').to_euler()
    return o


def bat_sang(vat, manh):
    vat.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = manh


# bật/tắt vật phát sáng theo preset: (bóng đèn, nút, cửa sổ, màn hình)
SANG = {
    'dem-mot-den': (30.0, 0.0, 0.0, 0.6, 0.0),   # thêm: điện thoại
    'phong-lon-suong': (0.0, 6.0, 0.0, 2.0, 0.0),
    'san-khau': (0.0, 0.0, 0.0, 0.0, 0.0),
    'ngoai-troi-dem': (30.0, 0.0, 6.0, 0.0, 0.0),
    'can-mat': (0.0, 0.0, 0.0, 0.0, 3.0),
}
NGUON = {'dem-mot-den': 'den_ban', 'phong-lon-suong': 'nut', 'ngoai-troi-dem': 'den_ban', 'can-mat': 'phone'}
KIEU_MAY = {'can-mat': 'can'}


def chay(ten, out, tag):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    AS.cai_render(sc, arg('--bac', 'thu'), res=arg('--res', None, int), samples=arg('--mau', None, int))
    ngoai = ten == 'ngoai-troi-dem'
    kq = dung_ngoai(sc) if ngoai else dung_canh(sc)
    cam = may(sc, 'ngoai' if ngoai else KIEU_MAY.get(ten, 'rong'))
    if not ngoai:
        for vat, v in zip(('den_ban', 'nut', 'cua_so', 'phone'), SANG[ten][:3] + (SANG[ten][4],)):
            bat_sang(kq[vat], v)
        kq['mh_vl'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = SANG[ten][3]
    ghi_de = json.loads(arg('--tuy', '{}'))
    nguon = kq[NGUON[ten]] if ten in NGUON else None
    a = AS.ap_preset(sc, ten, tam=(0.3, -0.3, 0.8), cam=cam, nguon=nguon, muc=arg('--muc', 0.0, float),
                     suong='--khong-suong' not in argv, ghi_de=ghi_de,
                     vien=arg('--vien', 0.0, float), vat_vien=bpy.data.objects['ma-no-canh'] if arg('--vien', 0.0, float) > 0 else None)
    if '--vien-mat' in argv:
        print('VIEN-MAT', AS.vien_mat(bpy.data.objects['ma-no-canh'], a['cfg']['mau_am'] if False else '#FFE2A8', manh=3.0, mu=3.0), flush=True)
    if '--khong-dof' not in argv:
        AS.dof(cam, kq['nv'], fstop=arg('--fstop', None, float), nhoe_px=arg('--nhoe', a['cfg']['nhoe_px'], float) if '--fstop' not in argv else None)
    out.mkdir(parents=True, exist_ok=True)
    AS.dat_khung_hat(sc, 1)
    giay = AS.render_khung(sc, out / f'{tag}-{ten}.png', 1)
    ket = dict(preset=ten, giay_khung_dau=round(giay, 2), res=sc.render.resolution_percentage,
               mau=sc.eevee.taa_render_samples, suong=a['suong'] is not None, dof=cam.data.dof.use_dof)
    n = arg('--thoi-gian', 0, int)
    if n:
        ds = []
        base = cam.location.copy()
        for k in range(2, 2 + n):  # máy đi chậm theo hàm của số khung
            cam.location = base + Vector((0.02 * (k - 1), 0.0, 0.0))
            AS.dat_khung_hat(sc, k)
            ds.append(AS.render_khung(sc, out / f'_tg-{ten}.png', k))
        ket['giay_cac_khung_sau'] = [round(x, 2) for x in ds]
        ket['giay_tb_khung_sau'] = round(sum(ds) / len(ds), 2)
    (out / f'{tag}-{ten}.json').write_text(json.dumps(ket, ensure_ascii=False, indent=1), encoding='utf-8')
    print('XONG', json.dumps(ket, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    p = arg('--preset', 'all')
    out = Path(arg('--out', '<THU_MUC_DU_AN>/studio/out/goha-moi/anh-sang/thu'))
    tag = arg('--tag', 'vong1')
    if p == 'all':
        # mỗi lần chạy Blender chỉ một preset: gọi lại chính script này bằng tiến trình con, lần lượt (1 tiến trình Blender)
        import subprocess
        for ten in AS.ten_presets():
            t0 = time.perf_counter()
            subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', __file__, '--',
                            *[a for a in argv if a not in ('--preset', 'all')], '--preset', ten], check=True)
            print(f'{ten}: {time.perf_counter() - t0:.1f}s cả tiến trình', flush=True)
    else:
        chay(p, out, tag)

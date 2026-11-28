"""Bảng thử Đèn Lồng chốt (nhân vật chính, 3D khối). Chạy trong Blender, mỗi lần một phần:

  blender -b --factory-startup --python-exit-code 1 -P thu_chot.py -- --phan <phan> [--res 100] [--samples 48]
Phần: xoay, bieu-cam, bong, dt360 (dùng lại thu.py), can-toi (ngồi giường thật, điện thoại là nguồn sáng chính),
ngoi-5s (bấm điện thoại → ngẩng lên lo → thở dài → ôm gối, 150 khung 50 %), di-3s (nam và nữ đi bộ, 90 khung 50 %).
Ảnh ghi vào studio/out/goha-moi/nhan-vat/den-long-chot/<phan>/.
"""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

GOC = Path(__file__).resolve().parents[4]
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PHAN = argv[argv.index('--phan') + 1] if '--phan' in argv else 'can-toi'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'nhan-vat' / 'den-long-chot' / PHAN
RA.mkdir(parents=True, exist_ok=True)
sys.argv += ['--huong', 'den-long', '--ra', str(RA)]  # thu.py đọc tham số khi import
sys.path.insert(0, str(Path(__file__).resolve().parent))
import thu  # noqa: E402
from thu import K, NV, den, may, sc  # noqa: E402

TEX = GOC / 'studio' / 'out' / 'goha-moi' / 'ui' / 'tex' / 'danh-sach-tim-doc'
TEX_HAM = GOC / 'studio' / 'out' / 'goha-moi' / 'ui' / 'tex' / 'danh-sach-ham-doc'
NEM = 0.45  # mặt nệm


def giuong(cx=0.0, cy=0.0):
    """Giường thật: khung gỗ, nệm, hai gối dựa đầu giường, chăn trùm từ hông xuống chân; vật liệu thường (không cel)."""
    m = lambda ten, mau, nham=0.8: K.mat_mo(ten, mau, nham=nham, cel=False)  # noqa: E731
    vat = {}
    vat['khung'] = K.vuong_bo('g-khung', (0.78, 1.08, 0.16), m('g-go', '#4A3226', 0.5), n=6)
    vat['khung'].location = (cx, cy - 0.55, 0.18)
    vat['nem'] = K.vuong_bo('g-nem', (0.74, 1.04, 0.1), m('g-nem', '#D8D2CC'), n=4)
    vat['nem'].location = (cx, cy - 0.55, NEM - 0.1)
    vat['dau'] = K.vuong_bo('g-dau', (0.8, 0.05, 0.5), m('g-go2', '#4A3226', 0.5), n=6)
    vat['dau'].location = (cx, cy + 0.5, 0.62)
    for i, x in enumerate((-0.36, 0.36)):
        g = K.vuong_bo(f'g-goi-{i}', (0.28, 0.1, 0.16), m('g-goi', '#E8E0D6'), n=2.6)
        g.location = (cx + x, cy + 0.36, NEM + 0.16)
        g.rotation_euler = (math.radians(-18), 0, 0)
        vat[f'goi{i}'] = g
    # chăn: phẳng phía chân, gợn sóng mềm, mép gập ga trắng ở trên
    vat['chan'] = K.vuong_bo('g-chan', (0.8, 0.62, 0.14), m('g-chan', '#3C4466', 0.85), n=3,
                             bien=lambda x, y, z: (x, y, z + 0.05 * math.sin(x * 6 + y * 3) * max(0.0, z) + 0.35 *
                                                   max(0.0, z) * max(0.0, 0.6 - abs(x))))
    vat['chan'].location = (cx, cy - 0.78, NEM + 0.08)
    return vat


def phong_ngu_toi():
    """Phòng ngủ tối: tường, sàn, cửa sổ ánh trăng lạnh rất dịu (phụ), trời xanh đêm. Nguồn chính là điện thoại."""
    tuong = K.vuong_bo('tuong', (4, 0.05, 2), K.mat_mo('tuong', '#3E3F52', nham=0.95, cel=False), n=8)
    tuong.location = (0, 0.62, 1.5)
    san = K.vuong_bo('san', (4, 4, 0.05), K.mat_mo('san', '#3A2C26', nham=0.7, cel=False), n=8)
    san.location = (0, -1.5, -0.05)
    cs = K.vuong_bo('cua-so', (0.32, 0.02, 0.4), K.mat_phat('cua-so-m', '#5C78C0', 1.2), n=6)
    cs.location = (-1.25, 0.58, 1.55)
    den('AREA', (-1.25, 0.3, 1.55), '#8C9CC8', 45, 0.8, nhin=(0.2, -0.8, 0.7))
    den('AREA', (1.8, -1.6, 2.0), '#7C84A8', 110, 2.5, nhin=(0, 0, 0.8), bong=False)
    thu.the_gioi('#262838', 5.4)


def chup(ten, khung=1):
    thu.chup(ten, khung)


def ngoi_giuong(gioi, x=0.0, y=0.0, khung=1):
    r = NV.tao_nhan_vat('den-long', gioi, vi_tri=(x, y + 0.05, NEM), xoay_z=0)
    NV.dat_tu_the(r, 'ngoi-cam-dt', khung, dai=0)
    return r


def phan_can_toi():
    thu.cai_render(res=100)
    phong_ngu_toi()
    giuong()
    for gioi in ('nam', 'nu'):
        r = ngoi_giuong(gioi)
        NV.dat_bieu_cam(r, 'binh-thuong' if gioi == 'nam' else 'vui', 1, chop=False)
        sc.frame_set(1)
        bpy.context.view_layer.update()
        t = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
        co = may((t.x + 0.34, t.y - 2.3, t.z + 0.08), (t.x, t.y - 0.2, t.z - 0.22), lens=40, fstop=2.2)
        NV.gan_dien_thoai(r, 1, 1, tex=TEX if gioi == 'nam' else TEX_HAM, nhin=tuple(co.location))
        chup(f'{gioi}-can-toi', 1)
        thu.an(r)
        for o in list(sc.objects):
            if o.name.startswith(r.ten + '-dt') or o.name == 'cam':
                bpy.data.objects.remove(o)


def phan_ngoi_5s():
    thu.cai_render(res=50)
    sc.eevee.taa_render_samples = 24
    phong_ngu_toi()
    g = giuong()
    r = ngoi_giuong('nam')
    NV.tho(r, 1, 150, chu_ky=3.4)
    NV.tu_chop(r, 1, 150, seed=5)
    # mỗi động tác bắt đầu khi động tác trước đã khoá xong (không chồng khoá trên cùng kênh)
    NV.bam_dien_thoai(r, 1, 40, seed=3)
    f = NV.dat_tu_the(r, dict(NV.TU_THE_DIEN['ngoi-nhin-len'], dau=(-8, 6, 14)), 42, dai=12)  # ngẩng lên lo
    NV.dat_bieu_cam(r, 'so', 46)
    f = NV.tho_dai(r, f + 8, toc=0.55)
    NV.dat_bieu_cam(r, 'buon', f - 10)
    f_dat = NV.dat_tu_the(r, 'ngoi-dat-dt', f, dai=16)  # đặt điện thoại xuống chăn, 16 khung có lấy đà
    NV.om_goi(r, f_dat + 2, g['goi1'], dai=16)  # với lấy gối thấy trong khung rồi ôm
    sc.frame_set(1)
    bpy.context.view_layer.update()
    t = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
    co = may((t.x + 0.4, t.y - 2.3, t.z + 0.05), (t.x, t.y - 0.2, t.z - 0.2), lens=40, fstop=2.4)
    for f, d in ((1, 0.0), (150, 0.28)):  # máy đẩy chậm
        co.location = (t.x + 0.4 - 0.06 * d, t.y - 2.3 + d, t.z + 0.05)
        co.keyframe_insert('location', frame=f)
    sc.frame_set(f_dat)
    vi = (r.x['tay_T'].matrix_world.translation + r.x['tay_P'].matrix_world.translation) / 2
    NV.gan_dien_thoai(r, 1, f_dat, tex=TEX, nhin=tuple(co.location),
                      dat_xuong=((vi.x, vi.y, max(NEM + 0.24, vi.z - 0.03)), f_dat + 8))  # nằm lại chỗ tay, tắt dần
    _quay('khung', 1, 150)


def phan_di_3s():
    thu.cai_render(res=50)
    sc.eevee.taa_render_samples = 24
    thu.phong_dem()
    a = NV.tao_nhan_vat('den-long', 'nam', vi_tri=(-1.2, -0.25, 0), xoay_z=90)
    b = NV.tao_nhan_vat('den-long', 'nu', vi_tri=(-0.45, 0.5, 0), xoay_z=90)
    for r, s in ((a, 7), (b, 9)):
        NV.tho(r, 1, 90, chu_ky=3.0)
        NV.tu_chop(r, 1, 90, seed=s)
        NV.di_bo(r, 1, 90, nhip=2.1 if r is a else 2.2)
    NV.dat_bieu_cam(a, 'vui', 30)
    may((-0.4, -2.9, 0.85), (-0.4, 0.1, 0.62), lens=28, fstop=2.8)
    _quay('khung', 1, 90)


def phan_nhap_nhay():
    """Tự kiểm nhấp nháy: đổi vui → sợ → buồn (qua chớp mắt) + chớp mắt rời, 120 khung, cảnh tối có đèn đầu soi phòng."""
    thu.cai_render(res=50)
    sc.eevee.taa_render_samples = 24
    phong_ngu_toi()
    giuong()
    r = ngoi_giuong('nam')
    NV.tho(r, 1, 120)
    NV.tu_chop(r, 1, 120, seed=4)
    for f in (32, 66, 104):
        NV.chop_mat(r, f)
    NV.dat_bieu_cam(r, 'vui', 18)
    NV.dat_bieu_cam(r, 'so', 48)
    NV.dat_bieu_cam(r, 'buon', 84)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    t = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
    may((t.x + 0.34, t.y - 2.3, t.z + 0.08), (t.x, t.y - 0.2, t.z - 0.22), lens=40, fstop=2.2)
    _quay('khung', 1, 120)


def _dung_cam_may(gioi='nam'):
    """Cảnh đứng trong phòng tối, cầm máy hai tay; trả rig và tâm đầu."""
    thu.phong_dem()
    r = NV.tao_nhan_vat('den-long', gioi, vi_tri=(0, 0.2, 0), xoay_z=0)
    return r


def phan_tay_3goc():
    """Ảnh 3 góc tư thế cầm máy: trước, 3/4, qua vai (thấy màn hình), cộng cận hai bàn tay."""
    thu.cai_render(res=100)
    r = _dung_cam_may()
    NV.dat_tu_the(r, 'cam-may', 1, dai=0)
    NV.dat_bieu_cam(r, 'binh-thuong', 1, chop=False)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    co = may((0, -2.2, 1.2), (0, 0.2, 1.0), lens=40, fstop=2.4)
    dt = NV.gan_dien_thoai(r, 1, 1, tex=TEX, manh_den=16.0)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    t = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
    p = dt.matrix_world.translation
    goc = {'truoc': ((0.0, t.y - 2.0, t.z - 0.05), (0.0, t.y, t.z - 0.32)),
           '34': ((t.x + 1.25, t.y - 1.45, t.z - 0.02), (t.x, t.y, t.z - 0.32)),
           'qua-vai': ((t.x - 0.44, t.y + 0.26, t.z - 0.1), tuple(p)),
           'can-tay': ((p.x + 0.12, p.y - 0.42, p.z + 0.06), tuple(p))}
    for ten, (vi, nhin) in goc.items():
        thu.nhin_may(co, vi, nhin, fstop=2.4)
        co.data.lens = 50 if ten in ('qua-vai', 'can-tay') else 40
        chup(f'cam-may-{ten}', 1)


def phan_tay_nhac_may():
    """60 khung: tay buông cầm máy, nhấc lên trước ngực (có lấy đà), cúi nhìn, ngón cái bấm; máy gắn vào tay phải."""
    thu.cai_render(res=50)
    sc.eevee.taa_render_samples = 24
    r = _dung_cam_may()
    NV.tho(r, 1, 60)
    NV.tu_chop(r, 1, 60, seed=2)
    NV.dat_tu_the(r, dict(P=(8, 6, 0, 22, -6), co_tay_P=(-30, 0, 0)), 1, dai=0)  # tay phải buông, cầm máy hờ
    f = NV.dat_tu_the(r, 'cam-may', 8, dai=26, da=0.06, vuot=0.04)
    NV.bam_dien_thoai(r, f + 4, 60, seed=5)
    t0 = r.x['dau_bc'].matrix_world.translation
    co = may((0.55, -1.9, 1.05), (0.0, 0.2, 0.9), lens=38, fstop=2.6)
    NV.gan_dien_thoai(r, 1, 60, tex=TEX, khung_bam=f, manh_den=16.0)
    _quay('khung', 1, 60)


def _quay(thu_muc, f0, f1):
    (RA / thu_muc).mkdir(exist_ok=True)
    sc.frame_start, sc.frame_end = f0, f1
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        sc.render.filepath = str(RA / thu_muc / f'f{f:03d}.png')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        thu.NHAT_KY.append(f'f{f:03d}\t{time.time() - t:.2f}s')
    print(f'CHUP xong {f1 - f0 + 1} khung', flush=True)


PHAN_HAM = {'xoay': thu.phan_a, 'bieu-cam': thu.phan_b, 'bong': thu.phan_c, 'dt360': thu.phan_d,
            'can-toi': phan_can_toi, 'ngoi-5s': phan_ngoi_5s, 'di-3s': phan_di_3s, 'nhap-nhay': phan_nhap_nhay,
            'tay-3goc': phan_tay_3goc, 'tay-nhac-may': phan_tay_nhac_may}
PHAN_HAM[PHAN]()
thu.ghi_nhat_ky()

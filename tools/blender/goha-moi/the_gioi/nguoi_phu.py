"""Người phụ (đám đông bến xe, người đi ngang) cùng ngôn ngữ vẽ phẳng với Đèn Lồng.

Mỗi người là một cụm đối tượng: `than` (thân + chân + vai, màu áo theo màu của đối tượng) và các con gắn vào thân bằng toạ độ
cục bộ (không bù nghịch đảo cha): `dau` (đầu + tóc), hai `mat`, hai `long_may`, `mieng`, hai `ma` (má ửng), hai `tay`, `dt` (điện thoại
trước ngực) và `dong_ho` (mặt đồng hồ trên tay trái). Hướng mặt là −Y của thân. Dáng và mặt chỉ có hình học đơn giản: mắt tròn bầu
đối xứng, miệng nhỏ, lông mày mảnh, tóc là mũ tròn; không có đặc điểm khuôn mặt nào đặc trưng cho người hay dân tộc cụ thể.

`tao(...)` trả về dict các phần và nhớ vào `TAT_CA`. `dat_dang(n, ...)` đặt tư thế một lần cho một khung (hàm thuần của tham số, không keyframe).
"""
import math

import bmesh
import bpy
from mathutils import Vector

from . import loi
from .loi import vl, vl_mau_vat

TAT_CA = []

DA = ('#E8CDB0', '#E4C4A4', '#D9B08C', '#C99A74')
TOC = ('#2A1E1C', '#161216', '#6B5A52', '#4A2E24', '#A8A09A', '#3A2A20')
MAU_MIENG = '#7A2A34'


def _cau(bm, kt, vt, mi, u=20, v=12):
    r = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    bmesh.ops.scale(bm, vec=kt, verts=r['verts'])
    bmesh.ops.translate(bm, vec=vt, verts=r['verts'])
    for f in {f for vv in r['verts'] for f in vv.link_faces}:
        f.material_index = mi
        f.smooth = True
    return r['verts']


def _mesh(ten, bm, mats):
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    for m in mats:
        me.materials.append(m)
    return me


def _doi_tuong(ten, me, vt, cha=None, mau=None, xoay=(0, 0, 0), ti_le=(1, 1, 1)):
    o = bpy.data.objects.new(ten, me)
    o.location, o.rotation_euler, o.scale = vt, xoay, ti_le
    if mau:
        o.color = loi.hexrgb(mau) if isinstance(mau, str) else mau
    loi.link(o)
    if cha is not None:
        o.parent = cha  # không đặt matrix_parent_inverse: toạ độ cục bộ là toạ độ trong hệ của thân
    return o


def _luoi_than(ten, mats):
    bm = bmesh.new()
    for s in (-0.07, 0.07):
        _cau(bm, (0.065, 0.065, 0.14), (s, 0, 0.14), 2, 14, 8)             # chân
    _cau(bm, (0.2, 0.15, 0.3), (0, 0, 0.55), 0, 20, 12)                     # thân
    for s in (-0.17, 0.17):
        _cau(bm, (0.085, 0.085, 0.085), (s, 0, 0.74), 0, 14, 8)             # vai
    _cau(bm, (0.055, 0.055, 0.06), (0, 0, 0.87), 1, 12, 8)                  # cổ
    return _mesh(ten, bm, mats)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _luoi_dau(ten, mats, kieu):
    """Đầu da + mũ tóc. Mũ tóc là quả cầu lớn hơn chút; đỉnh nào dưới đường chân tóc được kéo vào TRONG đầu da (ẩn đi) theo hàm trơn,
    nên mép tóc là một đường cong mượt (không còn khoét bậc thang). kieu: 0 gọn, 1 dày, 2 đỉnh cao, 3 đầu trọc."""
    bm = bmesh.new()
    _cau(bm, (0.14, 0.135, 0.15), (0, 0, 0), 0, 32, 20)
    if kieu != 3:
        k = 1.07 if kieu != 1 else 1.11
        r = bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
        for v in r['verts']:
            x, y, z = v.co.x * 0.14, v.co.y * 0.135, v.co.z * 0.15  # toạ độ trên đầu da
            truoc = _smooth((-y - 0.035) / 0.05)  # 1 ở mặt trước (y âm)
            dong = 0.058 if kieu != 1 else 0.045
            duong = (-0.075 + (dong + 0.075) * truoc) + 0.035 * truoc * max(0.0, (-y - 0.075) / 0.06)  # đường chân tóc: thấp ở sau, cao ở trán
            w = _smooth((z - duong) / 0.035 + 0.5)
            ban_kinh = 0.86 + (k - 0.86) * w  # dưới đường chân tóc: chìm vào trong đầu da
            v.co.x = x * ban_kinh
            v.co.y = (y + 0.012 * w) * ban_kinh if True else y
            v.co.z = (z + (0.012 if kieu != 2 else 0.03) * w) * ban_kinh
        for f in r['verts'][0].link_faces:
            pass
        faces = {f for v in r['verts'] for f in v.link_faces}
        for f in faces:
            f.material_index = 1
            f.smooth = True
    return _mesh(ten, bm, mats)


def _luoi_tay(ten, mats):
    bm = bmesh.new()
    _cau(bm, (0.048, 0.048, 0.16), (0, 0, -0.12), 0, 14, 8)                 # ống tay áo
    _cau(bm, (0.042, 0.042, 0.042), (0, 0, -0.275), 1, 12, 8)               # bàn tay
    return _mesh(ten, bm, mats)


def _mat_cau(ten, mats, kt):
    bm = bmesh.new()
    _cau(bm, kt, (0, 0, 0), 0, 14, 8)
    return _mesh(ten, bm, mats)


def tao(ten, vt, yaw_deg, ti_le, mau_ao, kieu=0, co_dt=True, bieu_cam='thuong'):
    """Tạo một người. vt = vị trí chân (m), yaw_deg = quay quanh Z (0 = nhìn −Y), mau_ao = '#RRGGBB'. Trả về dict các phần."""
    da = DA[kieu % len(DA)]
    toc = TOC[(kieu * 2 + 1) % len(TOC)]
    m_ao, m_da, m_chan = vl_mau_vat(0.6, 0.0, 'ao-ng'), vl(da, 0.6, ten='da-ng'), vl('#1B1626', 0.6)
    m_toc = vl(toc, 0.7, ten='toc-ng')
    m_mat = vl('#14101C', 0.25, ten='mat-ng')
    m_hat = vl('#000000', 1.0, phat='#FFFFFF', cuong_do=1.6, ten='mat-anh')
    m_ma = vl('#F09AA0', 0.8, ten='ma-ng')
    m_mieng = vl(MAU_MIENG, 0.5, ten='mieng-ng')
    m_dt = vl('#000000', 1.0, phat='#9FE0FF', cuong_do=2.0, ten='dt-ng')
    m_dh = vl('#000000', 1.0, phat='#BFE8FF', cuong_do=2.4, ten='dh-ng')

    than = _doi_tuong(ten, _luoi_than(ten + '-than', [m_ao, m_da, m_chan]), tuple(vt), mau=mau_ao,
                      xoay=(0, 0, math.radians(yaw_deg)), ti_le=(ti_le,) * 3)
    dau = _doi_tuong(ten + '-dau', _luoi_dau(ten + '-dau', [m_da, m_toc], kieu), (0, 0, 0.98), cha=than)
    mat = [_doi_tuong(f'{ten}-mat{i}', _mat_cau(ten + '-mat', [m_mat], (0.021, 0.012, 0.029)), (s * 0.05, -0.121, 0.012), cha=dau)
           for i, s in enumerate((-1, 1))]
    anh = [_doi_tuong(f'{ten}-anh{i}', _mat_cau(ten + '-anh', [m_hat], (0.0075, 0.005, 0.0075)), (s * 0.05 + 0.009, -0.131, 0.022), cha=dau)
           for i, s in enumerate((-1, 1))]
    may = [_doi_tuong(f'{ten}-may{i}', _mat_cau(ten + '-may', [m_toc], (0.036, 0.006, 0.0085)), (s * 0.052, -0.118, 0.058), cha=dau,
                      xoay=(0, s * math.radians(6), 0)) for i, s in enumerate((-1, 1))]
    mieng = _doi_tuong(ten + '-mieng', _mat_cau(ten + '-mieng', [m_mieng], (0.021, 0.008, 0.008)), (0, -0.127, -0.056), cha=dau)
    ma = [_doi_tuong(f'{ten}-ma{i}', _mat_cau(ten + '-ma', [m_ma], (0.026, 0.006, 0.016)), (s * 0.088, -0.1, -0.03), cha=dau,
                     xoay=(0, 0, s * math.radians(30))) for i, s in enumerate((-1, 1))]
    me_tay = _luoi_tay(ten + '-tay', [m_ao, m_da])
    tay = [_doi_tuong(f'{ten}-tay{i}', me_tay, (s * 0.18, 0, 0.74), cha=than, mau=mau_ao) for i, s in enumerate((-1, 1))]
    bm = bmesh.new()
    _cau(bm, (0.1, 0.012, 0.18), (0, 0, 0), 0, 10, 6)
    dt = _doi_tuong(ten + '-dt', _mesh(ten + '-dt', bm, [m_dt]), (0, -0.19, 0.55), cha=than, xoay=(0.35, 0, 0))
    dt.hide_render = not co_dt
    bm = bmesh.new()
    _cau(bm, (0.026, 0.01, 0.026), (0, 0, 0), 0, 10, 6)
    dong_ho = _doi_tuong(ten + '-dh', _mesh(ten + '-dh', bm, [m_dh]), (0, 0, 0), cha=than)
    dong_ho.hide_render = True
    d = dict(ten=ten, than=than, dau=dau, mat=mat, anh=anh, may=may, mieng=mieng, ma=ma, tay=tay, dt=dt, dong_ho=dong_ho, kieu=kieu)
    TAT_CA.append(d)
    bieu_cam_tinh(d, bieu_cam)
    dat_dang(d)
    return d


def bieu_cam_tinh(n, ten):
    """Biểu cảm nền: 'thuong' | 'met' (mày xệ ra ngoài, mắt hơi híp) | 'tho' (mày nhướn, mắt tròn)."""
    goc, co = {'thuong': (3, 1.0), 'met': (-8, 0.72), 'tho': (0, 1.1)}[ten]
    for i, o in enumerate(n['may']):
        o.rotation_euler = (0, math.radians((-1 if i == 0 else 1) * goc), 0)
    n['mat_co'] = co


def dat_dang(n, cui=0.0, ngang=0.0, nghieng=0.0, ngap=0.0, nhay=0.0, tay_dt=0.0, tay_dh=0.0, nhin=0.0, may=0.0):
    """Đặt dáng cho một khung. cui/ngang/nghieng (độ): cúi(+)/ngửa(−), quay trái(+)/phải(−), nghiêng đầu; ngap 0..1: há miệng + nheo mắt;
    nhay 0..1: nhắm mắt; tay_dt 0..1: hai tay đưa lên cầm máy trước ngực (dt hiện); tay_dh 0..1: tay trái giơ lên xem đồng hồ (đồng hồ hiện);
    may: nhướn mày (độ cộng thêm)."""
    n['dau'].rotation_euler = (math.radians(cui), math.radians(nghieng), math.radians(ngang))
    co = n.get('mat_co', 1.0)
    z_mat = max(0.06, co * (1.0 - 0.8 * ngap) * (1.0 - 0.94 * nhay))
    for o in n['mat']:
        o.scale = (1.0, 1.0, z_mat)
    for o in n['anh']:
        o.hide_render = z_mat < 0.35
    # miệng: đường nhỏ khi nghỉ, bầu dục dọc khi ngáp
    n['mieng'].scale = (1.0 + 0.45 * ngap, 1.0, 1.0 + 4.2 * ngap)
    n['mieng'].location = (0, -0.127, -0.056 - 0.012 * ngap)
    for i, o in enumerate(n['may']):
        o.location.z = 0.058 + 0.006 * min(1.0, max(0.0, may / 12.0)) + 0.004 * ngap
    dt, dh = n['dt'], n['dong_ho']
    for i, o in enumerate(n['tay']):
        s = -1 if i == 0 else 1  # i = 0: x âm
        # tay buông, hoặc cầm máy, hoặc (tay dương x) giơ xem đồng hồ
        th_buong, ph_buong = 3.0, 0.0
        th_dt, ph_dt = -50.0, -s * 26.0
        th_dh, ph_dh = -92.0, -s * 22.0
        t_dt = tay_dt
        t_dh = tay_dh if s > 0 else 0.0
        th = th_buong + (th_dt - th_buong) * t_dt
        ph = ph_buong + (ph_dt - ph_buong) * t_dt
        th = th + (th_dh - th) * t_dh
        ph = ph + (ph_dh - ph) * t_dh
        o.rotation_euler = (math.radians(th), 0, math.radians(ph))
    dt.hide_render = not (tay_dt > 0.5)
    dh.hide_render = not (tay_dh > 0.5)
    if tay_dh > 0.5:
        # gắn mặt đồng hồ vào cổ tay trái (tay dương x): vị trí hệ thân = vai + R·(0,0,−0.235)
        o = n['tay'][1]
        v = o.matrix_basis.to_3x3() @ Vector((0.0, 0.0, -0.235))
        dh.location = o.location + v
        dh.rotation_euler = o.rotation_euler

"""Tổng đài trong đầu (thế giới `tram_nao`, như s3a/s3b của cuon11), tập "Thức trắng đêm trước ngày lớn": S11, S12 (gọi qua canh.py).

S11  WIDE chính diện: Lantern ngồi ghế trực giữa phòng, sau lưng là bảng đèn gọi (khung gỗ, 3 hàng x 6 ô `INCOMING`, dây cắm rối rủ
     xuống bàn trực); từ chữ `Every` các ô sáng dần, tới `in.` sáng đồng loạt và nhấp nháy; hai điện thoại quay số trên bàn đổ chuông
     (ống nghe nảy); Lantern giật mình ngó trái ngó phải. Tím + hổ phách, đèn đầu 1/2.
S12  MED 3/4 thấp: Lantern co vai cúi đầu ở 1/3 phải, một bóng người tối (nỗi lo) nhoè ép sát dần từ tiền cảnh trái; các ô đèn
     dịu thành chấm đỏ nhạt chiếu ngược sau lưng; chuông thưa dần rồi tắt; thở dài ở chữ `worried`. Đèn đầu 1/2.
"""
import math
import random

import bpy
from mathutils import Vector

import anh_sang as AS
import den_dau
import khung as K
import nhan_vat as NV
import the_gioi
from the_gioi import loi, nguoi_phu

TEX = K.TEX
BANG_X, BANG_Y, BANG_Z0 = -0.3, 1.86, 0.785   # bảng đèn gọi đứng ở mép sau bàn trực (mặt bàn z 0,785)
HANG, COT = 3, 6
O_W, O_H = 0.34, 0.14
GHE = (-0.3, 0.55)                            # ghế trực dời vào giữa, Lantern ngồi nhìn −Y (về máy quay)
SEAT_Z = 0.485


def _khoa_tt(o):
    ad = o.animation_data
    act = ad.action if ad else None
    fcs = getattr(act, 'fcurves', None) if act else None
    if fcs is None and act is not None:
        fcs = [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs or ():
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------- thế giới
def phong(nhan_phat=0.6, den_that=0.6):
    the_gioi.dung('tram_nao')
    from canh_so_do import thay_anh
    thay_anh('tivi', 'man-so-do-tivi.png')  # tivi của thế giới có chữ tiếng Việt
    for m in bpy.data.materials:  # như s3a: vật sáng của thế giới dịu lại
        p = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if p and p.inputs['Emission Strength'].default_value > 0:
            p.inputs['Emission Strength'].default_value *= nhan_phat
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.get('den_that'):
            o.data.energy *= den_that
        if o.name.startswith('ghe-'):  # ghế trực vào giữa phòng, trước bảng đèn gọi
            o.location.x += GHE[0] - 1.1
            o.location.y += GHE[1] - 0.6


def _vl_o(i):
    """Vật liệu riêng cho một ô đèn: ảnh INCOMING nhân tông màu (đổi được) làm phát xạ; độ phát 'phat' khoá theo khung."""
    m = bpy.data.materials.new(f'o-goi{i}')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(str(TEX / 'man-so-do-incoming.png'), check_existing=True)
    tong = nt.nodes.new('ShaderNodeMix')
    tong.data_type = 'RGBA'
    tong.blend_type = 'MULTIPLY'
    tong.inputs['Factor'].default_value = 1.0
    tong.name = 'tong'
    nt.links.new(tx.outputs['Color'], tong.inputs['A'])
    tong.inputs['B'].default_value = (1, 1, 1, 1)
    toi = nt.nodes.new('ShaderNodeMix')
    toi.data_type = 'RGBA'
    toi.blend_type = 'MULTIPLY'
    toi.inputs['Factor'].default_value = 1.0
    toi.inputs['B'].default_value = (0.22, 0.2, 0.18, 1)
    nt.links.new(tx.outputs['Color'], toi.inputs['A'])
    nt.links.new(toi.outputs['Result'], p.inputs['Base Color'])
    nt.links.new(tong.outputs['Result'], p.inputs['Emission Color'])
    p.inputs['Roughness'].default_value = 0.35
    p.inputs['Emission Strength'].default_value = 0.05
    return m


def bang_goi():
    """Bảng đèn gọi: khung gỗ óc chó, 18 ô INCOMING, hàng lỗ cắm, dây cắm rủ rối xuống bàn. Trả danh sách (ô, vật liệu)."""
    go = loi.vl('#4A2A1A', 0.45, phu=0.3, ten='go-bang-goi')
    W, H = COT * (O_W + 0.06) + 0.2, 1.3
    loi.hop('bang-goi-khung', (W, 0.1, H), (BANG_X, BANG_Y + 0.03, BANG_Z0 + H / 2), go, bo=0.03)
    loi.hop('bang-goi-mat', (W - 0.12, 0.02, H - 0.12), (BANG_X, BANG_Y - 0.03, BANG_Z0 + H / 2), loi.vl('#1A1422', 0.6), bo=0.008)
    o_ds = []
    for h in range(HANG):
        for c in range(COT):
            x = BANG_X + (c - (COT - 1) / 2) * (O_W + 0.06)
            z = BANG_Z0 + H - 0.2 - h * (O_H + 0.08)
            m = _vl_o(len(o_ds))
            loi.hop(f'o-goi-vien{len(o_ds)}', (O_W + 0.03, 0.03, O_H + 0.03), (x, BANG_Y - 0.045, z), loi.vl('#2A1E16', 0.4, kim=0.5), bo=0.006)
            o = loi.tam_dung(f'o-goi{len(o_ds)}', (O_W, O_H), (x, BANG_Y - 0.062, z), m)
            o_ds.append((o, m, Vector((x, BANG_Y - 0.07, z))))
    # hàng lỗ cắm đồng + dây cắm rủ xuống bàn, chùng và rối
    dong = loi.vl('#C89A5A', 0.3, kim=0.85, ten='dong-lo-cam')
    day_m = [loi.vl(c, 0.5) for c in ('#08060C', '#08060C', '#7A1E1E', '#C07A2A', '#08060C')]
    R = random.Random(11)
    z_lo = BANG_Z0 + 0.28
    for i in range(14):
        x = BANG_X - W / 2 + 0.2 + i * (W - 0.4) / 13
        loi.tru(f'lo-cam{i}', 0.018, 0.02, (x, BANG_Y - 0.045, z_lo), dong, xoay=(math.radians(90), 0, 0), seg=12)
        if i % 3 == 2:
            continue
        x2 = x + R.uniform(-0.7, 0.7)
        y2 = BANG_Y - R.uniform(0.15, 0.55)
        pts = [(x, BANG_Y - 0.06, z_lo), (x + 0.02, BANG_Y - 0.12, z_lo - 0.12)]
        for k in range(1, 5):
            t = k / 5
            pts.append((x + (x2 - x) * t + R.uniform(-0.06, 0.06), BANG_Y - 0.12 + (y2 - BANG_Y + 0.12) * t,
                        BANG_Z0 + 0.02 + 0.2 * (1 - t) * R.uniform(0.3, 1.0) + 0.03 * math.sin(t * 9 + i)))
        pts.append((x2, y2, BANG_Z0 + 0.012))
        loi.duong_cong(f'day-cam{i}', pts, 0.008, day_m[i % len(day_m)])
    return o_ds


def phat_o(o_ds, n, ham):
    """ham(i, f) -> (độ phát, (r, g, b) tông): khoá cho mọi ô ở mọi khung."""
    for i, (_, m, _) in enumerate(o_ds):
        p = m.node_tree.nodes['Principled BSDF']
        tong = m.node_tree.nodes['tong']
        for f in range(1, n + 1):
            v, mau = ham(i, f)
            p.inputs['Emission Strength'].default_value = v
            p.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
            tong.inputs['B'].default_value = (*mau, 1.0)
            tong.inputs['B'].keyframe_insert('default_value', frame=f)


def chuong(n, ham_bien):
    """Hai điện thoại quay số trên bàn đổ chuông: ống nghe nảy theo nhịp chuông; ham_bien(k, f) = biên độ 0..1."""
    for k in range(2):
        cac = [o for o in bpy.data.objects if o.name.startswith((f'dt-ong-nghe{k}', f'dt-loa{k}'))]
        goc = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in cac}
        for f in range(1, n + 1):
            b = ham_bien(k, f)
            reo = b * abs(math.sin(f * 2.1 + k)) * (1.0 if (f // 9 + k) % 3 else 0.25)
            for o in cac:
                p0, r0 = goc[o.name]
                o.location = p0 + Vector((0.004 * math.sin(f * 3.3 + k) * b, 0, 0.018 * reo))
                o.rotation_euler = (r0[0], r0[1] + 0.12 * math.sin(f * 2.7 + k) * reo, r0[2])
                o.keyframe_insert('location', frame=f)
                o.keyframe_insert('rotation_euler', frame=f)
        for o in cac:
            _khoa_tt(o)


def nv_ghe(n, bc, seed, than=(4, 0, 0), dau=(0, 0, 0), vai=0.0):
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(GHE[0], GHE[1], SEAT_Z), xoay_z=0)
    NV.dat_tu_the(r, dict(ngoi=True, T=(26, 6, 0, 38, -12), P=(26, 6, 0, 38, -12), than=than, dau=dau, vai=vai), 1, dai=0)
    NV.dat_bieu_cam(r, bc, 1, chop=False, dau=False)
    NV.tu_chop(r, 1, n, seed=seed)
    return r


def anh(sc, cam, r, o_ds, n, ham_den, mau_den):
    """Preset phòng lớn có sương như s3a + ánh bảng đèn gọi hắt ra (khoá theo số ô sáng) + viền cho Lantern."""
    H = K.dau_cua(r)
    # bảng màu tập: tím + hổ phách (sương tím thay cho sương xanh mặc định của preset)
    AS.ap_preset(sc, 'phong-lon-suong', mau_lanh='#7A5CE0', tam=tuple(H), cam=cam, co=1.6, muc=-0.4, suong=True, vien=0.45,
                 vat_vien=[r.x['goc']], ghi_de={'suong': dict(mat_do=0.004, mau='#7A62D8', bat_doi=0.6),
                                                'the_gioi': dict(mau='#2A2050', do=0.003)})
    d = AS.den(sc, 'bang-goi-hat', 'AREA', (BANG_X, BANG_Y - 0.35, BANG_Z0 + 0.75), mau_den, 0, size=2.2,
               nhin=(BANG_X, GHE[1] - 2.0, 0.9), vol=0.3)
    for f in range(1, n + 1):
        d.data.energy = ham_den(f)
        d.data.keyframe_insert('energy', frame=f)
    return H


# ----------------------------------------------------------------------------- cảnh
def s11(sc, c):
    """STT 11 · 'Every worry starts dialing in.' · WIDE chính diện: đèn gọi đến sáng dần rồi đồng loạt, Lantern ngồi giữa."""
    n = c['n']
    K.F = n
    phong()
    o_ds = bang_goi()
    tu = {w.strip('.,').lower(): (a, b) for w, a, b in c['tu']}
    f_dau, f_het = c['k'](tu['every'][0]), c['k'](tu['in'][0])
    R = random.Random(4)
    thu_tu = list(range(len(o_ds)))
    R.shuffle(thu_tu)
    bat = {}
    for j, i in enumerate(thu_tu):  # nhịp sáng dồn dập dần: ô đầu ở "Every", ô cuối ở "in."
        bat[i] = f_dau + (f_het - f_dau) * (j / (len(o_ds) - 1)) ** 0.75
    pha = {i: R.uniform(0, 6.28) for i in range(len(o_ds))}

    def ham_o(i, f):
        if f < bat[i]:
            return 0.05, (1.0, 0.86, 0.7)
        t = f - bat[i]
        len_ = min(1.0, t / 3)
        nhay = 0.7 + 0.3 * math.sin(f * 0.9 + pha[i]) if f < f_het else 0.85 + 0.15 * math.sin(f * 0.6 + pha[i])
        return 0.05 + 2.4 * len_ * nhay, (1.0, 0.86, 0.7)
    phat_o(o_ds, n, ham_o)
    chuong(n, lambda k, f: _ease((f - c['k'](tu['every' if k == 0 else 'worry'][0])) / 4))
    r = nv_ghe(n, 'so', seed=11, dau=(-4, 0, 0), vai=0.0)
    NV.tho(r, 1, n + 4, chu_ky=2.6, bien=1.3)
    for f, ng, cui in ((1, 0, -2), (c['k'](tu['every'][0]) + 6, 22, -8), (c['k'](tu['starts'][0]), -24, -10),
                       (c['k'](tu['dialing'][0]) + 4, 12, -14), (n, 4, -16)):
        NV.quay_dau(r, f, ngang=ng, cui=cui)
    for f in (1, n):
        den_dau.dat_muc(r, 'nua', f)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    vi = Vector((BANG_X, -2.75, 1.22))
    nhin = Vector((BANG_X, 1.6, 1.32))
    cam = K.may_nhin(vi, nhin, 26, ten='cam-S11')
    ham_den = lambda f: 6 + 240 * sum(1 for i in bat if f >= bat[i] + 2) / len(o_ds)  # noqa: E731
    H = anh(sc, cam, r, o_ds, n, ham_den, '#FFB468')
    AS.dof(cam, tuple(H), nhoe_px=9)
    from canh_so_do import day_may
    day_may(cam, n, (0.0, 0.32, 0.02))
    return cam


def bong_lo(n, vt0, vt1, yaw):
    """Bóng người tối (nỗi lo) ở tiền cảnh: người phụ tô tối, bỏ nét mặt, trườn sát dần và cúi về phía Lantern."""
    d = nguoi_phu.tao('bong-lo', vt0, yaw, 1.15, '#100C18', kieu=2, co_dt=False)
    for k in ('mat', 'anh', 'ma'):
        for o in d[k]:
            o.hide_render = True
    for k in ('mieng', 'may'):
        for o in (d[k] if isinstance(d[k], list) else [d[k]]):
            o.hide_render = True
    den_m = bpy.data.materials.new('bong-lo-den')
    den_m.use_nodes = True
    p = den_m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.006, 0.005, 0.01, 1)
    p.inputs['Roughness'].default_value = 1.0
    p.inputs['Specular IOR Level'].default_value = 0.0
    th = d['than']
    for o in [th] + list(th.children_recursive):  # bóng tối thuần (silhouette), không ăn ánh đỏ thành mảng cam
        if o.type == 'MESH':
            for i in range(len(o.material_slots)):
                o.material_slots[i].link = 'OBJECT'
                o.material_slots[i].material = den_m
    for f in range(1, n + 1):
        t = _ease((f - 1) / (n - 1))
        th.location = Vector(vt0).lerp(Vector(vt1), t) + Vector((0.012 * math.sin(f * 0.11), 0, 0))
        th.rotation_euler = (0, 0, math.radians(yaw + 4 * t))
        th.keyframe_insert('location', frame=f)
        th.keyframe_insert('rotation_euler', frame=f)
        d['dau'].rotation_euler = (math.radians(14 * t + 3), 0, math.radians(-6))
        d['dau'].keyframe_insert('rotation_euler', frame=f)
    return d


def s12(sc, c):
    """STT 12 · 'Sleep loss can make you cranky and worried.' · MED 3/4 thấp: Lantern co vai 1/3 phải, bóng tối ép sát tiền cảnh trái."""
    n = c['n']
    K.F = n
    phong()
    o_ds = bang_goi()
    tu = {w.strip('.,').lower(): (a, b) for w, a, b in c['tu']}
    R = random.Random(12)
    pha = {i: R.uniform(0, 6.28) for i in range(len(o_ds))}

    def ham_o(i, f):
        t = _ease((f - 1) / 34)  # hổ phách đồng loạt -> chấm đỏ nhạt, nhấp chậm
        v = (2.2 * (1 - t) + 0.9 * t) * (0.8 + 0.2 * math.sin(f * (0.9 - 0.6 * t) + pha[i]))
        return v, (1.0, 0.86 - 0.58 * t, 0.7 - 0.5 * t)
    phat_o(o_ds, n, ham_o)
    chuong(n, lambda k, f: max(0.0, 1 - f / (30 + 14 * k)) ** 1.5)
    r = nv_ghe(n, 'buon', seed=12, than=(10, 0, 0), dau=(8, 0, 0))
    NV.tho(r, 1, n + 4, chu_ky=3.0, bien=1.2)
    # co vai, cúi dần ("cranky"), thở dài ở "worried"
    NV.dat_tu_the(r, dict(ngoi=True, T=(40, -10, 0, 70, -40), P=(40, -10, 0, 70, -40), than=(20, 0, 0), dau=(16, 6, 0), vai=0.022),
                  c['k'](tu['sleep'][0]), dai=c['k'](tu['cranky'][0]) - c['k'](tu['sleep'][0]), da=0.06, vuot=0.04)
    NV.tho_dai(r, c['k'](tu['worried'][0]) - 4, manh=0.8, toc=0.85)
    for f in (1, n):
        den_dau.dat_muc(r, 'nua', f)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = K.dau_cua(r)
    vi = H + Vector((-1.2, -1.55, -0.55))
    nhin = H + Vector((-0.24, 0.0, -0.22))
    cam = K.may_nhin(vi, nhin, 38, ten='cam-S12')
    # bóng người tối ở tiền cảnh trái, giữa máy và Lantern, trườn vào khung
    d0 = vi + (H - vi) * 0.32
    bong_lo(n, (d0.x - 0.48, d0.y - 0.1, 0.0), (d0.x - 0.37, d0.y - 0.04, 0.0), -120)
    anh(sc, cam, r, o_ds, n, lambda f: 90 - 50 * _ease((f - 1) / 34), '#FF7A58')
    AS.den(sc, 'vien-do', 'SPOT', (H.x + 0.5, BANG_Y - 0.2, H.z + 0.3), '#FF6A50', 160, size=0.2, nhin=tuple(H), spot=40, blend=0.7, vol=0.0)
    AS.dof(cam, tuple(H), nhoe_px=16)
    from canh_so_do import day_may
    day_may(cam, n, (H - vi).normalized() * 0.09)
    return cam


SHOTS = {'S11': s11, 'S12': s12}

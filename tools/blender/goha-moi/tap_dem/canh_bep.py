"""Cảnh bếp 4 AM (S13–S17) của tập "Thức trắng đêm trước ngày lớn" (gọi qua canh.py / chay-canh.sh).

Nền: storyboard K3 (bếp, khung.k3) và K4 (gõ `Hi Mom`, khung.k4); bối cảnh bep_dem.py; ảnh màn hình man_bep.py
(tex/man-bep-*.png + tex/man-bep-lich.json: tên ảnh theo từng khung cục bộ, đổi ảnh bằng handler frame_change_pre).
Đèn đầu: S13–S14 1/3 · S15 bùng (1/3 -> 3/4 -> 1/2) · S16 giữ 1/2 rồi sụp xuống đốm ở cổ · S17 đốm ở cổ.
"""
import json
import math

import bpy
from mathutils import Vector

import anh_sang as AS
import bep_dem
import den_dau
import khung as K
import nhan_vat as NV
from nhan_vat import khoi as KH
from the_gioi import loi

LICH = json.loads((K.TEX / 'man-bep-lich.json').read_text(encoding='utf-8'))
CHO = (0.68, 2.3)  # chỗ đứng của Lantern ở K3 (trước dãy tủ, cạnh tủ lạnh)
CHO_TL = (0.78, 1.98)  # S15–S16: đứng lùi ra, nhìn chéo về phía tủ lạnh mở (nền có khoang sáng)
XOAY_TL = 141.0


# ----------------------------------------------------------------------------- chung
def day_may(cam, n, dich, nhin=None):
    """Máy trôi chậm suốt cảnh (mượt hai đầu): vị trí + dich (m); nhin=(điểm đầu, điểm cuối) để hướng nhìn trôi theo."""
    p0 = cam.location.copy()
    for f, p in ((1, p0), (n, p0 + Vector(dich))):
        cam.location = p
        if nhin is not None:
            cam.rotation_euler = (Vector(nhin[0 if f == 1 else 1]) - p).to_track_quat('-Z', 'Y').to_euler()
            cam.keyframe_insert('rotation_euler', frame=f)
        cam.keyframe_insert('location', frame=f)
    _em_cong(cam)


def _em_cong(o):
    ad = o.animation_data
    act = ad.action if ad else None
    for fc in (getattr(act, 'fcurves', None) or _fcurves_layer(act)):
        for kp in fc.keyframe_points:
            kp.interpolation = 'SINE'
            kp.easing = 'EASE_IN_OUT'


def _fcurves_layer(act):
    """Blender 4.4+/5.x: action phân lớp (layers > strips > channelbags)."""
    ds = []
    for ly in getattr(act, 'layers', ()) if act else ():
        for st in ly.strips:
            for cb in getattr(st, 'channelbags', ()):
                ds.extend(cb.fcurves)
    return ds


def man_theo_khung(shot, ds=None):
    """Đổi ảnh màn hình điện thoại theo khung cục bộ (lịch của man_bep.py, hoặc lịch `ds` riêng) bằng handler
    frame_change_pre."""
    ds = ds or LICH[shot]
    nodes = [nd for m in bpy.data.materials if m.name.startswith('dt-man-hinh') and m.use_nodes
             for nd in m.node_tree.nodes if nd.type == 'TEX_IMAGE']
    imgs = {t: bpy.data.images.load(str(K.TEX / f'man-bep-{t}.png'), check_existing=True) for t in set(ds)}

    def man_bep_h(sc, *_):
        ten = ds[min(max(sc.frame_current - 1, 0), len(ds) - 1)]
        for nd in nodes:
            if nd.image is not imgs[ten]:
                nd.image = imgs[ten]

    hs = bpy.app.handlers.frame_change_pre
    for h in [h for h in hs if getattr(h, '__name__', '') == 'man_bep_h']:
        hs.remove(h)
    hs.append(man_bep_h)


def anh_bep(sc, cam, tam, tran_bep=70.0):
    """Hậu kỳ + thế giới đêm (không đèn preset); ánh khoang tủ lạnh tràn sang dãy tủ bếp (nguồn thật: khoang sáng)."""
    K.preset_rong(sc, 'dem-mot-den', cam, tam, the_gioi_=dict(mau='#120E24', do=0.004))
    return AS.den(sc, 'tl-tran-bep', 'AREA', (1.15, 3.0, 1.2), '#C8DCF5', tran_bep, size=0.6, nhin=(-0.6, 3.3, 0.9), vol=0.0)


def coc_nuoc(vi, cha_tay=None, f_dat=1, n=1, lac=(), rung=1.0):
    """Cốc thuỷ tinh to hơn K3 (r 4,2 cm, cao 13 cm), nước + mặt nước bóng bắt ánh khoang. cha_tay: bám lòng găng (cốc luôn
    đứng thẳng, khoá từng khung theo tay, độ lệch lấy ở f_dat). Mặt nước rung liên tục; mỗi khung trong `lac` thêm một cú
    sóng tắt dần. Trả đối tượng gốc của cốc."""
    tt = loi.vl('#C8DCF0', 0.04, alpha=0.32, ten='coc-thuy-tinh')
    nuoc = loi.vl('#7FB4E8', 0.05, phat='#9CCCFF', cuong_do=0.5, alpha=0.8, ten='nuoc')
    mat = loi.vl('#DDEEFF', 0.03, phat='#BFE0FF', cuong_do=1.1, alpha=0.9, ten='mat-nuoc')
    goc = loi.rong('coc-goc', tuple(vi))
    vat = [loi.tru('coc', 0.042, 0.13, (0, 0, 0), tt, r2=0.048, seg=32, nap=False),
           loi.tru('coc-day', 0.041, 0.01, (0, 0, -0.06), tt, seg=32),
           loi.tru('coc-nuoc', 0.039, 0.085, (0, 0, -0.018), nuoc, r2=0.0435, seg=32),
           loi.tru('coc-vanh', 0.0485, 0.004, (0, 0, 0.064), loi.vl('#E8F4FF', 0.05, phat='#CFE6FF', cuong_do=0.6), seg=32)]
    mn = loi.tru('coc-mat-nuoc', 0.0428, 0.002, (0, 0, 0.0255), mat, seg=32)
    for o in vat + [mn]:
        o.parent = goc
    sc = bpy.context.scene
    if cha_tay is not None:
        sc.frame_set(f_dat)
        bpy.context.view_layer.update()
        lech = cha_tay.matrix_world.inverted() @ Vector(vi)
        for f in range(1, n + 1):
            sc.frame_set(f)
            goc.location = cha_tay.matrix_world @ lech
            goc.keyframe_insert('location', frame=f)
    for f in range(1, n + 1):  # mặt nước nghiêng qua lại (sóng nhỏ) + cú sóng khi tay động
        a = 1.4 * rung + sum(6.0 * math.exp(-(f - e) / 9.0) for e in lac if f >= e)
        mn.rotation_euler = (math.radians(a * math.sin(f * 0.9)), math.radians(a * 0.7 * math.cos(f * 1.3)), 0)
        mn.keyframe_insert('rotation_euler', frame=f)
        mn.location.z = 0.0255 + 0.0008 * math.sin(f * 1.7)
        mn.keyframe_insert('location', index=2, frame=f)
    return goc


def tho_va_chop(r, n, seed):
    NV.tho(r, 1, n + 4, chu_ky=3.4)
    NV.tu_chop(r, 1, n, seed=seed)


def ngon_cai(r, ben, f_goc, cham, sau=-14.0, dai=3):
    """Ngón cái chạm kính ở các khung `cham`: gập thêm `sau` độ quanh trục X rồi về (khoá quanh góc đang giữ ở f_goc)."""
    sc = bpy.context.scene
    sc.frame_set(f_goc)
    g = [math.degrees(x) for x in r.x['cai_' + ben].rotation_euler]
    for f in cham:
        r.xoay('cai_' + ben, f - dai, *g)
        r.xoay('cai_' + ben, f, g[0] + sau, g[1], g[2])
        r.xoay('cai_' + ben, f + dai, *g)


# ----------------------------------------------------------------------------- S13
def s13(sc, c):
    """STT 13 · WIDE bếp tối 4 AM như K3: tủ lạnh mở hắt nêm lạnh lên gạch, Lantern 3/4 cầm cốc (nâng cốc đúng chữ "glass"),
    nước rung; lò vi sóng 4:00; tiền cảnh trái góc bàn + bình thuỷ tối nhoè; máy đẩy chậm vào. Đèn đầu 1/3."""
    n, k = c['n'], c['k']
    K.F = n
    bep_dem.dung('4:00')
    bep_dem.tien_canh((-1.2, 0.6, 0.74), xoay=24)
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(CHO[0], CHO[1], 0.0), xoay_z=-8)
    nang = dict(P=(62, -14, 0, 112, -30), T=(8, -6, 0, 14, 0), dau=(4, 0, -10), than=(2, 0, 0))
    ha = dict(P=(38, -12, 0, 88, -24), T=(8, -6, 0, 14, 0), dau=(10, 0, -4), than=(3, 0, 0))
    NV.dat_tu_the(r, ha, 1, dai=0)
    NV.dat_tu_the(r, ha, k(30), dai=0)
    NV.dat_tu_the(r, nang, k(34), dai=18)  # nâng cốc lên ngang ngực trong chữ "glass" (40–50)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False, dau=False)
    tho_va_chop(r, n, 13)
    den_dau.dat_muc(r, 'mot_ba', 1)
    den_dau.dat_muc(r, 'mot_ba', n)
    sc.frame_set(k(54))
    bpy.context.view_layer.update()
    tay = r.x['tay_P']
    coc_nuoc(tay.matrix_world @ Vector((0.0, 0.0, -0.075)) + Vector((0, 0, 0.05)), cha_tay=tay, f_dat=k(54), n=n,
             lac=(k(36), k(52)))
    cam = K.may_nhin(Vector((-1.05, 0.15, 0.95)), Vector((0.35, 2.9, 0.95)), 24, ten='cam-S13')
    day_may(cam, n, (0.16, 0.26, 0.02))
    anh_bep(sc, cam, K.dau_cua(r))
    H = K.dau_cua(r)
    AS.den(sc, 'tl-soi-nv', 'SPOT', (1.35, 2.75, 0.75), '#D6F0FF', 140, size=0.2, nhin=tuple(H - Vector((0, 0, 0.62))), spot=38,
           blend=0.8, vol=0.0)
    K.vien_nv(sc, r, cam, '#BFD6FF', 70, phia=1.0)
    AS.den(sc, 'pho-am', 'AREA', (0.3, 3.4, 1.6), '#E0A070', 14, size=0.6, nhin=tuple(H - Vector((0, 0, 0.5))), vol=0.0)
    AS.dof(cam, tuple(H - Vector((0, 0, 0.3))), nhoe_px=10)
    return cam


# ----------------------------------------------------------------------------- S14
def _bong(ten, x, z, mat, ti=1.0, n=1, pha=0.0):
    """Bóng phản chiếu Lantern vẽ dẹt trên mặt cửa ngăn đá (mặt phẳng XZ ở y = Y_GUONG): quả đầu có gân, nắp, đai cổ, vai
    liền khối. Cả bóng nhấp theo nhịp thở (như ảnh của người thật đang thở). Trả rỗng gốc."""
    y = Y_GUONG - 0.004
    g = loi.rong(f'{ten}-goc', (x, y, z - 0.2 * ti))
    ds = [loi.cau(f'{ten}-dau', 0.078 * ti, (0, 0, 0.2 * ti), mat, ti_le=(1.0, 0.04, 1.22)),
          loi.hop(f'{ten}-nap', (0.07 * ti, 0.003, 0.03 * ti), (0, 0, 0.312 * ti), mat, bo=0.006),
          loi.hop(f'{ten}-co', (0.05 * ti, 0.003, 0.03 * ti), (0, 0, 0.1 * ti), mat, bo=0.006),
          loi.cau(f'{ten}-vai', 0.14 * ti, (0, 0, 0.0), mat, ti_le=(1.0, 0.04, 0.62))]
    for i, gx in enumerate((-0.045, 0.0, 0.045)):  # gân lụa: vạch tối mảnh trên quả đầu
        ds.append(loi.hop(f'{ten}-gan{i}', (0.004, 0.003, 0.15 * ti), (gx * ti, -0.001, 0.2 * ti), loi.vl('#06100F', 0.8,
                          alpha=0.5, ten='bong-gan'), bo=0.001))
    for o in ds:
        o.parent = g
    for f in range(1, n + 1, 2):
        s_ = math.sin(2 * math.pi * (f - 1) / (3.4 * 30) + pha)
        g.scale = (1 - 0.006 * s_, 1, 1 + 0.018 * s_)
        g.keyframe_insert('scale', frame=f)
    return g


Y_GUONG = 2.858  # mặt ngoài cánh ngăn đá (cánh trên, đóng)


def _tia(ten, tam, so, dai, mat, pha=0.0):
    """Chùm tia cam toả từ tâm đầu (mặt XZ). Trả các rỗng gốc tia (scale gốc = độ vươn của tia)."""
    goc_ds = []
    for i in range(so):
        g = 2 * math.pi * i / so + pha
        e = loi.rong(f'{ten}-g{i}', tam, xoay=(0, g, 0))
        t = loi.hop(f'{ten}{i}', (0.008, 0.002, dai * (0.75 + 0.5 * ((i * 7) % 3) / 2)), (0, 0, 0), mat, bo=0.003)
        t.parent = e
        t.location = (0, 0, dai * 0.55)
        goc_ds.append(e)
    return goc_ds


def s14(sc, c):
    """STT 14 · DIAGRAM trong bóng phản chiếu của Lantern trên cửa ngăn đá bóng: hai bóng cạnh nhau, bóng trái êm (đốm cam
    nhỏ đều), bóng phải tia cam bùng rộng dần ("bad feelings") rồi vượt khỏi đầu ("hit harder") theo nhịp tim nhanh dần;
    nêm lạnh quét phải sang trái; cốc nước trên mặt bếp ở mép trái, mặt nước rung theo nhịp. Đầu thật nhoè tiền cảnh phải."""
    n, k = c['n'], c['k']
    K.F = n
    bep_dem.dung('4:00')
    for m in bpy.data.materials:  # cửa tủ lạnh bóng như gương mờ (để bóng phản chiếu đọc được)
        if m.name.startswith('bep-tl-vo') and m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            p.inputs['Roughness'].default_value = 0.12
            p.inputs['Base Color'].default_value = (0.09, 0.1, 0.12, 1)
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(1.62, 2.12, 0.0), xoay_z=172)
    NV.dat_tu_the(r, dict(P=(10, -6, 0, 20, 0), T=(10, -6, 0, 20, 0), dau=(-6, 0, 0)), 1, dai=0)
    NV.dat_bieu_cam(r, 'buon', 1, chop=False, dau=False)
    tho_va_chop(r, n, 14)
    den_dau.dat_muc(r, 'mot_ba', 1)
    den_dau.dat_muc(r, 'mot_ba', n)
    # hai bóng phản chiếu: lụa teal sậm trong suốt, như ảnh trên kim loại tối
    mb = loi.vl('#0E2A2C', 0.6, phat='#2E8A86', cuong_do=0.3, alpha=0.45, ten='bong-phan-chieu')
    zc = 1.5
    _bong('bong-trai', 1.38, zc, mb, 0.95, n)
    _bong('bong-phai', 1.70, zc, mb, 0.95, n, pha=1.3)
    cam_m = loi.vl('#000000', 1.0, phat='#FF8A30', cuong_do=7.0, ten='tia-cam')
    lo = loi.cau('bong-trai-lua', 0.022, (1.38, Y_GUONG - 0.006, zc - 0.03), cam_m, ti_le=(1, 0.2, 1.3))
    lp = loi.cau('bong-phai-lua', 0.022, (1.70, Y_GUONG - 0.006, zc - 0.03), cam_m, ti_le=(1, 0.2, 1.3))
    tia = _tia('tia-phai', (1.70, Y_GUONG - 0.007, zc - 0.03), 11, 0.07, cam_m)
    tia_tr = []  # bóng trái: chỉ đốm ấm êm, không tia
    # nhịp tim nhanh dần: mỗi nhịp tia phải giật ra; độ vươn nền tăng theo lời ("bad feelings" 38–57, "hit harder" 64–86)
    nhip, f, kc = [], 6, 26.0
    while f < n:
        nhip.append(f)
        f += round(kc)
        kc = max(13.0, kc * 0.86)

    def nen_vuon(i):
        if i < 36:
            return 0.55
        if i < 60:
            return 0.55 + 0.45 * (i - 36) / 24
        return 1.0 + 1.3 * min(1.0, (i - 62) / 10) if i >= 62 else 1.0

    for i in range(n):
        dap = sum(0.35 * math.exp(-(i - p) / 4.0) for p in nhip if i >= p)
        s = nen_vuon(i) + dap * (0.6 + 0.6 * (i >= 60))
        for e in tia:
            e.scale = (1, 1, s)
            e.keyframe_insert('scale', frame=k(i))
        lp.scale = (1 + 0.5 * dap + 0.4 * (i >= 62), 0.2, 1.3 + 0.6 * dap)
        lp.keyframe_insert('scale', frame=k(i))
        tr = 0.85 + 0.12 * math.sin(i * 0.12)  # bóng trái: đều, êm
        for e in tia_tr:
            e.scale = (1, 1, tr)
            e.keyframe_insert('scale', frame=k(i))
        lo.scale = (tr, 0.2, 1.3 * tr)
        lo.keyframe_insert('scale', frame=k(i))
    AS.den(sc, 'tia-hat', 'POINT', (1.70, Y_GUONG - 0.12, zc), '#FF8A30', 0.0, size=0.05, vol=0.0)
    hat = bpy.data.objects['tia-hat']
    for i in range(0, n, 2):  # ánh cam hắt nhẹ lên mặt cửa quanh bóng phải theo độ bùng
        hat.data.energy = 0.25 * nen_vuon(i) ** 2
        hat.data.keyframe_insert('energy', frame=k(i))
    # cốc nước trên mặt bếp (mép trái khung), sóng theo nhịp tim
    coc_nuoc((0.96, 3.02, 0.952), n=n, lac=tuple(k(p) for p in nhip), rung=0.8)
    cam = K.may_nhin(Vector((1.18, 1.62, 1.42)), Vector((1.56, Y_GUONG, 1.38)), 35, ten='cam-S14')
    day_may(cam, n, (0.05, 0.12, 0.0), nhin=((1.56, Y_GUONG, 1.38), (1.54, Y_GUONG, 1.4)))
    anh_bep(sc, cam, (1.55, Y_GUONG, 1.45))
    # nêm lạnh quét từ phải sang trái trên mặt cửa (ánh khoang hắt qua cánh mở đang chao)
    q = AS.den(sc, 'nem-quet', 'SPOT', (1.95, 2.25, 0.7), '#D6F0FF', 60, size=0.1, nhin=(1.85, Y_GUONG, 1.5), spot=16, blend=0.5,
               vol=0.0)
    for f_, x in ((1, 1.95), (n, 1.12)):
        q.rotation_euler = (Vector((x, Y_GUONG, 1.5)) - q.location).to_track_quat('-Z', 'Y').to_euler()
        q.keyframe_insert('rotation_euler', frame=f_)
    AS.dof(cam, (1.55, Y_GUONG, 1.45), nhoe_px=12)
    return cam


# ----------------------------------------------------------------------------- S15
def _nv_cam_may_bep(nac, man, phat=0.7, cao=0.04, xa=0.04, mot_tay=False):
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(CHO_TL[0], CHO_TL[1], 0.0), xoay_z=XOAY_TL)
    r, dt = K.nv_cam_may_demo(nac, 'buon', man, phat=phat, ngoi=False, rig=r, cao=cao, xa=xa, dau=(26, 0, 0), dt_den=18.0,
                              mot_tay=mot_tay)
    return r, dt


# Lịch S15 theo ngón cái (dùng lại ảnh danh bạ có sẵn của man_bep.py): lướt 1 (k2–5, danh bạ bám ngón), nhấc ngón, danh bạ
# trôi quán tính (k7–13); lướt 2 chậm (k14–30) tới khi hàng MOM nằm dưới ngón; MOM sáng k31, ngón ấn k44, mở khung nhắn k47
# (chữ "name" 46–53).
_LUOT1 = (0, 125, 241, 350)                          # k2..k5: ngón chạm kính, kéo lên
_QUAN_TINH = (450, 543, 630, 709, 781, 848, 908, 962)  # k6..k13: ngón nhấc, danh bạ trôi tiếp
_LUOT2 = (1011, 1055, 1094, 1129, 1159, 1185, 1207, 1226, 1242, 1255, 1266, 1274, 1280, 1284, 1287, 1289, 1290)  # k14..k30
_HANG_MOM_Y = 585                                    # px (ảnh 540x1170): tâm hàng MOM khi đã cuộn 1290
_TIP_X = 395                                         # px: ngón chạm mép phải hàng, không che chữ MOM (x 170–400)


def _lich_s15(n):
    lech = [0, 0] + list(_LUOT1) + list(_QUAN_TINH) + list(_LUOT2)
    ds = [f's15-cuon-{x:04d}-00' for x in lech]
    ds += ['s15-cuon-1290-10'] * (44 - len(ds)) + ['s15-cuon-1290-11'] * 3
    ds += [f's15-mo-{int(((i - 47) // 9) % 2 == 0)}' for i in range(47, n)]
    return ds[:n]


def _muot(a, b, t):
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t * t * (3 - 2 * t)


def _dau_ngon(i):
    """(x px, y px, nhấc) của đầu ngón cái trên ảnh màn hình ở khung cục bộ i; nhấc 0 = chạm kính, 1 = nhấc hẳn, âm = ấn."""
    y1, y2 = 1000, 900
    if i <= 1:
        return _TIP_X - 10, y1 + 12, 1.0 - i
    if i <= 5:
        return _TIP_X - 10 + 3 * (i - 2), y1 - _LUOT1[i - 2], 0.0
    if i <= 13:  # nhấc, kéo ngón về thấp
        t = (i - 5) / 8
        return _TIP_X, _muot(y1 - _LUOT1[-1], y2, t), min(1.0, 2.2 * math.sin(math.pi * t))
    if i <= 30:
        return _TIP_X, y2 - (_LUOT2[i - 14] - _LUOT2[0]), 0.0
    if i <= 43:  # nghỉ trên nửa dưới hàng MOM (sáng), nhấc nhẹ lấy đà trước khi ấn
        return _TIP_X, _muot(y2 - 279, _HANG_MOM_Y + 15, (i - 30) / 6), 0.35 * math.sin(math.pi * max(0.0, (i - 38) / 6))
    if i <= 46:  # ấn
        return _TIP_X, _HANG_MOM_Y + 15, -0.25
    t = (i - 46) / 8  # mở khung nhắn: ngón nhấc, lùi về góc dưới-phải để lộ khung
    return _muot(_TIP_X, 450, t), _muot(_HANG_MOM_Y + 15, 960, t), _muot(0.0, 0.8, t * 1.6)


def _gang_om_may(r, dt, cam, n):
    """Ngón cái găng nằm trên mặt kính (gốc ở mép phải máy theo hướng nhìn của máy quay) cuộn theo _dau_ngon; ba đầu ngón
    găng ôm mép trái: đọc thành bàn tay ôm máy. Các khối gắn vào điện thoại (cùng chuyển động với máy)."""
    mg = r.mats['gang'][0]
    mh = next(o for o in dt.children if o.name.endswith('-dt-mh'))
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    phai = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    sx = 1.0 if (dt.matrix_world.to_quaternion() @ Vector((1, 0, 0))).dot(phai) >= 0 else -1.0
    W, H = mh.dimensions.x, mh.dimensions.z
    y_kinh = mh.location.y - mh.dimensions.y / 2
    rv = dt.dimensions.x / 2

    def cuc_bo(px, py):
        return Vector((sx * (px / 540 - 0.5) * W, 0.0, (0.5 - py / 1170) * H))

    rt, rg = 0.0105, 0.0135
    cai = KH.vien_nang('s15-cai', rg, 0.05, mg, huong=1, r2=rt)
    for o in (cai,):
        o.parent = dt
        o.matrix_parent_inverse.identity()
        o.rotation_mode = 'QUATERNION'
    for i in range(n):
        px, py, nhac = _dau_ngon(i)
        T = cuc_bo(px, py)
        T.y = y_kinh - rt * 0.75 - 0.008 * max(nhac, 0.0) - 0.002 * min(nhac, 0.0)
        # gốc ngón ở góc dưới-phải máy (lòng găng ôm phía sau), ngón chĩa lên-vào mặt kính; gốc nhích theo đầu ngón như
        # khớp ngón cái (nhìn qua vai từ bên phải: ngón dọc theo máy thì không bị gốc che)
        B = Vector((sx * (rv + 0.004), y_kinh - 0.003, -0.07 + 0.3 * (T.z + 0.04)))
        d = T - B
        cai.location = B
        cai.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        cai.scale = (1, 1, max(0.4, (d.length - rt) / 0.05))
        for kp in ('location', 'rotation_quaternion', 'scale'):
            cai.keyframe_insert(kp, frame=i + 1)
    long_ = KH.vuong_bo('s15-long-gang', (0.022, 0.011, 0.034), mg, n=2.6)  # lòng găng sau lưng máy, lộ ở mép phải:
    long_.parent = dt                                                        # nối gốc ngón cái với cổ găng
    long_.matrix_parent_inverse.identity()
    long_.location = (sx * (rv - 0.004), y_kinh + 0.02, -0.03)
    long_.rotation_euler = (0, math.radians(-12 * sx), 0)
    for j, z in enumerate((-0.042, -0.016, 0.01)):  # ba đầu ngón ôm mép trái, nhích theo nhịp ngón cái
        ng = KH.vien_nang(f's15-ngon-{j}', 0.0075, 0.01, mg, huong=1, r2=0.007)
        ng.parent = dt
        ng.matrix_parent_inverse.identity()
        ng.rotation_euler = (0, math.radians(90 * sx), 0)
        for i in range(0, n, 3):
            ng.location = (-sx * (rv + 0.006), y_kinh + 0.005 - 0.0015 * math.sin(i * 0.4 + j), z)
            ng.keyframe_insert('location', frame=i + 1)


def s15(sc, c):
    """STT 15 · OTS sau vai phải Lantern: găng ôm máy, ngón cái nằm trên kính lướt danh bạ (danh bạ trôi theo ngón) tới MOM
    (chữ "Mom's"), ấn, mở khung nhắn đúng chữ "name"; ánh tím màn hình là nguồn thứ hai cạnh nêm lạnh tủ lạnh; cột sáng
    bùng lên giữa đầu (1/3 -> 3/4 -> 1/2)."""
    n, k = c['n'], c['k']
    K.F = n
    bep_dem.dung('4:00')
    ds = _lich_s15(n)
    tay15 = json.loads(K.arg('--tay15', '[-0.15, 0.12]'))  # (cao, xa) của máy: đưa máy ra xa ngực để thấy được qua vai
    r, dt = _nv_cam_may_bep('mot_ba', 'bep-' + ds[0], cao=tay15[0], xa=tay15[1],
                            mot_tay='--hai-tay15' not in K.argv)  # một tay cầm: cẳng tay trái không che mặt kính qua vai
    K.NVD._khoa_vec(r, r._tt, 1)  # tay trái đã buông ngay từ khung đầu (nv_cam_may_demo chỉ buông từ khung 2)
    man_theo_khung('S15', ds)
    NV.tu_chop(r, 1, n, seed=15)
    for i, nac in ((0, 'mot_ba'), (24, 'mot_ba'), (40, 'ba_tu'), (54, 'nua'), (n - 1, 'nua')):
        den_dau.dat_muc(r, nac, k(i))
    for i, ngang in ((0, 0.0), (30, 0.0), (40, -4.0), (n - 1, -4.0)):  # đầu nhích nhẹ khi thấy MOM
        r.xoay('dau', k(i), 26 + (2 if i >= 40 else 0), 0, ngang)
    sc.frame_set(n)
    bpy.context.view_layer.update()
    P, nor, doc = K.man_hinh_cua(dt)
    H = K.dau_cua(r)
    # máy sau vai phải: theo hệ màn hình (a dọc pháp tuyến về phía mặt, b ngang mặt kính, c lên), nhìn chúc qua vai xuống máy
    g = json.loads(K.arg('--may15', '[0.5, -0.45, 0.45, 62]'))
    cam, _ = K.may_theo_man(P, nor, doc, g[0], g[1], g[2], g[3], 'cam-S15')
    vi = cam.location.copy()
    day_may(cam, n, tuple((P - vi).normalized() * 0.06))
    _gang_om_may(r, dt, cam, n)
    anh_bep(sc, cam, P)
    AS.den(sc, 'man-tim', 'POINT', tuple(P + nor * 0.06), '#A070FF', 3.0, size=0.03, vol=0.0)
    AS.den(sc, 'tl-soi-nv', 'SPOT', (1.5, 2.7, 0.8), '#D6F0FF', 120, size=0.2, nhin=tuple(H - Vector((0, 0, 0.5))), spot=40,
           blend=0.8, vol=0.0)
    AS.dof(cam, tuple(P), nhoe_px=16)
    return cam


# ----------------------------------------------------------------------------- S16
def s16(sc, c):
    """STT 16 (không lời, 118 khung) · INSERT như K4: hai găng ôm máy, ngón cái gõ `Hi Mom` rồi xoá từng chữ (chạm kính đúng
    khung đổi chữ), con trỏ nhấp nháy, 4:00 -> 4:01 AM; nền thấy khoang tủ lạnh sáng nhoè; sương hơi thở ở mép khung trong
    nêm lạnh ngược từ trái; cột sáng giữ 1/2 rồi sụp xuống đốm ở cổ (ánh ấm trên găng tắt dần)."""
    n, k = c['n'], c['k']
    K.F = n
    bep_dem.dung('4:00')
    r, dt = _nv_cam_may_bep('nua', 'bep-' + LICH['S16'][0])
    man_theo_khung('S16')
    K.an_than_pov(r)
    for i, nac in ((0, 'nua'), (80, 'nua'), (100, 'mot_ba'), (112, 'dom'), (n - 1, 'dom')):
        den_dau.dat_muc(r, nac, k(i))
    ds = LICH['S16']
    doi = [i for i in range(1, n) if ds[i].split('-')[2] != ds[i - 1].split('-')[2]]
    go = [i for i in doi if i < 60]
    xoa = [i for i in doi if i >= 60]
    ngon_cai(r, 'T', 1, [k(i) for i in go[0::2]], sau=-16.0)
    ngon_cai(r, 'P', 1, [k(i) for i in go[1::2] + xoa], sau=-16.0)
    sc.frame_set(k(40))
    bpy.context.view_layer.update()
    P, nor, doc = K.man_hinh_cua(dt)
    cam, ngang = K.may_theo_man(P, nor, doc, 0.28, -0.15, 0.1, 58, 'cam-S16', nhin=(0.0, 0.022))
    day_may(cam, n, tuple((P - cam.location).normalized() * 0.03 + ngang * 0.015))
    anh_bep(sc, cam, P)
    cpos = cam.matrix_world.translation
    huong = (P - cpos).normalized()
    sau_trai = huong * 0.9 + huong.cross(Vector((0, 0, 1))) * -0.6 + Vector((0, 0, 0.3))
    AS.den(sc, 'tl-nguoc', 'SPOT', tuple(P + sau_trai), '#D6F0FF', 60, size=0.15, nhin=tuple(P), spot=40, blend=0.6, vol=0.0)
    AS.den(sc, 'man-tim', 'POINT', tuple(P + nor * 0.05), '#A070FF', 1.5, size=0.03, vol=0.0)
    _hoi_tho(cpos + huong * 0.12 + huong.cross(Vector((0, 0, 1))) * 0.07 + Vector((0, 0, 0.045)), n)
    AS.dof(cam, tuple(P), nhoe_px=22)
    return cam


def _hoi_tho(vi, n):
    """Sương hơi thở ở mép trên-trái khung: khối khí mờ phồng ra rồi tan theo nhịp thở (~3,4 s)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=tuple(vi))
    hoi = bpy.context.active_object
    hoi.name = 'hoi-tho'
    mv = bpy.data.materials.new('hoi-tho')
    mv.use_nodes = True
    nt = mv.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.85, 0.92, 1.0, 1)
    nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    hoi.data.materials.append(mv)
    d = vol.inputs['Density']
    for f in range(1, n + 1, 3):
        t = ((f - 1) / (3.4 * 30)) % 1.0  # 0..1 trong một nhịp thở: thở ra 0..0,4 thì phồng, sau đó tan
        phong = math.sin(math.pi * min(t / 0.4, 1.0)) if t < 0.4 else 0.0
        s = 0.7 + 0.8 * min(t / 0.4, 1.0)
        hoi.scale = (1.6 * s, 1.0 * s, 0.8 * s)
        hoi.keyframe_insert('scale', frame=f)
        d.default_value = 0.9 * phong
        d.keyframe_insert('default_value', frame=f)


# ----------------------------------------------------------------------------- S17
def s17(sc, c):
    """STT 17 · MED góc 3/4 sau: Lantern ở 1/3 trái quay lưng về tủ lạnh, điện thoại tối áp ngực (màn hình tắt ở đầu cảnh);
    cánh tủ lạnh khép dần, nêm lạnh trên nền và trên vai thu hẹp từ phải rồi tắt hẳn khi cánh đóng. Đèn đầu: đốm ở cổ."""
    n, k = c['n'], c['k']
    K.F = n
    bep_dem.dung('4:01')
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(0.55, 2.0, 0.0), xoay_z=-118)
    r, dt = K.nv_cam_may_demo('dom', 'buon', 'bep-' + LICH['S16'][-1], phat=0.6, ngoi=False, rig=r, cao=0.0, xa=-0.05,
                              dau=(24, 0, 0), dt_den=10.0)
    NV.tu_chop(r, 1, n, seed=17)
    den_dau.dat_muc(r, 'dom', 1)
    den_dau.dat_muc(r, 'dom', n)
    if r.den is not None:  # đốm ở cổ: đèn trong đầu chỉ còn le lói (không hắt sáng nửa quả đầu)
        for f in (1, n):
            bpy.context.scene.frame_set(f)
            r.den.data.energy *= 0.3
            r.den.data.keyframe_insert('energy', frame=f)
    for m in bpy.data.materials:  # tách khoá màn hình: tắt ở khung 5
        if m.name.startswith('dt-man-hinh') and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    s = nd.inputs['Emission Strength']
                    s.keyframe_insert('default_value', frame=k(3))
                    s.default_value = 0.0
                    s.keyframe_insert('default_value', frame=k(6))
    for o in dt.children:
        if o.type == 'LIGHT':
            o.data.keyframe_insert('energy', frame=k(3))
            o.data.energy = 0.0
            o.data.keyframe_insert('energy', frame=k(6))
    # cánh tủ lạnh khép: 105° -> 0°, đèn khoang tắt khi đóng (công tắc cửa)
    cua = bpy.data.objects['bep-tl-ban-le']
    tl_den = [(bpy.data.objects[t], bpy.data.objects[t].data.energy) for t in ('bep-tl-den', 'bep-tl-trong-den', 'bep-tl-bong')]
    f_dong = k(74)
    for f in range(1, n + 1):
        t = min(1.0, (f - 1) / (f_dong - 1))
        g = 105.0 * (1 - (t * t * (3 - 2 * t))) if f < f_dong else 0.0
        cua.rotation_euler = (0, 0, math.radians(g))
        cua.keyframe_insert('rotation_euler', index=2, frame=f)
        mo = min(1.0, g / 60.0) if f < f_dong else 0.0
        for o, e in tl_den:
            o.data.energy = e * mo
            o.data.keyframe_insert('energy', frame=f)
    for m in bpy.data.materials:
        if m.name.startswith('bep-tl-trong') and m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            s = p.inputs['Emission Strength']
            s.keyframe_insert('default_value', frame=f_dong - 1)
            s.default_value = 0.0
            s.keyframe_insert('default_value', frame=f_dong + 1)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    H = K.dau_cua(r)
    cam = K.may_nhin(Vector((1.25, 0.55, 1.32)), H + Vector((0.32, 0.25, -0.38)), 35, ten='cam-S17')
    day_may(cam, n, (-0.06, 0.1, -0.02))
    tran = anh_bep(sc, cam, H)
    s_ = AS.den(sc, 'tl-soi-nv', 'SPOT', (1.45, 2.75, 0.8), '#D6F0FF', 140, size=0.2, nhin=tuple(H - Vector((0, 0, 0.6))), spot=40,
                blend=0.8, vol=0.0)
    for o, e in ((tran, tran.data.energy), (s_, s_.data.energy)):
        for f in range(1, n + 1, 2):
            t = min(1.0, (f - 1) / (f_dong - 1))
            g = 105.0 * (1 - (t * t * (3 - 2 * t))) if f < f_dong else 0.0
            o.data.energy = e * min(1.0, g / 60.0)
            o.data.keyframe_insert('energy', frame=f)
    AS.den(sc, 'pho-am', 'AREA', (0.3, 3.4, 1.6), '#5A64C0', 18, size=0.8, nhin=tuple(H - Vector((0, 0, 0.5))), vol=0.0)
    AS.dof(cam, tuple(H - Vector((0, 0, 0.35))), nhoe_px=10)
    return cam


SHOTS = {'S13': s13, 'S14': s14, 'S15': s15, 'S16': s16, 'S17': s17}

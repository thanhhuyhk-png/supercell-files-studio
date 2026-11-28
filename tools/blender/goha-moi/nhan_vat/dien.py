"""Diễn bằng thân và tay cho rig nhân vật (dùng chính cho Đèn Lồng): tư thế có lấy đà và vượt rồi lắng, ngồi giường thật,
cầm và bấm điện thoại, thở dài, ôm gối, đổi trọng tâm, đi bộ đúng (con lắc ngược: luôn một chân chạm đất).

Tư thế là dict độ/mét trên các kênh của rig (xem `TU_THE_DIEN`); `dat_tu_the` khoá chuyển từ tư thế hiện tại sang tư thế mới:
khung đầu giữ tư thế cũ, lấy đà ngược ~12 %, vượt ~8 % ở 75 % thời lượng, lắng về đích ở cuối (docs/tinh-hoa-what-if.md mục 3).
Mọi chuyển động là hàm của số khung; nhiễu có seed.
"""
import math
import random

import bpy
from mathutils import Euler, Matrix, Vector

from . import khoi as K
from .rig import FPS, khoa

# kênh: tay T/P = (truoc, ngoai, xoan, khuyu_truoc, khuyu_ngoai); than, dau = (cui, nghieng, quay); chan_T/P = độ (+ ra sau);
# hong = dz (m); vai = nhấc vai (m); ngoi = True: hạ hông xuống mặt ngồi, hai chân duỗi trước (ngồi trên giường)
TU_THE_DIEN = {
    'dung': dict(),
    'chao': dict(P=(10, 88, 0, 0, 78)),
    'vui': dict(T=(12, 100, 0, 0, 38), P=(12, 100, 0, 0, 38), than=(-6, 0, 0), dau=(-10, 0, 0)),
    'buon': dict(T=(14, -8, 0, 12, 0), P=(14, -8, 0, 12, 0), than=(14, 0, 0), dau=(10, -8, 0), vai=-0.012),
    'so': dict(T=(35, 58, 0, 115, -20), P=(35, 58, 0, 115, -20), than=(-8, 0, 0), dau=(8, 0, 0), vai=0.015),
    'gian': dict(T=(-8, 48, 0, 0, -105), P=(-8, 48, 0, 0, -105), than=(4, 0, 0), dau=(6, 0, 0)),
    'cam-dt': dict(T=(30, -20, 0, 78, -52), P=(30, -20, 0, 78, -52), dau=(20, 0, 0)),
    'ngoi': dict(ngoi=True, T=(22, 4, 0, 30, -10), P=(22, 4, 0, 30, -10)),
    'ngoi-cam-dt': dict(ngoi=True, T=(34, -20, 0, 76, -52), P=(34, -20, 0, 76, -52), than=(6, 0, 0), dau=(22, 0, 0)),
    'ngoi-nhin-len': dict(ngoi=True, T=(30, -18, 0, 70, -50), P=(30, -18, 0, 70, -50), than=(-3, 0, 0), dau=(-8, 6, 0),
                          vai=0.012),
    # cầm máy: 'cam-may', 'ngoi-cam-may', 'cam-may-mot-tay', 'ngoi-cam-may-mot-tay' tính bằng IK theo từng rig
    # (TU_THE_IK, tu_the_cam_may); dùng với gan_dien_thoai(..., bam_tay='P') để máy gắn vào tay
    'ngoi-dat-dt': dict(ngoi=True, T=(44, -38, 0, 30, -30), P=(40, 34, 0, 18, 0), than=(12, 6, -14), dau=(24, 8, -18)),
    'ngoi-om-goi': dict(ngoi=True, T=(62, -14, 0, 74, -48), P=(62, -14, 0, 74, -48), than=(12, 0, 0),
                        dau=(16, 10, 0), vai=0.01),
}



# ------------------------------------------------------------------ IK nhỏ cho tay (tư thế cầm máy)
DT_THAN = Vector((0.0, -0.245, 0.27))  # tâm điện thoại khi cầm, toạ độ của trục 'than' (m, trước nghiêng)
DT_NUA_RONG = 0.058  # nửa khoảng cách hai lòng găng (mép máy + độ dày găng)
XOAN_CAI = 75.0  # xoay cổ tay quanh trục cẳng tay (độ) để ngón cái đặt lên mép mặt máy


def _diem_gang(rig, ben, a, co_tay=(0.0, 0.0, 0.0)):
    """Tâm lòng găng (toạ độ trục 'than') khi tay đặt góc a = (truoc, ngoai, xoan, khuyu_truoc, khuyu_ngoai)."""
    s = 1 if ben == 'T' else -1
    out = []
    for ten, rot in (('vai_' + ben, (-a[0], -s * a[1], s * a[2])), ('khuyu_' + ben, (-a[3], -s * a[4], 0.0)),
                     ('tay_' + ben, co_tay)):
        o = rig.x[ten]
        n = rig.nghi.get(ten, (0, 0, 0))
        e = Euler(tuple(math.radians(n[i] + rot[i]) for i in range(3)), 'XYZ')
        out.append(Matrix.Translation(rig.nghi_loc.get(ten, tuple(o.location))) @ e.to_matrix().to_4x4())
    M = out[0] @ out[1] @ out[2]
    return M @ Vector((0.0, 0.0, -0.062))


def _ik_tay(rig, ben, dich, dau=(30.0, -20.0, 0.0, 70.0, -40.0), co_tay=(0.0, 0.0, 0.0)):
    """Tìm góc tay (độ) để tâm lòng găng tới `dich` (toạ độ trục 'than'): dò từng toạ độ, bước giảm dần."""
    a = list(dau)
    chi_so = (0, 1, 3, 4)

    def gia(x):
        d = (_diem_gang(rig, ben, x, co_tay) - dich).length
        return d * d + 2e-7 * (x[1] ** 2 + x[4] ** 2)
    g = gia(a)
    buoc = 16.0
    while buoc > 0.25:
        tot = False
        for i in chi_so:
            for d in (buoc, -buoc):
                b = list(a)
                b[i] += d
                gb = gia(b)
                if gb < g:
                    a, g, tot = b, gb, True
        if not tot:
            buoc *= 0.5
    return tuple(round(x, 2) for x in a)


def tu_the_cam_may(rig, ngoi=False, mot_tay=False, cao=0.0, xa=0.0):
    """Tư thế cầm máy tính bằng IK cho đúng rig: hai lòng găng ôm hai mép điện thoại trước ngực (cách ngực ~12 cm).
    mot_tay=True: chỉ tay phải cầm, tay trái buông. cao, xa: dời tâm máy lên/ra trước (m). Trả về dict tư thế."""
    tam = DT_THAN + Vector((0.0, -xa, cao))
    ct_ben = {b: (-14.0, 0.0, (1 if b == 'T' else -1) * XOAN_CAI) for b in ('T', 'P')}  # ngón cái quay vào mặt máy
    t = dict(ngoi=ngoi, than=(5, 0, 0) if ngoi else (0, 0, 0), dau=(20, 0, 0))
    t['P'] = _ik_tay(rig, 'P', tam + Vector((-DT_NUA_RONG, 0.012, -0.01)), co_tay=ct_ben['P'])
    t['co_tay_P'] = ct_ben['P']
    if not mot_tay:
        t['T'] = _ik_tay(rig, 'T', tam + Vector((DT_NUA_RONG, 0.012, -0.01)), co_tay=ct_ben['T'])
        t['co_tay_T'] = ct_ben['T']
    return t


TU_THE_IK = {'cam-may': dict(), 'ngoi-cam-may': dict(ngoi=True), 'cam-may-mot-tay': dict(mot_tay=True),
             'ngoi-cam-may-mot-tay': dict(ngoi=True, mot_tay=True),
             # tên cũ dùng chung IK để code gọi sẵn (cuộn thử) tự có tay cầm máy thật
             'cam-dt': dict(), 'ngoi-cam-dt': dict(ngoi=True)}


def _vec(rig, tu_the):
    """Tư thế -> dict kênh -> giá trị (để trộn tuyến tính). Tư thế cầm máy tính IK theo rig (lưu sẵn trên rig)."""
    if isinstance(tu_the, str) and tu_the in TU_THE_IK:
        bo = rig.__dict__.setdefault('_ik_cache', {})
        if tu_the not in bo:
            bo[tu_the] = tu_the_cam_may(rig, **TU_THE_IK[tu_the])
        tu_the = bo[tu_the]
    t = TU_THE_DIEN[tu_the] if isinstance(tu_the, str) else tu_the
    v = {}
    for ben in ('T', 'P'):
        for i, x in enumerate(t.get(ben, (0, 0, 0, 0, 0))):
            v[f'{ben}{i}'] = float(x)
    for k in ('than', 'dau'):
        for i, x in enumerate(t.get(k, (0, 0, 0))):
            v[f'{k}{i}'] = float(x)
    ngoi = t.get('ngoi', False)
    v['chan_T'] = float(t.get('chan_T', -86.0 if ngoi else 0.0))
    v['chan_P'] = float(t.get('chan_P', -86.0 if ngoi else 0.0))
    v['hong'] = float(t.get('hong', 0.0)) - ((rig.dai_chan - 0.08 * rig.goc().scale[2]) if ngoi else 0.0)
    v['vai'] = float(t.get('vai', 0.0))
    for ben in ('T', 'P'):  # cổ tay (độ): gập, nghiêng, xoay
        for i, x in enumerate(t.get('co_tay_' + ben, (0, 0, 0))):
            v[f'ct{ben}{i}'] = float(x)
    return v


def _khoa_vec(rig, v, f, kieu='BEZIER'):
    for ben in ('T', 'P'):
        a = [v[f'{ben}{i}'] for i in range(5)]
        rig.tay(ben, f, truoc=a[0], ngoai=a[1], xoan=a[2], khuyu_truoc=a[3], khuyu_ngoai=a[4], kieu=kieu)
    rig.xoay('than', f, v['than0'], v['than1'], v['than2'], kieu)
    rig.xoay('dau', f, v['dau0'], v['dau1'], v['dau2'], kieu)
    rig.xoay('chan_T', f, v['chan_T'], 0, 0, kieu)
    rig.xoay('chan_P', f, v['chan_P'], 0, 0, kieu)
    s = rig.goc().scale[2]
    rig.doi('hong', f, 0, 0, v['hong'] / s, kieu)
    for ben in ('T', 'P'):
        rig.doi('vai_' + ben, f, 0, 0, v['vai'] / s, kieu)
        rig.xoay('tay_' + ben, f, v[f'ct{ben}0'], v[f'ct{ben}1'], v[f'ct{ben}2'], kieu)


def _tron(a, b, t):
    return {k: a[k] + (b[k] - a[k]) * t for k in a}


def _em(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def hien_tai(rig):
    if not hasattr(rig, '_tt'):
        rig._tt = _vec(rig, 'dung')
    return rig._tt


def dat_tu_the(rig, tu_the, khung, dai=10, da=0.12, vuot=0.08):
    """Chuyển sang tư thế `tu_the` (tên trong TU_THE_DIEN hoặc dict) bắt đầu ở `khung`, xong sau `dai` khung.
    da = lấy đà ngược (0 = không), vuot = vượt rồi lắng. dai=0: đặt ngay, không chuyển."""
    a, b = hien_tai(rig), _vec(rig, tu_the)
    if dai <= 0:
        _khoa_vec(rig, b, khung)
    else:
        _khoa_vec(rig, a, khung)
        # lấy đà ở ~20 %, vượt ở ~85 %: đoạn chạy chính trải trên 65 % thời lượng, không dồn vào vài khung
        if da > 0:
            _khoa_vec(rig, _tron(a, b, -da), khung + max(2, round(dai * 0.2)))
        if vuot > 0:
            _khoa_vec(rig, _tron(a, b, 1 + vuot), khung + max(3, round(dai * 0.85)))
        _khoa_vec(rig, b, khung + dai)
    rig._tt = b
    return khung + max(0, dai)


def tho_dai(rig, khung, manh=1.0, toc=1.0):
    """Thở dài: hít (vai nhấc, ngực ưỡn, ngẩng) 14 khung, giữ 4, thở ra chùng vai cúi 24 khung rồi về tư thế cũ.
    Không đổi ánh đèn (ánh đèn chỉ theo biểu cảm, tránh nhấp nháy). Trả về khung kết thúc."""
    a = hien_tai(rig)
    hit = dict(a, vai=a['vai'] + 0.028 * manh, than0=a['than0'] - 5 * manh, dau0=a['dau0'] - 8 * manh)
    ra = dict(a, vai=a['vai'] - 0.016 * manh, than0=a['than0'] + 9 * manh, dau0=a['dau0'] + 12 * manh)
    k = [khung + round(x * toc) for x in (0, 14, 18, 42, 58)]
    _khoa_vec(rig, a, k[0])
    _khoa_vec(rig, hit, k[1])
    _khoa_vec(rig, hit, k[2])
    _khoa_vec(rig, ra, k[3])
    _khoa_vec(rig, _tron(ra, a, 0.6), k[4])
    rig._tt = _tron(ra, a, 0.6)
    return k[4]


def doi_trong_tam(rig, f0, f1, chu_ky=4.0, bien=1.0):
    """Đứng đổi trọng tâm chậm: hông dồn sang một chân, thân nghiêng bù (khoá từng khung)."""
    s = rig.goc().scale[2]
    for f in range(f0, f1 + 1):
        p = math.sin(2 * math.pi * (f - f0) / (chu_ky * FPS))
        vao = min(1.0, (f - f0) / 12, (f1 - f) / 12)
        rig.doi('hong', f, 0.022 * p * bien * vao / s, 0, -0.006 * abs(p) * vao / s, 'LINEAR')
        rig.xoay('hong', f, 0, 2.5 * p * bien * vao, 0, 'LINEAR')
        rig.xoay('than', f, 0, -3.5 * p * bien * vao, 0, 'LINEAR')


def di_bo(rig, f0, f1, buoc=None, nhip=1.9, tai_cho=False):
    """Đi bộ đúng: chân trụ chạm đất suốt pha trụ (hông đi theo cung con lắc ngược, cao nhất giữa bước), chân bước co ngắn
    khi đưa qua để không quệt đất, tay đánh ngược pha chân cùng bên, thân nhún và xoắn nhẹ. Nhân vật tiến theo hướng mặt
    (−Y của gốc). nhip = số bước mỗi giây; buoc = độ dài một bước (m); tai_cho=True:
    bước tại chỗ (không tiến, chân trụ đứng thẳng, chân bước nhấc lên). Mặc định buoc = 0,5 × chiều dài chân."""
    goc = rig.goc()
    s = goc.scale[2]
    L = rig.dai_chan
    S = 0.0 if tai_cho else (buoc or 0.5 * L)
    th_max = math.degrees(math.asin(min(0.95, (S / 2) / L))) if S else 0.0
    fc = nhip / 2.0  # chu kỳ hai bước
    p0 = goc.location.copy()
    yaw = goc.rotation_euler[2]
    toi = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
    di = 0.0
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS
        vao = min(1.0, (f - f0) / 8, (f1 - f) / 8)
        e = vao * vao * (3 - 2 * vao)
        goc_chan, ngan = {}, {}
        goi, got = {}, {}
        for ben, lech in (('T', 0.0), ('P', 0.5)):
            ph = (t * fc + lech) % 1.0
            if ph < 0.5:  # trụ: bàn chân đứng yên, hông lướt qua từ sau ra trước; cuối pha nhấc gót
                u = ph / 0.5
                x = (S / 2 - u * S)
                goc_chan[ben] = -math.degrees(math.asin(max(-0.95, min(0.95, x / L)))) if S else 0.0
                goi[ben] = 6.0 * math.sin(math.pi * u)
                got[ben] = 24.0 * _em((u - 0.6) / 0.4) if S else 0.0
            else:  # bước: co gối đưa chân từ sau ra trước (bàn chân không quệt đất), gót hạ dần
                u = (ph - 0.5) / 0.5
                uu = u * u * (3 - 2 * u)
                nhac = math.sin(math.pi * u)
                goc_chan[ben] = th_max - 2 * th_max * uu - (18.0 if S else 28.0) * nhac
                goi[ben] = (48.0 if S else 55.0) * nhac
                got[ben] = 24.0 * max(0.0, 1 - u / 0.35) if S else 0.0
            ngan[ben] = 0.0
        for ben in ('T', 'P'):
            rig.xoay('chan_' + ben, f, goc_chan[ben] * e, 0, 0, 'LINEAR')
            rig.xoay('goi_' + ben, f, goi[ben] * e, 0, 0, 'LINEAR')
            rig.xoay('co_chan_' + ben, f, (got[ben] - goi[ben] * 0.35) * e, 0, 0, 'LINEAR')
        tru = 'T' if (t * fc) % 1.0 < 0.5 else 'P'
        th = math.radians(goc_chan[tru])
        h = -L * (1 - math.cos(th)) if S else -0.008 * L * abs(math.sin(2 * math.pi * fc * 2 * t))
        rig.doi('hong', f, 0, 0, h * e / s, 'LINEAR')
        xoan = math.sin(2 * math.pi * fc * t)
        rig.xoay('hong', f, 0, 1.5 * xoan * e, 4.0 * xoan * e, 'LINEAR')
        rig.xoay('than', f, 3.0 * e, -1.0 * xoan * e, -5.0 * xoan * e, 'LINEAR')
        for ben in ('T', 'P'):
            rig.tay(ben, f, truoc=goc_chan[ben] * 1.1 * e, ngoai=0.0, kieu='LINEAR')
        if not tai_cho:
            di += (S * 2 * fc / FPS) * e
            for i in range(3):
                khoa(goc, 'location', i, f, (p0 + toi * di)[i], 'LINEAR')
    rig._tt = _vec(rig, 'dung')


def di_tai_cho(rig, f0, f1, nhip=1.8, bien=1.0):
    """Bước tại chỗ (sửa lỗi cũ trông như nhảy): luôn một chân chạm đất."""
    di_bo(rig, f0, f1, nhip=nhip, tai_cho=True)


def bam_dien_thoai(rig, f0, f1, seed=1):
    """Ngón cái bấm: hai bàn tay gõ luân phiên (cổ tay gập nhanh 3 khung), nhịp có seed."""
    r = random.Random(seed)
    f = f0 + r.randint(2, 6)
    ben = 'P'
    v = hien_tai(rig)
    goc_ct = {b: (v.get(f'ct{b}0', 0.0), v.get(f'ct{b}1', 0.0), v.get(f'ct{b}2', 0.0)) for b in ('T', 'P')}
    for b in ('T', 'P'):
        rig.xoay('tay_' + b, f0, *goc_ct[b], 'LINEAR')
    while f + 4 < f1:  # gõ cộng thêm vào góc cổ tay của tư thế đang giữ
        g = goc_ct[ben]
        rig.xoay('tay_' + ben, f - 1, *g, 'LINEAR')
        rig.xoay('tay_' + ben, f + 1, g[0] - 12, g[1], g[2], 'LINEAR')
        rig.xoay('tay_' + ben, f + 3, *g, 'LINEAR')
        f += r.randint(5, 11)
        ben = 'T' if ben == 'P' else 'P'


def _mat_man_hinh(tex=None, manh=1.8):
    m = K.mat_phat('dt-man-hinh', '#7FC8FF', manh)
    anh = sorted(tex.glob('*.png')) if tex is not None and tex.exists() else []
    if anh:
        N, Lk = m.node_tree.nodes, m.node_tree.links
        t = N.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(str(anh[len(anh) // 3]), check_existing=True)
        tc = N.new('ShaderNodeTexCoord')
        mp = N.new('ShaderNodeMapping')  # Generated của hộp dẹt: x ngang, z dọc
        sx = N.new('ShaderNodeSeparateXYZ')
        cb = N.new('ShaderNodeCombineXYZ')
        Lk.new(tc.outputs['Generated'], sx.inputs[0])
        Lk.new(sx.outputs['X'], cb.inputs['X'])
        Lk.new(sx.outputs['Z'], cb.inputs['Y'])
        Lk.new(cb.outputs[0], t.inputs['Vector'])
        p = N['Principled BSDF']
        sc = N.new('ShaderNodeVectorMath')
        sc.operation = 'MULTIPLY_ADD'  # nội dung màn hình + nền xanh rất nhẹ: đọc được, không loá
        Lk.new(t.outputs['Color'], sc.inputs[0])
        sc.inputs[1].default_value = (1.0, 1.0, 1.0)
        sc.inputs[2].default_value = (0.03, 0.06, 0.1)
        Lk.new(sc.outputs[0], p.inputs['Emission Color'])
    return m


def gan_dien_thoai(rig, f0, f1, tex=None, nhin=None, dat_xuong=None, manh_den=16.0, bam_tay='P', khung_bam=None,
                   cach_nguc=0.1):
    """Điện thoại trong tay từ f0 tới f1 (khoá từng khung, nên gọi SAU khi đã đặt tư thế).

    bam_tay='P' (mặc định) hoặc 'T': ở `khung_bam` (mặc định f0) đặt máy giữa hai bàn tay, cách ngực `cach_nguc` m,
    màn hình quay về mặt nhân vật (pha 30 % về điểm `nhin` nếu có), rồi gắn cứng vào bàn tay đó: máy chỉ xoay, nhấc khi
    tay xoay, nhấc (không tự quay theo máy quay). bam_tay=None: cách cũ, mỗi khung tính lại giữa hai tay.
    Lưng máy tối, không phát sáng; màn hình phát sáng; đèn area ở mặt màn hình là nguồn chính hắt lên mặt đèn, ngực;
    đèn điểm nhỏ hắt mu tay. dat_xuong=(vị trí, khung): sau f1 đặt nằm ngửa ở đó, đèn tắt dần.
    tex: thư mục ảnh màn hình dọc (vd studio/out/goha-moi/ui/tex/danh-sach-tim-doc). Trả về đối tượng điện thoại."""
    sc = bpy.context.scene
    vo = K.vuong_bo(f'{rig.ten}-dt', (0.04, 0.0065, 0.082), K.mat_mo('dt-vo', '#26222E', nham=0.45, cel=False), n=5)
    mh = K.vuong_bo(f'{rig.ten}-dt-mh', (0.036, 0.002, 0.077), _mat_man_hinh(tex), n=6)  # nằm trong viền vỏ
    mh.parent = vo
    mh.location = (0, -0.0065, 0)
    mh.visible_shadow = False
    d1 = bpy.data.lights.new(f'{rig.ten}-dt-den', 'AREA')
    d1.energy, d1.size, d1.color = manh_den, 0.09, K.rgb('#AEE4FF')[:3]
    o1 = bpy.data.objects.new(f'{rig.ten}-dt-den', d1)
    sc.collection.objects.link(o1)
    o1.parent = vo
    o1.location = (0, -0.03, 0)
    o1.rotation_euler = (math.radians(-90), 0, 0)  # area chiếu theo −Z cục bộ -> xoay về −Y (mặt màn hình)
    d2 = bpy.data.lights.new(f'{rig.ten}-dt-hat', 'POINT')
    d2.energy, d2.shadow_soft_size, d2.color = manh_den * 0.7, 0.07, K.rgb('#A8E0FF')[:3]
    o2 = bpy.data.objects.new(f'{rig.ten}-dt-hat', d2)
    sc.collection.objects.link(o2)
    o2.parent = vo
    o2.location = (0, -0.025, -0.03)  # phía màn hình, hơi thấp: hắt lòng găng, ngực; lưng máy vẫn tối
    vo.rotation_mode = 'QUATERNION'

    def dat_giua_tay():
        g = Vector((0.0, 0.0, -0.062))
        pt = (rig.x['tay_T'].matrix_world @ g + rig.x['tay_P'].matrix_world @ g) / 2  # giữa hai lòng găng
        dau = rig.x['dau_bc'].matrix_world.translation
        than = rig.x['than'].matrix_world
        truoc = (than.to_3x3() @ Vector((0, -1, 0))).normalized()  # hướng trước ngực
        nguc = than.translation + Vector((0, 0, 0.2 * rig.goc().scale[2]))
        vi = pt + truoc * 0.012
        d = (vi - nguc).dot(truoc)  # giữ máy cách ngực, không xuyên áo
        if d < cach_nguc:
            vi = vi + truoc * (cach_nguc - d)
        huong = dau - vi
        huong.z *= 0.35
        huong.normalize()
        if nhin is not None:
            huong = (huong * 0.7 + (Vector(nhin) - vi).normalized() * 0.3).normalized()
        return vi, (-huong).to_track_quat('Y', 'Z')

    if bam_tay:
        tay = rig.x['tay_' + bam_tay]
        sc.frame_set(khung_bam if khung_bam is not None else f0)
        bpy.context.view_layer.update()
        vi, q = dat_giua_tay()
        M = Matrix.Translation(vi) @ q.to_matrix().to_4x4()
        Lc = tay.matrix_world.inverted() @ M
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            W = tay.matrix_world @ Lc
            vo.location = W.to_translation()
            vo.rotation_quaternion = W.to_quaternion()
            vo.keyframe_insert('location', frame=f)
            vo.keyframe_insert('rotation_quaternion', frame=f)
    for f in (range(f0, f1 + 1) if not bam_tay else ()):
        sc.frame_set(f)
        pt = (rig.x['tay_T'].matrix_world.translation + rig.x['tay_P'].matrix_world.translation) / 2
        dau = rig.x['dau_bc'].matrix_world.translation
        vi = pt + (dau - pt).normalized() * 0.05 + Vector((0, 0, 0.03))
        huong = dau - vi
        huong.z *= 0.35  # dựng điện thoại đứng hơn (cầm trước ngực nhìn xuống), màn hình vẫn quay về mặt
        huong.normalize()
        if nhin is not None:
            huong = (huong * 0.7 + (Vector(nhin) - vi).normalized() * 0.3).normalized()
        vo.location = vi
        vo.rotation_quaternion = (-huong).to_track_quat('Y', 'Z')
        vo.keyframe_insert('location', frame=f)
        vo.keyframe_insert('rotation_quaternion', frame=f)
    if dat_xuong:
        vi, fd = dat_xuong
        vo.location = Vector(vi)
        vo.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('-Y', 'X')
        vo.keyframe_insert('location', frame=fd)
        vo.keyframe_insert('rotation_quaternion', frame=fd)
        for o, e in ((o1, d1.energy), (o2, d2.energy)):
            o.data.keyframe_insert('energy', frame=f1)
            o.data.energy = e * 0.35
            o.data.keyframe_insert('energy', frame=fd)
    return vo


def om_goi(rig, khung, goi, dai=14):
    """Ôm gối: xoay người, tay với lấy đối tượng `goi` ở chỗ của nó (14 khung, có lấy đà), giữ 2 khung, rồi kéo vào
    trước ngực và ôm trong `dai` khung. Trả về khung xong."""
    sc = bpy.context.scene
    sc.frame_set(khung)
    bpy.context.view_layer.update()
    tu = goi.matrix_world.translation.copy()
    cuc_bo = rig.goc().matrix_world.inverted() @ tu
    ben = 'T' if cuc_bo.x > 0 else 'P'
    s = 1 if ben == 'T' else -1
    voi = dict(ngoi=True, than=(4, -s * 5, s * 18), dau=(8, 0, s * 24))
    voi[ben] = (-12, 74, 0, 16, 0)
    voi['P' if ben == 'T' else 'T'] = (36, -34, 0, 40, -24)
    nam = dat_tu_the(rig, voi, khung, dai=14, da=0.08)
    goi.keyframe_insert('location', frame=khung)
    goi.keyframe_insert('location', frame=nam + 2)
    xong = dat_tu_the(rig, 'ngoi-om-goi', nam + 2, dai=dai)
    sc.frame_set(xong)
    nguc = rig.x['than'].matrix_world @ Vector((0, -0.2 * rig.goc().scale[2], 0.16 * rig.goc().scale[2]))
    goi.location = nguc
    goi.keyframe_insert('location', frame=xong - 2)
    goi.keyframe_insert('location', frame=xong + 30)
    sc.frame_set(khung)
    return xong

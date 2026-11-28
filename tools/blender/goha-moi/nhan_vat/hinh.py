"""Dựng ba hướng tạo hình nhân vật Goha mới trên cùng một kiểu rig (xem rig.py).

    banh-bao  Bánh Bao: chibi đầu tròn bè má màu da ấm, chỏm tóc dựng hình dấu «?», mắt to có đốm sáng.
    lat-dat   Lật Đật: đầu và thân liền một khối hoodie trùm mũ, mặt nằm trong ô viền mũ, dây mũ đung đưa.
    den-long  Đèn Lồng: đầu đèn lồng giấy tự phát sáng (có đèn thật trong đầu), nét mặt mực, thân que khối.
Nhân vật đứng ở gốc toạ độ, chân chạm z = 0, nhìn về −Y. Đơn vị mét; cao khoảng 1,25 / 1,05 / 1,42 m (nhân ti_le).
"""
import math

import bmesh
import bpy

from . import khoi as K
from .rig import Rig

DA = '#E3A57A'
TOC = '#2A1C18'
GIAY = '#F7E2B8'  # giấy đèn lồng
GO = '#E9D4B2'    # tay chân giấy bồi của người đèn lồng
GANG = '#6E5A88'  # găng tay tím bụi của người đèn lồng (cùng chất nhựa mờ với thân, không bóng)
GANG_CO = '#8C78AA'

LOOK = {
    'xanh': dict(ao='#27B0A0', ao2='#1C8277', quan='#3A3450', giay='#ECE6DE', day='#E8F4F0', phu='#F2C14E'),
    'hong': dict(ao='#EE7FA2', ao2='#C2587C', quan='#4A3448', giay='#F6E9E6', day='#FBE6EE', phu='#FFD36A'),
    'tim': dict(ao='#8F62D6', ao2='#6744AA', quan='#2C2436', giay='#ECE6F2', day='#EEE6FA', phu='#7CE0C8'),
    'nau': dict(ao='#C47A45', ao2='#8F522C', quan='#3A2C26', giay='#F0E4D4', day='#F8ECDC', phu='#7CC0F0'),
    # cảm xúc của cả phe đổi bằng màu đồ: «xám buồn» là phe xanh đã mất màu
    'xam': dict(ao='#7E8C8A', ao2='#5E6A69', quan='#383A42', giay='#C9CBCB', day='#DADFDE', phu='#9AA2A1'),
}

THONG_SO = {  # nhịp riêng mỗi hướng cho vẫy tay, đi bộ
    'banh-bao': dict(vay_vai=82, vay_khuyu=72, di_chan=24, cao=1.25),
    'lat-dat': dict(vay_vai=88, vay_khuyu=65, di_chan=32, cao=1.05),
    'den-long': dict(vay_vai=78, vay_khuyu=82, di_chan=22, cao=1.42),
}


class _Bo:
    """Gom vật liệu theo vai trò để đổi Look; tạo vật liệu viền theo vai trò."""

    def __init__(self, rig, look):
        self.rig = rig
        self.L = LOOK[look]
        self.net_day = 0.0065

    def mau(self, vai):
        return {'da': DA, 'toc': TOC, 'giay_den': GIAY, 'go': GO, 'go_sam': '#5E1A1C', 'gang': GANG,
                'gang_co': GANG_CO}.get(vai) or self.L[vai]

    def m(self, vai, **kw):
        lst = self.rig.mats.setdefault(vai, [])
        if lst:
            return lst[0]
        m = K.mat_mo(f'{self.rig.ten}-{vai}', self.mau(vai), **kw)
        lst.append(m)
        return m

    def net(self, vai):
        key = 'net-' + vai
        lst = self.rig.mats.setdefault(key, [])
        if not lst:
            lst.append(K.mat_net(K.sang_hon(self.mau(vai), 0.4), 0.18, ten=f'{self.rig.ten}-{key}'))
        return lst[0]

    def khoi(self, o, vai, cha, loc=(0, 0, 0), rot=(0, 0, 0), vien=False):
        K.gan(o, cha, loc, rot)
        if vien:
            K.net_vien(o, self.net(vai), self.net_day)
        return o


def doi_look(rig, look):
    """Đổi bộ màu trang phục (Look) của một rig; da, tóc, giấy giữ nguyên."""
    L = LOOK[look]
    for vai, lst in rig.mats.items():
        goc = vai[4:] if vai.startswith('net-') else vai
        if goc not in L:
            continue
        for m in lst:
            N = m.node_tree.nodes
            if vai.startswith('net-'):
                N['mau'].outputs[0].default_value = K.rgb(K.sang_hon(L[goc], 0.4))
            else:
                N['mau'].outputs[0].default_value = K.rgb(L[goc])
                if 'vien' in N:
                    N['vien'].outputs[0].default_value = K.rgb(K.sang_hon(L[goc], 0.45))
    if rig.huong == 'den-long':  # lụa đèn theo màu phe
        rig.lua = L['ao']
        for m in rig.mat_mat:
            N = m.node_tree.nodes
            N['mau'].outputs[0].default_value = K.rgb(K.sang_hon(L['ao'], 0.12))
            N['mau_den'].outputs[0].default_value = K.rgb(K.sang_hon(L['ao'], 0.12))
    rig.look = look


# ------------------------------------------------------------------ bộ phận chung
def _tay(b, cha, ben, vai_loc, r1, l1, r2, l2, r_tay, vai_ao='ao', vai_cang='ao', vai_ban='da', khop=None,
         ong_tay=None):
    rig = b.rig
    s = 1 if ben == 'T' else -1
    vai = K.truc('vai_' + ben, cha, vai_loc)
    rig.x['vai_' + ben] = vai
    if ong_tay:  # tay áo ngắn trùm vai (người đèn lồng)
        b.khoi(K.vien_nang(f'{rig.ten}-tayao-{ben}', ong_tay[0], ong_tay[1], b.m(vai_ao)), vai_ao, vai)
    b.khoi(K.vien_nang(f'{rig.ten}-canh-{ben}', r1, l1, b.m(vai_cang if ong_tay else vai_ao)),
           vai_cang if ong_tay else vai_ao, vai)
    kh = K.truc('khuyu_' + ben, vai, (0, 0, -l1))
    rig.x['khuyu_' + ben] = kh
    if khop:
        b.khoi(K.cau(f'{rig.ten}-khop-{ben}', khop, b.m(vai_cang)), vai_cang, kh)
    b.khoi(K.vien_nang(f'{rig.ten}-cang-{ben}', r2, l2, b.m(vai_cang)), vai_cang, kh)
    ty = K.truc('tay_' + ben, kh, (0, 0, -l2))
    rig.x['tay_' + ben] = ty
    _ban_tay(b, ty, ben, r_tay, vai_ban)
    return vai


def _ban_tay(b, ty, ben, r, vai):
    """Tay găng tròn mập: lòng bàn tay, khối ba ngón gộp (đường tách ngón vẽ phẳng ở mu), ngón cái tách riêng chĩa ra
    trước, cổ găng. Không có ngón nào duỗi riêng nên không thể thành cử chỉ thô. Tay buông dọc −Z, lòng hướng vào thân,
    ngón cái hướng −Y (trước). Không viền vỏ phát sáng (viền vỏ + mép fresnel từng làm tay đọc thành đĩa kính crôm)."""
    rig = b.rig
    s = 1 if ben == 'T' else -1
    m = b.m(vai, nham=0.85)
    mau = b.mau(vai)
    m_toi = K.mat_mo(f'{rig.ten}-{vai}-net', K.toi_hon(mau, 0.28), nham=0.9)
    m_co = b.m(vai + '_co', nham=0.85) if vai == 'gang' else m
    b.khoi(K.vuong_bo(f'{rig.ten}-long-{ben}', (0.36 * r, 0.6 * r, 0.58 * r), m, n=2.6), vai, ty, (0, 0, -0.62 * r))
    gop = K.vuong_bo(f'{rig.ten}-ngon-gop-{ben}', (0.33 * r, 0.57 * r, 0.52 * r), m, n=2.4,
                     bien=lambda x, y, z: (x * (1 - 0.18 * max(0.0, -z)), y * (1 - 0.1 * max(0.0, -z)), z))
    # khớp gập ba ngón (đốt bàn) và khớp ngón cái: rig.x['ngon_T'|'ngon_P'], rig.x['cai_T'|'cai_P']; góc 0 = dáng cũ
    kn = K.truc('ngon_' + ben, ty, (-s * 0.05 * r, 0, -0.95 * r))
    rig.x['ngon_' + ben] = kn
    b.khoi(gop, vai, kn, (0, 0, -0.5 * r), (0, s * 0.21, 0))
    for i, y in enumerate((-0.19 * r, 0.19 * r)):  # hai đường tách ngón ở mu găng (vẽ phẳng, nằm sát mặt)
        net = K.vien_nang(f'{rig.ten}-tach-ngon-{ben}-{i}', 0.018 * r, 0.8 * r, m_toi)
        K.gan(net, gop, (s * 0.318 * r, y, 0.38 * r))
    kc = K.truc('cai_' + ben, ty, (-s * 0.08 * r, -0.5 * r, -0.42 * r))
    rig.x['cai_' + ben] = kc
    cai = K.vien_nang(f'{rig.ten}-ngon-cai-{ben}', 0.21 * r, 0.5 * r, m)
    b.khoi(cai, vai, kc, (0, 0, 0), (math.radians(-48), s * 0.26, 0))
    b.khoi(K.xuyen(f'{rig.ten}-co-gang-{ben}', 0.6 * r, 0.15 * r, m_co, scale=(0.75, 1.05, 1)), vai, ty,
           (0, 0, -0.03 * r))


def _chan(b, cha, ben, loc, r, dai, giay, vai_chan='quan'):
    rig = b.rig
    c = K.truc('chan_' + ben, cha, loc)
    rig.x['chan_' + ben] = c
    nua = dai * 0.5  # đùi và cẳng chân bằng nhau, khớp gối ở giữa (co gối khi bước), cổ chân để nhấc gót
    if dai > 0.01:
        b.khoi(K.vien_nang(f'{rig.ten}-dui-{ben}', r, nua, b.m(vai_chan)), vai_chan, c)
    goi = K.truc('goi_' + ben, c, (0, 0, -nua))
    rig.x['goi_' + ben] = goi
    if dai > 0.01:
        b.khoi(K.cau(f'{rig.ten}-khop-goi-{ben}', r * 1.02, b.m(vai_chan)), vai_chan, goi)
        b.khoi(K.vien_nang(f'{rig.ten}-ong-chan-{ben}', r * 0.97, nua, b.m(vai_chan)), vai_chan, goi)
    co = K.truc('co_chan_' + ben, goi, (0, 0, -nua))
    rig.x['co_chan_' + ben] = co
    g = K.vuong_bo(f'{rig.ten}-giay-{ben}', giay, b.m('giay'), n=2.6,
                   bien=lambda x, y, z: (x, y, z * (1.0 if z > 0 else 0.6)))
    b.khoi(g, 'giay', co, (0, -giay[1] * 0.28, -giay[2] * 0.55))
    de = K.vuong_bo(f'{rig.ten}-de-{ben}', (giay[0] * 1.02, giay[1] * 1.02, giay[2] * 0.22), b.m('ao2'), n=3)
    b.khoi(de, 'ao2', co, (0, -giay[1] * 0.28, -giay[2] * 0.95), vien=False)


def _toc_mu(ten, R, m, mep, phong=1.07, n_kinh=96, n_vi=28):
    """Mũ tóc dựng theo đường mép: mep(cx, cy) -> z (trên cầu đơn vị) nơi tóc dừng ở hướng (cx, cy) quanh đầu
    (mặt trước là cy = -1). Lưới chạy từ đỉnh tới mép nên mép trơn, không răng cưa; dày bằng solidify."""
    bm = bmesh.new()
    dinh = bm.verts.new((0, 0, R * phong))
    hang = []
    for i in range(n_kinh):
        phi = 2 * math.pi * i / n_kinh
        cx, cy = math.cos(phi), math.sin(phi)
        th_c = math.acos(max(-0.98, min(0.98, mep(cx, cy))))
        cot = []
        for j in range(1, n_vi + 1):
            th = th_c * j / n_vi
            cot.append(bm.verts.new((R * phong * math.sin(th) * cx, R * phong * math.sin(th) * cy,
                                     R * phong * math.cos(th))))
        hang.append(cot)
    for i in range(n_kinh):
        a, b = hang[i], hang[(i + 1) % n_kinh]
        bm.faces.new((dinh, a[0], b[0]))
        for j in range(n_vi - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K._ra_obj(ten, bm, m)
    s = o.modifiers.new('day', 'SOLIDIFY')
    s.thickness = R * 0.09
    s.offset = -1.0
    return o


def _dia(ten, r, cao, m, seg=48):
    """Đĩa tròn dẹt (trụ thấp) tâm ở gốc, cạnh vát nhẹ: nắp, đáy đèn lồng."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=cao)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=cao * 0.3, segments=2, affect='EDGES', profile=0.5)
    return K._ra_obj(ten, bm, m)


def _sau(z, a, b):
    t = max(0.0, min(1.0, (z - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ hướng 1: Bánh Bao
def _banh_bao(b, gioi):
    rig = b.rig
    nu = gioi == 'nu'
    hong = rig.x['hong']
    hong.location = (0, 0, 0.34)
    for ben, s in (('T', 1), ('P', -1)):
        _chan(b, hong, ben, (s * 0.085, 0, -0.01), 0.058, 0.2, (0.072, 0.11, 0.055))
    if nu:  # váy xoè ngắn
        vay = K.vuong_bo(f'{rig.ten}-vay', (0.18, 0.14, 0.075), b.m('ao2'), n=2.6,
                         bien=lambda x, y, z: (x * (1.16 - 0.2 * z), y * (1.16 - 0.2 * z), z))
        b.khoi(vay, 'ao2', hong, (0, 0, -0.005))
    else:
        b.khoi(K.vuong_bo(f'{rig.ten}-quan', (0.165, 0.125, 0.095), b.m('quan'), n=2.3), 'quan', hong, (0, 0, -0.01))
    than = K.truc('than', hong, (0, 0, 0.02))
    rig.x['than'] = than
    ao = K.vuong_bo(f'{rig.ten}-ao', (0.195, 0.15, 0.19), b.m('ao'), n=2.4,
                    bien=lambda x, y, z: (x * (1 + 0.13 * max(0, -z) - 0.08 * max(0, z)),
                                          y * (1 + 0.05 * max(0, -z)), z))
    b.khoi(ao, 'ao', than, (0, 0, 0.18))
    b.khoi(K.xuyen(f'{rig.ten}-co-ao', 0.115, 0.042, b.m('ao2'), scale=(1.1, 1.0, 1.0)), 'ao2', than, (0, 0.01, 0.36))
    b.khoi(K.cau(f'{rig.ten}-mu-ao', 0.12, b.m('ao2'), scale=(1.15, 0.6, 0.75)), 'ao2', than, (0, 0.11, 0.33))
    b.khoi(K.vuong_bo(f'{rig.ten}-tui', (0.11, 0.02, 0.05), b.m('ao2'), n=3), 'ao2', than, (0, -0.152, 0.1),
           (math.radians(8), 0, 0), vien=False)
    for s in (-1, 1):
        d = K.ong_cong(f'{rig.ten}-day-{s}', [(s * 0.045, -0.12, 0.34), (s * 0.05, -0.16, 0.27),
                                              (s * 0.048, -0.172, 0.2)], 0.0085, b.m('day'))
        K.gan(d, than)
    for ben, s in (('T', 1), ('P', -1)):
        _tay(b, than, ben, (s * 0.19, 0, 0.31), 0.052, 0.13, 0.047, 0.12, 0.058)
        rig.dat_nghi('vai_' + ben, (0, -s * 9, 0))
    co = K.truc('co', than, (0, 0, 0.35))
    rig.x['co'] = co
    dau = K.truc('dau', co, (0, 0, 0.0))
    rig.x['dau'] = dau
    bc = K.truc('dau_bc', dau, (0, 0, 0.02))
    rig.x['dau_bc'] = bc
    R = 0.262
    mm = K.mat_mat(f'{rig.ten}-mat', 'banh-bao', gioi, DA, R * 0.9, z0=-0.03 * R)
    rig.mat_mat.append(mm)
    rig.mats.setdefault('da', []).append(mm)
    dau_o = K.cau(f'{rig.ten}-dau', R, mm, seg=64, rings=32,
                  bien=lambda x, y, z: (x * (1 + 0.07 * max(0, -z) ** 1.3), y * (0.95 + 0.03 * max(0, -z)), z * 0.9))
    b.khoi(dau_o, 'da', bc, (0, 0, R * 0.9))
    for s in ((-1, 1) if not nu else ()):
        b.khoi(K.cau(f'{rig.ten}-tai-{s}', R * 0.17, b.m('da'), scale=(0.6, 0.9, 1.0)), 'da', bc,
               (s * R * 1.02, 0.01, R * 0.86))
    zc = R * 0.9  # tâm đầu so với dau_bc
    if not nu:
        toc = _toc_mu(f'{rig.ten}-toc', R, b.m('toc', nham=0.5),
                      lambda cx, cy: 0.1 + 0.2 * _sau(-cy, 0.55, 0.9) - 0.72 * _sau(cy, -0.15, 0.45) +
                      0.04 * math.cos(6 * math.atan2(cy, cx)) * max(0.0, -cy), phong=1.06)
        b.khoi(toc, 'toc', bc, (0, 0, zc))
        for i, (x, z, g) in enumerate(((-0.42, 0.36, 0.5), (-0.05, 0.42, 0.42), (0.34, 0.38, 0.35))):
            y = -math.sqrt(max(0.0, 1 - x * x - z * z)) * 1.0
            bl = K.cau(f'{rig.ten}-mai-{i}', R * 0.26, b.m('toc'), scale=(1.0, 0.5, 0.85),
                       bien=lambda xx, yy, zz: (xx + 0.45 * max(0, -zz) ** 1.5, yy, zz * (1.0 if zz > 0 else 1.5)))
            b.khoi(bl, 'toc', bc, (x * R * 0.98, y * R * 0.97, zc + z * R * 0.95), (math.radians(-38), g * 0.3, -0.2),
                   vien=False)
        q = [(0.0, 0.0, 1.0), (0.0, 0.0, 1.18), (0.07, 0.0, 1.32), (0.12, 0.0, 1.46), (0.06, 0.0, 1.58),
             (-0.04, 0.0, 1.6), (-0.1, 0.0, 1.51), (-0.09, 0.0, 1.42)]
        hoi = K.ong_cong(f'{rig.ten}-hoi', [(x * R * 1.4, y, zc + z * R * 1.0) for x, y, z in q], 0.03, b.m('toc'),
                         r_cuoi=0.014)
        K.gan(hoi, bc)
    else:
        def mep(cx, cy):
            # mái lệch: cao bên trái người xem, rủ chéo xuống bên phải; hai bên trên tai; sau gáy gọn
            truoc = _sau(-cy, 0.5, 0.85)
            lech = 0.42 - 0.22 * (cx + 1) / 2
            return 0.08 * (1 - truoc) + lech * truoc - 0.62 * _sau(cy, -0.1, 0.5)
        toc = _toc_mu(f'{rig.ten}-toc', R, b.m('toc', nham=0.5), mep, phong=1.07)
        b.khoi(toc, 'toc', bc, (0, 0, zc))
        for s in (-1, 1):  # hai búi hai bên đỉnh đầu + dây buộc màu phụ
            b.khoi(K.cau(f'{rig.ten}-bui-{s}', R * 0.3, b.m('toc')), 'toc', bc, (s * R * 0.72, R * 0.05, zc + R * 0.82))
            b.khoi(K.xuyen(f'{rig.ten}-buoc-{s}', R * 0.2, R * 0.055, b.m('phu')), 'phu', bc,
                   (s * R * 0.6, R * 0.04, zc + R * 0.7), (0, s * 0.75, 0))
        for k, dx in enumerate((-0.07, 0.07)):  # kẹp nơ nhỏ trên mái
            b.khoi(K.cau(f'{rig.ten}-kep-{k}', R * 0.1, b.m('phu'), scale=(1.0, 0.45, 0.7)), 'phu', bc,
                   (R * (0.52 + dx), -R * 0.78, zc + R * 0.6), (math.radians(-50), 0.3, 0.35 + dx * 4), vien=False)
        b.khoi(K.cau(f'{rig.ten}-kep-g', R * 0.05, b.m('phu')), 'phu', bc, (R * 0.52, -R * 0.82, zc + R * 0.6),
               vien=False)


# ------------------------------------------------------------------ hướng 2: Lật Đật
def _lat_dat(b, gioi):
    rig = b.rig
    nu = gioi == 'nu'
    hong = rig.x['hong']
    hong.location = (0, 0, 0.115)
    for ben, s in (('T', 1), ('P', -1)):
        _chan(b, hong, ben, (s * 0.12, -0.02, 0.0), 0.06, 0.04, (0.08, 0.11, 0.055))
    than = K.truc('than', hong, (0, 0, 0.0))
    rig.x['than'] = than
    Rx, Ry, Rz, zc = 0.37, 0.33, 0.48, 0.42

    def trung(x, y, z):
        k = 1 + 0.09 * max(0, -z) - 0.05 * max(0, z)
        return x * k, y * k, z
    b.khoi(K.cau(f'{rig.ten}-than', 1.0, b.m('ao'), scale=(Rx, Ry, Rz), seg=64, rings=32, bien=trung), 'ao', than,
           (0, 0, zc))
    b.khoi(K.vuong_bo(f'{rig.ten}-tui', (0.16, 0.03, 0.065), b.m('ao2'), n=3), 'ao2', than, (0, -0.31, 0.19),
           (math.radians(-14), 0, 0), vien=False)
    for ben, s in (('T', 1), ('P', -1)):
        _tay(b, than, ben, (s * 0.32, 0, 0.36), 0.055, 0.13, 0.05, 0.11, 0.066)
        rig.dat_nghi('vai_' + ben, (0, -s * 24, 0))
    # trục đầu ở tâm khối trứng: cúi, quay đầu thì ô mặt trượt theo mặt cong của mũ, không chìm vào thân
    co = K.truc('co', than, (0, 0, zc))
    rig.x['co'] = co
    dau = K.truc('dau', co, (0, 0, 0))
    rig.x['dau'] = dau
    xoay = K.truc('dau_bc', dau, (0, 0, 0))
    rig.x['dau_bc'] = xoay
    bc = K.truc(f'{rig.ten}-mat-goc', xoay, (0, 0, 0.56 - zc))
    Rf = 0.2
    mm = K.mat_mat(f'{rig.ten}-mat', 'lat-dat', gioi, DA, Rf * 1.02, z0=0.0)
    rig.mat_mat.append(mm)
    rig.mats.setdefault('da', []).append(mm)
    mat_o = K.cau(f'{rig.ten}-mat-o', 1.0, mm, scale=(0.205, 0.075, 0.18), seg=64, rings=32)
    b.khoi(mat_o, 'da', bc, (0, -0.27, 0.02))
    vien_mu = K.xuyen(f'{rig.ten}-vien-mu', 1.0, 0.052, b.m('ao2'), scale=(0.222, 0.198, 1.0), quay=(math.pi / 2, 0, 0))
    b.khoi(vien_mu, 'ao2', bc, (0, -0.29, 0.02))
    for i, x in enumerate((-0.1, 0.0, 0.1)):
        b.khoi(K.cau(f'{rig.ten}-mai-{i}', 1.0, b.m('toc', nham=0.5), scale=(0.075, 0.035, 0.05)), 'toc', bc,
               (x, -0.305 + abs(x) * 0.25, 0.165 - abs(x) * 0.25), (math.radians(-20), 0, -x * 2.5), vien=False)
    for s in (-1, 1):
        d = K.ong_cong(f'{rig.ten}-day-{s}', [(s * 0.075, -0.32, -0.15), (s * 0.08, -0.34, -0.22),
                                              (s * 0.078, -0.345, -0.29)], 0.009, b.m('day'))
        K.gan(d, bc)
        b.khoi(K.vien_nang(f'{rig.ten}-dau-day-{s}', 0.013, 0.03, b.m('ao2')), 'ao2', bc,
               (s * 0.078, -0.345, -0.285), vien=False)
    if nu:
        for s in (-1, 1):
            b.khoi(K.cau(f'{rig.ten}-bim-{s}', 1.0, b.m('toc'), scale=(0.11, 0.065, 0.07)), 'toc', bc,
                   (s * 0.38, -0.02, 0.03), (0, s * 0.5, 0))
            b.khoi(K.xuyen(f'{rig.ten}-buoc-{s}', 0.045, 0.016, b.m('phu')), 'phu', bc, (s * 0.335, -0.02, 0.03),
                   (0, math.pi / 2, 0), vien=False)
        b.khoi(K.cau(f'{rig.ten}-no', 1.0, b.m('phu'), scale=(0.07, 0.03, 0.045)), 'phu', bc, (0.15, -0.16, 0.27),
               (math.radians(-40), 0, -0.45))


# ------------------------------------------------------------------ hướng 3: Đèn Lồng
def _den_long(b, gioi):
    rig = b.rig
    nu = gioi == 'nu'
    hong = rig.x['hong']
    hong.location = (0, 0, 0.5)
    for ben, s in (('T', 1), ('P', -1)):  # quần dài phủ chân: bớt dáng búp bê gỗ que
        _chan(b, hong, ben, (s * 0.078, 0, -0.02), 0.052, 0.33, (0.076, 0.12, 0.06), vai_chan='quan')
    if nu:
        vay = K.vuong_bo(f'{rig.ten}-vay', (0.15, 0.12, 0.1), b.m('ao2'), n=2.4,
                         bien=lambda x, y, z: (x * (1.25 - 0.25 * z), y * (1.25 - 0.25 * z), z))
        b.khoi(vay, 'ao2', hong, (0, 0, -0.02))
    else:
        b.khoi(K.vuong_bo(f'{rig.ten}-quan', (0.135, 0.095, 0.085), b.m('quan'), n=2.3), 'quan', hong, (0, 0, -0.02))
    than = K.truc('than', hong, (0, 0, 0.02))
    rig.x['than'] = than
    b.khoi(K.vuong_bo(f'{rig.ten}-ao', (0.168, 0.125, 0.175), b.m('ao'), n=2.8,
                      bien=lambda x, y, z: (x * (1 + 0.1 * z), y, z)), 'ao', than, (0, 0, 0.16))
    b.khoi(K.xuyen(f'{rig.ten}-co-ao', 0.07, 0.03, b.m('ao2')), 'ao2', than, (0, 0, 0.325))
    b.khoi(K.vuong_bo(f'{rig.ten}-nep', (0.03, 0.01, 0.12), b.m('ao2'), n=3), 'ao2', than, (0.0, -0.106, 0.17),
           vien=False)
    for ben, s in (('T', 1), ('P', -1)):
        _tay(b, than, ben, (s * 0.17, 0, 0.29), 0.05, 0.15, 0.046, 0.14, 0.056, vai_ban='gang')
        rig.dat_nghi('vai_' + ben, (0, -s * 8, 0))
    co = K.truc('co', than, (0, 0, 0.33))
    rig.x['co'] = co
    b.khoi(K.vien_nang(f'{rig.ten}-co', 0.03, 0.06, b.m('go'), huong=1), 'go', co)
    dau = K.truc('dau', co, (0, 0, 0.06))
    rig.x['dau'] = dau
    bc = K.truc('dau_bc', dau, (0, 0, 0))
    rig.x['dau_bc'] = bc
    R = 0.25
    rig.lua = b.L['ao']  # lụa đèn theo màu phe
    mm = K.mat_mat(f'{rig.ten}-mat', 'den-long', gioi, K.sang_hon(rig.lua, 0.12), R * 0.8, z0=-0.02, kieu='giay',
                   vien='#FFE6B0')
    rig.mat_mat.append(mm)

    def suon(x, y, z):  # dáng trứng thuôn cao như đèn Hội An (cao ~1,3 lần rộng), 8 múi nông, hai đầu thu nhỏ
        k = (1 + 0.02 * math.cos(8 * math.atan2(y, x)) * (1 - abs(z)) ** 0.5) * (1 - 0.12 * abs(z) ** 3)
        return x * k * 0.86, y * k * 0.84, z * 1.12
    dau_o = K.cau(f'{rig.ten}-dau', R, mm, seg=72, rings=48, bien=suon)
    zc = R * 1.14
    K.gan(dau_o, bc, (0, 0, zc))
    dau_o.visible_shadow = False
    # nắp và đáy: đĩa tiện PHẲNG một tầng có gờ, sơn mài đỏ sẫm, khoen treo kim loại nhỏ trên đỉnh
    # (bỏ các tầng tròn chồng nhau: nhìn nghiêng đọc thành hình đống xoắn)
    son = b.m('go_sam', nham=0.3)
    kl = K.mat_mo(f'{rig.ten}-khoen-m', '#C9A24E', nham=0.3, tu_sang=0.08)
    zt, zd = zc + R * 1.06, zc - R * 1.06
    go = [b.khoi(_dia(f'{rig.ten}-nap', 0.088, 0.036, son), 'go_sam', bc, (0, 0, zt + 0.01)),
          b.khoi(K.xuyen(f'{rig.ten}-nap-go', 0.089, 0.0055, kl), 'go_sam', bc, (0, 0, zt + 0.01)),
          b.khoi(_dia(f'{rig.ten}-nap-2', 0.06, 0.016, son), 'go_sam', bc, (0, 0, zt + 0.034)),
          b.khoi(K.xuyen(f'{rig.ten}-nap-go2', 0.061, 0.004, kl), 'go_sam', bc, (0, 0, zt + 0.034)),
          b.khoi(_dia(f'{rig.ten}-day', 0.082, 0.022, son), 'go_sam', bc, (0, 0, zd - 0.004)),
          b.khoi(K.xuyen(f'{rig.ten}-day-go', 0.082, 0.006, son), 'go_sam', bc, (0, 0, zd - 0.004)),
          b.khoi(K.xuyen(f'{rig.ten}-khoen', 0.02, 0.0045, kl, quay=(math.pi / 2, 0, 0)), 'go_sam', bc,
                 (0, 0, zt + 0.064))]
    for o in go:
        o.visible_shadow = False
    # tua mảnh nhiều sợi treo dưới đáy, ở hai bên hông đèn (không rủ trước ngực), màu vàng kim / hồng kim
    tua_m = K.mat_mo(f'{rig.ten}-tua-m', '#FFC2D4' if nu else '#FFC94E', nham=0.85, tu_sang=0.6)
    rig.mats.setdefault('tua', []).append(tua_m)
    dai = 0.19 if nu else 0.17
    for i, goc in enumerate((-100, 100)):
        a = math.radians(goc)
        x, y = 0.078 * math.sin(a), -0.078 * math.cos(a)
        s = math.copysign(1, x)
        b.khoi(K.cau(f'{rig.ten}-tua-hat-{i}', 0.014, kl), 'go_sam', bc, (x, y, zd - 0.014))
        for j, (dx, dy, nghieng) in enumerate(((0.0, 0.0, 0.1), (0.008, 0.006, 0.2), (-0.006, 0.007, 0.0),
                                               (0.004, -0.007, 0.15))):
            soi = K.vien_nang(f'{rig.ten}-tua-{i}-{j}', 0.0075, dai * (1 - 0.08 * j), tua_m, r2=0.011)
            b.khoi(soi, 'phu', bc, (x + s * dx, y + dy, zd - 0.02), (0, s * nghieng, 0))
    # đèn thật trong đầu: soi sáng thân và cảnh quanh
    d = bpy.data.lights.new(f'{rig.ten}-den', 'POINT')
    d.energy = 6.0
    d.shadow_soft_size = 0.12
    d.color = K.rgb('#FFB45E')[:3]
    o = bpy.data.objects.new(f'{rig.ten}-den', d)
    bpy.context.scene.collection.objects.link(o)
    K.gan(o, bc, (0, -0.02, zc))
    rig.den, rig.den_manh = o, 6.0


def _ve_phang(rig):
    """Chi tiết vẽ phẳng lên bề mặt (đọc trong khoi._chi_tiet): gân bo gấu áo, cổ tay, cổ mũ; mũi chỉ túi áo."""
    for o in rig.goc().children_recursive:
        if o.type != 'MESH' or not o.data.materials:
            continue
        ten, m0 = o.name, o.data.materials[0].name
        zs = [c[2] for c in o.bound_box]
        if ten.endswith('-co-ao'):
            o['bo_on'], o['bo_z'], o['bo_n'] = 1.0, max(zs) + 1.0, 40.0
        elif ten.endswith('-ao') or ten.endswith('-than'):
            o['bo_on'], o['bo_z'], o['bo_n'] = 1.0, min(zs) + (0.07 if ten.endswith('-than') else 0.04), 44.0
        elif ('-cang-' in ten and m0.endswith('-ao')) or '-tayao-' in ten:
            o['bo_on'], o['bo_z'], o['bo_n'] = 1.0, min(zs) + 0.032, 20.0
        elif ten.endswith('-tui'):
            xs = [c[0] for c in o.bound_box]
            o['tui_on'], o['tui_a'], o['tui_c'] = 1.0, max(xs), max(zs)


def _cham_dat(rig):
    """Hạ trục hông để đế giày chạm z của gốc."""
    from mathutils import Vector
    goc = rig.goc()
    bpy.context.view_layer.update()
    thap = min((o.matrix_world @ Vector(c)).z for o in goc.children_recursive if o.type == 'MESH'
               for c in o.bound_box)
    rig.x['hong'].location.z -= (thap - goc.matrix_world.translation.z) / goc.scale[2]


_DUNG = {'banh-bao': _banh_bao, 'lat-dat': _lat_dat, 'den-long': _den_long}
DANH_SACH = []


def tao_nhan_vat(huong, gioi='nam', look=None, ten=None, vi_tri=(0, 0, 0), xoay_z=0.0, ti_le=1.0):
    """Dựng một nhân vật và trả về Rig.

    huong ∈ {'banh-bao', 'lat-dat', 'den-long'}; gioi ∈ {'nam', 'nu'}; look ∈ LOOK (mặc định nam 'xanh', nữ 'hong').
    vi_tri: chân chạm đất tại đây; xoay_z: độ (0 = nhìn về −Y); ti_le: nhân cỡ."""
    if huong not in _DUNG:
        raise ValueError(f'hướng lạ: {huong}; có {list(_DUNG)}')
    if gioi not in ('nam', 'nu'):
        raise ValueError('gioi phải là nam hoặc nu')
    look = look or ('xanh' if gioi == 'nam' else 'hong')
    ten = ten or f'{huong}-{gioi}-{len(DANH_SACH)}'
    rig = Rig(ten, huong, gioi)
    for k, v in THONG_SO[huong].items():
        setattr(rig, k, v)
    rig.cao *= ti_le
    goc = K.truc(ten, None, vi_tri)
    goc.rotation_euler = (0, 0, math.radians(xoay_z))
    goc.scale = (ti_le,) * 3
    rig.x['goc'] = goc
    rig.x['hong'] = K.truc('hong', goc)
    b = _Bo(rig, look)
    _DUNG[huong](b, gioi)
    _cham_dat(rig)
    _ve_phang(rig)
    bpy.context.view_layer.update()  # chiều dài chân (khớp hông tới đất, m thế giới) cho đi bộ và ngồi
    rig.dai_chan = rig.x['chan_T'].matrix_world.translation.z - goc.matrix_world.translation.z
    for k, e in rig.x.items():
        if k != 'goc':
            e.name = f'{ten}-{k}'
        rig.nghi.setdefault(k, tuple(math.degrees(a) for a in e.rotation_euler))
        rig.nghi_loc[k] = tuple(e.location)
    rig.look = look
    DANH_SACH.append(rig)
    return rig

"""Thư viện 3D bão — lốc xoáy và mây bão. Bốn dạng lốc có thật, chọn theo báo cáo NWS của từng cơn:
  'nem'        nêm rất rộng, thấp, bị mưa bọc (Joplin 2011, El Reno 2013, Moore 2013): khó thấy rõ phễu
  'non'        phễu nón cổ điển, loe lên mây (đa số lốc mạnh nhìn rõ)
  'day'        dây thừng mảnh, uốn cong (lốc đang tan hoặc lốc yếu)
  'nhieu_xoay' phễu chính mờ + 3–5 xoáy con quay quanh (lốc nhiều xoáy, ví dụ Jarrell 1997)

    import loc
    L = loc.loc('nem', (0, 220, 0), ti_le=2.6)     # trả dict: goc (empty gốc), cac_phan, cao_may
    loc.quay(L, n=120)                              # xoay ngược kim đồng hồ (bán cầu bắc) + trôi tùy chọn
    loc.may_bao((0, 220, 0), cao=L['cao_may'])      # chân mây + mây tường trên lốc
Gốc lốc ở chân (z = 0); mọi phần là con của L['goc'], đổi vị trí/tỉ lệ bằng goc.location / goc.scale.
"""
import math
import random

from mathutils import Vector

import nen
from nen import P, toon

CAO = 46.0  # chiều cao phễu (đơn vị cục bộ, trước tỉ lệ)

# biên dạng (bán kính theo độ cao) của từng dạng, đơn vị cục bộ
_PROF = {
    'non': (lambda z: 7.5 + (z / CAO) ** 1.7 * 15, lambda z: 5.0 + (z / CAO) ** 1.9 * 10),
    'nem': (lambda z: 19 + (z / CAO) ** 1.3 * 11, lambda z: 15 + (z / CAO) ** 1.5 * 8),
    'day': (lambda z: 0.9 + (z / CAO) ** 3.0 * 6, lambda z: 0.6 + (z / CAO) ** 3.2 * 3),
    'nhieu_xoay': (lambda z: 15 + (z / CAO) ** 1.4 * 12, lambda z: 0.0),
}
_MAC_DINH = {  # mau_ngoai, alpha_ngoai, mat_do_mua, mat_do_bui, so_manh
    'non': ('#8C9EA3', 0.7, 0.09, 0.5, 70),
    'nem': ('#6F8287', 0.85, 0.16, 0.6, 110),
    'day': ('#A9B8BC', 0.75, 0.0, 0.25, 12),
    'nhieu_xoay': ('#8C9EA3', 0.35, 0.08, 0.55, 80),
}


def loc(kieu='non', vi_tri=(0, 220, 0), ti_le=2.8, mua=None, bui=None, manh=None, mau=None, seed=1, ten='lo'):
    """Dựng một cơn lốc. mua/bui = mật độ (None = mặc định của dạng, 0 = tắt); manh = số mảnh vụn bay."""
    rng = random.Random(seed)
    m_ngoai, a_ngoai, d_mua, d_bui, n_manh = _MAC_DINH[kieu]
    mau = mau or m_ngoai
    d_mua = d_mua if mua is None else mua
    d_bui = d_bui if bui is None else bui
    n_manh = n_manh if manh is None else manh
    goc = toon.rong(ten, tuple(vi_tri))
    goc.scale = (ti_le,) * 3
    phan = {}
    zs = [0, 2, 5, 9, 14, 20, 27, 34, 40, CAO - 2]
    lech = None
    if kieu == 'day':  # trục uốn chữ S, chân lệch xa so với đỉnh
        lech = lambda z: (9 * math.sin(math.pi * (1 - z / CAO)) * (1 - z / CAO), 3 * math.sin(2.2 * z / CAO))  # noqa: E731
        zs = [i * CAO / 24 for i in range(24)]
    r_ngoai, r_trong = _PROF[kieu]
    phan['ngoai'] = nen.tien(f'{ten}-pheu-ngoai', [(r_ngoai(z), z) for z in zs],
                             nen.vl_mo(f'{ten}-pheu-ngoai', mau, a_ngoai, bang=5 if kieu != 'nem' else 3.5, nhieu=3,
                                       sau_chan=0.45 if kieu == 'nem' else 0.3), lech=lech)
    if kieu != 'nhieu_xoay':
        phan['trong'] = nen.tien(f'{ten}-pheu-trong', [(r_trong(z), z) for z in zs[:-1]],
                                 nen.vl_mo(f'{ten}-pheu-trong', '#55666C', 0.95, bang=0, nhieu=4), lech=lech)
    else:  # xoáy con: phễu nhỏ quanh tâm, mỗi cái gắn vào một empty quay riêng
        phan['xoay_con'] = []
        for k in range(4):
            e = toon.rong(f'{ten}-xc{k}', (0, 0, 0))
            e.parent = goc
            e.rotation_euler.z = k * math.pi / 2 + rng.uniform(-0.3, 0.3)
            r0 = rng.uniform(1.6, 2.4)
            v = nen.tien(f'{ten}-xoay-con{k}', [(r0 + (z / 22) ** 1.6 * 3, z) for z in (0, 3, 7, 12, 17, 22)],
                         nen.vl_mo(f'{ten}-xc{k}', '#55666C', 0.9, bang=4, nhieu=4, sau_chan=0.2), seg=24)
            v.location = (rng.uniform(9, 13), 0, 0)
            v.parent = e
            v.visible_shadow = False
            phan['xoay_con'].append(e)
    for k in ('ngoai', 'trong'):
        if k in phan:
            phan[k].parent = goc
            phan[k].visible_shadow = False
    # bụi xoáy ở chân
    if d_bui:
        r_b = r_ngoai(0) * (1.6 if kieu != 'day' else 4)
        b = toon.cau(f'{ten}-bui', 1, (lech(0)[0] if lech else 0, 0, 3.5), nen.vl_khoi(f'{ten}-bui', '#5C4A3A', d_bui),
                     scale=(r_b, r_b, 6 if kieu != 'nem' else 9), seg=16)
        b.parent = goc
        b.visible_shadow = False
        phan['bui'] = b
    # màn mưa bọc (dày hơn ở phía sau-phải: mưa trong luồng giáng phía sau của supercell)
    if d_mua:
        phan['mua'] = []
        for k, (dx, dy, sx, sy, sz, dd) in enumerate(((5, -2, 30, 20, 26, 1.0), (24, 6, 28, 22, 24, 1.4))):
            s = 1.5 if kieu == 'nem' else 1.0
            mu = toon.cau(f'{ten}-mua{k}', 1, (dx * s, dy, 20), nen.vl_khoi(f'{ten}-mua{k}', '#8FA7AE' if k == 0 else '#7E929A',
                                                                       d_mua * dd, nhieu=0.08, tuong_phan=1.3),
                          scale=(sx * s, sy * s, sz), seg=16)
            mu.parent = goc
            mu.visible_shadow = False
            phan['mua'].append(mu)
    # mảnh vụn bay vòng quanh chân (mỗi mảnh trên một empty quay; gần tâm quay nhanh hơn)
    phan['manh'] = []
    mv, mv2 = toon.toon(P['go'], 'manh'), toon.toon('#3A3036', 'manh2')
    r_min = r_ngoai(0) * 0.8
    for k in range(n_manh):
        e = toon.rong(f'{ten}-qm{k}', (0, 0, 0))
        e.parent = goc
        r = rng.uniform(r_min, r_min * 2.2)
        z = rng.uniform(0.5, 18)
        b = toon.hop(f'{ten}-manh{k}', (rng.uniform(0.3, 1.1), rng.uniform(0.1, 0.4), 0.06), (r, 0, z), mv if k % 3 else mv2,
                     bevel=0.0, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
        b.parent = e
        e.rotation_euler.z = rng.uniform(0, 2 * math.pi)
        phan['manh'].append((e, b, 1.2 * r_min * 2 / r))
    return dict(goc=goc, kieu=kieu, cac_phan=phan, cao_may=CAO * ti_le, ti_le=ti_le)


def quay(L, n=120, vong=0.6, troi=None):
    """Hoạt hình n khung: phễu xoay ngược kim đồng hồ (nhìn từ trên), lớp trong nhanh hơn, mảnh vụn quay vòng;
    troi = (dx, dy) m: lốc trôi trong n khung."""
    p = L['cac_phan']
    T = 2 * math.pi
    if 'ngoai' in p:
        nen.kf(p['ngoai'], 'rotation_euler', [(1, (0, 0, 0)), (n, (0, 0, T * vong))])
    if 'trong' in p:
        nen.kf(p['trong'], 'rotation_euler', [(1, (0, 0, 0)), (n, (0, 0, T * vong * 1.5))])
    for k, e in enumerate(p.get('xoay_con', [])):
        z0 = e.rotation_euler.z
        nen.kf(e, 'rotation_euler', [(1, (0, 0, z0)), (n, (0, 0, z0 + T * vong * 1.3))])
    if 'bui' in p:
        nen.kf(p['bui'], 'rotation_euler', [(1, (0, 0, 0)), (n, (0, 0, T * vong * 1.2))])
    for e, b, w in p.get('manh', []):
        z0 = e.rotation_euler.z
        nen.kf(e, 'rotation_euler', [(1, (0, 0, z0)), (n, (0, 0, z0 + T * vong * w))])
        r0 = tuple(b.rotation_euler)
        nen.kf(b, 'rotation_euler', [(1, r0), (n, (r0[0] + 9, r0[1] + 6, r0[2]))])
    if troi:
        g = L['goc']
        x, y, z = g.location
        nen.kf(g, 'location', [(1, (x, y, z)), (n, (x + troi[0], y + troi[1], z))])


def may_bao(tam=(0, 220, 0), cao=128.0, rong=420.0, seed=3, tuong=True, ti_le_tuong=22 * 2.8):
    """Chân mây bão phủ trời (các khối mây dẹt tối) + mây tường hạ thấp ngay trên lốc."""
    rng = random.Random(seed)
    toi, vua = toon.toon(P['chan_may'], 'chan-may'), toon.toon(P['may'], 'may')
    out = []
    for k in range(26):
        out.append(toon.cau(f'chan-may{k}', rng.uniform(40, 80),
                            (tam[0] + rng.uniform(-rong, rong), tam[1] + rng.uniform(-50, 300), cao + rng.uniform(4, 30)),
                            toi if k % 3 else vua, scale=(1.6, 1.2, 0.3), seg=16))
    if tuong:
        out.append(toon.cau('may-tuong', ti_le_tuong, (tam[0], tam[1] + 6, cao - 3 * cao / CAO), toi, scale=(1.15, 1.0, 0.3),
                            seg=24))
    return out

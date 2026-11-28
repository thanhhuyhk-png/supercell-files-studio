"""Thế giới 6: bảng lật chữ (split-flap) ở bến xe Việt, cho số liệu so sánh ("ĐÚNG GIỜ" lật thành "TRỄ 15P").

Bến xe khách Việt về đêm: mái tôn dốc trên xà gồ thép, cột thép sơn xanh vàng, sàn bê tông có vạch vàng, quầy vé ô kính có bảng LED đỏ
chạy chữ, biển xanh "BẾN XE MIỀN ĐÔNG" vắt ngang cửa bến, bảng lật chữ treo bằng bốn sợi cáp dưới mái, ghế nhựa xanh, vali, bao tải, thùng
carton, người chờ; ngoài bến là xe khách giường nằm hai tầng cửa sổ có rèm, đèn pha, biển nhà xe (hư cấu "SAO ĐÊM") và hai cột đèn pha.

Bảng lật: mỗi ô hai mesh nhỏ (phần tĩnh: nửa trên chữ MỚI + nửa dưới chữ CŨ; lá lật: nửa trên chữ cũ ở mặt trước + nửa dưới chữ mới ở mặt sau)
quay quanh trục X từ 0 tới 180° bằng keyframe; chữ lấy từ atlas ký tự (bang-chu.png + bang-chu.json, ô có lề >= 12 %, đủ dấu tiếng Việt),
thay được qua tex['bang_chu']. `dung_bang(...)` dùng lại được cho bảng khác (trường quay dùng làm bảng điểm lật số).

bien_the: tu / sang (danh sách hàng chữ IN HOA, tối đa 8 hàng x 30 ký tự, gồm 1 cột đệm mỗi bên), khung_lat (khung bắt đầu lật, mặc định 24), do_tre (khung trễ giữa ô liền
kề, mặc định 0,55), thoi_gian_lat (khung của một lần lật, mặc định 9), toc_do_led (cuộn chữ LED, UV/khung, mặc định 0,004).
"""
import json
import math
from pathlib import Path

import bmesh
import bpy

from . import loi
from . import nguoi_phu
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_anh, vl_mau_vat, vl_phat_mau_vat, den, rong, tam_dung, mat_phang, ban_sao, goi_y,
                  rng, duong_tex, duong_cong)

TEN = 'bang_lat'
COT, HANG = 30, 8


def _hang(ten, gio, tinh):
    return f' {ten:<14}{gio} {tinh:<8} '


_TUYEN = (('ĐÀ LẠT', '07:30'), ('NHA TRANG', '08:00'), ('CẦN THƠ', '08:15'), ('VŨNG TÀU', '08:40'), ('BUÔN MA THUỘT', '09:10'),
          ('PHAN THIẾT', '09:30'), ('HUẾ', '10:00'))
def _hang_en(ten, gio, tinh):
    return f' {ten:<9}{gio:>5} {tinh:<11} '.ljust(30)


_TUYEN_EN = (('BOSTON', '8:00'), ('CHICAGO', '8:15'), ('DENVER', '8:30'), ('PHOENIX', '8:45'), ('SEATTLE', '9:00'), ('AUSTIN', '9:15'),
             ('MIAMI', '9:30'))
_TT_EN = ('DELAYED 15M', 'DELAYED 40M', 'ON TIME', 'DELAYED 5M', 'DEPARTED', 'DELAYED 25M', 'CANCELED')


def bang_tu():
    if loi.NGON_NGU == 'en':
        return [' NIGHT BUS TERMINAL'] + [_hang_en(t, g, 'ON TIME') for t, g in _TUYEN_EN]
    return BANG_TU


def bang_sang():
    if loi.NGON_NGU == 'en':
        return [' NIGHT BUS TERMINAL'] + [_hang_en(t, g, s) for (t, g), s in zip(_TUYEN_EN, _TT_EN)]
    return BANG_SANG


BANG_TU = [' BẾN XE MIỀN ĐÔNG'] + [_hang(t, g, 'ĐÚNG GIỜ') for t, g in _TUYEN]
BANG_SANG = [' BẾN XE MIỀN ĐÔNG'] + [_hang(t, g, s) for (t, g), s in zip(_TUYEN, ('TRỄ 15P', 'TRỄ 40P', 'ĐÚNG GIỜ', 'TRỄ 5P', 'ĐÃ ĐI',
                                                                                    'TRỄ 25P', 'HỦY'))]


def _atlas(duong):
    j = Path(duong).with_suffix('.json')
    if not j.exists():
        raise FileNotFoundError(f'thiếu {j} (chạy tao_tex.py)')
    dd = json.load(open(j, encoding='utf-8'))
    return dd['chars'], dd['cols'], dd['rows']


def _uv_chu(c, chars, cols, rows, w_px, h_px):
    """UV của ký tự c trong atlas: (u0, u1, v đáy, v giữa, v đỉnh), thụt vào nửa điểm ảnh để lọc tuyến tính không lấy mẫu ô bên cạnh."""
    i = chars.find(c)
    if i < 0:
        i = 0
    cc, rr = i % cols, i // cols
    eu, ev = 0.5 / w_px, 0.5 / h_px
    u0, u1 = cc / cols + eu, (cc + 1) / cols - eu
    v_top, v_bot = 1 - rr / rows - ev, 1 - (rr + 1) / rows + ev
    return u0, u1, v_bot, 1 - (rr + 0.5) / rows, v_top


def _quad(bm, uv_layer, x0, x1, z0, z1, y, u0, u1, v0, v1, mat_i, dao_dung=False):
    """Mặt phẳng đứng tại y, pháp tuyến -Y (nhìn từ máy). Mặt sau (dao_dung): pháp tuyến +Y, v lật theo chiều z."""
    vs = [bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    if not dao_dung:
        f = bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    else:
        f = bm.faces.new((vs[1], vs[0], vs[3], vs[2]))
        uvs = [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]
    for lp, uv in zip(f.loops, uvs):
        lp[uv_layer].uv = uv
    f.material_index = mat_i


def dung_bang(vt, so_cot, so_hang, rc, rh, tu, sang_, khung_lat, do_tre, thoi_gian, tex, R, mau_khung, ten='bang'):
    """Dựng một bảng lật chữ ở vt (tâm bảng, mặt nhìn về -Y). Trả về (root, số ô lật). tu/sang là danh sách hàng chữ."""
    atlas = duong_tex(tex, 'bang_chu', 'bang-chu.png')
    chars, ac, ar = _atlas(atlas)
    img = bpy.data.images.load(str(atlas), check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    wpx, hpx = img.size
    m_lat = bpy.data.materials.new(ten + '-la-lat')
    m_lat.use_nodes = True
    nt = m_lat.node_tree
    p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Linear'
    nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.07
    p.inputs['Roughness'].default_value = 0.55
    root = rong(ten + '-goc')
    wb, hb = so_cot * rc, so_hang * rh
    for kt, vt_, m_ in (((wb + 0.5, 0.22, hb + 0.5), (0, 0.19, 0), vl(mau_khung, 0.45, kim=0.3)),
                        ((wb + 0.1, 0.16, hb + 0.1), (0, 0.15, 0), vl('#0B0912', 0.45))):
        o = hop(ten + '-khung', kt, vt_, m_, bo=0.05)
        o.parent = root
    n_lat = 0
    mep = 0.012
    for r in range(so_hang):
        a_ = (tu[r] if r < len(tu) else '').ljust(so_cot)[:so_cot]
        b_ = (sang_[r] if r < len(sang_) else a_).ljust(so_cot)[:so_cot]
        zc = hb / 2 - (r + 0.5) * rh
        for c in range(so_cot):
            xc = -wb / 2 + (c + 0.5) * rc
            co, cn = a_[c], b_[c]
            ou0, ou1, ov0, ovm, ov1 = _uv_chu(co, chars, ac, ar, wpx, hpx)
            nu0, nu1, nv0, nvm, nv1 = _uv_chu(cn, chars, ac, ar, wpx, hpx)
            hw, hh = rc / 2 - mep, rh / 2 - mep * 0.6
            bm = bmesh.new()
            uvl = bm.loops.layers.uv.new('UV')
            _quad(bm, uvl, -hw, hw, 0, hh, 0, nu0, nu1, nvm, nv1, 0)
            _quad(bm, uvl, -hw, hw, -hh, 0, 0, ou0, ou1, ov0, ovm, 0)
            me = bpy.data.meshes.new(f'o{r}-{c}')
            bm.to_mesh(me)
            bm.free()
            me.materials.append(m_lat)
            me.shade_flat()
            o = bpy.data.objects.new(f'{ten}-tinh{r}-{c}', me)
            o.location = (xc, 0.0, zc)
            loi.link(o)
            o.parent = root
            if co != cn:
                bm = bmesh.new()
                uvl = bm.loops.layers.uv.new('UV')
                _quad(bm, uvl, -hw, hw, 0, hh, -0.004, ou0, ou1, ovm, ov1, 0)
                _quad(bm, uvl, -hw, hw, 0, hh, 0.004, nu0, nu1, nv0, nvm, 0, dao_dung=True)
                me = bpy.data.meshes.new(f'lat{r}-{c}')
                bm.to_mesh(me)
                bm.free()
                me.materials.append(m_lat)
                me.shade_flat()
                lat = bpy.data.objects.new(f'{ten}-lat{r}-{c}', me)
                lat.location = (xc, -0.002, zc)
                loi.link(lat)
                lat.parent = root
                f0 = khung_lat + (c * do_tre + r * 1.3) + 3 * R()
                f1 = f0 + thoi_gian
                lat.rotation_euler = (0, 0, 0)
                lat.keyframe_insert('rotation_euler', frame=int(f0), index=0)
                lat.rotation_euler = (math.pi * 0.96, 0, 0)
                lat.keyframe_insert('rotation_euler', frame=int(f0 + (f1 - f0) * 0.8), index=0)
                lat.rotation_euler = (math.pi, 0, 0)
                lat.keyframe_insert('rotation_euler', frame=int(f1), index=0)
                n_lat += 1
        o = hop(ten + '-hang', (wb, 0.01, 0.004), (0, -0.006, zc), vl('#050408', 0.6), bo=0.0)
        o.parent = root
    root.location = vt
    return root, n_lat


def roof_z(y):
    """Cao độ mặt dưới mái tôn tại y: thấp ở phía nhà chờ, cao dần ra phía bến xe (biển cửa bến và xe không bị mái che)."""
    return 3.9 + (y + 3.0) * 0.12


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(tu=bang_tu(), sang=bang_sang(), khung_lat=24, do_tre=0.55, thoi_gian_lat=9, toc_do_led=0.004)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(31)
    sat = vl('#1A1622', 0.45, kim=0.6, ten='sat')
    den_mo = vl('#0B0912', 0.45, ten='den-mo')
    xanh_tru = vl('#1F4FA8', 0.5, ten='cot-xanh')
    vang_tru = vl(B['vang'], 0.5, ten='cot-vang')
    ton = vl(loi.tron('#8A94A0', B['nen2'], 0.45), 0.4, kim=0.7, ten='ton')
    xanh = vl('#2F6FD8', 0.5, ten='nhua-xanh')
    kem_tuong = vl(loi.tron('#E8D8A8', B['nen2'], 0.55), 0.85, ten='son-kem')
    xanh_chan = vl(loi.tron('#2E7A56', B['nen'], 0.45), 0.85, ten='son-xanh')
    be_tong = loi.vl_caro(loi.tron(B['nen2'], B['kem'], 0.28), loi.tron(B['nen2'], B['kem'], 0.22), 11, 11, 0.5, 0.15, 'be-tong')
    nhua_duong = vl(loi.tron(B['nen'], '#000000', 0.3), 0.7, ten='nhua-duong')

    # ------------------------------------------------ nền: sàn bê tông có vạch vàng, mặt bến nhựa đường, vạch trắng
    mat_phang('san-cho', (12.4, 8.2), (0, 0.9, 0.0), be_tong)
    mat_phang('mat-ben', (40, 14), (-3, 11.5, -0.01), nhua_duong)
    vang = vl(B['vang'], 0.6, ten='vach-vang')
    trang = vl(B['kem'], 0.7, ten='vach-trang')
    hop('vach-vang-mep', (12.4, 0.12, 0.012), (0, 4.9, 0.008), vang, bo=0)
    hop('vach-vang-ngoai', (12.4, 0.12, 0.012), (0, 3.2, 0.008), vang, bo=0)
    for i in range(14):
        hop('vach-trang', (0.9, 0.12, 0.012), (-5.9 + i * 1.0, 7.2, 0.0), trang, bo=0)

    # ------------------------------------------------ mái tôn dốc, xà gồ, cột thép xanh vàng
    for i in range(9):
        x = -5.4 + i * 1.35
        loi.ton_song(f'ton{i}', 1.38, 9.0, (x, 0.9, roof_z(0.9) + 0.06), ton, xoay=(math.atan(0.12), 0, 0))
    for i, y in enumerate((-2.9, -1.0, 0.9, 2.8, 4.5)):
        z = roof_z(y)
        hop('xa-go', (12.6, 0.08, 0.12), (0, y, z - 0.02), sat, bo=0.01)
    for x in (-5.8, -2.0, 1.8, 5.8):
        for y in (-2.7, 5.0):
            zt = roof_z(y) - 0.08
            tru('cot-thep', 0.1, zt, (x, y, zt / 2), xanh_tru, seg=20)
            tru('cot-bang-vang', 0.105, 0.35, (x, y, 0.6), vang_tru, seg=20)
            tru('cot-chan', 0.18, 0.1, (x, y, 0.05), sat, seg=20)

    # ------------------------------------------------ tường trái sơn kem + chân xanh; biển xanh vắt ngang cửa bến
    hop('tuong-trai', (0.2, 9.0, 4.4), (-6.1, 1.2, 2.2), kem_tuong, bo=0)
    hop('chan-tuong-trai', (0.22, 9.0, 1.0), (-6.09, 1.2, 0.5), xanh_chan, bo=0)
    plate = vl('#1F4FA8', 0.5, ten='bien-xanh')
    hop('bien-ben-nen', (5.4, 0.1, 0.8), (-3.0, 4.3, 4.0), plate, bo=0.04)
    o = chu('bien-ben-chu', loi.t('BẾN XE MIỀN ĐÔNG', 'NIGHT BUS TERMINAL'), (-3.0, 4.24, 4.0), 0.42, sang('#FFFFFF', 3.0), day=0.02)
    vat_sang_ds.append(o.name)
    den_that.append(den('AREA', (-3.0, 3.0, 4.2), '#FFFFFF', 35, 2.0, nhin=(-3.0, 4.3, 3.9), bong=False, ten='bien-ben-den').name)

    # ------------------------------------------------ quầy vé ô kính bên trái + bảng LED đỏ chạy chữ
    qx, qy = -4.3, 0.9
    hop('quay-ve-than', (3.0, 1.7, 2.7), (qx, qy, 1.35), vl(loi.tron(B['nau'], B['nen'], 0.2), 0.6), bo=0.04)
    hop('quay-ve-mai', (3.3, 2.0, 0.12), (qx, qy, 2.75), sat, bo=0.02)
    hop('quay-ve-bang', (2.9, 0.1, 0.12), (qx, qy - 0.9, 1.1), vl(B['nau_sang'], 0.5), bo=0.01)
    for k, dx in enumerate((-0.95, 0.0, 0.95)):
        hop(f'o-kinh-khung{k}', (0.78, 0.06, 0.9), (qx + dx, qy - 0.86, 1.6), den_mo, bo=0.02)
        o = hop(f'o-kinh{k}', (0.66, 0.05, 0.78), (qx + dx, qy - 0.9, 1.6), sang('#FFC878', 2.6), bo=0.01)
        vat_sang_ds.append(o.name)
        hop(f'o-kinh-ngan{k}', (0.06, 0.04, 0.78), (qx + dx + 0.18, qy - 0.93, 1.6), den_mo, bo=0.0)
        den_that.append(den('AREA', (qx + dx, qy - 1.2, 1.6), '#FFC878', 25, 0.7, nhin=(qx + dx, qy - 3, 0.7), bong=False, ten=f'o-kinh{k}-den').name)
    o = chu('quay-ve-chu', loi.t('VÉ XE', 'TICKETS'), (qx, qy - 0.9, 2.28), 0.22, sang(B['do'], 5.0), day=0.02)
    vat_sang_ds.append(o.name)
    led = loi.vl_anh_cuon(duong_tex(tex, 'led_tuyen', 'led-tuyen.png'), bt['toc_do_led'], 2.2, 'led-do-chay')
    hop('led-vien', (3.0, 0.08, 0.26), (qx, qy - 0.93, 2.55), den_mo, bo=0.02)
    bl = tam_dung('led-do', (2.88, 0.18), (qx, qy - 0.98, 2.55), led)
    vat_sang_ds.append(bl.name)
    den_that.append(den('AREA', (qx, qy - 1.3, 2.5), B['do'], 30, 1.2, nhin=(qx, qy - 3, 1.0), bong=False, ten='led-do-den').name)

    # ------------------------------------------------ bảng lật chữ treo dưới mái bằng 4 sợi cáp
    bx, by, bz = 1.7, 2.9, 2.6
    rc, rh = 0.15, 0.23
    root, n_lat = dung_bang((bx, by, bz), COT, HANG, rc, rh, bt['tu'], bt['sang'], bt['khung_lat'], bt['do_tre'], bt['thoi_gian_lat'], tex, R,
                            loi.tron(B['vang'], B['nen'], 0.35))
    for sx in (-1, 1):
        for sz in (1, -1):
            ong('cap-treo', (bx + sx * (COT * rc / 2 - 0.1), by, bz + sz * 0.8), (bx + sx * (COT * rc / 2 - 0.15), by, roof_z(by) - 0.05), 0.01, sat)
    den_that.append(den('AREA', (bx, by - 1.8, 3.9), '#FFF0D8', 55, 3.0, nhin=(bx, by, bz), ten='bang-den-roi', bong=False).name)
    for sx in (-1.3, 1.3):
        den_that.append(den('SPOT', (bx + sx * 1.3, by - 1.6, 3.9), '#FFE8C0', 110, 0.1, nhin=(bx + sx * 0.5, by, bz), goc=55, ten='bang-den-chieu').name)

    # ------------------------------------------------ xe khách giường nằm (hư cấu "SAO ĐÊM") ngoài bến
    cx, cy = -1.5, 9.4
    thanh_xe = vl(loi.tron(B['tim_dam'], B['nen'], 0.2), 0.35, phu=0.4, ten='xe-khach')
    day_xe = vl(loi.tron('#E8D8A8', B['nen'], 0.4), 0.4, ten='xe-day')
    hop('xe-thung', (11.0, 2.5, 2.3), (cx, cy, 1.55), thanh_xe, bo=0.18, seg=3)
    hop('xe-day', (11.0, 2.52, 0.55), (cx, cy - 0.01, 0.62), day_xe, bo=0.08, seg=3)
    hop('xe-mui', (11.0, 2.4, 0.45), (cx, cy, 2.95), thanh_xe, bo=0.15, seg=3)
    for hang_cs, zc in ((0, 1.35), (1, 2.35)):
        for i in range(10):
            x = cx - 4.7 + i * 1.04
            o = hop('xe-cua-so', (0.86, 0.05, 0.5), (x, cy - 1.27, zc), sang('#FFD890' if (i + hang_cs) % 3 else '#C9A0FF', 1.7), bo=0.03)
            vat_sang_ds.append(o.name)
            hop('xe-rem', (0.12, 0.04, 0.5), (x + 0.15 * ((i + hang_cs) % 3 - 1), cy - 1.3, zc), vl(B['tim'], 0.8), bo=0.01)
    o = chu('xe-bien-nha-xe', loi.t('NHÀ XE SAO ĐÊM  ·  TP.HCM – ĐÀ LẠT', 'NIGHT STAR COACH  -  BOSTON TO CHICAGO'), (cx, cy - 1.27, 0.95), 0.34, sang(B['vang'], 3.5), day=0.02)
    vat_sang_ds.append(o.name)
    for x in (cx - 3.6, cx - 0.2, cx + 3.2):
        tru('xe-banh', 0.52, 0.34, (x, cy - 1.15, 0.52), vl('#0A0810', 0.7), xoay=(0, math.radians(90), 0))
        tru('xe-banh-mam', 0.28, 0.36, (x, cy - 1.15, 0.52), vl('#9AA0AA', 0.3, kim=0.8), xoay=(0, math.radians(90), 0))
    for dy in (-0.75, 0.75):
        o = cau('xe-den-pha', 0.17, (cx - 5.5, cy + dy, 0.8), sang('#FFF2C8', 12.0), ti_le=(0.5, 1, 1))
        vat_sang_ds.append(o.name)
        den_that.append(den('SPOT', (cx - 5.7, cy + dy, 0.8), '#FFF2C8', 220, 0.1, nhin=(cx - 12, cy + dy * 2, 0.2), goc=70, ten='xe-den-pha').name)
    den_that.append(den('AREA', (cx, cy - 3.2, 2.0), '#FFC890', 35, 5.0, nhin=(cx, cy, 1.4), bong=False, ten='xe-cua-so-den').name)
    for px in (-5.0, 2.6):
        tru('cot-pha', 0.06, 5.0, (px, 6.2, 2.5), sat)
        hop('pha-dau', (0.7, 0.16, 0.3), (px, 6.1, 5.0), den_mo, bo=0.03, xoay=(math.radians(-20), 0, 0))
        o = hop('pha-kinh', (0.6, 0.04, 0.22), (px, 6.0, 4.97), sang('#FFE8C0', 7.0), bo=0.01, xoay=(math.radians(-20), 0, 0))
        vat_sang_ds.append(o.name)
        den_that.append(den('SPOT', (px, 6.0, 4.95), '#FFE0B0', 500, 0.2, nhin=(px, 8.0, 0.0), goc=75, ten='cot-pha-den').name)

    # ------------------------------------------------ xà tuýp dưới mái
    for i, (sy, c) in enumerate(((-1.8, B['kem']), (0.2, '#CFE8FF'), (2.2, B['kem']))):
        z = roof_z(sy) - 0.05
        for sx in (-3.6, 3.6):
            o = hop(f'tuyp{i}', (1.3, 0.07, 0.07), (sx, sy, z - 0.2), sang(c, 3.5), bo=0.02)
            vat_sang_ds.append(o.name)
            for dx in (-0.5, 0.5):
                ong('day-tuyp', (sx + dx, sy, z - 0.2), (sx + dx, sy, z + 0.05), 0.006, sat)
        den_that.append(den('AREA', (0.0, sy, z - 0.25), c, 60, 2.2, nhin=(0, sy, 0), ten=f'tuyp{i}-den', bong=True).name)

    # ------------------------------------------------ đồ nhà chờ: ghế nhựa xanh, ghế sắt, hành lý, người chờ
    for i, y in enumerate((-1.6, -0.7, 0.2)):
        for sx in (-1.5, -0.9, -0.3):
            tru('ghe-mat', 0.2, 0.04, (sx + 0.4, y + 1.6, 0.44), xanh)
            hop('ghe-lung', (0.4, 0.04, 0.3), (sx + 0.4, y + 1.6 + 0.17, 0.66), xanh, bo=0.02)
            for a in range(4):
                ang = a * math.pi / 2 + math.pi / 4
                tru('ghe-chan', 0.015, 0.42, (sx + 0.4 + 0.14 * math.cos(ang), y + 1.6 + 0.14 * math.sin(ang), 0.21), sat)
    for k, (bx_, by_) in enumerate(((5.0, -1.2), (5.0, 0.6), (5.0, 2.4))):
        hop('bang-ghe-sat', (0.5, 1.6, 0.05), (bx_, by_, 0.45), vl(B['nau_sang'], 0.5), bo=0.012)
        hop('bang-ghe-lung', (0.06, 1.6, 0.4), (bx_ + 0.2, by_, 0.72), vl(B['nau_sang'], 0.5), bo=0.012)
        for dy in (-0.7, 0.7):
            hop('bang-ghe-chan', (0.4, 0.05, 0.45), (bx_, by_ + dy, 0.225), sat, bo=0.01)
    mau_vali = (B['do'], B['tim'], B['lanh'], B['am'], B['xanh_la'], B['vang'])
    for i, (x, y) in enumerate(((2.6, -0.4), (3.0, -0.1), (3.4, -0.5), (-2.9, -1.8), (-3.4, -1.4), (-1.7, -2.2), (3.9, 0.9), (-0.8, 2.7))):
        w_, d_, h_ = (0.5, 0.26, 0.7) if i % 3 else (0.42, 0.22, 0.55)
        hop(f'vali{i}', (w_, d_, h_), (x, y, h_ / 2 + 0.05), vl(mau_vali[i % 6], 0.5, phu=0.2), bo=0.05, xoay=(0, 0, math.radians(R() * 50 - 25)))
        ong('vali-tay', (x, y - d_ / 2, h_ + 0.03), (x, y - d_ / 2 + 0.01, h_ + 0.3), 0.012, sat)
    for i, (x, y) in enumerate(((-2.1, 3.1), (-2.6, 3.3), (0.9, 3.7), (4.0, 3.0))):
        hop(f'thung-carton{i}', (0.55, 0.4, 0.4), (x, y, 0.2), vl('#B88A55', 0.8, ten='carton'), bo=0.02, xoay=(0, 0, math.radians(15 * i)))
        hop(f'thung-bang{i}', (0.08, 0.41, 0.41), (x, y, 0.2), vl('#E8D8B0', 0.5), bo=0.0, xoay=(0, 0, math.radians(15 * i)))
    for i, (x, y) in enumerate(((0.4, 3.4), (0.7, 3.6), (-0.5, -2.0), (4.4, 1.9))):
        cau(f'bao-tai{i}', 0.24, (x, y, 0.27), vl('#D8C8A0' if i % 2 else '#B8A880', 0.95, ten='bao'), ti_le=(1, 0.8, 1.15))
        cau(f'bao-tai-co{i}', 0.07, (x, y, 0.55), vl('#D8C8A0', 0.95))
    for i, (x, y, c1) in enumerate(((0.6, 0.2, B['do']), (0.85, 0.4, B['xanh_la']), (-2.2, 0.0, B['tim']))):
        cau(f'tui-nilon{i}', 0.2, (x, y, 0.2), vl(c1, 0.35, phu=0.3), ti_le=(1, 0.8, 1.1))
        cau(f'tui-nilon-co{i}', 0.05, (x, y, 0.45), vl(c1, 0.35))
    mau_ng = (B['tim'], B['kem'], B['do'], B['lanh'], B['vang'], '#F08AC0', B['xanh_la'])
    nguoi_phu.TAT_CA.clear()
    for i, (x, y, yaw) in enumerate(((-2.4, -0.6, 150), (-3.0, 2.2, 200), (-3.3, 1.7, 160), (2.1, 0.6, 170), (4.4, -0.4, 90), (4.5, 1.4, 100),
                                      (-0.6, 3.8, 20), (0.2, 4.0, -30), (3.4, 3.5, 190), (-1.5, 1.6, 140))):
        nguoi_phu.tao(f'nguoi-cho{i}', (x, y, 0.45 if x > 4.3 else 0.0), yaw, 1.15, mau_ng[i % 7], kieu=i,
                      bieu_cam=('met', 'thuong', 'tho')[i % 3])
    loi.tat_bong_vat_sang()

    may = dict(
        toan=goi_y((-0.1, -4.6, 1.5), (-0.5, 6.0, 2.7), 22, 5.6, (1.7, 2.9, 2.4), 'toàn: mái tôn, quầy vé có LED đỏ chạy chữ, bảng lật treo bên phải, xe khách giường nằm ngoài bến', 90),
        trung=goi_y((1.7, -1.3, 1.9), (1.7, 2.9, 2.6), 35, 4.0, (1.7, 2.9, 2.6), 'trung: cả bảng đang lật dở, ghế/hành lý nhoè tiền cảnh', 36),
        can=goi_y((2.7, 1.5, 3.25), (3.1, 2.9, 3.2), 85, 2.0, (3.1, 2.9, 3.2), 'cận: các ô cuối hàng đang lật từ ĐÚNG GIỜ sang TRỄ (chủ thể là lá lật)', 40),
        troi=dict(tu=goi_y((-3.0, -3.0, 1.4), (0.5, 5.5, 2.4), 28, 4.5, (1.7, 2.9, 2.4)),
                  den=goi_y((1.3, 0.2, 1.95), (1.7, 2.9, 2.6), 36, 4.5, (1.7, 2.9, 2.6))),
    )
    cho_dung = [dict(ten='goha-nha-cho', vi_tri=(0.3, 1.2, 0.0), xoay_z=-150, tu_the='dung', ghi_chu='đứng giữa nhà chờ, ngước nhìn bảng lật')]
    return dict(ten=TEN, may=may, cho_dung=cho_dung, cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(14, 14, 5), bien_the=bt, troi_tam_cuong_do=0.08, khung_chup=60, so_o_lat=n_lat)


def den_tam(kq):
    """ĐÈN TẠM của script thử: lấp ấm nhẹ từ phía máy để thấy ghế/vali."""
    den('AREA', (0.0, -4.0, 4.0), '#FFC890', 25, 6.0, nhin=(0, 3, 0.5), bong=False, ten='tam-lap', that=False)

"""Thế giới 3: cơ thể là giao thông. Mạch máu / dây thần kinh = đường hầm cao tốc giờ cao điểm đầy xe máy.

Ống mạch bán kính 6 m dọc theo +Y (đỏ nâu, nhẵn mờ, có gân vòng), trong lòng là mặt đường sáu làn (ba làn đi xa máy, ba làn ngược
chiều), vỉa hè, cột đèn đường, cổng chào "CAO TỐC TỦY SỐNG", dây thần kinh sáng chạy dọc trần có xung, hồng cầu lơ lửng, cuối hầm là
cửa sáng. Xe máy đồ chơi (thân tròn, người lái hình cầu) dựng bằng một mesh dùng chung nhân bản, màu đổi theo từng đối tượng.

bien_the: so_xe (mỗi làn, mặc định 26), toc_do (m/s, xe chạy theo khung: y = y0 + v*frame/30), hat (hạt giống bố cục xe),
cong_chao (bool, mặc định True).
"""
import math

import bmesh
import bpy

from . import loi
from .loi import them_hinh as _them_hinh
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_anh, vl_mau_vat, vl_phat_mau_vat, den, rong, tam_dung,
                  mat_phang, duong_cong, ban_sao, goi_y, rng, duong_tex)

TEN = 'giao_thong_co_the'
BK_ONG = 6.2
TAM_Z = 3.0


def _luoi_xe(ten, mats):
    """Mesh một chiếc xe máy toy (hướng đầu xe về +Y), mats = [thân (màu đối tượng), đen, lốp, đèn trước, đèn sau]."""
    bm = bmesh.new()
    for y in (0.62, -0.62):
        _them_hinh(bm, 'tru_x', (0.29, 0.11), (0, y, 0.29), 2)
        _them_hinh(bm, 'tru_x', (0.14, 0.13), (0, y, 0.29), 1)
    _them_hinh(bm, 'cau', (0.17, 0.55, 0.19), (0, 0.12, 0.56), 0)       # thân
    _them_hinh(bm, 'cau', (0.15, 0.2, 0.17), (0, 0.55, 0.62), 0, ('X', -0.25))  # yếm trước
    _them_hinh(bm, 'hop', (0.3, 0.52, 0.09), (0, -0.28, 0.73), 1)        # yên
    _them_hinh(bm, 'hop', (0.62, 0.05, 0.05), (0, 0.5, 0.98), 1)         # ghi đông
    _them_hinh(bm, 'hop', (0.05, 0.05, 0.42), (0, 0.55, 0.74), 1, ('X', -0.35))  # phuộc
    _them_hinh(bm, 'cau', (0.07, 0.05, 0.07), (0, 0.66, 0.9), 3)         # đèn trước
    _them_hinh(bm, 'cau', (0.06, 0.03, 0.04), (0, -0.7, 0.76), 4)        # đèn sau
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def _luoi_nguoi(ten, mat):
    bm = bmesh.new()
    _them_hinh(bm, 'cau', (0.17, 0.13, 0.22), (0, -0.12, 1.06), 0, ('X', 0.12))
    _them_hinh(bm, 'cau', (0.16, 0.16, 0.16), (0, -0.02, 1.4), 0)
    _them_hinh(bm, 'hop', (0.05, 0.4, 0.05), (0.2, 0.2, 1.0), 0, ('Z', 0.0))
    _them_hinh(bm, 'hop', (0.05, 0.4, 0.05), (-0.2, 0.2, 1.0), 0, ('Z', 0.0))
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(so_xe=26, toc_do=5.0, hat=7, cong_chao=True)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(bt['hat'])

    thanh = vl(loi.tron('#7A2A30', B['nen'], 0.25), 0.62, ten='thanh-mach')
    thanh_toi = vl(loi.tron('#5A1E2C', B['nen'], 0.4), 0.6, ten='thanh-toi')
    duong_m = vl(loi.tron(B['nen2'], B['nen'], 0.5), 0.5, phu=0.2, ten='mat-duong')
    via = vl(loi.tron(B['nau'], B['nen2'], 0.4), 0.7, ten='via-he')
    kem = vl(B['kem'], 0.6, ten='kem')
    vang = vl(B['vang'], 0.5, ten='vang')
    sat = vl('#1C1824', 0.5, kim=0.6, ten='sat')
    den_m = vl('#0B0912', 0.45, ten='den-mo')

    # ------------------------------------------------ lòng ống (nhìn từ trong) + gân vòng
    ong_ = tru('mach', BK_ONG, 90.0, (0, 35, TAM_Z), thanh, xoay=(math.radians(90), 0, 0), seg=64, nap=False)
    for i in range(0, 24):
        y = -8 + i * 4.0
        loi.vanh(f'gan{i}', BK_ONG - 0.05, 0.16, (0, y, TAM_Z), thanh_toi, xoay=(math.radians(90), 0, 0), seg=64, seg_nho=8)
    # ống gân ngang dài (cơ trơn) hai bên
    for s in (-1, 1):
        ong(f'co-day{s}', (s * 4.8, -8, 3.6), (s * 4.8, 86, 3.6), 0.12, vl(loi.tron('#8A3A40', B['nen'], 0.2), 0.5))
    # ------------------------------------------------ mặt đường, vạch, vỉa hè
    mat_phang('duong', (7.4, 100), (0, 38, 0.0), duong_m)
    for s in (-1, 1):
        hop(f'via{s}', (1.4, 100, 0.2), (s * 4.3, 38, 0.1), via, bo=0.03)
    hop('giai-phan-cach-a', (0.07, 100, 0.012), (-0.07, 38, 0.012), vang, bo=0.0)
    hop('giai-phan-cach-b', (0.07, 100, 0.012), (0.07, 38, 0.012), vang, bo=0.0)
    vach = hop('vach-goc', (0.1, 1.3, 0.012), (0, -20, 0.01), kem, bo=0.0)
    for x in (-2.4, -1.2, 1.2, 2.4):
        for i in range(40):
            ban_sao(vach, vt=(x, -6 + i * 2.6, 0.012))
    bpy.data.objects.remove(vach)
    # ------------------------------------------------ cột đèn đường
    for i in range(10):
        for s in (-1, 1):
            y = -2 + i * 8 + (4 if s > 0 else 0)
            tru('cot-den', 0.06, 3.6, (s * 4.4, y, 1.9), sat)
            ong('tay-den', (s * 4.4, y, 3.65), (s * 3.2, y, 3.8), 0.04, sat)
            lamp = cau('den-duong', 0.17, (s * 3.2, y, 3.72), sang(B['am'], 7.0), ti_le=(1, 1.4, 0.7))
            vat_sang_ds.append(lamp.name)
            if i < 6:
                den_that.append(den('POINT', (s * 3.2, y, 3.6), B['am'], 700, 0.15, ten=f'den-duong{i}{"p" if s > 0 else "t"}').name)
    # ------------------------------------------------ cổng chào + biển báo (texture phần C thay được)
    if bt['cong_chao']:
        y = 20.0
        for s in (-1, 1):
            hop('cong-cot', (0.3, 0.3, 4.6), (s * 4.6, y, 2.3), sat, bo=0.04)
        hop('cong-ngang', (9.6, 0.3, 0.35), (0, y, 4.75), sat, bo=0.04)
        bb = vl_anh(duong_tex(tex, 'bien_bao', 'bien-bao.png'), 1.5, 'bien-bao')
        bien = tam_dung('bien-bao', (4.4, 2.2), (0, y - 0.24, 5.95), bb)
        hop('bien-bao-khung', (4.6, 0.12, 2.4), (0, y - 0.1, 5.95), den_m, bo=0.04)
        vat_sang_ds.append(bien.name)
        for sx in (-1.6, 1.6):
            den_that.append(den('SPOT', (sx, y - 1.6, 4.9), '#FFFFFF', 160, 0.1, nhin=(sx, y, 5.9), goc=60, ten='bien-bao-den').name)
    # ------------------------------------------------ dây thần kinh sáng dọc trần + xung
    day_tk = vl(B['kem'], 0.4, phat=B['kem'], cuong_do=2.5, ten='day-than-kinh')
    for x in (-1.2, 1.2):
        duong_cong(f'day-than-kinh{x}', [(x, -8 + i * 6, 8.7 - 0.18 * math.sin(i * 0.9)) for i in range(16)], 0.07, day_tk)
        vat_sang_ds.append(f'day-than-kinh{x}')
    for k in range(10):
        x = (-1.2, 1.2)[k % 2]
        o = cau(f'xung{k}', 0.2, (x, 0, 8.66), sang(B['am'], 14.0), ti_le=(1, 3, 1))
        fcv = o.driver_add('location', 1)
        fcv.driver.type = 'SCRIPTED'
        fcv.driver.expression = f'-8+((frame*0.45+{k * 8.6:.2f})%78)'
        vat_sang_ds.append(o.name)
    # ------------------------------------------------ hồng cầu lơ lửng
    hc_mat = vl(loi.tron('#C02F3B', B['nen'], 0.1), 0.45, phu=0.3, ten='hong-cau')
    hc0 = loi.dia_lom('hc-goc', 0.34, 0.2, (0, 0, -50), hc_mat)
    for i in range(90):
        a = 2 * math.pi * R()
        r = 1.5 + 3.8 * math.sqrt(R())
        x, y, z = r * math.cos(a), -4 + 60 * R(), TAM_Z + r * math.sin(a)
        if z < 1.8 and abs(x) < 4.5:
            z += 2.5
        c = ban_sao(hc0, vt=(x, y, z), xoay=(R() * 3, R() * 3, R() * 3), ti_le=(0.8 + 0.5 * R(),) * 3)
        c.name = f'hong-cau{i}'
        fcv = c.driver_add('location', 1)
        fcv.driver.type = 'SCRIPTED'
        fcv.driver.expression = f'{y:.2f}+frame*0.035'
    bpy.data.objects.remove(hc0)
    # ------------------------------------------------ xe máy: một mesh, nhân bản, chạy theo khung
    mau_xe = (B['tim'], B['am'], B['lanh'], B['do'], B['kem'], B['xanh_la'], B['vang'])
    mau_nguoi = (B['tim'], B['kem'], B['do'], B['lanh'], B['vang'], '#F08AC0', B['xanh_la'])
    mats = [vl_mau_vat(0.55, 0.15, 'than-xe'), vl('#14111C', 0.5), vl('#0A0810', 0.7), sang('#FFF2C8', 10.0), sang('#FF3A2A', 9.0)]
    luoi_xe = _luoi_xe('luoi-xe', mats)
    luoi_ng = _luoi_nguoi('luoi-nguoi', vl_mau_vat(0.7, 0.0, 'ao-nguoi'))
    lan = [(-3.0, 1), (-1.8, 1), (-0.6, 1), (0.6, -1), (1.8, -1), (3.0, -1)]
    n_xe = 0
    for lx, hg in lan:
        y = -4 + 5 * R()
        v = bt['toc_do'] * (0.8 + 0.4 * R()) * hg
        while y < 62:
            x = lx + 0.18 * (R() - 0.5)
            yy = y
            # xe ngược chiều (hg=-1) quay đầu 180°
            xo = (0, 0, 0 if hg > 0 else math.pi)
            o = bpy.data.objects.new(f'xe{n_xe}', luoi_xe)
            o.location, o.rotation_euler = (x, yy, 0), xo
            o.color = loi.hexrgb(mau_xe[int(R() * len(mau_xe))])
            loi.link(o)
            ng = bpy.data.objects.new(f'nguoi{n_xe}', luoi_ng)
            ng.location, ng.rotation_euler = (x, yy, 0), xo
            ng.color = loi.hexrgb(mau_nguoi[int(R() * len(mau_nguoi))])
            loi.link(ng)
            for ob in (o, ng):
                fcv = ob.driver_add('location', 1)
                fcv.driver.type = 'SCRIPTED'
                fcv.driver.expression = f'{yy:.3f}+({v:.3f})*frame/30'
            n_xe += 1
            y += (66.0 / bt['so_xe']) * (0.6 + 0.8 * R())
    # ------------------------------------------------ cửa sáng cuối hầm
    cua = tru('cua-sang', 5.4, 0.3, (0, 82, TAM_Z), sang(loi.tron(B['am'], '#FFFFFF', 0.4), 4.0), xoay=(math.radians(90), 0, 0), seg=64)
    vat_sang_ds.append(cua.name)
    den_that.append(den('AREA', (0, 78, TAM_Z), B['am'], 3000, 9.0, nhin=(0, 0, TAM_Z), ten='cua-sang-den').name)
    loi.tat_bong_vat_sang()

    may = dict(
        toan=goi_y((0.0, -6.0, 1.45), (0.0, 30.0, 2.8), 26, 6.3, (0.0, 12.0, 1.0), 'toàn: nhìn dọc cao tốc, hàng xe máy, cổng chào, cửa sáng'),
        trung=goi_y((-3.3, 7.0, 0.95), (0.7, 18.0, 1.6), 35, 2.8, (-1.8, 11.0, 0.9), 'trung: từ vỉa hè nhìn dòng xe và cổng chào'),
        can=goi_y((-0.1, -1.2, 1.0), (-0.6, 4.0, 1.0), 55, 2.0, (-0.6, 3.2, 1.0), 'cận: đuôi xe + người lái + đèn hậu đỏ'),
        troi=dict(tu=goi_y((-3.4, -4.0, 1.2), (1.0, 22.0, 2.4), 24, 4.0, (0.0, 10.0, 1.0)),
                  den=goi_y((-1.0, 3.0, 1.45), (0.4, 28.0, 2.3), 26, 3.5, (0.0, 12.0, 1.0))),
    )
    cho_dung = [dict(ten='goha-via-he', vi_tri=(-3.9, 5.2, 0.2), xoay_z=90, tu_the='dung', ghi_chu='đứng trên vỉa hè nhìn dòng xe'),
                dict(ten='goha-giua', vi_tri=(0.0, 9.0, 0.0), xoay_z=180, tu_the='dung', ghi_chu='đứng giữa đường (nhìn ngược lại máy)')]
    return dict(ten=TEN, may=may, cho_dung=cho_dung[:1], cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(12.4, 100, 9.2), bien_the=bt, troi_tam_cuong_do=0.08, khung_chup=10, so_xe=n_xe)


def den_tam(kq):
    """ĐÈN TẠM của script thử: lấp đỏ tím nhẹ từ trên + hắt ấm cuối hầm."""
    den('AREA', (0.0, 6.0, 8.0), '#B070E0', 600, 8.0, nhin=(0, 14, 0), bong=False, ten='tam-lap', that=False)
    den('AREA', (0.0, -9.0, 3.0), '#FF9A70', 150, 6.0, nhin=(0, 10, 2), bong=False, ten='tam-am', that=False)

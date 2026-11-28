"""Thế giới 4: biển đám đông đếm được (1.000 người bằng nhân bản dữ liệu mesh) cho con số lớn.

Quảng trường đêm: người xếp vòng tròn đồng tâm hướng vào bục sáng ở giữa (bố cục 'vong') hoặc lưới hướng về máy ('luoi'); mỗi người
cầm một cái điện thoại phát sáng cùng màu áo nên cả biển lấp lánh. `to_mau` người đầu tiên (theo thứ tự đặt) đổi sang màu nhấn: 410
trên 1.000 = "41 %" nhìn thấy ngay bằng mắt. Phía sau là dải nhà ống cao tầng sáng đèn cửa sổ, trăng, và con số 3D nổi (tuỳ chọn).

bien_the: so_nguoi (mặc định 1000), to_mau (số người đổi màu, mặc định 410), mau_to ('am' mặc định, khoá bảng màu), bo_cuc ('vong'|'luoi'),
so_chu (chuỗi số nổi, mặc định '1.000'; '' để tắt), nhan_chu (dòng nhỏ, mặc định 'NGƯỜI'), hat (hạt giống).
"""
import math

import bmesh
import bpy

from . import loi
from .loi import them_hinh
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_mau_vat, vl_phat_mau_vat, vl_cua_so, den, rong, mat_phang, ban_sao,
                  goi_y, rng)

TEN = 'bien_dong_nguoi'


def _luoi_nguoi(mats):
    bm = bmesh.new()
    for s in (-0.07, 0.07):
        them_hinh(bm, 'cau', (0.065, 0.065, 0.14), (s, 0, 0.14), 3)                 # chân
    them_hinh(bm, 'cau', (0.2, 0.15, 0.3), (0, 0, 0.55), 0)                          # thân
    them_hinh(bm, 'cau', (0.14, 0.14, 0.15), (0, 0, 0.98), 1)                        # đầu
    them_hinh(bm, 'hop', (0.1, 0.012, 0.18), (0, -0.2, 0.62), 2, ('X', 0.35))        # điện thoại
    me = bpy.data.meshes.new('luoi-dong-nguoi')
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(so_nguoi=1000, to_mau=410, mau_to='am', bo_cuc='vong', so_chu='1.000', nhan_chu='NGƯỜI', hat=5)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(bt['hat'])

    nen = vl(B['nen'], 0.85, ten='nen')
    san = vl('#0C0814', 0.25, phu=0.5, ten='san')
    mat_da = vl('#E4C4A4', 0.6, ten='da')
    mats = [vl_mau_vat(0.6, 0.0, 'ao'), mat_da, vl_phat_mau_vat(2.4, 'dien-thoai'), vl('#1B1626', 0.6)]
    luoi = _luoi_nguoi(mats)

    # ------------------------------------------------ sàn + vòng sáng + bục giữa
    tru('san', 70, 0.2, (0, 0, -0.1), san, seg=96)
    for r, c, ci in ((6.0, B['tim'], 1.6), (12.0, B['tim'], 1.2), (18.0, B['tim'], 0.9), (24.0, B['lanh'], 0.8)):
        loi.vanh(f'vanh{int(r)}', r, 0.04, (0, 0, 0.01), sang(c, ci), seg=160, seg_nho=6, ti_le=(1, 1, 0.3))
    bm_ = vl('#1A1024', 0.35, phu=0.4, ten='buc')
    tru('buc', 1.5, 0.3, (0, 0, 0.15), bm_, seg=48)
    vb = loi.vanh('buc-vien', 1.5, 0.05, (0, 0, 0.31), sang(B['am'], 6.0), seg=64, seg_nho=8)
    vat_sang_ds.append(vb.name)
    den_that.append(den('SPOT', (0, 0, 9.0), B['kem'], 2500, 0.3, nhin=(0, 0, 0), goc=30, ten='buc-den').name)

    # ------------------------------------------------ đám đông
    toa = []  # (x, y, yaw)
    if bt['bo_cuc'] == 'luoi':
        cot = int(math.sqrt(bt['so_nguoi'] * 1.6))
        hang = math.ceil(bt['so_nguoi'] / cot)
        for j in range(hang):
            for i in range(cot):
                if len(toa) < bt['so_nguoi']:
                    toa.append(((i - cot / 2) * 0.9 + 0.12 * (R() - 0.5), 4 + j * 0.9 + 0.12 * (R() - 0.5), 0.0))
    else:
        r = 3.4
        while len(toa) < bt['so_nguoi']:
            n = max(6, int(2 * math.pi * r / 0.78))
            for i in range(n):
                if len(toa) >= bt['so_nguoi']:
                    break
                phi = 2 * math.pi * (i + 0.5 * R()) / n
                rr = r + 0.12 * (R() - 0.5)
                toa.append((rr * math.cos(phi), rr * math.sin(phi), phi - math.pi / 2))
            r += 0.85
    mau_nen_nguoi = (loi.tron(B['tim_dam'], B['lanh'], 0.4), B['tim_dam'], loi.tron(B['tim'], B['nen'], 0.3), loi.tron(B['lanh'], B['nen'], 0.45),
                     loi.tron(B['tim'], B['lanh'], 0.5))
    # đánh dấu ngẫu nhiên to_mau vị trí nhưng rải đều theo số: hoán vị có hạt giống
    idx = list(range(len(toa)))
    for i in range(len(idx) - 1, 0, -1):
        j = int(R() * (i + 1))
        idx[i], idx[j] = idx[j], idx[i]
    to = set(idx[:bt['to_mau']])
    for i, (x, y, yaw) in enumerate(toa):
        o = bpy.data.objects.new(f'nguoi{i}', luoi)
        o.location, o.rotation_euler = (x, y, 0.0), (0, 0, yaw)
        o.scale = (1.0,) * 3
        o.color = loi.hexrgb(B[bt['mau_to']] if i in to else mau_nen_nguoi[int(R() * len(mau_nen_nguoi))])
        o['mau_to'] = i in to
        loi.link(o)
    # đèn thật rải trong đám đông (ánh điện thoại cộng dồn)
    for k in range(12):
        a = 2 * math.pi * k / 12
        rr = 7.0 + 6 * (k % 2)
        den_that.append(den('POINT', (rr * math.cos(a), rr * math.sin(a), 1.6), B['lanh'] if k % 3 else B['am'], 120, 0.3, bong=False,
                            ten=f'dam-dong-den{k}').name)

    # ------------------------------------------------ dải nhà ống + trăng
    R2 = rng(bt['hat'] + 3)
    n_nha = 46
    mau_nha = (loi.tron(B['nen'], B['tim_dam'], 0.4), loi.tron(B['nen'], B['nau'], 0.4), loi.tron(B['nen2'], B['nen'], 0.4))
    for i in range(n_nha):
        a = math.radians(200 + 140 * i / (n_nha - 1)) if False else 2 * math.pi * i / n_nha
        r = 42 + 6 * R2()
        w, d, h = 3.2 + 1.6 * R2(), 4.0, 8 + 22 * R2() * R2()
        x, y = r * math.cos(a), r * math.sin(a)
        goc = a + math.pi / 2
        hop(f'nha{i}', (w, d, h), (x, y, h / 2), vl(mau_nha[i % 3], 0.9), bo=0.05, xoay=(0, 0, goc))
        hop(f'nha-mai{i}', (w + 0.3, d + 0.3, 0.3), (x, y, h + 0.15), vl(B['nen2'], 0.8), bo=0.04, xoay=(0, 0, goc))
        mt = vl_cua_so(max(2, int(w / 1.0)), max(3, int(h / 1.4)), hat=i, mau_sang=(B['am'], B['kem'], B['lanh'])[i % 3], cuong_do=1.6)
        f = mat_phang(f'nha-cua-so{i}', (w - 0.3, h - 0.6), (x - math.sin(goc + math.pi / 2) * 0 - math.cos(a) * (d / 2 + 0.03),
                                                              y - math.sin(a) * (d / 2 + 0.03), h / 2), mt)
        f.rotation_euler = (math.radians(90), 0, a + math.pi / 2 + math.pi)
        vat_sang_ds.append(f.name)
    trang = cau('trang', 3.0, (-30, 60, 26), sang(B['kem'], 3.5), seg=32)
    vat_sang_ds.append(trang.name)
    den_that.append(den('AREA', (-18, 38, 22), '#BFC8FF', 800, 12.0, nhin=(0, 0, 0), bong=False, ten='trang-den').name)

    # ------------------------------------------------ con số nổi (số liệu thành vật thể)
    if bt['so_chu']:
        so = chu('so-lon', bt['so_chu'], (0, -2.2, 6.8), 2.6, sang(B['kem'], 3.0), day=0.25)
        vat_sang_ds.append(so.name)
        if bt['nhan_chu']:
            nh = chu('so-nhan', bt['nhan_chu'], (0, -2.2, 5.2), 0.9, sang(B['am'], 3.0), day=0.12, dam=False)
            vat_sang_ds.append(nh.name)
    loi.tat_bong_vat_sang()

    may = dict(
        toan=goi_y((0.0, -26.0, 9.0), (0.0, 0.0, 1.6), 28, 6.3, (0.0, 0.0, 1.0), 'toàn: nhìn xuống cả biển người, con số nổi phía trên bục'),
        trung=goi_y((-5.5, -9.5, 1.9), (0.0, 1.0, 1.2), 35, 2.6, (0.0, -2.0, 1.0), 'trung: tầm mắt, đám đông quay lưng, bục sáng'),
        can=goi_y((1.0, -0.7, 1.1), (3.25, 0.1, 0.8), 75, 1.8, (3.25, 0.1, 0.7), 'cận: một người ở hàng đầu cầm điện thoại sáng là chủ thể, hàng sau nhoè'),
        troi=dict(tu=goi_y((0.0, -11.0, 2.2), (0.0, 0.0, 1.5), 28, 3.5, (0.0, 0.0, 1.0)),
                  den=goi_y((0.0, -30.0, 13.0), (0.0, 0.0, 1.8), 28, 5.0, (0.0, 0.0, 1.0))),
    )
    cho_dung = [dict(ten='goha-buc', vi_tri=(0.0, 0.0, 0.3), xoay_z=0, tu_the='dung', ghi_chu='đứng trên bục giữa, quay mặt về máy')]
    return dict(ten=TEN, may=may, cho_dung=cho_dung, cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(140, 140, 30), bien_the=bt, troi_tam_cuong_do=0.2, khung_chup=1, so_nguoi=len(toa), so_to_mau=len(to))


def den_tam(kq):
    """ĐÈN TẠM của script thử: ánh lạnh phủ từ trên xuống cho thấy hình khối đám đông."""
    den('AREA', (0.0, -12.0, 20.0), '#8A7AE0', 420, 14.0, nhin=(0, 0, 0), bong=False, ten='tam-lap', that=False)

"""Thế giới 2: tổng đài / phòng trực đêm trong đầu Goha (ẩn dụ "não" kiểu Việt, không phải phòng điều khiển công nghệ).

Hang tròn là các nếp cuộn não tím hồng. Giữa hang là một phòng trực đêm cũ: bảng điện kiểu Việt ở cuối phòng (mười công tơ điện có đĩa nhôm quay,
mười hai cầu chì sứ, ba cầu dao hộp sắt, ba đồng hồ kim, dây điện buộc bó từ trần xuống); bàn trực gỗ có hai điện thoại bàn quay số, đèn bàn bóng
xanh, sổ trực, ly cà phê sữa đá; tủ điện xám bên phải có cầu dao lớn (hai lưỡi đồng, tay cầm đỏ), hai đồng hồ kim và ba đèn báo; trạm ống thư khí nén bên trái, tivi cũ chiếu
"PHÒNG TRỰC ĐÊM", ba bóng đèn tròn ấm treo thấp, mạng nơ-ron phát sáng và dây điện chằng chịt kiểu Việt từ trần xuống.

bien_the: xung (bool, xung nơ-ron chạy theo khung), tinh_tao 0..1 (ba đèn báo trên tủ điện: 0 = báo đỏ, 1 = xanh), nhay_den (bool, đèn báo trên
bảng điện nhấp nháy theo khung, mặc định True), so_day (số sợi dây điện vào bảng, mặc định 14).
"""
import math

import bpy

from . import loi
from .loi import (hop, tru, cau, ong, chu, vl, sang, vl_anh, vl_mau_vat, vl_phat_mau_vat, den, rong, tam_dung, mat_phang, duong_cong, ban_sao,
                  goi_y, rng, duong_tex)

TEN = 'tram_nao'
BK_HANG = 7.6


def dung(bien_the=None, bang_mau=None, tex=None):
    bt = dict(xung=True, tinh_tao=0.5, nhay_den=True, so_day=14, hat=23)
    bt.update(bien_the or {})
    B = loi.bm_mau(bang_mau)
    loi.bat_dau(TEN)
    den_that, vat_sang_ds = [], []
    R = rng(bt['hat'])

    nen = vl(B['nen'], 0.9, ten='nen')
    go_san = vl(loi.tron(B['nau'], B['nen'], 0.45), 0.55, phu=0.25, ten='go-san')
    oc_cho = vl(loi.tron('#4A2A1A', B['nen'], 0.2), 0.45, phu=0.3, ten='go-oc-cho')
    go_ban = vl(loi.tron(B['nau_sang'], B['nen'], 0.35), 0.45, phu=0.3, ten='go-ban')
    dong = vl(B['nau_sang'], 0.28, kim=0.85, ten='dong')
    den_mo = vl('#0B0912', 0.45, phu=0.3, ten='den-mo')
    sat = vl('#1A1622', 0.5, kim=0.6, ten='sat')
    xam_tu = vl(loi.tron('#7A8088', B['nen'], 0.4), 0.45, kim=0.5, ten='tu-dien')
    kem = vl(B['kem'], 0.8, ten='kem')

    # ------------------------------------------------ sàn gỗ + vành đèn sàn
    tru('san-go', 4.9, 0.2, (0, 0, -0.1), go_san, seg=96)
    tru('san-vanh-ngoai', 5.2, 0.12, (0, 0, -0.18), nen, seg=96)
    o = loi.vanh('vanh-sang', 4.8, 0.022, (0, 0, 0.005), sang(B['tim'], 3.0), seg=128, seg_nho=8, ti_le=(1, 1, 0.4))
    vat_sang_ds.append(o.name)
    den_that.append(den('POINT', (0, 1.5, 0.6), B['am'], 25, 0.4, bong=False, ten='san-am-den').name)

    # ------------------------------------------------ tường là nếp cuộn não
    gyri_mat = vl_mau_vat(0.62, ten='nep-nao')
    mau_nao = (loi.tron(B['tim_dam'], '#C06A9A', 0.35), loi.tron(B['tim_dam'], '#C06A9A', 0.55), loi.tron(B['nen2'], B['tim'], 0.5),
               loi.tron(B['nen2'], '#B45A8A', 0.5), B['tim_dam'])
    goc_nep = cau('nep-goc', 1.0, (0, 0, -50), gyri_mat, seg=20)
    for t in range(7):
        z = 0.2 + t * 0.95
        r = BK_HANG + 0.3 * math.sin(t * 1.3) - 0.28 * max(0, t - 3) ** 1.4
        so = 26
        for i in range(so):
            a = 360 * (i + 0.4 * (t % 2) + 0.3 * R()) / so
            ar = math.radians(a)
            rr = r + 0.45 * (R() - 0.5)
            kich = 0.55 + 0.45 * R()
            ti_le = (0.75 + 0.5 * R(), 1.5 + 0.9 * R(), 0.62 + 0.3 * R()) if (i + t) % 2 else (1.3 * kich, 0.9 * kich, 0.7 * kich)
            c = ban_sao(goc_nep, vt=(rr * math.cos(ar), rr * math.sin(ar), z + 0.35 * (R() - 0.5)),
                        xoay=(0.5 * (R() - 0.5), 0.5 * (R() - 0.5), ar + math.radians(90) + 0.8 * (R() - 0.5)),
                        ti_le=ti_le, mau=mau_nao[int(R() * len(mau_nao))])
            c.name = f'nep-nao{t}-{i}'
    bpy.data.objects.remove(goc_nep)

    # ------------------------------------------------ bảng điện kiểu Việt: công tơ có đĩa nhôm quay, cầu chì sứ, cầu dao hộp, đồng hồ kim, dây điện chằng chịt
    bx, by = -0.5, 4.0
    W, H, z0 = 5.6, 2.9, 0.8
    son_tuong = vl(loi.tron('#5C6A62', B['nen'], 0.45), 0.8, ten='son-bang-dien')
    hop('bang-dien-khung', (W + 0.3, 0.3, H + 0.3), (bx, by + 0.15, z0 + H / 2), oc_cho, bo=0.04)
    hop('bang-dien-mat', (W, 0.04, H), (bx, by - 0.02, z0 + H / 2), son_tuong, bo=0.01)
    nhua_kem = vl(loi.tron(B['kem'], B['nen'], 0.18), 0.4, phu=0.3, ten='vo-cong-to')
    nhom = vl('#B8BCC8', 0.25, kim=0.9, ten='dia-nhom')
    kinh_cto = vl('#10141C', 0.08, phu=0.8, ten='kinh-cong-to')
    so_cto = vl_phat_mau_vat(1.2, 'so-cong-to')
    n_cto = 0
    for r in range(2):
        for c in range(5):
            x = bx - W / 2 + 0.7 + c * (W - 1.4) / 4
            z = z0 + H - 0.75 - r * 0.78
            hop(f'cong-to{n_cto}', (0.42, 0.14, 0.58), (x, by - 0.1, z), nhua_kem, bo=0.04)
            tru(f'cong-to-kinh{n_cto}', 0.15, 0.03, (x, by - 0.185, z + 0.05), kinh_cto, xoay=(math.radians(90), 0, 0), seg=28)
            emp = rong(f'cong-to-quay{n_cto}')
            d_ = tru(f'cong-to-dia{n_cto}', 0.12, 0.01, (0, 0, 0), nhom, xoay=(math.radians(90), 0, 0), seg=28)
            v_ = hop(f'cong-to-vach{n_cto}', (0.025, 0.012, 0.07), (0.0, 0.0, 0.07), vl(B['do'], 0.5), bo=0.0)
            d_.parent = emp
            v_.parent = emp
            emp.location = (x, by - 0.2, z + 0.05)
            v_.rotation_euler = (math.radians(90), 0, 0)
            fcv = emp.driver_add('rotation_euler', 1)
            fcv.driver.type = 'SCRIPTED'
            fcv.driver.expression = f'frame*{0.08 + 0.03 * ((r * 5 + c) % 4):.3f}'
            sw = hop(f'cong-to-so{n_cto}', (0.2, 0.012, 0.05), (x, by - 0.172, z - 0.18), so_cto, bo=0.0)
            sw.color = loi.hexrgb(B['kem'])
            vat_sang_ds.append(sw.name)
            n_cto += 1
    # hàng cầu chì sứ (trụ sứ trắng, nắp đồng)
    su = vl('#ECE6D8', 0.3, phu=0.5, ten='su')
    for c in range(12):
        x = bx - W / 2 + 0.45 + c * (W - 0.9) / 11
        tru(f'cau-chi{c}', 0.05, 0.16, (x, by - 0.12, z0 + 0.62), su, xoay=(math.radians(90), 0, 0), seg=16)
        cau(f'cau-chi-nap{c}', 0.04, (x, by - 0.2, z0 + 0.62), dong, seg=12)
        hop(f'cau-chi-de{c}', (0.13, 0.05, 0.2), (x, by - 0.07, z0 + 0.62), su, bo=0.02)
    # ba cầu dao hộp sắt sơn xám có tay gạt đỏ
    for c, x in enumerate((bx - 1.8, bx, bx + 1.8)):
        hop(f'cd-hop{c}', (0.5, 0.16, 0.42), (x, by - 0.1, z0 + 0.2), xam_tu, bo=0.03)
        hop(f'cd-nap{c}', (0.44, 0.02, 0.36), (x, by - 0.19, z0 + 0.2), vl(loi.tron('#5A6068', B['nen'], 0.2), 0.45, kim=0.4), bo=0.01)
        ong(f'cd-tay{c}', (x, by - 0.21, z0 + 0.12), (x + 0.05, by - 0.3, z0 + 0.34), 0.015, vl(B['do'], 0.4, phu=0.4))
        cau(f'cd-nut{c}', 0.03, (x + 0.05, by - 0.31, z0 + 0.35), vl(B['do'], 0.4, phu=0.4))
    # ba đồng hồ kim cỡ lớn trên đầu bảng
    t_radar0 = vl_anh(duong_tex(tex, 'bang_radar', 'bang-radar.png'), 1.5, 'mat-radar')
    t_cot0 = vl_anh(duong_tex(tex, 'bang_cot', 'bang-cot.png'), 1.5, 'mat-cot')
    for j, (sx, m_) in enumerate(((-1.6, t_cot0), (0.0, t_radar0), (1.6, t_cot0))):
        hop(f'bd-dh-vien{j}', (0.5, 0.05, 0.5), (bx + sx, by - 0.08, z0 + H - 0.2 + 0.0), den_mo, bo=0.025)
        o = tam_dung(f'bd-dh-mat{j}', (0.42, 0.42), (bx + sx, by - 0.11, z0 + H - 0.2), m_)
        vat_sang_ds.append(o.name)
    # hàng đèn báo nhỏ dưới đồng hồ
    den_so = cau('den-so-goc', 0.03, (0, -30, 0), vl_phat_mau_vat(8.0, 'den-so'), seg=10)
    mau_so = (B['do'], B['am'], '#3A2A20', B['xanh_la'])
    cot_, hang_ = 14, 1
    for i in range(cot_):
        x = bx - W / 2 + 0.35 + i * (W - 0.7) / (cot_ - 1)
        o = ban_sao(den_so, vt=(x, by - 0.05, z0 + H - 0.55), mau=mau_so[int(R() * 4)] if (i % 3) else '#3A2A20')
        o.name = f'den-so{i}'
        vat_sang_ds.append(o.name)
        if bt['nhay_den'] and i % 3:
            for ax in (0, 1, 2):
                g_ = o.driver_add('scale', ax)
                g_.driver.type = 'SCRIPTED'
                g_.driver.expression = f'0.75+0.25*sin(frame*0.45+{i * 1.7:.2f})'
    bpy.data.objects.remove(den_so)
    # dây điện buộc bó từ trần xuống đầu bảng (đen, vài sợi màu), chùng tự nhiên
    day_den = vl('#08060C', 0.45, ten='day-bang-dien')
    for k in range(bt['so_day']):
        xs = bx - W / 2 + 0.5 + (W - 1.0) * (k + 0.5) / bt['so_day']
        pts = []
        for i in range(9):
            t = i / 8
            pts.append((xs + 0.25 * math.sin(t * 5 + k), by - 0.18 - 0.1 * math.sin(t * math.pi) * (1 + (k % 3)), 6.0 + (z0 + H + 0.05 - 6.0) * t))
        duong_cong(f'day-vao-bang{k}', pts, 0.014 + 0.004 * (k % 2), vl(B['do'], 0.45) if k % 7 == 3 else day_den)
    for x_ in (bx - 1.6, bx + 1.6):
        den_that.append(den('POINT', (x_, by - 0.6, z0 + H - 0.1), B['am'], 40, 0.2, bong=False, ten='den-so-den').name)
    den_that.append(den('AREA', (bx, by - 2.6, 4.0), '#FFC890', 90, 3.5, nhin=(bx, by, z0 + H / 2), bong=False, ten='bang-dien-roi').name)

    # ------------------------------------------------ bàn trực + điện thoại quay số + đèn bàn + sổ + cà phê sữa đá
    dx, dy = -0.3, 1.5
    hop('ban-mat', (3.6, 0.9, 0.05), (dx, dy, 0.76), go_ban, bo=0.012)
    for sx in (-1.7, 1.7):
        hop('ban-chan', (0.06, 0.8, 0.73), (dx + sx, dy, 0.365), go_ban, bo=0.01)
    hop('ban-ngan-keo', (1.1, 0.8, 0.28), (dx - 1.0, dy, 0.58), go_ban, bo=0.01)
    hop('ban-hau', (3.4, 0.03, 0.4), (dx, dy + 0.42, 0.55), go_ban, bo=0.005)
    for k, (px, c) in enumerate(((dx - 1.1, B['do']), (dx + 0.15, '#E8DCC0'))):
        hop(f'dt-ban{k}', (0.28, 0.24, 0.1), (px, dy, 0.835), vl(c, 0.3, phu=0.6), bo=0.03, seg=3)
        tru(f'dt-quay{k}', 0.07, 0.015, (px, dy - 0.02, 0.892), vl('#E8E0D0', 0.4), seg=24)
        for i in range(8):
            aa = i * math.pi / 4 + 0.4
            cau(f'dt-lo{k}', 0.009, (px + 0.045 * math.cos(aa), dy - 0.02 + 0.045 * math.sin(aa), 0.9), den_mo)
        hop(f'dt-ong-nghe{k}', (0.2, 0.05, 0.04), (px, dy + 0.0, 0.915), vl(c, 0.3, phu=0.6), bo=0.015)
        for sx in (-1, 1):
            cau(f'dt-loa{k}', 0.035, (px + sx * 0.11, dy, 0.915), vl(c, 0.3, phu=0.6))
    lx = dx + 1.3
    tru('den-de', 0.08, 0.02, (lx, dy + 0.1, 0.795), dong)
    ong('den-than', (lx, dy + 0.1, 0.8), (lx, dy + 0.15, 1.08), 0.012, dong)
    chao = tru('den-chao', 0.13, 0.12, (lx, dy + 0.15, 1.12), vl('#1F7A5A', 0.2, phat='#6AF0B0', cuong_do=1.6), r2=0.04, seg=24)
    vat_sang_ds.append(chao.name)
    den_that.append(den('SPOT', (lx, dy + 0.12, 1.1), '#FFC878', 130, 0.06, nhin=(lx - 0.3, dy - 0.3, 0.76), goc=85, ten='den-ban-den').name)
    hop('so-truc', (0.28, 0.2, 0.025), (dx - 0.4, dy - 0.15, 0.79), vl(B['do'], 0.8), bo=0.006, xoay=(0, 0, math.radians(15)))
    hop('so-truc-trang', (0.26, 0.18, 0.02), (dx - 0.4, dy - 0.15, 0.808), kem, bo=0.004, xoay=(0, 0, math.radians(15)))
    vc = (dx + 0.7, dy - 0.2, 0.0)
    tru('ly', 0.045, 0.12, (vc[0], vc[1], 0.845), vl('#C9D8E8', 0.05, alpha=0.45), r2=0.036)
    tru('ly-cf', 0.04, 0.07, (vc[0], vc[1], 0.82), vl('#3A1E10', 0.3), r2=0.034)
    tru('ly-sua', 0.04, 0.03, (vc[0], vc[1], 0.795), vl('#E8D6B8', 0.4))
    for i in range(3):
        hop(f'da{i}', (0.025, 0.025, 0.025), (vc[0] + 0.012 * (i - 1), vc[1] + 0.01 * (i % 2), 0.87), vl('#DDEBFF', 0.1, alpha=0.7), bo=0.005)
    ong('ong-hut', (vc[0], vc[1], 0.8), (vc[0] + 0.02, vc[1] + 0.02, 0.93), 0.004, vl(B['do'], 0.4))

    # ------------------------------------------------ tủ điện bên phải: CẦU DAO LỚN + hai đồng hồ kim + ba đèn báo
    tx, ty = 3.5, 2.4
    hop('tu-dien', (1.3, 0.5, 2.0), (tx, ty, 1.0), xam_tu, bo=0.04)
    hop('tu-dien-mat', (1.1, 0.03, 1.8), (tx, ty - 0.265, 1.0), vl(loi.tron('#5A6068', B['nen'], 0.2), 0.5, kim=0.4), bo=0.01)
    hop('tam-da-cau-dao', (0.55, 0.05, 0.75), (tx, ty - 0.3, 0.75), vl('#2A2A30', 0.3, phu=0.5), bo=0.01)
    for sx in (-0.17, 0.17):
        hop('kep-dong', (0.07, 0.08, 0.1), (tx + sx, ty - 0.35, 1.05), dong, bo=0.01)
        hop('de-su', (0.1, 0.06, 0.08), (tx + sx, ty - 0.34, 0.45), vl('#EDE6D6', 0.3, phu=0.5), bo=0.02)
        ong('luoi-dao', (tx + sx, ty - 0.37, 0.5), (tx + sx + (0.02 if sx > 0 else -0.02), ty - 0.4, 1.0), 0.018, dong)
    ong('thanh-noi', (tx - 0.17, ty - 0.4, 1.02), (tx + 0.17, ty - 0.4, 1.02), 0.02, dong)
    ong('tay-cam', (tx, ty - 0.4, 1.02), (tx, ty - 0.55, 1.28), 0.02, dong)
    cau('tay-cam-nut', 0.06, (tx, ty - 0.56, 1.32), vl(B['do'], 0.35, phu=0.5))
    t_radar = vl_anh(duong_tex(tex, 'bang_radar', 'bang-radar.png'), 1.5, 'mat-radar')
    t_cot = vl_anh(duong_tex(tex, 'bang_cot', 'bang-cot.png'), 1.5, 'mat-cot')
    for j, (sx, m_) in enumerate(((-0.3, t_radar), (0.3, t_cot))):
        hop(f'dh-vien{j}', (0.4, 0.04, 0.4), (tx + sx, ty - 0.29, 1.62), den_mo, bo=0.02)
        o = tam_dung(f'dh-mat{j}', (0.34, 0.34), (tx + sx, ty - 0.315, 1.62), m_)
        vat_sang_ds.append(o.name)
    tt = bt['tinh_tao']
    for j, (c, ci) in enumerate(((B['xanh_la'], 2.0 + 7 * tt), (B['am'], 6.0), (B['do'], 2.0 + 7 * (1 - tt)))):
        o = cau(f'den-bao{j}', 0.045, (tx - 0.35 + 0.35 * j, ty - 0.3, 1.9), sang(c, ci), seg=16)
        vat_sang_ds.append(o.name)
        den_that.append(den('POINT', (tx - 0.35 + 0.35 * j, ty - 0.45, 1.9), c, 28 * (ci / 6), 0.06, ten=f'den-bao{j}-den').name)
    den_that.append(den('SPOT', (tx - 1.2, ty - 2.2, 2.6), '#FFF0D8', 120, 0.15, nhin=(tx, ty, 1.1), goc=35, ten='tu-dien-roi').name)

    # ------------------------------------------------ trạm ống thư khí nén bên trái + tivi cũ
    px, py = -3.9, 2.4
    hop('tram-thu', (0.7, 0.6, 1.1), (px, py, 0.55), dong, bo=0.05)
    cap = vl(B['kem'], 0.2, phat=B['kem'], cuong_do=3.0)
    for k, off in enumerate((-0.18, 0.18)):
        duong_cong(f'ong-thu{k}', [(px + off, py, 1.1), (px + off, py, 2.5), (px + off + 0.3 * (1 if off > 0 else -1), py + 0.2, 4.2), (px + off * 3, py + 0.8, 6.2)],
                   0.07, vl('#BFC8E0', 0.08, phat='#8FA0E0', cuong_do=0.5, alpha=0.35))
        for j in range(3):
            o = cau(f'nang{k}-{j}', 0.065, (px + off, py, 1.5 + 0.8 * j + 0.6 * k), cap, ti_le=(1, 1, 1.8))
            vat_sang_ds.append(o.name)
    hop('ke-tivi', (1.5, 0.5, 0.05), (-3.7, 4.4, 2.0), go_ban, bo=0.01)
    mh = vl_anh(duong_tex(tex, 'man_hinh_nao', 'man-hinh-nao.png'), cuong_do=1.5, ten='tivi')
    hop('tivi-vo', (1.5, 0.5, 0.75), (-3.7, 4.4, 2.43), vl('#14111C', 0.4, phu=0.3), bo=0.06)
    tv = tam_dung('tivi-mat', (1.35, 0.56), (-3.7, 4.12, 2.43), mh)
    vat_sang_ds.append(tv.name)
    den_that.append(den('AREA', (-3.7, 3.6, 2.4), B['tim'], 40, 1.5, nhin=(-3.7, -2, 1.2), bong=False, ten='tivi-den').name)

    # ------------------------------------------------ ghế gỗ + ba bóng đèn tròn ấm treo thấp
    gx, gy = 1.1, 0.6
    hop('ghe-ngoi', (0.45, 0.45, 0.05), (gx, gy, 0.46), go_ban, bo=0.01)
    hop('ghe-lung', (0.45, 0.05, 0.5), (gx, gy + 0.22, 0.72), go_ban, bo=0.01)
    for sx in (-0.19, 0.19):
        for sy in (-0.19, 0.19):
            hop('ghe-chan', (0.04, 0.04, 0.45), (gx + sx, gy + sy, 0.225), go_ban, bo=0.005)
    for j, (x, y) in enumerate(((-1.8, 0.2), (1.6, 1.8), (0.0, -1.6))):
        z0b = 3.4 + 0.2 * j
        ong(f'day-bong{j}', (x, y, 6.0), (x, y, z0b), 0.008, vl('#0A0810', 0.4))
        tru(f'duoi-bong{j}', 0.05, 0.1, (x, y, z0b - 0.05), den_mo, r2=0.08)
        b_ = cau(f'bong{j}', 0.1, (x, y, z0b - 0.2), sang(B['am'], 10.0), seg=20)
        vat_sang_ds.append(b_.name)
        den_that.append(den('POINT', (x, y, z0b - 0.22), B['am'], 110, 0.11, ten=f'bong{j}-den').name)

    # ------------------------------------------------ nơ-ron treo cao (nguồn tím) + xung chạy theo khung
    pos = []
    for i in range(30):
        a = 2 * math.pi * R()
        r = 0.4 + 4.6 * R()
        pos.append((r * math.cos(a), r * math.sin(a), (5.2 + 1.4 * R()) if r < 3.6 else (3.8 + 2.4 * R())))
    xm = vl(B['tim'], 0.4, phat=B['tim'], cuong_do=2.2)
    mat_soma = vl('#1A0F30', 0.3, phat=B['tim'], cuong_do=2.4, ten='soma')
    for i, (x, y, z) in enumerate(pos):
        o = cau(f'soma{i}', 0.16 + 0.12 * R(), (x, y, z), mat_soma, ti_le=(1, 1, 1.15))
        vat_sang_ds.append(o.name)
        for d in range(5):
            ang = 2 * math.pi * (d + R())
            pts = [(x, y, z)]
            cx, cy, cz = x, y, z
            for k in range(5):
                cx += 0.28 * math.cos(ang) + 0.12 * (R() - 0.5)
                cy += 0.28 * math.sin(ang) + 0.12 * (R() - 0.5)
                cz += 0.16 * (R() - 0.5)
                pts.append((cx, cy, cz))
            duong_cong(f'sinh{i}-{d}', pts, 0.012, xm)
        j = (i + 1 + int(R() * 3)) % len(pos)
        q = pos[j]
        mid = ((x + q[0]) / 2, (y + q[1]) / 2, (z + q[2]) / 2 - 0.5)
        duong_cong(f'truc{i}', [(x, y, z), ((x + mid[0]) / 2, (y + mid[1]) / 2, (z + mid[2]) / 2 - 0.1), mid,
                                ((q[0] + mid[0]) / 2, (q[1] + mid[1]) / 2, (q[2] + mid[2]) / 2 - 0.1), q], 0.016, xm)
        if bt['xung'] and i % 2 == 0:
            xp = cau(f'xung{i}', 0.05, (x, y, z), sang(B['kem'], 12.0))
            for ax, (a0, a1) in enumerate(zip((x, y, z), q)):
                fcv = xp.driver_add('location', ax)
                fcv.driver.type = 'SCRIPTED'
                fcv.driver.expression = f'{a0:.4f}+({a1:.4f}-({a0:.4f}))*((frame*0.012+{R():.3f})%1)'
    for i in range(0, 30, 6):
        den_that.append(den('POINT', pos[i], B['tim'], 80, 0.3, bong=False, ten=f'soma{i}-den').name)

    # ------------------------------------------------ dây điện chằng chịt từ trần xuống (chỉ ở hai bên, không che bảng)
    day_mat = vl('#08060C', 0.45, ten='day-dien')
    day_mau = [vl(c, 0.5) for c in (B['do'], B['am'], B['lanh'])]
    for b in range(4):
        a0 = (15, 165, 205, 335)[b] + 10 * R()
        ar = math.radians(a0)
        p0 = (3.6 * math.cos(ar), 3.6 * math.sin(ar), 6.0)
        p1 = (2.6 * math.cos(ar + 0.15), 2.6 * math.sin(ar + 0.15), 2.3)
        for c in range(5):
            off = [0.05 * (R() - 0.5) for _ in range(6)]
            pts = []
            for k in range(11):
                t = k / 10
                pts.append((p0[0] + (p1[0] - p0[0]) * t + off[0] + off[3] * math.sin(t * 3), p0[1] + (p1[1] - p0[1]) * t + off[1],
                            p0[2] + (p1[2] - p0[2]) * t * t * (3 - 2 * t) + off[2]))
            duong_cong(f'day{b}-{c}', pts, 0.015 + 0.006 * R(), day_mau[int(R() * 3)] if c == 0 else day_mat)
    loi.tat_bong_vat_sang()

    may = dict(
        toan=goi_y((0.0, -5.3, 2.1), (0.0, 2.8, 1.9), 24, 5.6, (0.0, 1.5, 1.2), 'toàn: phòng trực đêm: bảng điện công tơ + cầu chì sứ sau lưng, bàn trực, tủ điện có cầu dao lớn bên phải, ống thư bên trái'),
        trung=goi_y((-1.9, -1.8, 1.4), (0.2, 2.8, 1.6), 36, 2.8, (-0.3, 1.5, 1.0), 'trung: điện thoại bàn quay số + đèn bàn, hàng công tơ có đĩa quay phía sau'),
        can=goi_y((2.6, 0.6, 1.2), (3.45, 2.05, 1.25), 50, 1.8, (3.5, 2.0, 1.2), 'cận: CẦU DAO LỚN (tay cầm đỏ, hai lưỡi đồng) trên tủ điện, đồng hồ kim phía trên'),
        troi=dict(tu=goi_y((-3.0, -5.0, 3.2), (0.0, 2.5, 1.7), 24, 4.0, (0.0, 1.5, 1.2)),
                  den=goi_y((-1.4, -2.2, 1.7), (0.3, 2.6, 1.5), 28, 3.0, (-0.3, 1.5, 1.0))),
    )
    cho_dung = [dict(ten='goha-truc', vi_tri=(1.0, 0.3, 0.0), xoay_z=-160, tu_the='dung', ghi_chu='đứng cạnh ghế trực, nhìn lên bảng điện'),
                dict(ten='goha-tu-dien', vi_tri=(2.4, 1.2, 0.0), xoay_z=-30, tu_the='dung', ghi_chu='đứng trước tủ điện, tay chạm cầu dao')]
    return dict(ten=TEN, may=may, cho_dung=cho_dung[:1], cho_dung_goi_y=cho_dung, den_that=den_that, vat_sang=vat_sang_ds,
                kich_thuoc=(15.2, 15.2, 7.0), bien_the=bt, troi_tam_cuong_do=0.06, khung_chup=20, so_cong_to=n_cto, so_day=bt['so_day'])


def den_tam(kq):
    """ĐÈN TẠM của script thử: lấp tím nhẹ từ trên cao + hắt ấm từ phía máy."""
    den('AREA', (0.0, -3.0, 6.0), '#8A7AE0', 45, 6.0, nhin=(0, 0.5, 0.5), bong=False, ten='tam-lap', that=False)
    den('AREA', (-3.0, -5.5, 2.8), '#FFB070', 30, 3.0, nhin=(0, 0.5, 1.0), bong=False, ten='tam-am', that=False)

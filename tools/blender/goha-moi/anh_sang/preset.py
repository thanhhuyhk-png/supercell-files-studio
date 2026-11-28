"""Preset ánh sáng tổng cho hướng hình mới của kênh Goha (Blender 5.x, Eevee).

Triết lý (rút từ awaken, mẹo 22 + số đo): nền chìm tối, một nguồn sáng nhỏ trong cảnh làm trọng tâm, hai nguồn
ấm/lạnh đối nhau, viền sáng tách nhân vật khỏi nền, sương khối có tia ở phòng lớn. Bối cảnh KHÔNG được sáng đều:
thế giới (world) gần đen, đèn nhỏ và có suy giảm theo khoảng cách, không có đèn Sun/Area lớn phủ cả cảnh (trừ ngoai-troi-dem).

Mỗi preset là một dict dữ liệu: đổi số trong `PRESETS` hoặc ghi đè lúc gọi `ap_preset(..., ghi_de=...)`.
Vị trí đèn là (r, f, u) tương đối theo máy quay quanh `tam`: r mét sang phải máy, f mét xa máy (âm = về phía máy), u mét lên.
Năng lượng đèn đã chuẩn hoá cho bối cảnh cỡ phòng (co = 1); co lớn hơn thì vị trí nhân co, năng lượng nhân co².
"""
import bpy

from .nen import Truc, den, hexrgb, vec, vien_mat
from .suong import suong_khoi

# nguong/manh bloom được tinh chỉnh bằng số đo ở thu_anh_sang.py; ghi số cuối cùng vào báo cáo.
PRESETS = {
    'dem-mot-den': dict(
        mo_ta='Phòng ngủ đêm, MỘT đèn ấm nhỏ làm trọng tâm, ánh trăng lạnh yếu, viền lạnh sau lưng. Đích: awaken s157, s222.',
        muc=0.1,  # đo bằng tu_chinh.py
        mau_am='#FFC088', mau_lanh='#5A70B8',
        the_gioi=dict(mau='lanh', do=0.003),
        den=[
            dict(ten='den-ban', kind='POINT', vi=(-1.4, 0.3, 0.7), mau='am', nang=700, size=0.06, nguon=True),
            dict(ten='ho-tro-am', kind='SPOT', vi=(-1.6, -1.8, 1.6), mau='am', nang=200, size=0.3, spot=34, blend=0.9, vol=0.0),
            dict(ten='trang', kind='AREA', vi=(3.0, -1.5, 2.5), mau='#A0A8C0', nang=45, size=3.0),
            dict(ten='vien-lanh', kind='SPOT', vi=(2.0, 2.5, 2.4), mau='#A8C0F0', nang=650, size=0.1, spot=50, blend=0.6),
        ],
        suong=None,
        fstop=2.0,
        nhoe_px=14,  # đường kính vòng nhoè (px) của vật xa 1,6× khoảng nét; dùng `dof(cam, vat, nhoe_px=cfg['nhoe_px'])`
        hau_ky=dict(bloom=dict(nguong=0.8, manh=0.5, co=0.55), gamma=(0.99, 1.0, 1.03), gain=(1.03, 1.0, 0.96),
                    vignette=0.15, hat=0.12, quang_sai=0.008, tach_kenh_px=1.0, bao_hoa=0.94, toe=0.01),
    ),
    'phong-lon-suong': dict(
        mo_ta='Phòng lớn tối có sương và tia từ trần (phòng điều khiển). Một nút/đèn ấm nhỏ là điểm nhấn. Đích: awaken s032.',
        muc=-0.6,  # đo bằng tu_chinh.py
        mau_am='#FF7A45', mau_lanh='#35D7C8',
        the_gioi=dict(mau='lanh', do=0.002),
        den=[
            dict(ten='tran-giua', kind='SPOT', vi=(0.0, 0.3, 5.8), mau='lanh', nang=2800, size=0.2, spot=24, blend=0.4, nhin=True, vol=90),
            dict(ten='tran-trai', kind='SPOT', vi=(-3.0, 1.0, 5.5), mau='lanh', nang=1800, size=0.2, spot=20, blend=0.4, nhin=True, vol=90),
            dict(ten='tran-phai', kind='SPOT', vi=(3.0, 1.0, 5.5), mau='lanh', nang=1800, size=0.2, spot=20, blend=0.4, nhin=True, vol=90),
            dict(ten='nut-am', kind='POINT', vi=(0.2, -1.6, 0.9), mau='am', nang=140, size=0.1, nguon=True),
        ],
        suong=dict(mat_do=0.004, mau='#6FD8D0', bat_doi=0.6),
        fstop=3.5,
        nhoe_px=12,  # đường kính vòng nhoè (px) của vật xa 1,6× khoảng nét; dùng `dof(cam, vat, nhoe_px=cfg['nhoe_px'])`
        hau_ky=dict(bloom=dict(nguong=0.8, manh=0.55, co=0.6), gamma=(0.99, 1.0, 1.03), gain=(1.03, 1.0, 0.96),
                    vignette=0.6, hat=0.1, quang_sai=0.008, tach_kenh_px=1.0, bao_hoa=1.0, toe=0.04),
    ),
    'san-khau': dict(
        mo_ta='Sân khấu tối, hai đèn rọi ngược màu (lạnh trái, ấm/hồng phải) tạo tia qua sương tím, quầng sáng + vệt sao. Đích: awaken s115.',
        muc=0.75,  # đo bằng tu_chinh.py
        mau_am='#F28CB6', mau_lanh='#1FC8B8',
        the_gioi=dict(mau='#2A1450', do=0.002),
        den=[
            dict(ten='roi-lanh', kind='SPOT', vi=(-4.0, -2.0, 5.5), mau='lanh', nang=2200, size=0.15, spot=16, blend=0.3, nhin=True, vol=90),
            dict(ten='roi-am', kind='SPOT', vi=(4.0, -2.0, 5.5), mau='am', nang=2200, size=0.15, spot=16, blend=0.3, nhin=True, vol=90),
            dict(ten='roi-tren', kind='SPOT', vi=(0.0, 0.0, 6.0), mau='#FFE6C0', nang=1600, size=0.2, spot=24, blend=0.4, nhin=True, vol=90),
        ],
        suong=dict(mat_do=0.0025, mau='#B090E0', bat_doi=0.6),
        fstop=3.0,
        nhoe_px=12,  # đường kính vòng nhoè (px) của vật xa 1,6× khoảng nét; dùng `dof(cam, vat, nhoe_px=cfg['nhoe_px'])`
        hau_ky=dict(bloom=dict(nguong=0.7, manh=0.6, co=0.65), tia=dict(nguong=2.0, manh=0.15, so_tia=4, goc=0.45),
                    gamma=(1.02, 0.98, 1.04), vignette=0.55, hat=0.1, quang_sai=0.008, tach_kenh_px=1.0, bao_hoa=1.0, toe=0.03),
    ),
    'ngoai-troi-dem': dict(
        mo_ta='Ngoài trời đêm: trăng lạnh làm key, trời tối chuyển sắc, sương đêm mỏng, một đèn ấm nhỏ (cửa sổ/đèn đường). Đích: awaken s354, s470.',
        muc=0.0,  # đo bằng tu_chinh.py
        mau_am='#FFB070', mau_lanh='#7E9CFF',
        the_gioi=dict(troi=('#2A3A7A', '#0A1030'), do=0.10),
        den=[
            dict(ten='trang', kind='SUN', vi=(6.0, 3.0, 6.0), mau='lanh', nang=0.7, size=3.0, nhin=True),
            dict(ten='cua-so', kind='POINT', vi=(1.2, -0.5, 1.8), mau='am', nang=350, size=0.1, nguon=True),
        ],
        suong=dict(mat_do=0.004, mau='#5A74B8', bat_doi=0.5),
        fstop=4.0,
        nhoe_px=10,  # đường kính vòng nhoè (px) của vật xa 1,6× khoảng nét; dùng `dof(cam, vat, nhoe_px=cfg['nhoe_px'])`
        hau_ky=dict(bloom=dict(nguong=0.8, manh=0.45, co=0.6), gamma=(0.99, 1.0, 1.03), vignette=0.35, hat=0.1, quang_sai=0.008, tach_kenh_px=1.0, bao_hoa=1.0, toe=0.0),
    ),
    'can-mat': dict(
        mo_ta='Cận nhân vật: nền tối, nguồn sáng trong cảnh là điện thoại trong tay (truyền `nguon=vật_điện_thoại`), ánh lạnh phía trước-thấp, hai viền sáng ấm/lạnh sau lưng ôm mép. Đích: awaken s001.',
        muc=0.1,  # đo bằng tu_chinh.py
        mau_am='#FF9A55', mau_lanh='#35C8F0',
        the_gioi=dict(mau='lanh', do=0.003),
        den=[
            dict(ten='dien-thoai', kind='AREA', vi=(-0.4, -1.6, -0.1), mau='#2BB8B0', nang=26, size=0.25, nhin=[0, 0, 0.3], nguon=True),
            dict(ten='vien-am', kind='SPOT', vi=(1.0, 1.4, 1.3), mau='am', nang=2200, size=0.1, spot=34, blend=0.5, nhin=True),
            dict(ten='nen-lanh', kind='SPOT', vi=(-1.8, -1.0, 2.2), mau='#5A78B0', nang=4500, size=0.3, spot=75, blend=1.0, nhin=[0.5, 4.5, 0.8], vol=0.0),
            dict(ten='vien-lanh', kind='SPOT', vi=(-1.0, 1.4, 1.3), mau='lanh', nang=2200, size=0.1, spot=34, blend=0.5, nhin=True),
        ],
        suong=dict(mat_do=0.003, mau='#6A86C0', bat_doi=0.5),
        fstop=1.8,
        nhoe_px=18,  # đường kính vòng nhoè (px) của vật xa 1,6× khoảng nét; dùng `dof(cam, vat, nhoe_px=cfg['nhoe_px'])`
        hau_ky=dict(bloom=dict(nguong=0.8, manh=0.5, co=0.5), vignette=0.4, hat=0.1, quang_sai=0.008, tach_kenh_px=1.0, bao_hoa=1.0, toe=0.018),
    ),
}


def ten_presets():
    return list(PRESETS)


def _mau(m, am, lanh):
    return {'am': am, 'lanh': lanh}.get(m, m)


def _gop(goc, ghi_de):
    kq = dict(goc)
    for k, v in (ghi_de or {}).items():
        kq[k] = {**kq[k], **v} if isinstance(v, dict) and isinstance(kq.get(k), dict) else v
    return kq


def don_preset(sc):
    """Xoá đèn, sương, thế giới do ap_preset tạo ra lần trước (để gọi lại nhiều preset trên một cảnh)."""
    for o in [o for o in sc.objects if o.get('anh_sang')]:
        bpy.data.objects.remove(o, do_unlink=True)


def the_gioi(sc, cfg, am, lanh):
    w = bpy.data.worlds.new('anh-sang')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    if 'troi' in cfg:  # gradient chân trời → thiên đỉnh
        chan, tren = cfg['troi']
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[0].color = hexrgb(chan)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = hexrgb(tren)
        nt.links.new(sep.outputs['Z'], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    else:
        bg.inputs['Color'].default_value = hexrgb(_mau(cfg['mau'], am, lanh))
    bg.inputs['Strength'].default_value = cfg['do']
    sc.world = w
    return w


def den_vien(sc, tam, cam, mau_am, mau_lanh, manh=1.0, co=1.0, vat_vien=None):
    """Đèn viền + trọng tâm RIÊNG cho chủ thể (dùng khi chủ thể ở cảnh rộng vẫn là khối tối không viền): hai viền ấm/lạnh sau lưng
    ôm mép, một đèn nhấn nhỏ phía trước-cao-lệch, và viền Fresnel trên vật liệu của `vat_vien` (đối tượng hoặc danh sách; nên là nhân vật).
    manh 1,0 = mức chuẩn (380 W viền, 70 W nhấn ở cỡ phòng, Fresnel 1,0); 0,5 viền mảnh hơn; 2 viền rực. Đèn gắn cờ `anh_sang` nên `ap_preset` lần sau tự dọn.
    Trả về danh sách đèn đã tạo."""
    tr = Truc(tam, cam)
    dat = [('vien-am', (1.0, 1.5, 1.2), mau_am, 380), ('vien-lanh', (-1.0, 1.5, 1.2), mau_lanh, 380), ('nhan-chu-the', (-0.5, -1.6, 1.6), '#FFE6C8', 70)]
    ds = []
    for ten, vi, mau, nang in dat:
        o = den(sc, ten, 'SPOT', tr.pos(*vi, co=co), mau, nang * manh * co * co, size=0.08 * co, nhin=tr.tam, spot=32, blend=0.6, vol=0.0)
        o['anh_sang'] = True
        ds.append(o)
    if vat_vien is not None:
        for v in (vat_vien if isinstance(vat_vien, (list, tuple)) else [vat_vien]):
            vien_mat(v, mau_am, manh=1.0 * manh, mu=4.0)
    return ds


def ap_preset(sc, ten, mau_am=None, mau_lanh=None, tam=(0, 0, 1), cam=None, nguon=None, co=1.0, muc=0.0,
              suong=True, hau_ky_bat=True, ghi_de=None, vien=0.0, vat_vien=None):
    """Áp một preset ánh sáng lên cảnh `sc` (xoá bộ đèn của preset trước đó).

    ten       tên preset (xem `ten_presets()`): dem-mot-den | phong-lon-suong | san-khau | ngoai-troi-dem | can-mat
    mau_am / mau_lanh   cặp màu đối nhau của phe/ý (hex); None = màu mặc định của preset. Dùng cặp cố định xuyên phim.
    tam       điểm nhân vật/trọng tâm (đối tượng hoặc (x,y,z)); đèn chiếu và đặt quanh đây
    cam       máy quay (đối tượng) để đèn đặt theo hướng nhìn; None = máy ở phía -Y nhìn +Y
    nguon     vị trí (đối tượng hoặc (x,y,z)) của đèn thật trong cảnh (đèn bàn, nút, cửa sổ); đèn "nguon" của preset gắn vào đó
    co        cỡ bối cảnh so với phòng chuẩn (vị trí nhân co, năng lượng nhân co²)
    muc       tăng/giảm sáng toàn bộ theo stop (EV): +1 = gấp đôi năng lượng đèn
    suong     False = bỏ sương khối (nhanh hơn)
    hau_ky_bat False = không dựng compositor/view (tự gọi `hau_ky` sau)
    ghi_de    dict ghi đè khoá của preset, vd {'den': [...], 'hau_ky': {'vignette': 0.3}, 'suong': {'mat_do': 0.02}}
    vien      > 0 thêm bộ đèn viền + nhấn riêng cho `tam` (xem `den_vien`; 1,0 = mức chuẩn). Dùng ở cảnh rộng, nơi chủ thể là khối tối không viền.
    vat_vien  đối tượng/danh sách nhân vật để thêm viền Fresnel vật liệu (chỉ có tác dụng khi vien > 0)
    Trả về dict(den=[...], suong=obj|None, world, cfg, nt) — cfg gồm 'fstop' gợi ý cho `dof`."""
    if ten not in PRESETS:
        raise KeyError(f'preset "{ten}" không có; có: {", ".join(PRESETS)}')
    cfg = _gop(PRESETS[ten], ghi_de)
    don_preset(sc)
    am = mau_am or cfg['mau_am']
    lanh = mau_lanh or cfg['mau_lanh']
    tr = Truc(tam, cam)
    nang_k = co * co * (2.0 ** (muc + cfg.get('muc', 0.0)))  # cfg['muc'] = độ sáng chuẩn hoá của preset (đo ở thu_anh_sang.py)
    ds = []
    for sp in cfg['den']:
        if sp.get('nguon') and nguon is not None:
            vi = vec(nguon)
        else:
            vi = tr.pos(*sp['vi'], co=co)
        nhin = sp.get('nhin')
        if nhin == 'xuong':  # rọi thẳng xuống sàn từ vị trí đèn
            nhin = (vi.x, vi.y, tr.tam.z - 1.0)
        elif isinstance(nhin, list):  # [r, f, u] tương đối quanh tâm (tuple = toạ độ tuyệt đối)
            nhin = tr.pos(*nhin, co=co)
        elif nhin is True or (nhin is None and sp['kind'] in ('SPOT', 'AREA', 'SUN')):
            nhin = tr.tam
        o = den(sc, sp['ten'], sp['kind'], vi, _mau(sp['mau'], am, lanh), sp['nang'] * nang_k,
                size=sp.get('size', 0.1) * (co if sp['kind'] != 'SUN' else 1.0), nhin=nhin, spot=sp.get('spot'),
                blend=sp.get('blend', 0.5), bong=sp.get('bong', True), vol=sp.get('vol', 1.0))
        o['anh_sang'] = True
        ds.append(o)
    w = the_gioi(sc, cfg['the_gioi'], am, lanh)
    sg = None
    if suong and cfg.get('suong'):
        sg = suong_khoi(sc, tam=tr.pos(0, 0, 4.0, co), co=(18 * co, 18 * co, 14 * co), **cfg['suong'])  # hộp cao tới sau các đèn trần
        sg['anh_sang'] = True
    if vien and vien > 0:
        ds += den_vien(sc, tam, cam, am, lanh, vien, co, vat_vien)
    nt = None
    if hau_ky_bat:
        from .hau_ky import hau_ky
        nt = hau_ky(sc, cfg.get('hau_ky'))
    return dict(den=ds, suong=sg, world=w, cfg=cfg, nt=nt)

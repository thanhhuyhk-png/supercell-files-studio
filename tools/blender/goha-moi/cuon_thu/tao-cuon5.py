"""Tạo cuon5.py từ cuon4.py (một lần): python -I tao-cuon5.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon4.py').read_text(encoding='utf-8')


def thay(a, b, dem=1):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:70]}')
    s = s.replace(a, b, dem)


thay("    's1b': dict(PHONG, n=18, f0=60, tieu_cu=55, den_that=0.35, vien=0.0, muc=-0.9, nhoe=10,",
     "    's1b': dict(PHONG, n=18, f0=60, tieu_cu=55, den_that=0.2, vien=0.0, muc=-1.6, nhoe=10, phat=0.4,")
thay("    's2': dict(PHONG, n=30, f0=1, tieu_cu=32,", "    's2': dict(PHONG, n=30, f0=1, tieu_cu=32, man_hinh='nho', man_phat=0.55,")
thay("name_placeholder", "name_placeholder") if False else None
thay("""    's3b': dict(gioi='tram_nao', preset='phong-lon-suong', n=22, f0=40, tieu_cu=50,""",
     """    's3b': dict(gioi='tram_nao', preset='phong-lon-suong', n=22, f0=40, tieu_cu=50, cau_dao=(5, 14),""")
thay("ease='lin', net=((3.5, 2.0, 1.2), (3.5, 2.0, 1.2)), phat=0.6, den_that=0.6, co=1.6, muc=0.0),",
     "ease='lin', net=((3.5, 2.0, 1.2), (3.5, 2.0, 1.2)), phat=0.6, den_that=0.5, co=1.6, muc=-0.3),")
thay("bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8), phat=0.7, den_that=0.6, co=1.5, muc=0.0, song=True),\n    # 5.",
     "bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8), phat=0.65, den_that=0.4, co=1.5, muc=-0.7, song=True,\n"
     "               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(8, -14), so=22)),\n    # 5.")
thay("bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8), phat=0.7, den_that=0.6, co=1.5, muc=0.0, song=True, nhoe=16),",
     "bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8), phat=0.65, den_that=0.4, co=1.5, muc=-0.7, song=True, nhoe=16,\n"
     "               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(0, -14), so=0, quay=(0, 40))),")
thay("               ease='out', nv='s6',", "               ease='out', nv='s6', den_ngu_tat=True,")
thay("               ease='lin', nv='s7',", "               ease='lin', nv='s7', den_ngu_tat=True,")

HELP = '''def tao_nv_dam(c):
    """Đèn Lồng 3D đứng giữa đám đông bến xe (trong đầu), ngước nhìn bảng lật; `so` = khung đổi sang nét sợ, `quay` = (khung, độ) quay đầu nhìn máy."""
    d = c['nv_dam']
    f0, n = c['f0'], c['n']
    r = NV.tao_nhan_vat('den-long', 'nam', look='xanh', vi_tri=(d['vt'][0], d['vt'][1], 0.0), xoay_z=d['xoay'], ti_le=1.25)
    NV.dat_tu_the(r, 'dung', f0, dai=0)
    NV.dat_bieu_cam(r, 'binh-thuong', f0, chop=False)
    NV.tho(r, f0, f0 + n + 4, chu_ky=3.4)
    NV.tu_chop(r, f0, f0 + n + 4, seed=9)
    NV.doi_trong_tam(r, f0, f0 + n)
    NV.quay_dau(r, f0 + d['cao'][0] + 4, ngang=0, cui=d['cao'][1])
    if d.get('so'):
        NV.dat_bieu_cam(r, 'so', f0 + d['so'])
    if d.get('quay'):
        NV.quay_dau(r, f0 + d['quay'][0] + 10, ngang=d['quay'][1], cui=-4)
    return r


def tat_den_ngu():
    """Đèn ngủ đầu giường tắt: hậu quả của việc gạt cầu dao trong phòng trực."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('den-ngu'):
            o.data.energy = 0.0
        if o.name.startswith('den-chao'):
            for m in o.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'EMISSION':
                        nd.inputs['Strength'].default_value *= 0.02
                    elif nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Emission Strength'].default_value *= 0.02


def doi_man_hinh(ten, phat):
    """Thay ảnh màn hình điện thoại bằng ảnh tiếng Việt của cuộn và hạ độ phát (không cháy trắng)."""
    img = bpy.data.images.load(str(GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex' / f'man-hinh-{ten}.png'), check_existing=True)
    for m in bpy.data.materials:
        if m.name.startswith('dt-man-hinh') and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    nd.image = img
                    nd.extension = 'CLIP'
                elif nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Emission Strength'].default_value = phat


class CauDao:
    """Gạt cầu dao lớn: tay gạt, hai lưỡi đồng và thanh nối xoay quanh trục ngang ở chân; đèn phòng trực tối dần sau cú gạt."""

    def __init__(self, f0, f1):
        self.vat = [o for o in bpy.data.objects if o.name.startswith(('luoi-dao', 'thanh-noi', 'tay-cam'))]
        self.mw = {o.name: o.matrix_world.copy() for o in self.vat}
        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT']
        self.f0, self.f1 = f0, f1

    def dat(self, i):
        from mathutils import Matrix
        t = max(0.0, min(1.0, (i - self.f0) / (self.f1 - self.f0)))
        t = t * t * (3 - 2 * t)
        piv = Vector((3.5, 2.02, 0.5))
        M = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-72 * t), 4, 'X') @ Matrix.Translation(-piv)
        for o in self.vat:
            o.matrix_world = M @ self.mw[o.name]
        k = 1.0 - 0.55 * max(0.0, min(1.0, (i - self.f1) / 6.0))
        for o, e in self.den:
            o.data.energy = e * k


def tao_nv(c):'''
thay("def tao_nv(c):", HELP)
thay("    r = tao_nv(c) if c.get('nv') else None\n",
     "    r = tao_nv(c) if c.get('nv') else (tao_nv_dam(c) if c.get('nv_dam') else None)\n"
     "    if c.get('den_ngu_tat'):\n        tat_den_ngu()\n"
     "    cd = CauDao(*[c['f0'] + x for x in c['cau_dao']]) if c.get('cau_dao') else None\n")
thay("    H = tuple(r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))) if r else (0, 0, 0)",
     "    H = tuple(r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))) if r and c.get('nv') else (0, 0, 0)")
thay("    tam = Vector(H) if r else Vector(c['net'][0])", "    tam = Vector(H) if (r and c.get('nv')) else Vector(c['net'][0])")
thay("    if r:\n        k = c['nv']", "    if r and c.get('nv'):\n        k = c['nv']")
thay("manh_den=36.0)\n    ", "manh_den=36.0)\n    ", 0) if False else None
thay("            dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, nhin=None if c.get('dt_pov') else tuple(cam.location), manh_den=36.0)",
     "            dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, nhin=None if c.get('dt_pov') else tuple(cam.location), manh_den=36.0)\n"
     "            if c.get('man_hinh'):\n                doi_man_hinh(c['man_hinh'], c.get('man_phat', 0.6))")
thay("        if song:\n            song.dat(k)", "        if song:\n            song.dat(k)\n        if cd:\n            cd.dat(k)")
# camera s2: kết thúc sát hơn để màn hình lấp đầy khung
thay("p1 = P + nor * 0.05", "p1 = P + nor * 0.034")
(HERE / 'cuon5.py').write_text(s, encoding='utf-8')
print('ok')

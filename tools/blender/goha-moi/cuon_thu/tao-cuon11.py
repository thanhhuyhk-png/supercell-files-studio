"""Tạo cuon11.py từ cuon10.py (một lần): python -I tao-cuon11.py  (bản demo v11, sửa theo QC vòng 14 + phê bình mỹ thuật Gemini).

Mục đánh dấu [G] là đề xuất chỉ Gemini 4 Argon nêu (không có trong QC 14), để đo phần đóng góp của Gemini.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon10.py').read_text(encoding='utf-8')


def thay(a, b, het=False):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:100]}')
    s = s.replace(a, b) if het else s.replace(a, b, 1)


# --- #126 s2: màn hình không còn thẻ BATTERY (mẩu "TTERY" luôn bị cẳng tay che) — ảnh do tao-chu-en11.py sinh
thay("doi_man_hinh('nho-en' if EN else c['man_hinh'], c.get('man_phat', 0.55))",
     "doi_man_hinh('nho-en11' if EN else c['man_hinh'], c.get('man_phat', 0.55))")

# --- [G] s1, s2: nét mặt mệt/buồn ngay từ đầu (v10 đang cười lúc 2:47 sáng); đèn lồng tối đi nên ánh màn hình thành nguồn chính (#130)
thay("NV.dat_bieu_cam(r, {'s6': 'so', 's7': 'buon'}.get(k, 'binh-thuong'), f0, chop=False)",
     "NV.dat_bieu_cam(r, {'s6': 'so', 's7': 'buon', 's1': 'buon', 's2': 'buon'}.get(k, 'binh-thuong'), f0, chop=False)")

# --- #130 ánh màn hình hắt lên găng, cằm, mặt dưới đầu ở s1, s7 (v10 không thấy); s6 cũng lấy máy làm nguồn từ dưới [G]
thay("MANH_DT = float(arg('--manh-dt', 24.0, float))", "MANH_DT = float(arg('--manh-dt', 70.0, float))")

# --- #125 s2: cẳng tay góc nhìn thứ nhất: phần thân ẩn không đổ bóng lên cẳng tay (khối tối hình nêm), cẳng tay mịn (chia nhỏ + smooth)
thay("""        if p_ is not None and not thay_tay:
            o.visible_camera = False
""", """        if p_ is not None and not thay_tay:
            o.visible_camera = False
            o.visible_shadow = False
        elif p_ is not None and thay_tay and o.type == 'MESH' and '-cang-' in o.name:
            sd = o.modifiers.new('min', 'SUBSURF')
            sd.levels = sd.render_levels = 2
            for poly in o.data.polygons:
                poly.use_smooth = True
""")

# --- s1, s7 [G]: tắt dải LED tím đầu giường, chao đèn ngủ bớt cháy trắng; nhân vật và quầng màn hình là tâm
thay("    if k == 's6':  # #90 hạ dải đèn tím xuống sau vai, không cắt ngang má",
     """    if k in ('s1', 's7'):
        for o in bpy.data.objects:
            if o.name.startswith('led-tim'):
                if o.type == 'LIGHT':
                    o.data.energy *= 0.15
                elif o.type == 'MESH':
                    for m in o.data.materials:
                        p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
                        if p_ is not None:
                            p_.inputs['Emission Strength'].default_value *= 0.25
            if o.name.startswith('den-chao') and o.type == 'MESH':
                for m in o.data.materials:
                    for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                        if nd.type == 'BSDF_PRINCIPLED':
                            nd.inputs['Emission Strength'].default_value *= 0.45
                        elif nd.type == 'EMISSION':
                            nd.inputs['Strength'].default_value *= 0.45
    if k == 's6':  # #90 hạ dải đèn tím xuống sau vai, không cắt ngang má""")

# --- s6 [G]: bớt đèn phủ trước mặt (đầu phẳng), để ánh máy từ dưới và viền cửa sổ tạo khối
thay("MAT_PHU = float(arg('--mat-phu', 22.0, float))", "MAT_PHU = float(arg('--mat-phu', 11.0, float))")

# --- #124, #132 s1b: phòng về tông đêm (đèn bàn hạ, trăng lạnh tăng), vũng sáng ấm quanh đồng hồ làm tâm, số phát sáng
thay("""    's1b': dict(PHONG, n=18, f0=60, tieu_cu=55, den_that=0.2, vien=0.0, muc=-1.6, nhoe=10, phat=0.4,""",
     """    's1b': dict(PHONG, n=18, f0=60, tieu_cu=55, den_that=0.04, vien=0.0, muc=-1.0, nhoe=10, phat=0.25,
                ghi_de_preset={'den': [dict(ten='den-ban', kind='POINT', vi=(-1.4, 0.3, 0.7), mau='am', nang=30, size=0.06, nguon=True),
                                       dict(ten='trang', kind='AREA', vi=(1.4, -0.6, 1.4), mau='#6F84D8', nang=420, size=1.5),
                                       dict(ten='vien-lanh', kind='SPOT', vi=(1.0, 1.2, 1.4), mau='#A8C0F0', nang=300, size=0.1, spot=50, blend=0.6)]},""")
thay("loi.den('POINT', (0.08, 4.16, 0.6), '#FFB070', float(arg('--dh-am', 1.2, float)), 0.05, bong=False, ten='dong-ho-am', that=False)",
     """loi.den('POINT', (0.08, 4.16, 0.6), '#FFB070', float(arg('--dh-am', 4.0, float)), 0.05, bong=False, ten='dong-ho-am', that=False)
    if so_ is not None:  # số đồng hồ phát sáng làm nguồn (v10 hồng đục)
        for m in so_.data.materials:
            p_ = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
            if p_ is not None:
                p_.inputs['Emission Strength'].default_value = max(p_.inputs['Emission Strength'].default_value, 1.0) * 3.0""")

# --- #128 s3b: tay gạt cầu dao là tay của nhân viên trực s3a (da trần, ống tay cam), không phải găng tím vô chủ
thay("from tram10 import TayCauDao, TrucDem", "from tram11 import TayCauDao, TrucDem", het=True)

# --- #129, #120 s3b: cú gạt làm phòng sập tối thật: cả đèn rọi tường thu lại chỉ còn quầng núm, nền thế giới tối theo
thay("""        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and o.name != 'cd-nhan']
""", """        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and o.name != 'cd-nhan']
        self.nhan = bpy.data.objects.get('cd-nhan')
        self.nhan0 = (self.nhan.data.energy, self.nhan.data.spot_size) if self.nhan else None
        w = bpy.context.scene.world
        self.nen = [(nd.inputs['Strength'], nd.inputs['Strength'].default_value) for nd in w.node_tree.nodes
                    if nd.type == 'BACKGROUND'] if w and w.use_nodes else []
        self.vol = [(nd.inputs['Density'], nd.inputs['Density'].default_value) for m in bpy.data.materials if m.use_nodes
                    for nd in m.node_tree.nodes if nd.type in ('PRINCIPLED_VOLUME', 'VOLUME_SCATTER') and 'Density' in nd.inputs]
""")
thay("""        k = 1.0 - 0.82 * u * u * (3 - 2 * u)
        for o, e in self.den:
            o.data.energy = e * k
""", """        k = 1.0 - 0.95 * u * u * (3 - 2 * u)
        for o, e in self.den:
            o.data.energy = e * k
        for inp, e in self.nen:
            inp.default_value = e * k
        for inp, e in self.vol:
            inp.default_value = e * (0.35 + 0.65 * k)
        if self.nhan0:  # đèn rọi: hẹp lại chỉ còn núm đỏ, bớt vệt trên tường
            self.nhan.data.energy = self.nhan0[0] * (1.0 - 0.55 * (1.0 - k) / 0.95)
            self.nhan.data.spot_size = self.nhan0[1] - (self.nhan0[1] - math.radians(9)) * (1.0 - k) / 0.95
""")
thay("            inp.default_value = e * (1.0 - 0.85 * (1.0 - k) / 0.82)", "            inp.default_value = e * (1.0 - 0.9 * (1.0 - k) / 0.95)")


# --- #112 s4: biển "NIGHT BUS TERMINAL" vào trọn khung đầu cảnh; [G] nắp Đèn Lồng không chạm hàng chữ cuối bảng (máy nâng)
thay("may=[(0, (-0.6, -3.7, 1.45), (0.5, 5.5, 2.2)), (1, (0.2, -1.7, 1.7), (1.7, 2.9, 2.2))],",
     "may=[(0, (-0.6, -3.7, 1.55), (-0.1, 5.5, 2.3)), (1, (0.2, -1.7, 1.98), (1.7, 2.9, 2.35))],")

# --- #134 bảng giờ là lịch sáng mai: tiêu đề bảng "TOMORROW" (biển tường vẫn ghi NIGHT BUS TERMINAL)
thay("BANG10 = dict(tu=[' NIGHT BUS TERMINAL']", "BANG10 = dict(tu=[' TOMORROW  MORNING']")
thay("              sang=[' NIGHT BUS TERMINAL']", "              sang=[' TOMORROW  MORNING']")

# --- [G] s1, s2: nét "buon" không giọt nước mắt (khóc để dành cho s6, s7)
thay("NVD.DT_NUA_RONG = 0.051", """NVD.DT_NUA_RONG = 0.051
if arg('--shot') in ('s1', 's2'):
    from nhan_vat import ve_mat as _VM
    _VM.BUON_GIOT = False""")

# --- #127 s5: đo bằng Blender thì thân CÓ xoay đủ 180° theo đầu, nhưng mặt trước và lưng áo trông giống nhau nên đọc thành "vặn cổ".
# Chỉ xoay 120° về góc 3/4 (thấy cả mặt lẫn sườn người), chậm hơn 4 khung
thay("so_dau=True, quay_nguoi=(6, 22, -25),", "so_dau=True, quay_nguoi=(4, 24, 35),")

# --- #124 s1b: chao đèn ngủ ở mép trái khung cận làm viền sáng hơn tâm (đo v11 lần 1: tâm 0,24 / viền 0,35) -> chao gần tắt ở cận này
thay("""    if c['gioi'] == 'phong_ngu_viet':
        trang_tri_phong()
""", """    if c['gioi'] == 'phong_ngu_viet':
        trang_tri_phong()
    if SHOT == 's1b':
        for o in bpy.data.objects:
            if o.name.startswith('den-chao') and o.type == 'MESH':
                for m in o.data.materials:
                    for nd in (m.node_tree.nodes if m and m.use_nodes else ()):
                        if nd.type == 'BSDF_PRINCIPLED':
                            nd.inputs['Emission Strength'].default_value *= 0.12
                        elif nd.type == 'EMISSION':
                            nd.inputs['Strength'].default_value *= 0.12
""")

(HERE / 'cuon11.py').write_text(s, encoding='utf-8')
print('ok')

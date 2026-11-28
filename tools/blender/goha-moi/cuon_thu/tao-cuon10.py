"""Tạo cuon10.py từ cuon9.py (một lần): python -I tao-cuon10.py  (bản demo v10, sửa theo QC vòng 13)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon9.py').read_text(encoding='utf-8')


def thay(a, b, het=False):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:100]}')
    s = s.replace(a, b) if het else s.replace(a, b, 1)


# --- #99 s2: góc nhìn từ mắt nhân vật xuống điện thoại (hai găng ôm hai mép máy), đẩy dần vào màn hình.
# Cẳng tay đi từ dưới lên hai bên máy nên không còn che chữ; vai, cổ áo không vào khung.
thay("'s2': dict(PHONG, n=30, f0=1, tieu_cu=70,", "'s2': dict(PHONG, n=30, f0=1, tieu_cu=float(arg('--s2-tc', 35, float)),")
thay("""        t = ease(i / max(1, n - 1), 'in')
        al = S2_P0[0] + (S2_FIN - S2_P0[0]) * t  # khoảng cách theo pháp tuyến màn hình
        gi = max(0.0, min(1.0, (al - S2_FIN) / (S2_CONG - S2_FIN)))  # tới gần màn hình thì về trục (đi vòng qua đầu nhân vật)
        cam.location = P + nor * al + Vector((-1, 0, 0)) * S2_P0[1] * gi + Vector((0, 0, 1)) * S2_P0[2] * gi
""", """        t = ease(i / max(1, n - 1), S2_EASE)
        cam.location = (P + nor * S2_MAT[0] + Vector((0, 0, S2_MAT[1]))).lerp(P + nor * S2_FIN, t)  # trên trục màn hình, đẩy vào
""")
thay("    truoc = None\n    for i in range(n):\n        k = c['f0'] + i\n        P, q = lam_muot(i)",
     """    truoc = None
    sc.frame_set(c['f0'])
    bpy.context.view_layer.update()
    R = c['_rig']
    giu = {R.x[k_] for k_ in ('khuyu_T', 'khuyu_P', 'chan_T', 'chan_P') if k_ in R.x}
    for o in bpy.data.objects:  # góc nhìn thứ nhất: đầu, cổ, thân không hiện với máy quay (vẫn đổ bóng, vẫn hắt sáng); giữ cẳng tay, găng, chân
        p_, thay_tay = o, False
        while p_ is not None and p_ != R.x['goc']:
            thay_tay = thay_tay or p_ in giu
            p_ = p_.parent
        if p_ is not None and not thay_tay:
            o.visible_camera = False
    for i in range(n):
        k = c['f0'] + i
        P, q = lam_muot(i)""")
thay("S2_FIN = float(arg('--s2-fin', 0.12, float))",
     "S2_FIN = float(arg('--s2-fin', 0.12, float))\nS2_MAT = tuple(float(x) for x in arg('--s2-mat', '0.30,0.24').split(','))  # (xa màn hình theo pháp tuyến, nâng cao) m ở khung đầu\n"
     "S2_EASE = arg('--s2-ease', 'out')")
thay("    if c.get('dt_pov'):\n        dat_may_pov(cam, dt, c)", "    if c.get('dt_pov'):\n        c['_rig'] = r\n        dat_may_pov(cam, dt, c)")

# --- #110 ngón găng ôm máy (thử góc): --ngon 'rx,ry,rz' cho khớp ba ngón, --cai cho ngón cái (độ, đối xứng hai bên)
thay("    if c.get('mo'):\n        lam_mo_den(r, f0, n, *c['mo'])\n    return r",
     """    for ten_, a_ in (('ngon', arg('--ngon', '')), ('cai', arg('--cai', ''))):
        if a_ and k in ('s1', 's2', 's7'):
            g_ = [float(x) for x in a_.split(',')]
            for b_, s_ in (('T', 1), ('P', -1)):
                r.xoay(f'{ten_}_{b_}', f0, g_[0], s_ * g_[1], s_ * g_[2])
    if c.get('mo'):
        lam_mo_den(r, f0, n, *c['mo'])
    return r""")

# --- #110 điện thoại: cụm camera mặt sau nhỏ lại cỡ thật (v9 to bằng nửa bề ngang, đọc thành cái loa), lưng máy bớt đen kịt
thay("(('dt-cum-cam', (-0.018, 0.0078, 0.052), 0.021, ma2), ('dt-kinh-1', (-0.018, 0.0098, 0.058), 0.0075, ma), ('dt-kinh-2', (-0.018, 0.0098, 0.043), 0.0075, ma))",
     "(('dt-cum-cam', (-0.022, 0.0074, 0.060), 0.013, ma2), ('dt-kinh-1', (-0.022, 0.0092, 0.066), 0.0046, ma), ('dt-kinh-2', (-0.022, 0.0092, 0.054), 0.0046, ma))")
thay("p.inputs['Base Color'].default_value = (0.045, 0.04, 0.07, 1.0)", "p.inputs['Base Color'].default_value = (0.075, 0.068, 0.11, 1.0)")

# --- #110 ngón ôm lưng máy + ngón cái bấm theo nhịp: tính hướng bằng hình học ở khung đầu cảnh (máy gắn cứng vào tay phải)
thay("def lam_dep_dt(dt):\n", """DT_LUI = float(arg('--dt-lui', 0.02, float))  # dời máy về phía mặt màn hình (m) để lòng găng ôm cạnh máy
OM_SAU = float(arg('--om-sau', 0.022, float))  # đầu ngón cách tâm bề dày máy, về phía lưng (m); lưng máy ở 0,0065
OM_TRONG = float(arg('--om-trong', 0.025, float))  # đầu ngón cách tâm máy theo bề ngang (m); mép máy ở 0,04
CAI_TRONG = float(arg('--cai-trong', 0.03, float))  # đầu ngón cái đặt trên màn hình, cách tâm máy theo bề ngang (m)
CAI_NOI = float(arg('--cai-noi', 0.02, float))  # trục ngón cái cách tâm bề dày máy về phía màn hình (m); mặt kính ở 0,0065
CAI_GAP = float(arg('--cai-gap', 22.0, float))  # góc ngón cái gập vào màn hình mỗi nhịp bấm (độ)


def _xoay_khop_toi(r, ten, f, huong_moi):
    # xoay trục `ten` (khoá ở khung f) để hướng -Z cục bộ của nó trùng `huong_moi` (thế giới); trả về góc độ đã khoá
    o = r.x[ten]
    R0 = o.matrix_world.to_3x3().normalized()
    d0 = (R0 @ Vector((0, 0, -1))).normalized()
    R1 = d0.rotation_difference(huong_moi.normalized()).to_matrix() @ R0
    Rp = o.parent.matrix_world.to_3x3().normalized()
    e = (Rp.inverted() @ R1).to_euler('XYZ')
    g = tuple(math.degrees(x) for x in e)
    r.xoay(ten, f, *g)
    return g


def nhip_bam(f0, f1, seed=3):
    # lặp lại đúng chuỗi nhịp của NV.bam_dien_thoai (cùng seed): [(khung, bên)]
    import random as _r
    rr = _r.Random(seed)
    f, ben, out = f0 + rr.randint(2, 6), 'P', []
    while f + 4 < f1:
        out.append((f, ben))
        f += rr.randint(5, 11)
        ben = 'T' if ben == 'P' else 'P'
    return out


def om_may(r, dt, f0, f1, nhip=()):
    sc = bpy.context.scene
    # máy đang nằm lệch ra sau lòng găng (cổ tay ở phía mặt màn hình ~6,8 cm): dời máy về phía mặt màn hình DT_LUI m,
    # để lòng găng ôm đúng cạnh máy; máy vẫn gắn cứng theo tay (dời theo trục của chính máy ở từng khung đã khoá)
    for kf in range(f0, f1 + 1):  # gan_dien_thoai khoá máy ở mọi khung f0..f1
        sc.frame_set(kf)
        dt.location = dt.location + dt.rotation_quaternion.to_matrix() @ Vector((0, -DT_LUI, 0))
        dt.keyframe_insert('location', frame=kf)
    sc.frame_set(f0)
    bpy.context.view_layer.update()
    M = dt.matrix_world
    C = M.translation
    X = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()  # lưng máy
    goc_cai = {}
    for b in ('T', 'P'):
        kn = r.x['ngon_' + b]
        Pk = kn.matrix_world.translation
        dau = 1 if (Pk - C).dot(X) > 0 else -1
        doc = (Pk - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        dich = C + doc + X * dau * OM_TRONG + Y * OM_SAU
        _xoay_khop_toi(r, 'ngon_' + b, f0, dich - Pk)
        bpy.context.view_layer.update()
        if 'omin' in arg('--dbg', '').split(','):
            Mi = M.inverted()
            print('OM-DBG khop', b, 'ngon', tuple(round(x, 4) for x in Mi @ Pk), 'cai', tuple(round(x, 4) for x in Mi @ r.x['cai_' + b].matrix_world.translation),
                  'tay', tuple(round(x, 4) for x in Mi @ r.x['tay_' + b].matrix_world.translation), 'dt', tuple(round(x, 4) for x in dt.dimensions), flush=True)
            for o in bpy.data.objects:
                if o.name.endswith(('ngon-gop-' + b, 'long-' + b, 'ngon-cai-' + b)):
                    ps = [Mi @ (o.matrix_world @ Vector(cn)) for cn in o.bound_box]
                    print('OM-DBG', o.name, *(f'{t} {min(getattr(q, t) for q in ps):.4f}..{max(getattr(q, t) for q in ps):.4f}' for t in 'xyz'), flush=True)
        kc = r.x['cai_' + b]
        Pc = kc.matrix_world.translation
        doc_c = (Pc - C).project(M.to_3x3() @ Vector((0, 0, 1)))
        _xoay_khop_toi(r, 'cai_' + b, f0, C + doc_c + Vector((0, 0, 0)) + X * dau * CAI_TRONG - Y * CAI_NOI - Pc)  # đặt hờ trên mặt kính
        bpy.context.view_layer.update()
        goc_cai[b] = (kc, tuple(math.degrees(x) for x in kc.rotation_euler))
    for f, b in nhip:
        kc, g0 = goc_cai[b]
        # gập ngón cái về phía mặt màn hình (-Y của máy): quay quanh trục vuông góc giữa hướng ngón và pháp tuyến màn hình
        sc.frame_set(f)
        bpy.context.view_layer.update()
        R0 = kc.matrix_world.to_3x3().normalized()
        d0 = (R0 @ Vector((0, 0, -1))).normalized()
        nor = (dt.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()  # ngón cái ở trên mặt kính, nhấn về phía thân máy
        truc_ = d0.cross(nor)
        if truc_.length < 1e-4:
            continue
        from mathutils import Matrix as _M
        R1 = _M.Rotation(math.radians(CAI_GAP), 3, truc_.normalized()) @ R0
        Rp = kc.parent.matrix_world.to_3x3().normalized()
        g1 = tuple(math.degrees(x) for x in (Rp.inverted() @ R1).to_euler('XYZ', kc.rotation_euler))
        r.xoay('cai_' + b, f - 1, *g0, 'LINEAR')
        r.xoay('cai_' + b, f + 1, *g1, 'LINEAR')
        r.xoay('cai_' + b, f + 3, *g0, 'LINEAR')


def lam_dep_dt(dt):
""")
thay("            mu.operation = 'MULTIPLY'\n            mu.inputs[1].default_value = 1.6\n",
     "            mu.operation = 'MULTIPLY_ADD'  # viền Fresnel + ánh nền rất nhẹ: lưng máy không còn là lỗ đen\n            mu.inputs[1].default_value = 1.6\n            mu.inputs[2].default_value = 0.22\n")
thay("    if dt is not None:\n        lam_dep_dt(dt)\n", """    if dt is not None:
        lam_dep_dt(dt)
        if 'om' not in arg('--dbg', '').split(','):
            k_ = c['nv']
            nh_ = nhip_bam(c['f0'], c['f0'] + c['n']) if k_ in ('s1', 's2') else (nhip_bam(c['f0'], c['f0'] + 14) if k_ == 's6' else ())
            om_may(r, dt, c['f0'], c['f0'] + c['n'] + 4, nh_)
""")

# --- #117 s2: cẳng tay tiền cảnh nhoè hơn (giấu cạnh đa giác), màn hình vẫn nét
thay("               net=((0, 0, 0), (0, 0, 0)), nhoe=10),", "               net=((0, 0, 0), (0, 0, 0)), nhoe=18),")

# --- #109 s1: máy nâng nhẹ để nắp và móc treo không chạm mép trên lúc ngẩng; #122: cúi lại 15 khung có giảm tốc
thay("may=[(0, ('H', 0.4, -2.1, 0.1), ('H', 0.0, 0.0, -0.2)), (1, ('H', 0.15, -1.6, 0.08), ('H', 0.0, 0.0, -0.22))],",
     "may=[(0, ('H', 0.4, -2.2, 0.16), ('H', 0.0, 0.0, -0.13)), (1, ('H', 0.15, -1.72, 0.14), ('H', 0.0, 0.0, -0.15))],")
thay("NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 40, dai=12, da=0.06, vuot=0.04)", "NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 39, dai=15, da=0.05, vuot=0.03)")

# --- #114 s6: một lần nhắm duy nhất k294–299, đổi nét (lo -> buồn) giữa lúc mắt nhắm; không còn khung mở mắt lẻ
thay("        NV.dat_bieu_cam(r, 'buon', f0 + 34, dau=False)\n",
     "        NV.dat_bieu_cam(r, 'buon', f0 + 34, dau=False)\n"
     "        r.chop = [c_ for c_ in r.chop if not (f0 + 24 <= c_[0] <= f0 + 44)] + [(f0 + 31, 6)]\n        r.ghi_mat()\n")

# --- mật độ phòng ngủ (s1, s1b, s6, s7): dây đèn nhỏ chùng ngang tường sau đầu giường + ảnh polaroid, laptop mở sáng mờ
# trên giường, sách trên tủ; #106 đồng hồ chạm mặt tủ; #124 ánh ấm nhỏ làm tâm cận đồng hồ. Đèn ở đây that=False (không bị
# hệ số den_that của cảnh nhân lên), cường độ đặt thẳng.
thay("def lam_dep_dt(dt):\n", '''def trang_tri_phong():
    B = loi.bm_mau(None)
    am = loi.sang('#FFC27A', 7.0, ten='bong-day-sau')
    day_toi = loi.vl('#0A0810', 0.5, ten='day-sau')
    pts = []
    for i in range(15):
        t = i / 14
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t)
        pts.append((x, 5.17, z))
        loi.cau(f'bong-day-sau{i}', 0.017, (x, 5.15, z - 0.02), am, seg=10)
    loi.duong_cong('day-den-sau', pts, 0.003, day_toi)
    for i, x in enumerate((-1.3, -0.62)):
        loi.den('POINT', (x, 5.0, 1.68), '#FFB870', 5.0, 0.15, bong=False, ten=f'day-sau-den{i}', that=False)
    trang = loi.vl('#EDE6DA', 0.7, ten='polaroid')
    for i, (t, c, g) in enumerate(((0.16, B['tim'], 6), (0.33, B['am'], -5), (0.67, B['lanh'], 4), (0.84, B['xanh_la'], -7))):
        x = -1.62 + 1.5 * t
        z = 1.86 - 0.26 * math.sin(math.pi * t) - 0.1
        loi.hop(f'polaroid{i}', (0.1, 0.006, 0.12), (x, 5.185, z), trang, bo=0.004, xoay=(0, math.radians(g), 0))
        loi.hop(f'polaroid-anh{i}', (0.08, 0.004, 0.08), (x, 5.18, z + 0.012), loi.vl(loi.tron(c, B['nen'], 0.25), 0.8), bo=0.002,
                xoay=(0, math.radians(g), 0))
    # laptop mở trên giường, màn hình quay về nhân vật, sáng mờ
    vo = loi.vl('#3A3646', 0.4, kim=0.5, ten='laptop-vo')
    loi.hop('laptop-de', (0.32, 0.22, 0.014), (-1.32, 3.55, 0.56), vo, bo=0.006, xoay=(0, 0, math.radians(-28)))
    nap = loi.hop('laptop-nap', (0.32, 0.012, 0.21), (-1.37, 3.46, 0.665), vo, bo=0.006, xoay=(math.radians(-14), 0, math.radians(-28)))
    loi.hop('laptop-man', (0.29, 0.004, 0.18), (-1.366, 3.468, 0.665), loi.sang('#7FA6FF', 1.6, ten='laptop-man'), bo=0.002,
            xoay=(math.radians(-14), 0, math.radians(-28)))
    loi.den('AREA', (-1.35, 3.5, 0.68), '#8FB0FF', 2.5, 0.25, nhin=(-1.1, 3.9, 0.7), bong=False, ten='laptop-den', that=False)
    # chồng sách + kính trên tủ đầu giường
    for i, (h_, c, g) in enumerate(((0.035, B['tim'], 0), (0.03, B['am'], 8), (0.028, B['lanh'], -5))):
        loi.hop(f'sach{i}', (0.16, 0.11, h_), (0.34, 4.55, 0.5 + 0.035 * i + h_ / 2), loi.vl(c, 0.7), bo=0.004, xoay=(0, 0, math.radians(g)))
    # #106: đồng hồ dựng lại bo tròn mượt (bản cũ bậc thang), đặt chạm mặt tủ (mặt tủ z 0,50); ly nước vào khung cận đồng hồ
    cu = bpy.data.objects.get('dong-ho')
    if cu is not None:
        m_ = cu.active_material
        bpy.data.objects.remove(cu)
        import bmesh as _bm
        me = bpy.data.meshes.new('dong-ho')
        bm = _bm.new()
        _bm.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(loi.vl(arg('--dh-mau'), 0.35, ten='dong-ho-vo') if arg('--dh-mau') else m_)
        o = bpy.data.objects.new('dong-ho', me)
        o.scale = (0.13, 0.065, 0.075)
        o.location = (0.06, 4.3, 0.5375)
        loi.link(o)
        bpy.context.view_layer.objects.active = o
        bv = o.modifiers.new('bo', 'BEVEL')
        bv.width, bv.segments, bv.use_clamp_overlap = 0.016, 5, True
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True) if False else None
        for poly in me.polygons:
            poly.use_smooth = True
    so_ = bpy.data.objects.get('dong-ho-so')
    if so_ is not None:
        so_.location.z = 0.5375
        so_.location.y = 4.3 - 0.0335
    ly = bpy.data.objects.get('ly-nuoc')
    if ly is not None:
        ly.location.x, ly.location.y = 0.25, 4.27
    loi.den('POINT', (0.08, 4.16, 0.6), '#FFB070', float(arg('--dh-am', 1.2, float)), 0.05, bong=False, ten='dong-ho-am', that=False)


def lam_dep_dt(dt):
''')
thay("    nhan_phat(c.get('phat', 1.0))\n    for o in bpy.data.objects:\n        if o.name.startswith('quat-'):",
     "    nhan_phat(c.get('phat', 1.0))\n    if c['gioi'] == 'phong_ngu_viet':\n        trang_tri_phong()\n    for o in bpy.data.objects:\n        if o.name.startswith('quat-'):")

# --- tổng đài (#115 chip ở lớp UI): #116 ngón ôm trước núm (tram10), rút tay 7 khung có giảm tốc; #103 nhân viên xem đồng hồ rồi quay sang
# cầu dao; #120 cú gạt có hậu quả thấy được: cả phòng sập tối trong 4 khung, chỉ còn đèn rọi núm đỏ
thay("from tram9 import TayCauDao, TrucDem", "from tram10 import TayCauDao, TrucDem")
thay("vao=4, ra_tu=17, n=c['n'])", "vao=4, ra_tu=14, n=c['n'])")
thay("cau_dao=(5, 14),", "cau_dao=(5, 12),")
thay("""        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT']
""", """        self.den = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and o.name != 'cd-nhan']
        self.phat = []
        for m in bpy.data.materials:
            p_ = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            if p_ is not None and p_.inputs['Emission Strength'].default_value > 0:
                self.phat.append((p_.inputs['Emission Strength'], p_.inputs['Emission Strength'].default_value))
""")
thay("""        k = 1.0 - 0.55 * max(0.0, min(1.0, (i - self.f1) / 6.0))
        for o, e in self.den:
            o.data.energy = e * k
""", """        u = max(0.0, min(1.0, (i - self.f1) / 4.0))
        k = 1.0 - 0.82 * u * u * (3 - 2 * u)
        for o, e in self.den:
            o.data.energy = e * k
        for inp, e in self.phat:
            inp.default_value = e * (1.0 - 0.85 * (1.0 - k) / 0.82)
""")

# --- #113 bảng giờ: giờ có AM, "LATE 15 MIN" thay "DELAYED 15M", "SOLD OUT" thay "DEPARTED" (2:47 sáng chưa chuyến nào đi)
thay("PHONG = dict(", """_TUYEN10 = (('BOSTON', '8:00 AM'), ('CHICAGO', '8:15 AM'), ('DENVER', '8:30 AM'), ('PHOENIX', '8:45 AM'), ('SEATTLE', '9:00 AM'),
            ('AUSTIN', '9:15 AM'), ('MIAMI', '9:30 AM'))
_TT10 = ('LATE 15 MIN', 'LATE 40 MIN', 'ON TIME', 'LATE 5 MIN', 'SOLD OUT', 'LATE 25 MIN', 'CANCELED')
BANG10 = dict(tu=[' NIGHT BUS TERMINAL'] + [f' {t:<8}{g:>7} {"ON TIME":<11} ' for t, g in _TUYEN10],
              sang=[' NIGHT BUS TERMINAL'] + [f' {t:<8}{g:>7} {s_:<11} ' for (t, g), s_ in zip(_TUYEN10, _TT10)])
PHONG = dict(""")
thay("bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8)", "bien_the=dict(khung_lat=8, do_tre=0.35, thoi_gian_lat=8, **(BANG10 if EN else {}))", het=True)

(HERE / 'cuon10.py').write_text(s, encoding='utf-8')
print('ok')

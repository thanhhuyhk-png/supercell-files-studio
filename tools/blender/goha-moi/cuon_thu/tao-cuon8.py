"""Tạo cuon8.py từ cuon7.py (một lần): python -I tao-cuon8.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon7.py').read_text(encoding='utf-8')


def thay(a, b, het=False):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:90]}')
    s = s.replace(a, b) if het else s.replace(a, b, 1)


# --- #85 người phụ có dáng và mặt: Song mới nằm trong song8.py
a = s.index('class Song:')
b = s.index('# ----------------------------------------------------------------------------- chạy')
s = s[:a] + 'from song8 import Song  # noqa: E402  (người phụ có dáng/mặt, phản ứng: ngáp, nhìn bảng, xem đồng hồ)\n\n\n' + s[b:]
thay("sys.path.insert(0, str(HERE.parent))", "sys.path.insert(0, str(HERE.parent))\nsys.path.insert(0, str(HERE))")

# --- tiếng Anh: --ngon-ngu en đổi chữ trong cảnh (the_gioi.loi.NGON_NGU), thư mục texture màn hình động và ảnh màn hình điện thoại
thay("TEXD = GOC / 'studio' / 'out' / 'goha-moi' / 'ui' / 'tex'",
     "EN = arg('--ngon-ngu', 'vi') == 'en'\nTEXD = GOC / 'studio' / 'out' / 'goha-moi' / ('cuon-thu' if EN else 'ui') / ('tex-en' if EN else 'tex')\nTEX_CHU = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu' / 'tex'")
thay("    kq = the_gioi.dung(c['gioi'], bien_the=c.get('bien_the'))",
     "    loi.NGON_NGU = 'en' if EN else 'vi'\n    kq = the_gioi.dung(c['gioi'], bien_the=c.get('bien_the'), tex={'led_tuyen': str(TEX_CHU / 'led-tuyen-en.png')} if EN else None)")
thay("    song = Song(kq,", """    if dt is not None and (EN or c.get('man_hinh')):
        doi_man_hinh('nho-en' if EN else c['man_hinh'], c.get('man_phat', 0.55))
    song = Song(kq,""")

thay("TEX_DT = TEXD / 'danh-sach-ham-doc'", "TEX_DT = TEXD / ('dt' if EN else 'danh-sach-ham-doc')")

# --- #93 s1: ngẩng 17 khung có lực đi trước, cúi lại 12 khung; chớp mắt dời khỏi đoạn ngẩng (lệch nhịp)
thay("""            NV.dat_tu_the(r, dict(NV.TU_THE_DIEN['ngoi-nhin-len'], dau=(-4, 4, 10)), f0 + 30, dai=8)
            NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 44, dai=8)""",
     """            NV.dat_tu_the(r, nhin_len(r, (-4, 4, 10)), f0 + 20, dai=17, da=0.10, vuot=0.05)
            NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 40, dai=12, da=0.06, vuot=0.04)
            r.chop = [c_ for c_ in r.chop if not (f0 + 16 <= c_[0] <= f0 + 44)] + [(f0 + 39, 3)]  # chớp sau khi đầu tới đỉnh
            r.ghi_mat()""")

# --- tay găng cầm máy (#81): tư thế IK cầm máy, ngẩng đầu giữ nguyên hai tay; máy bám tay phải
thay("import nhan_vat as NV  # noqa: E402  (goha-moi đứng trước goha3d trong sys.path)",
     """import nhan_vat as NV  # noqa: E402  (goha-moi đứng trước goha3d trong sys.path)
from nhan_vat import dien as NVD  # noqa: E402


def nhin_len(r, dau, than=(-3, 0, 0), vai=0.012):
    # tư thế ngồi cầm máy (IK, hai găng ôm máy) nhưng đầu ngẩng: tay giữ nguyên nên máy không trôi
    return dict(NVD.tu_the_cam_may(r, ngoi=True), dau=dau, than=than, vai=vai)""")
thay("    NV.dat_tu_the(r, 'ngoi-cam-dt', f0, dai=0)\n    NV.dat_bieu_cam", "    NV.dat_tu_the(r, 'ngoi-cam-may', f0, dai=0)\n    NV.dat_bieu_cam")
thay("NV.dat_tu_the(r, dict(NV.TU_THE_DIEN['ngoi-nhin-len'], dau=(-6, 0, 0)), f0 + 6, dai=18)", "NV.dat_tu_the(r, nhin_len(r, (-6, 0, 0)), f0 + 6, dai=18)")
thay("NV.dat_tu_the(r, 'ngoi-nhin-len', f0, dai=0)\n        NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 6, dai=16)", "NV.dat_tu_the(r, nhin_len(r, (-8, 6, 0)), f0, dai=0)\n        NV.dat_tu_the(r, 'ngoi-cam-may', f0 + 6, dai=16)")
thay("tex=TEX_DT, nhin=None, manh_den=36.0)", "tex=TEX_DT, manh_den=MANH_DT * (0.2 if k == 's2' else 1.0), khung_bam=f0)", het=True)
thay("                    nd.inputs['Emission Strength'].default_value = phat",
     "                    nd.inputs['Emission Strength'].default_value = phat\n                    nd.inputs['Roughness'].default_value = 1.0\n                    nd.inputs['Specular IOR Level'].default_value = 0.0")
thay("def tao_nv(c):", "S2_FIN = float(arg('--s2-fin', 0.065, float))\nS2_CONG = float(arg('--s2-cong', 0.2, float))\nS2_P0 = tuple(float(x) for x in arg('--s2-p0', '0.60,0.34,0.14').split(','))\nMANH_DT = float(arg('--manh-dt', 24.0, float))\nMAT_PHU = float(arg('--mat-phu', 22.0, float))\nVIEN6 = float(arg('--vien6', 10.0, float))\n\n\ndef tao_nv(c):")

# --- #97 s6: đèn phụ mềm cho mặt, giữ ánh đầu giảm dần
thay("""    if c.get('mo'):
        lam_mo_den(r, f0, n, *c['mo'])
    return r


def bo_dien_thoai_phong""",
     """    if k == 's6':  # #97 đèn phụ mềm cho mặt, giữ ánh đầu giảm dần
        hd = r.x['dau_bc'].matrix_world.translation + Vector((0, 0, 0.29))
        AS.den(bpy.context.scene, 'mat-phu', 'AREA', tuple(hd + Vector((-0.9, -1.5, 0.55))), '#FFD9BC', MAT_PHU, size=0.9, nhin=tuple(hd), bong=False, vol=0.0)
        AS.den(bpy.context.scene, 'vien-cua-so6', 'AREA', (-1.7, 4.5, 1.3), '#7FA6FF', VIEN6, size=0.9, nhin=tuple(hd), bong=False, vol=0.0)
    if c.get('mo'):
        lam_mo_den(r, f0, n, *c['mo'])
    return r


def bo_dien_thoai_phong""")

# --- s2 (#94): góc qua vai phải, máy đẩy vào màn hình; máy đứng yên trong tay, không xoay, không xuyên ngực
a = s.index("def dat_may_pov(cam, dt, c):")
b = s.index("def chan_doan(")
s = s[:a] + '''def dat_may_pov(cam, dt, c):
    # góc qua vai phải nhân vật (thấy hai găng ôm máy) đẩy vào màn hình tới khi màn hình lấp đầy khung; máy đứng yên trong tay
    from mathutils import Matrix
    sc = bpy.context.scene
    n = c['n']
    luu = []
    for i in range(n):
        sc.frame_set(c['f0'] + i)
        bpy.context.view_layer.update()
        mw = dt.matrix_world
        luu.append((mw.translation.copy(), mw.to_quaternion()))
    # làm mượt vị trí/hướng máy theo cửa sổ 11 khung: ngón cái bấm làm máy rung nhẹ, máy quay không bám theo từng cú rung
    def lam_muot(i, w=5):
        ks = range(max(0, i - w), min(n, i + w + 1))
        Pm = sum((luu[j][0] for j in ks), Vector()) / len(ks)
        from mathutils import Quaternion
        q0 = luu[i][1]
        qs = [luu[j][1] if luu[j][1].dot(q0) >= 0 else -luu[j][1] for j in ks]
        qm = Quaternion((sum(x.w for x in qs), sum(x.x for x in qs), sum(x.y for x in qs), sum(x.z for x in qs))).normalized()
        return Pm, qm
    truoc = None
    for i in range(n):
        k = c['f0'] + i
        P, q = lam_muot(i)
        nor = (q @ Vector((0, -1, 0))).normalized()
        len_ = (q @ Vector((0, 0, 1))).normalized()
        t = ease(i / max(1, n - 1), 'in')
        al = S2_P0[0] + (S2_FIN - S2_P0[0]) * t  # khoảng cách theo pháp tuyến màn hình
        gi = max(0.0, min(1.0, (al - S2_FIN) / (S2_CONG - S2_FIN)))  # tới gần màn hình thì về trục (đi vòng qua đầu nhân vật)
        cam.location = P + nor * al + Vector((-1, 0, 0)) * S2_P0[1] * gi + Vector((0, 0, 1)) * S2_P0[2] * gi
        fw = (P - cam.location).normalized()
        up = Vector((0, 0, 1)).lerp(len_, ease(t * 1.4, 'smooth')).normalized()
        z = -fw
        x = up.cross(z).normalized()
        y = z.cross(x)
        M = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
        cam.rotation_euler = M.to_euler('XYZ', truoc) if truoc is not None else M.to_euler()
        truoc = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=k)
        cam.keyframe_insert('rotation_euler', frame=k)
        cam.data.dof.focus_distance = (cam.location - P).length
        cam.data.dof.keyframe_insert('focus_distance', frame=k)


''' + s[b:]

(HERE / 'cuon8.py').write_text(s, encoding='utf-8')
print('ok')

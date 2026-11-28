"""Tạo cuon7.py từ cuon6.py (một lần): python -I tao-cuon7.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon6.py').read_text(encoding='utf-8')


def thay(a, b):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:90]}')
    s = s.replace(a, b, 1)


# --- #81 điện thoại: màn hình luôn hướng về mặt nhân vật (không pha về máy)
thay("tex=TEX_DT, nhin=None if c.get('dt_pov') else tuple(cam.location), manh_den=36.0)", "tex=TEX_DT, nhin=None, manh_den=36.0)")
thay("dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, nhin=tuple(cam.location), manh_den=36.0)", "dt = NV.gan_dien_thoai(r, f0, f0 + n + 4, tex=TEX_DT, nhin=None, manh_den=36.0)")

# s2: điện thoại ban đầu hướng về mặt (liền với s1); tay nghiêng dần màn hình ra phía máy trong 14 khung khi máy đẩy vào
a = s.index("        t = ease(i / max(1, n - 1), 'in')\n        P = dt.location.copy()")
b = s.index("        cam.rotation_euler = (P - cam.location)")
s = s[:a] + """        t = ease(i / max(1, n - 1), 'in')
        P = mw.translation.copy()
        p0 = P + Vector((0.12, -0.55, 0.2))
        p1 = P + Vector((0, -1, 0.15)).normalized() * 0.034
        cam.location = p0.lerp(p1, t)
        d = (cam.location - P).length
        w = ease(i / 14.0, 'smooth')
        hu = nor.lerp((cam.location - P).normalized(), w).normalized()
        dt.rotation_quaternion = (-hu).to_track_quat('Y', 'Z')
        dt.keyframe_insert('rotation_quaternion', frame=k)
""" + s[b:]

# --- #83, #84: s6 mở bằng nét sợ (nối từ s5), đầu ngẩng chậm 18 khung, đổi sang buồn bằng chớp mắt; s7 tiếp nét buồn
thay("    NV.dat_bieu_cam(r, 'so' if k == 's7' else 'binh-thuong', f0, chop=False)",
     "    NV.dat_bieu_cam(r, {'s6': 'so', 's7': 'buon'}.get(k, 'binh-thuong'), f0, chop=False)")
thay("""        NV.bam_dien_thoai(r, f0, f0 + 18, seed=3)
        NV.dat_tu_the(r, dict(NV.TU_THE_DIEN['ngoi-nhin-len'], dau=(-6, 0, 0)), f0 + 14, dai=8)
        NV.dat_bieu_cam(r, 'so', f0 + 22)
        NV.tho_dai(r, f0 + 36, toc=0.62)""",
     """        NV.bam_dien_thoai(r, f0, f0 + 14, seed=3)
        NV.dat_tu_the(r, dict(NV.TU_THE_DIEN['ngoi-nhin-len'], dau=(-6, 0, 0)), f0 + 6, dai=18)
        NV.dat_bieu_cam(r, 'buon', f0 + 34, dau=False)
        NV.tho_dai(r, f0 + 42, toc=0.62)""")
thay("        NV.dat_bieu_cam(r, 'buon', f0 + 8)\n        NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 6, dai=16)", "        NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 6, dai=16)")
thay("    if c.get('mo'):\n        lam_mo_den(r, f0, n, *c['mo'])\n    return r\n\n\ndef bo_dien_thoai_phong",
     """    if k == 's7':  # #92 viền lạnh từ cửa sổ cho thân và tay đỡ chìm
        AS.den(bpy.context.scene, 'vien-cua-so', 'AREA', (-1.7, 4.5, 1.3), '#7FA6FF', 22.0, size=0.7, nhin=(-0.85, 4.0, 0.9), bong=False, vol=0.0)
    if k == 's6':  # #90 hạ dải đèn tím xuống sau vai, không cắt ngang má
        for o in bpy.data.objects:
            if o.name.startswith('led-tim') and o.type == 'MESH':
                o.location.z -= 0.45
    if c.get('mo'):
        lam_mo_den(r, f0, n, *c['mo'])
    return r


def bo_dien_thoai_phong""")
thay("mo=(0.5, 0.34),", "mo=(0.5, 0.42),")

# --- #86 cầu dao: tối hơn, chiếu riêng quả đỏ
thay("ease='lin', net=((3.5, 2.0, 1.2), (3.5, 2.0, 1.2)), phat=0.6, den_that=0.5, co=1.6, muc=-0.3),",
     "ease='lin', net=((3.5, 2.0, 1.2), (3.5, 2.0, 1.2)), phat=0.5, den_that=0.3, co=1.6, muc=-1.0, den_nhan=True),")
thay("    cd = CauDao(", """    if c.get('den_nhan'):
        AS.den(sc, 'cd-nhan', 'SPOT', (3.0, 0.2, 2.4), '#FFB070', 900.0, size=0.08, nhin=(3.5, 1.85, 1.25), spot=24, blend=0.6, bong=True, vol=0.0)
    cd = CauDao(""")
(HERE / 'cuon7.py').write_text(s, encoding='utf-8')
print('ok')

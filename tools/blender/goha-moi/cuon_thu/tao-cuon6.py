"""Tạo cuon6.py từ cuon5.py (một lần): python -I tao-cuon6.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon5.py').read_text(encoding='utf-8')


def thay(a, b):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:80]}')
    s = s.replace(a, b, 1)


HELP = '''def chan_doan(r, f0, n):
    """In bước nhảy lớn nhất giữa hai khung liền của các điểm chính của rig (bắt nhảy tư thế 1 khung)."""
    sc = bpy.context.scene
    ten = ('tay_T', 'tay_P', 'dau_bc', 'khuyu_T', 'khuyu_P', 'vai_T', 'vai_P')
    truoc = None
    kq = []
    for f in range(f0, f0 + n):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        cur = {k: r.x[k].matrix_world.translation.copy() for k in ten}
        if truoc:
            kq.append((max((cur[k] - truoc[k]).length for k in ten), f))
        truoc = cur
    kq.sort(reverse=True)
    print('NHAY-TU-THE', [(round(a, 4), f) for a, f in kq[:6]], flush=True)


def lam_mo_den(r, f0, n, k0, k1):
    """Ánh đầu đèn lồng mờ dần từ k0 tới k1 (nhân hệ số tuyến tính theo khung) qua mọi khung của cảnh: đọc giá trị đã khoá rồi khoá lại
    từng khung nên mượt, không xung."""
    sc = bpy.context.scene
    nut = []
    for m in r.mat_mat:
        N = m.node_tree.nodes
        if 'den' in N:
            nut.append(N['den'].outputs[0])
    dl = r.den.data if r.den is not None else None
    luu = []
    for i in range(n):
        sc.frame_set(f0 + i)
        luu.append(([s_.default_value for s_ in nut], dl.energy if dl else 0.0))
    for i in range(n):
        h = k0 + (k1 - k0) * i / max(1, n - 1)
        vs, e = luu[i]
        for s_, v in zip(nut, vs):
            s_.default_value = v * h
            s_.keyframe_insert('default_value', frame=f0 + i)
        if dl:
            dl.energy = e * h
            dl.keyframe_insert('energy', frame=f0 + i)
    sc.frame_set(f0)


def main():
    for o in list(bpy.data.objects):'''
thay("def main():\n    for o in list(bpy.data.objects):", HELP)

# s3b: máy lùi, biên độ cầu dao nhỏ để tay gạt luôn trong khung
thay("""    's3b': dict(gioi='tram_nao', preset='phong-lon-suong', n=22, f0=40, tieu_cu=50, cau_dao=(5, 14),
                may=[(0, (2.5, 0.3, 1.25), (3.45, 2.05, 1.25)), (1, (2.85, 0.9, 1.25), (3.45, 2.05, 1.25))],""",
     """    's3b': dict(gioi='tram_nao', preset='phong-lon-suong', n=22, f0=40, tieu_cu=40, cau_dao=(5, 14),
                may=[(0, (2.2, -0.5, 1.3), (3.5, 2.0, 1.05)), (1, (2.45, -0.2, 1.3), (3.5, 2.0, 1.05))],""")
thay("math.radians(38 * t)", "math.radians(24 * t)")

# bến xe: người đi ngang không che Đèn Lồng; Đèn Lồng quay mặt về máy; ánh đầu mờ dần
thay("song=True, nhoe=16, song_ymin=-0.8,\n               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(0, -14), so=0, quay=(0, 40))),",
     "song=True, nhoe=16, song_ymin=0.9,\n               nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(0, -14), so=17, quay_nguoi=(6, 22, -25), mo=(0.82, 0.66))),")
thay("nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(8, -14), so=22)),", "nv_dam=dict(vt=(0.35, 0.5), xoay=155, cao=(8, -14), so=22, mo=(1.0, 0.82))),")
thay("    if d.get('quay'):\n        NV.quay_dau(r, f0 + d['quay'][0] + 10, ngang=d['quay'][1], cui=-4)\n    return r",
     """    if d.get('quay_nguoi'):  # quay cả người từ hướng bảng sang hướng máy
        a, b, goc_dich = d['quay_nguoi']
        g = r.x['goc']
        for f, deg in ((f0, d['xoay']), (f0 + a, d['xoay']), (f0 + b, goc_dich)):
            g.rotation_euler[2] = math.radians(deg)
            g.keyframe_insert('rotation_euler', index=2, frame=f)
    if d.get('mo'):
        lam_mo_den(r, f0, n, *d['mo'])
    return r""")

# phòng ngủ: s7 tư thế liền mạch; ánh đầu mờ dần
thay("""        NV.dat_tu_the(r, 'ngoi-nhin-len', f0, dai=0)
        NV.tho_dai(r, f0 + 2, toc=0.62)
        NV.dat_bieu_cam(r, 'buon', f0 + 10)
        NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 12, dai=14)  # buồn, cúi lại nhìn điện thoại (giữ máy trong tay)""",
     """        NV.dat_tu_the(r, 'ngoi-nhin-len', f0, dai=0)
        NV.dat_bieu_cam(r, 'buon', f0 + 8)
        NV.dat_tu_the(r, 'ngoi-cam-dt', f0 + 6, dai=16)  # buồn, cúi lại nhìn điện thoại (giữ máy trong tay)
        NV.tho_dai(r, f0 + 26, toc=0.62)  # thở dài sau khi đã cúi xong, không chồng lên chuyển tư thế""")
thay("    bpy.context.scene.frame_set(f0)\n    bpy.context.view_layer.update()\n    return r\n\n\n",
     "    bpy.context.scene.frame_set(f0)\n    bpy.context.view_layer.update()\n    if c.get('mo'):\n        lam_mo_den(r, f0, n, *c['mo'])\n    return r\n\n\n")
thay("ease='out', nv='s6', den_ngu_tat=True,", "ease='out', nv='s6', den_ngu_tat=True, mo=(0.66, 0.5),")
thay("ease='lin', nv='s7', den_ngu_tat=True,", "ease='lin', nv='s7', den_ngu_tat=True, mo=(0.5, 0.34),")
thay("    sc.frame_start, sc.frame_end = c['f0'], c['f0'] + c['n'] - 1",
     "    if '--dbg' in argv and r:\n        chan_doan(r, c['f0'], c['n'])\n    sc.frame_start, sc.frame_end = c['f0'], c['f0'] + c['n'] - 1")
(HERE / 'cuon6.py').write_text(s, encoding='utf-8')

# bản v5 có thêm chẩn đoán, để xác nhận lỗi nhảy ở khung 330
d = (HERE / 'cuon5.py').read_text(encoding='utf-8')
i, j = HELP.index('def chan_doan'), HELP.index('def lam_mo_den')
d = d.replace('def main():', HELP[i:j] + 'def main():', 1)
d = d.replace("    sc.frame_start, sc.frame_end = c['f0'], c['f0'] + c['n'] - 1",
              "    if '--dbg' in argv and r:\n        chan_doan(r, c['f0'], c['n'])\n    sc.frame_start, sc.frame_end = c['f0'], c['f0'] + c['n'] - 1", 1)
(HERE / 'cuon5_dbg.py').write_text(d, encoding='utf-8')
print('ok')

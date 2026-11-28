"""Tạo cuon9.py từ cuon8.py (một lần): python -I tao-cuon9.py  (bản Final demo, sửa theo QC vòng 12)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE / 'cuon8.py').read_text(encoding='utf-8')


def thay(a, b, het=False):
    global s
    if a not in s:
        raise SystemExit(f'không thấy đoạn: {a[:100]}')
    s = s.replace(a, b) if het else s.replace(a, b, 1)


# --- #100 sáng lên xuống từng khung: quạt trần quay 19 độ mỗi khung (vượt tốc độ lấy mẫu) làm bóng cánh quạt chớp trên cả phòng
thay("    nhan_phat(c.get('phat', 1.0))\n",
     "    nhan_phat(c.get('phat', 1.0))\n    for o in bpy.data.objects:\n        if o.name.startswith('quat-'):\n            o.visible_shadow = False  # #100: cánh quạt không đổ bóng (bóng chớp theo từng khung)\n")

thay("    nhan_phat(c.get('phat', 1.0))\n", "    DBG = arg('--dbg', '').split(',')\n    if 'quat' in DBG:\n        for o in bpy.data.objects:\n            if o.name.startswith('quat-'):\n                o.hide_render = True\n    nhan_phat(c.get('phat', 1.0))\n")
thay("        AS.dat_khung_hat(sc, k)\n", "        if 'hat' not in arg('--dbg', '').split(','):\n            AS.dat_khung_hat(sc, k)\n")

# --- #100 (nguồn thật): hạt phim 4D white-noise của hậu kỳ có TRUNG BÌNH lệch theo từng khung (+-2 % toàn khung, cả khi 24 hay 200 mẫu).
# Tắt hạt trong render (hệ số 0), ghép thêm hạt trung bình 0 ở khâu ghép (ghep_cuon9.py)
thay("    cam.data.dof.use_dof = True\n", """    cam.data.dof.use_dof = True
    ng = sc.compositing_node_group
    if ng is not None and ng.nodes.get('hat-w') is not None:
        w = ng.nodes['hat-w']
        for l1 in ng.links:
            if l1.from_node == w:
                sub = l1.to_node
                for l2 in ng.links:
                    if l2.from_node == sub and l2.to_node.bl_idname == 'ShaderNodeMath':
                        l2.to_node.inputs[1].default_value = 0.0
                        print('HAT-TAT', flush=True)
""")

# --- #101 s5: nét sợ ngay từ khung đầu, không còn lóe nét cười trước khi quay đầu về máy
thay("    NV.dat_bieu_cam(r, 'binh-thuong', f0, chop=False)\n    NV.tho(r, f0, f0 + n + 4, chu_ky=3.4)",
     "    NV.dat_bieu_cam(r, 'so' if d.get('so_dau') else 'binh-thuong', f0, chop=False)\n    NV.tho(r, f0, f0 + n + 4, chu_ky=3.4)")
thay("cao=(0, -14), so=17, quay_nguoi", "cao=(0, -14), so_dau=True, quay_nguoi")

# --- #108 s7: đèn ngủ giữ sáng như s1 (không tắt vô cớ)
thay("ease='lin', nv='s7', den_ngu_tat=True,", "ease='lin', nv='s7',")

# --- #99 s2: điện thoại chiếm khoảng 35 % khung ngay từ đầu cảnh, thân/cổ chỉ ở một mép
thay("arg('--s2-p0', '0.60,0.34,0.14')", "arg('--s2-p0', '0.62,0.34,0.20')")
thay("arg('--s2-fin', 0.065, float)", "arg('--s2-fin', 0.12, float)")
thay("arg('--s2-cong', 0.2, float)", "arg('--s2-cong', 0.34, float)")
thay("'s2': dict(PHONG, n=30, f0=1, tieu_cu=32,", "'s2': dict(PHONG, n=30, f0=1, tieu_cu=70,")

# --- #110 điện thoại: viền bắt sáng + cụm camera mặt sau; găng ôm sát mép máy hơn
thay("from nhan_vat import dien as NVD  # noqa: E402\n", """from nhan_vat import dien as NVD  # noqa: E402
NVD.DT_NUA_RONG = 0.051  # hai lòng găng ôm sát mép máy hơn (mặc định 0,058)


def lam_dep_dt(dt):
    # lưng máy: màu hơi sáng hơn, bóng hơn, viền Fresnel xanh nhạt bắt sáng; cụm camera nhô ra ở lưng (lưng máy là +Y cục bộ)
    for m in bpy.data.materials:
        if m.name.startswith('dt-vo') and m.use_nodes:
            nt = m.node_tree
            p = nt.nodes.get('Principled BSDF')
            if p is None:
                continue
            p.inputs['Base Color'].default_value = (0.045, 0.04, 0.07, 1.0)
            p.inputs['Roughness'].default_value = 0.28
            lw = nt.nodes.new('ShaderNodeLayerWeight')
            lw.inputs['Blend'].default_value = 0.3
            mu = nt.nodes.new('ShaderNodeMath')
            mu.operation = 'MULTIPLY'
            mu.inputs[1].default_value = 1.6
            nt.links.new(lw.outputs['Fresnel'], mu.inputs[0])
            nt.links.new(mu.outputs[0], p.inputs['Emission Strength'])
            p.inputs['Emission Color'].default_value = (0.45, 0.58, 1.0, 1.0)
    import bmesh as _bm
    ma = bpy.data.materials.new('dt-cam')
    ma.use_nodes = True
    ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.03, 1)
    ma.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.15
    ma2 = bpy.data.materials.new('dt-cam-vien')
    ma2.use_nodes = True
    ma2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.2, 0.2, 0.26, 1)
    ma2.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    ma2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
    for ten, vt, r, mat in (('dt-cum-cam', (-0.018, 0.0078, 0.052), 0.021, ma2), ('dt-kinh-1', (-0.018, 0.0098, 0.058), 0.0075, ma), ('dt-kinh-2', (-0.018, 0.0098, 0.043), 0.0075, ma)):
        bm = _bm.new()
        _bm.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=0.003)
        me = bpy.data.meshes.new(ten)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.materials.append(mat)
        o = bpy.data.objects.new(ten, me)
        o.parent = dt
        o.location = vt
        o.rotation_euler = (1.5708, 0, 0)
        loi.link(o)

""")
thay("    song = Song(kq,", "    if dt is not None:\n        lam_dep_dt(dt)\n    song = Song(kq,")

# --- #103 tổng đài có người: bàn tay găng gạt cầu dao (cần chỉ chạy khi có tay), nhân viên trực đêm ở s3a
thay("from song8 import Song  # noqa: E402", "from song8 import Song  # noqa: E402\nfrom tram9 import TayCauDao, TrucDem  # noqa: E402")
thay("    H = tuple(r.x['dau_bc']", """    mano = None
    truc = None
    if cd:
        mano = TayCauDao(next(o for o in bpy.data.objects if o.name.startswith('tay-cam-nut')), c['f0'], vao=4, ra_tu=17, n=c['n'])
    elif c['gioi'] == 'tram_nao':
        truc = TrucDem()
    H = tuple(r.x['dau_bc']""")
thay("        if cd:\n            cd.dat(k)\n", "        if cd:\n            cd.dat(k)\n            mano.dat(i)\n        if truc:\n            truc.dat(k)\n")
(HERE / 'cuon9.py').write_text(s, encoding='utf-8')
print('ok')

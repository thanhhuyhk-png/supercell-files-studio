"""Đèn trong đầu Lantern kiểu "cột dầu": ánh trong thân đèn lồng là một cột sáng có mực, rút theo nấc.

Chỉnh vật liệu đầu của rig LÚC CHẠY (không sửa nhan_vat/): chèn mặt nạ theo độ cao toạ độ đối tượng của quả đầu vào mọi
nhánh dùng nút Value 'den' (ánh lụa + lõi). Dưới mực: sáng đủ; trên mực: còn chút ánh dư; ngay mực có một vạch sáng
(mặt dầu) để mắt đọc được mực ở mọi cỡ cảnh. Đèn điểm trong đầu hạ xuống giữa cột sáng và yếu theo phần còn sáng.

    dat_muc(rig, 'nua', khung)   # nấc: day | ba_tu | nua | mot_ba | dom | xam
"""
import bpy

# toạ độ đối tượng của quả đầu đèn lồng: z từ −0,28 (đáy, sát cổ) tới +0,28 (nắp)
Z_DAY, Z_NAP = -0.28, 0.28
# nấc: (mực z, độ mềm mép, hệ số 'den' dưới mực, ánh dư trên mực, sáng dải mặt dầu, phần cột (0..1) cho đèn điểm, màu lõi,
#       độ tối màu lụa trên mực, ánh giữ cho vùng nét mặt).
# Mép mực mềm ±0,035 (chuyển dần ~12 % chiều cao quả đầu) để không thành vạch cắt ngang mặt như mặt nạ; vùng nét mặt luôn còn
# ánh dư nên mắt, miệng (mực in tối trên lụa sáng) đọc được cả khi mực thấp.
NAC = {
    'day': (0.40, 0.03, 1.25, 1.0, 0.0, 1.0, None, 1.0, 0.0),
    'ba_tu': (0.14, 0.035, 1.4, 0.05, 0.35, 0.75, None, 0.35, 0.36),
    'nua': (0.0, 0.035, 1.4, 0.05, 0.35, 0.5, None, 0.35, 0.36),
    'mot_ba': (-0.093, 0.035, 1.45, 0.045, 0.35, 0.33, None, 0.33, 0.34),
    'dom': (-0.2, 0.03, 2.4, 0.035, 0.6, 0.15, None, 0.3, 0.3),
    'xam': (-0.40, 0.02, 1.0, 0.12, 0.0, 0.05, '#8E9098', 0.75, 0.3),
}


def _rgb(h):
    h = h.lstrip('#')

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def _mth(N, L, op, a, b=None):
    nd = N.new('ShaderNodeMath')
    nd.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            nd.inputs[i].default_value = v
        else:
            L.new(v, nd.inputs[i])
    return nd


def _mat_na(m):
    """Chèn (một lần) nhánh mặt nạ cột dầu vào vật liệu mặt đèn lồng. Trả về dict các nút tham số."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    if 'muc-z' in N:
        return {k: N[k] for k in ('muc-z', 'muc-mem', 'muc-du', 'muc-vach', 'muc-toi', 'muc-mat')}
    den = N['den']
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])
    z = sp.outputs['Z']
    tham = {}
    for ten, v in (('muc-z', 0.0), ('muc-mem', 0.012), ('muc-du', 0.06), ('muc-vach', 0.9), ('muc-toi', 0.35), ('muc-mat', 0.4)):
        nd = N.new('ShaderNodeValue')
        nd.name = ten
        nd.outputs[0].default_value = v
        tham[ten] = nd
    # dưới mực = 1, trên mực = ánh dư; chuyển trơn trong ±mềm quanh mực
    a = _mth(N, L, 'SUBTRACT', tham['muc-z'].outputs[0], tham['muc-mem'].outputs[0])
    b = _mth(N, L, 'ADD', tham['muc-z'].outputs[0], tham['muc-mem'].outputs[0])
    mr = N.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    L.new(z, mr.inputs['Value'])
    L.new(a.outputs[0], mr.inputs['From Min'])
    L.new(b.outputs[0], mr.inputs['From Max'])
    mr.inputs['To Min'].default_value = 1.0
    L.new(tham['muc-du'].outputs[0], mr.inputs['To Max'])
    # vạch mặt dầu: dải sáng mảnh ngay mực (rộng ~2 mềm)
    d = _mth(N, L, 'ABSOLUTE', _mth(N, L, 'SUBTRACT', z, tham['muc-z'].outputs[0]).outputs[0])
    vr = N.new('ShaderNodeMapRange')
    vr.interpolation_type = 'SMOOTHSTEP'
    L.new(d.outputs[0], vr.inputs['Value'])
    vr.inputs['From Min'].default_value = 0.0
    L.new(_mth(N, L, 'MULTIPLY', tham['muc-mem'].outputs[0], 2.2).outputs[0], vr.inputs['From Max'])
    vr.inputs['To Min'].default_value = 1.0
    vr.inputs['To Max'].default_value = 0.0
    vach = _mth(N, L, 'MULTIPLY', vr.outputs[0], tham['muc-vach'].outputs[0])
    he_so0 = _mth(N, L, 'ADD', mr.outputs[0], vach.outputs[0])
    # vùng nét mặt (phía trước, quanh mắt–miệng): giữ ánh tối thiểu 'muc-mat' và giữ màu lụa
    def vung(gia_tri, a0, a1):
        m_ = N.new('ShaderNodeMapRange')
        m_.interpolation_type = 'SMOOTHSTEP'
        L.new(gia_tri, m_.inputs['Value'])
        m_.inputs['From Min'].default_value, m_.inputs['From Max'].default_value = a0, a1
        m_.inputs['To Min'].default_value, m_.inputs['To Max'].default_value = 1.0, 0.0
        return m_.outputs[0]
    fx = vung(_mth(N, L, 'ABSOLUTE', sp.outputs['X']).outputs[0], 0.03, 0.17)
    fz = vung(_mth(N, L, 'ABSOLUTE', _mth(N, L, 'ADD', z, 0.02).outputs[0]).outputs[0], 0.03, 0.16)
    fy = vung(sp.outputs['Y'], -0.06, 0.02)
    fm = _mth(N, L, 'MULTIPLY', _mth(N, L, 'MULTIPLY', fx, fz).outputs[0], fy)
    he_so = _mth(N, L, 'MAXIMUM', he_so0.outputs[0], _mth(N, L, 'MULTIPLY', fm.outputs[0], tham['muc-mat'].outputs[0]).outputs[0])
    # màu lụa (nhánh 'Mau' vào nhóm cel) sậm đi phía trên mực
    mt = N.new('ShaderNodeMapRange')
    mt.interpolation_type = 'SMOOTHSTEP'
    L.new(z, mt.inputs['Value'])
    L.new(a.outputs[0], mt.inputs['From Min'])
    L.new(b.outputs[0], mt.inputs['From Max'])
    mt.inputs['To Min'].default_value = 1.0
    L.new(tham['muc-toi'].outputs[0], mt.inputs['To Max'])
    cel = next(n for n in N if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('nv-cel'))
    vao = cel.inputs['Mau']
    if vao.links:
        nguon = vao.links[0].from_socket
        sm = N.new('ShaderNodeVectorMath')
        sm.operation = 'SCALE'
        L.new(nguon, sm.inputs[0])
        L.new(_mth(N, L, 'MAXIMUM', mt.outputs[0], _mth(N, L, 'MULTIPLY', fm.outputs[0], 0.8).outputs[0]).outputs[0],
              sm.inputs['Scale'])
        L.new(sm.outputs[0], vao)
    den_moi = _mth(N, L, 'MULTIPLY', den.outputs[0], he_so.outputs[0])
    for lk in [lk for lk in L if lk.from_node == den]:
        if lk.to_node == den_moi:
            continue
        dich = lk.to_socket
        L.remove(lk)
        L.new(den_moi.outputs[0], dich)
    return tham


def dat_muc(rig, nac, khung):
    """Đặt nấc mực cho rig đèn lồng ở `khung` (khoá đúng khung đó nên ghi đè biểu cảm đã khoá đèn). Mọi tham số đều đặt
    keyframe: gọi ở nhiều khung với nấc khác nhau thì mực rút/bùng mượt giữa các khung (nội suy của Blender)."""
    z, mem, k, du, vach, phan, mau, toi, mat = NAC[nac]
    for m in rig.mat_mat:
        N = m.node_tree.nodes
        if 'den' not in N:
            continue
        t = _mat_na(m)
        for ten, v in (('muc-z', z), ('muc-mem', mem), ('muc-du', du), ('muc-vach', vach), ('muc-toi', toi), ('muc-mat', mat)):
            t[ten].outputs[0].default_value = v
            t[ten].outputs[0].keyframe_insert('default_value', frame=khung)  # gọi nhiều khung = mực chạy theo thời gian
        s = N['den'].outputs[0]
        s.default_value = k if not mau else 1.0  # lõi xám: 'den' = 1, toàn thân chỉ còn ánh dư xám (muc-du) + lụa sậm
        s.keyframe_insert('default_value', frame=khung)
        if mau:  # lõi xám: ánh còn lại xám lạnh, không còn màu lụa
            N['tint'].outputs[0].default_value = _rgb(mau)
            N['tint'].outputs[0].keyframe_insert('default_value', frame=khung)
            N['tron'].outputs[0].default_value = 1.0
            N['tron'].outputs[0].keyframe_insert('default_value', frame=khung)
        else:
            N['tron'].outputs[0].default_value = 0.0
            N['tron'].outputs[0].keyframe_insert('default_value', frame=khung)
    if rig.den is not None:
        o = rig.den
        z_tam = (Z_DAY + min(z, Z_NAP)) / 2  # giữa phần cột còn sáng
        zc = 0.25 * 1.14  # tâm quả đầu trong hệ 'dau_bc' (hinh._den_long)
        o.location.z = zc + z_tam
        o.keyframe_insert('location', index=2, frame=khung)
        d = o.data
        d.energy = rig.den_manh * (0.15 + 0.85 * phan) * (0.25 if mau else 1.0)
        d.keyframe_insert('energy', frame=khung)
        d.color = _rgb(mau)[:3] if mau else (1.0, 0.62, 0.3)
        d.keyframe_insert('color', frame=khung)
    bpy.context.view_layer.update()

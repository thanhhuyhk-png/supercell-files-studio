"""Hậu kỳ trong Blender (Eevee, Blender 5.x): quầng sáng bằng compositor Glare, chỉnh màu, vignette, hạt phim,
quang sai nhẹ, và phần "view": view transform + đường cong.

Eevee (Next) không còn bloom lúc render, nên quầng sáng nằm ở compositor. Thứ tự đồ thị:
  Render → Bloom (Glare) → [Streaks] → Lift/Gamma/Gain + bão hoà → quang sai → vignette → hạt phim → xuất.
Sau đó Blender áp view transform + đường cong (`ap_view`).

Tham số hậu kỳ (dict, mọi khoá đều tuỳ chọn):
  bloom    = dict(nguong, manh, co, mem)          # nguong: ngưỡng độ sáng tuyến tính; manh 0..1; co 0..1; mem 0..1
  tia      = dict(nguong, manh, so_tia, goc, mo)  # glare streaks (đèn sân khấu); None = tắt
  lift, gamma, gain = (r,g,b)                      # quanh (1,1,1). CẨN THẬN lift: lift > 1 nâng đen lên (xám sương); tô bóng
                                                   # bằng gamma (vd (0.99,1,1.03)), chỉ dùng lift trong ±0,005
  bao_hoa  = 1.0                                   # 1 = giữ nguyên
  quang_sai = 0.0                                  # quang sai xuyên tâm (0 ở giữa, tăng ra mép): 0,006 ≈ 0,8 px, 0,012 ≈ 2 px ở mép khung FHD (đo)
  tach_kenh_px = 0.0                               # tách đỏ/xanh dương đều khắp khung ±px (1–1,5 là mép tách xanh/vàng 1–2 px quanh cả chủ thể ở giữa)
  khu_nhieu = False                                # Denoise (OIDN) trong compositor, thêm ~0,3–0,6 s/khung; thường 32–64 mẫu đã đủ sạch
  vignette = 0.0                                   # 0..1, độ tối ở góc
  hat      = 0.0                                   # 0..0,3 hạt phim nhân với độ sáng; đổi theo khung bằng `dat_khung_hat`
  view = 'AgX' | 'Standard' | 'Khronos PBR Neutral' | 'Filmic'...,  look = None | tên look
  toe      = 0.0                                   # 0..0,07: ép đen sâu hơn (đường cong chân đen) — nhanh hơn tự vẽ duong_cong
  duong_cong = [(x, y), ...]                       # điểm đường cong tổng trên view (0..1), thường dạng chữ S
  phoi_sang = 0.0                                  # exposure (stop) của view
"""
import bpy

MAC_DINH = dict(
    bloom=dict(nguong=0.9, manh=0.45, co=0.55, mem=0.6),
    tia=None,
    lift=(1, 1, 1), gamma=(1, 1, 1), gain=(1, 1, 1),
    bao_hoa=1.0, quang_sai=0.0, tach_kenh_px=0.0, khu_nhieu=False, vignette=0.0, hat=0.0, toe=0.0,
    view='AgX', look=None, duong_cong=None, phoi_sang=0.0,
)


class _Do:
    """Bộ dựng đồ thị compositor ngắn gọn."""

    def __init__(self, nt):
        self.nt, self.N, self.L = nt, nt.nodes, nt.links

    def nut(self, loai, **kw):
        n = self.N.new(loai)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def vao(self, socket, val):
        if isinstance(val, bpy.types.NodeSocket):
            self.L.new(val, socket)
        else:
            socket.default_value = val

    def math(self, op, a, b):
        n = self.nut('ShaderNodeMath', operation=op)
        self.vao(n.inputs[0], a)
        self.vao(n.inputs[1], b)
        return n.outputs[0]

    def mix(self, blend, fac, a, b):
        n = self.nut('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        self.vao(n.inputs[0], fac)
        self.vao(n.inputs[6], a)
        self.vao(n.inputs[7], b)
        return n.outputs[2]

    def menu(self, nut, ten, gia_tri, du_phong=None):
        """Đặt ổ chọn (menu socket) của Blender 5.x, thử giá trị dự phòng nếu tên đổi."""
        for g in [gia_tri] + list(du_phong or []):
            try:
                nut.inputs[ten].default_value = g
                return g
            except (TypeError, KeyError):
                continue
        print(f'CANH-BAO hau_ky: không đặt được {ten}={gia_tri}', flush=True)
        return None


def _mau_tu(nut, ten):
    """Socket kiểu Color tên `ten` (node có hai socket cùng tên, một float một màu)."""
    for s in nut.inputs:
        if s.name == ten and s.bl_idname == 'NodeSocketColor':
            return s
    raise KeyError(ten)


def _gop(mac_dinh, ghi_de):
    kq = dict(mac_dinh)
    for k, v in (ghi_de or {}).items():
        if isinstance(v, dict) and isinstance(kq.get(k), dict):
            kq[k] = {**kq[k], **v}
        else:
            kq[k] = v
    return kq


def hau_ky(sc, preset=None, **ghi_de):
    """Dựng compositor + view cho cảnh `sc`.
    preset: tên preset (lấy khối hậu kỳ của nó), dict tham số, hoặc None (mặc định). `ghi_de` ghi đè từng khoá.
    Trả về node group compositor (nt)."""
    if isinstance(preset, str):
        from .preset import PRESETS
        p = _gop(MAC_DINH, PRESETS[preset].get('hau_ky'))
    else:
        p = _gop(MAC_DINH, preset)
    p = _gop(p, ghi_de)
    k = sc.render.resolution_percentage / 100

    sc.render.use_compositing = True
    for g in [g for g in bpy.data.node_groups if g.name.startswith('hau-ky')]:
        bpy.data.node_groups.remove(g)
    nt = bpy.data.node_groups.new('hau-ky', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    d = _Do(nt)
    img = d.nut('CompositorNodeRLayers').outputs['Image']

    b = p['bloom']
    if b:
        g = d.nut('CompositorNodeGlare')
        d.menu(g, 'Type', 'Bloom', ['Fog Glow'])
        d.menu(g, 'Quality', 'High', ['Medium'])
        for ten, v in (('Threshold', b['nguong']), ('Strength', b['manh']), ('Size', b['co']), ('Smoothness', b['mem'])):
            if ten in g.inputs:
                g.inputs[ten].default_value = v
        d.vao(g.inputs['Image'], img)
        img = g.outputs['Image']
    t = p['tia']
    if t:
        g = d.nut('CompositorNodeGlare')
        d.menu(g, 'Type', 'Streaks')
        d.menu(g, 'Quality', 'High', ['Medium'])
        g.inputs['Threshold'].default_value = t.get('nguong', 2.0)
        g.inputs['Strength'].default_value = t.get('manh', 0.3)
        g.inputs['Streaks'].default_value = t.get('so_tia', 4)
        g.inputs['Streaks Angle'].default_value = t.get('goc', 0.2618)
        g.inputs['Fade'].default_value = t.get('mo', 0.9)
        d.vao(g.inputs['Image'], img)
        img = g.outputs['Image']

    if any(tuple(p[x]) != (1, 1, 1) for x in ('lift', 'gamma', 'gain')):
        cb = d.nut('CompositorNodeColorBalance')
        d.menu(cb, 'Type', 'Lift/Gamma/Gain', ['LIFT_GAMMA_GAIN'])
        for ten, kx in (('Lift', 'lift'), ('Gamma', 'gamma'), ('Gain', 'gain')):
            _mau_tu(cb, ten).default_value = (*p[kx], 1.0)
        d.vao(cb.inputs['Image'], img)
        img = cb.outputs['Image']
    if abs(p['bao_hoa'] - 1.0) > 1e-3:
        hs = d.nut('CompositorNodeHueSat')
        hs.inputs['Saturation'].default_value = p['bao_hoa']
        d.vao(hs.inputs['Image'], img)
        img = hs.outputs['Image']
    if p['khu_nhieu']:
        dn = d.nut('CompositorNodeDenoise')
        dn.inputs['HDR'].default_value = True
        d.vao(dn.inputs['Image'], img)
        img = dn.outputs['Image']
    if p['tach_kenh_px']:
        sp = d.nut('CompositorNodeSeparateColor')
        d.vao(sp.inputs['Image'], img)
        cm = d.nut('CompositorNodeCombineColor')
        cm.inputs['Alpha'].default_value = 1.0
        for kenh, dich, dau in (('Red', 'Red', +1), ('Green', 'Green', 0), ('Blue', 'Blue', -1)):
            src = sp.outputs[kenh]
            if dau:
                tr = d.nut('CompositorNodeTranslate')
                tr.inputs['X'].default_value = dau * p['tach_kenh_px'] * k
                d.menu(tr, 'Interpolation', 'Bilinear')
                d.vao(tr.inputs['Image'], src)
                src = tr.outputs[0]
            d.vao(cm.inputs[dich], src)
        img = cm.outputs[0]
    if p['quang_sai']:
        ld = d.nut('CompositorNodeLensdist')
        d.menu(ld, 'Type', 'Radial')
        ld.inputs['Distortion'].default_value = 0.0
        ld.inputs['Dispersion'].default_value = p['quang_sai']
        d.vao(ld.inputs['Image'], img)
        img = ld.outputs['Image']

    if p['vignette']:
        el = d.nut('CompositorNodeEllipseMask')
        el.inputs['Size'].default_value = (1.0, 1.0)  # elip vừa khung: giữa mép khung đã mờ một nửa, góc tối hẳn
        bl = d.nut('CompositorNodeBlur')
        rong = sc.render.resolution_x * k * 0.3  # độ nhoè lề của mặt nạ, tỉ lệ với bề ngang ảnh
        bl.inputs['Size'].default_value = (rong, rong)
        d.vao(bl.inputs['Image'], el.outputs[0])
        f = d.math('MULTIPLY', d.math('SUBTRACT', 1.0, bl.outputs[0]), p['vignette'])
        img = d.mix('MIX', f, img, (0.0, 0.0, 0.0, 1.0))

    if p['hat']:
        ic = d.nut('CompositorNodeImageCoordinates')
        wn = d.nut('ShaderNodeTexWhiteNoise', noise_dimensions='4D')
        wn.name = 'hat-w'
        sai = ic.outputs[0]
        d.vao(wn.inputs['Vector'], sai)
        h = d.math('MULTIPLY', d.math('SUBTRACT', wn.outputs['Value'], 0.5), p['hat'])
        img = d.mix('MULTIPLY', 1.0, img, d.math('ADD', 1.0, h))  # nhân (1 + hạt): hạt tỉ lệ với độ sáng

    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = d.nut('NodeGroupOutput')
    d.vao(out.inputs[0], img)
    cong = p['duong_cong'] or ([(0.08, max(0.0, 0.08 - p['toe'])), (0.30, 0.30 - 0.4 * p['toe'])] if p['toe'] else None)
    ap_view(sc, p['view'], p['look'], p['phoi_sang'], cong)
    return nt


def dat_khung_hat(sc, khung):
    """Đổi mẫu hạt phim theo số khung (hạt nhảy mỗi khung như phim thật). Gọi trước mỗi lần render một khung."""
    nt = sc.compositing_node_group
    n = nt.nodes.get('hat-w') if nt else None
    if n is not None:
        n.inputs['W'].default_value = float(khung)


def ap_view(sc, view='AgX', look=None, phoi_sang=0.0, duong_cong=None):
    """View transform (+look, + đường cong tổng). Không có look hoặc view đó thì giữ mặc định và báo cảnh báo."""
    vs = sc.view_settings
    try:
        vs.view_transform = view
    except TypeError:
        print(f'CANH-BAO ap_view: không có view "{view}", dùng Standard', flush=True)
        vs.view_transform = 'Standard'
    if look:
        try:
            vs.look = look
        except TypeError:
            print(f'CANH-BAO ap_view: không có look "{look}" cho {view}', flush=True)
    vs.exposure = phoi_sang
    vs.use_curve_mapping = bool(duong_cong)
    if duong_cong:
        cv = vs.curve_mapping.curves[3]
        while len(cv.points) > 2:
            cv.points.remove(cv.points[1])
        cv.points[0].location = (0.0, 0.0)
        cv.points[1].location = (1.0, 1.0)
        for x, y in duong_cong:
            if 0.0 < x < 1.0:
                cv.points.new(x, y)
        vs.curve_mapping.update()

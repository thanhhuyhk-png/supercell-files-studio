"""Lõi dùng chung cho thư viện "thế giới ẩn dụ" của Goha (chạy trong Blender 5.x, Eevee).

Quy ước mọi thế giới: đơn vị mét, sàn z = 0, máy nhìn về +Y từ -Y, nhân vật quay mặt về -Y khi xoay_z = 0.
Mọi vật của một thế giới nằm trong một collection tên `tg.<tên>` (phiên ghép có thể ẩn/hiện/di chuyển cả cụm).

Nội dung:
  - màu (hexrgb: hex sRGB -> tuyến tính, nhìn trên màn hình đúng hex dưới view Standard), vật liệu có nhớ đệm
  - khối cơ bản (hộp bo cạnh, trụ, cầu, bầu dục, vòng xuyến, ống nối hai điểm, chữ Be Vietnam Pro)
  - vật sáng + đèn đi kèm (đèn thật của thế giới), màn hình gắn texture (đường dẫn thay được)
  - ma-nơ-canh xám giữ chỗ cho nhân vật, máy (có DOF), chuyển động là hàm của số khung
"""
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

GOC = Path(__file__).resolve().parents[4]
FONT = GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'
FONT_VUA = GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf'
TEX_MAC_DINH = GOC / 'studio' / 'out' / 'goha-moi' / 'the-gioi' / 'tex'

# Bảng màu mặc định của Goha (đen / nâu / tím làm nền, ấm đối lạnh làm nhấn). Phần ghép có thể truyền bảng khác vào dung().
BANG_MAU_MAC_DINH = dict(
    nen='#150F20',      # đen pha tím, nền chìm
    nen2='#2B1D33',     # tím nâu, mảng tường/sàn
    nau='#6B4430',      # gỗ, nâu espresso
    nau_sang='#A8703F',  # nâu đồng
    tim='#7A5AC8',      # tím nhấn
    tim_dam='#3A2A66',
    am='#FFA24A',       # ánh đèn ấm (vật thật: đèn ngủ, bóng đèn dây)
    lanh='#4FD8D0',     # ánh lạnh (màn hình, đèn LED)
    kem='#F4DDB0',      # kem ấm
    do='#E0503C',       # đỏ nhấn
    vang='#F6C84A',     # vàng nhấn
    xanh_la='#5ED88A',
    xam_ma_nom='#A7ABB4',
)

NGON_NGU = 'vi'  # 'en': chữ trong cảnh (biển, đồng hồ, bảng lật) bằng tiếng Anh; mặc định giữ tiếng Việt cho mã cũ


def t(vi, en):
    return en if NGON_NGU == 'en' else vi


_cache_mat = {}
_ctx = {'coll': None, 'ten': ''}


# ---------------------------------------------------------------- màu
def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h, a=1.0):
    h = h.lstrip('#')
    return (lin(int(h[0:2], 16) / 255), lin(int(h[2:4], 16) / 255), lin(int(h[4:6], 16) / 255), a)


def tron(c1, c2, t):
    a = [int(c1.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(c2.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#' + ''.join(f'{round(a[i] * (1 - t) + b[i] * t):02X}' for i in range(3))


def bm_mau(bang_mau):
    """Trộn bảng truyền vào với bảng mặc định (thiếu khoá thì lấy mặc định)."""
    b = dict(BANG_MAU_MAC_DINH)
    if bang_mau:
        b.update(bang_mau)
    return b


# ---------------------------------------------------------------- collection
def bat_dau(ten):
    """Mở collection `tg.<ten>` trong cảnh hiện tại; mọi khối tạo sau đó vào đây."""
    c = bpy.data.collections.new(f'tg.{ten}')
    bpy.context.scene.collection.children.link(c)
    _ctx['coll'] = c
    _ctx['ten'] = ten
    _cache_mat.clear()
    return c


def coll():
    return _ctx['coll'] or bpy.context.scene.collection


def link(o, cha=None):
    coll().objects.link(o)
    if cha is not None:
        gan_cha(o, cha)
    return o


def gan_cha(con, cha):
    bpy.context.view_layer.update()
    con.parent = cha
    con.matrix_parent_inverse = cha.matrix_world.inverted()


def rong(ten, vt=(0, 0, 0), xoay=(0, 0, 0), cha=None):
    e = bpy.data.objects.new(ten, None)
    e.location, e.rotation_euler = vt, xoay
    return link(e, cha)


# ---------------------------------------------------------------- vật liệu
def vl(mau, nham=0.7, kim=0.0, phu=0.0, phat=None, cuong_do=0.0, ten='vl', alpha=1.0):
    """Vật liệu nhẵn mờ (Principled) có nhớ đệm. `phat` + `cuong_do` > 0: tự phát sáng."""
    k = (mau, round(nham, 3), kim, phu, phat, cuong_do, alpha)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb(mau)
    p.inputs['Roughness'].default_value = nham
    p.inputs['Metallic'].default_value = kim
    if phu:
        p.inputs['Coat Weight'].default_value = phu
        p.inputs['Coat Roughness'].default_value = 0.12
    if phat and cuong_do > 0:
        p.inputs['Emission Color'].default_value = hexrgb(phat)
        p.inputs['Emission Strength'].default_value = cuong_do
    if alpha < 1.0:
        p.inputs['Alpha'].default_value = alpha
    _cache_mat[k] = m
    return m


def sang(mau, cuong_do=4.0, ten='sang'):
    """Vật tự phát sáng (đèn, nút, màn hình): nền đen, màu đi vào phát xạ."""
    return vl('#000000', 1.0, phat=mau, cuong_do=cuong_do, ten=ten)


def vl_mau_vat(nham=0.65, phu=0.0, ten='vl-mau-vat'):
    """Vật liệu lấy màu từ màu của từng đối tượng (object.color) để một mesh chung đổ nhiều màu."""
    k = ('mau-vat', nham, phu)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(oi.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = nham
    if phu:
        p.inputs['Coat Weight'].default_value = phu
    _cache_mat[k] = m
    return m


def vl_phat_mau_vat(cuong_do=3.0, ten='vl-phat-mau-vat'):
    """Tự phát sáng theo màu của từng đối tượng (cửa sổ sáng của cả thành phố, đèn xe...)."""
    k = ('phat-mau-vat', cuong_do)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(oi.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = cuong_do
    _cache_mat[k] = m
    return m


def dat_mau(o, mau):
    o.color = hexrgb(mau)


def vl_anh(duong_dan, cuong_do=1.6, ten='man-hinh', nham=0.4):
    """Màn hình/biển hiệu: ảnh phát sáng. Đường dẫn ảnh đổi được (phần C sẽ xuất texture thật)."""
    k = ('anh', str(duong_dan), cuong_do)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    p.inputs['Roughness'].default_value = nham
    t = nt.nodes.new('ShaderNodeTexImage')
    if duong_dan and Path(duong_dan).exists():
        t.image = bpy.data.images.load(str(duong_dan), check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
    else:
        print(f'CANH-BAO vl_anh: không có ảnh {duong_dan}, dùng màu giữ chỗ', flush=True)
        p.inputs['Emission Color'].default_value = hexrgb('#303060')
        p.inputs['Emission Strength'].default_value = cuong_do
        _cache_mat[k] = m
        return m
    t.interpolation = 'Linear'
    nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = cuong_do
    _cache_mat[k] = m
    return m


def duong_tex(tex, khoa, ten_file):
    """Đường dẫn texture: ưu tiên tex[khoá] do phần ghép truyền vào, không có thì ảnh giữ chỗ trong thư mục ra."""
    if tex and khoa in tex and tex[khoa]:
        return Path(tex[khoa])
    return TEX_MAC_DINH / ten_file



def vl_caro(mau1, mau2, ti_le_u, ti_le_v, nham=0.35, phu=0.35, ten='caro'):
    """Gạch lát / ô vuông: hai màu xen kẽ (tương phản nhẹ) theo UV của mat_phang, ti_le_u x ti_le_v ô."""
    k = ('caro', mau1, mau2, ti_le_u, ti_le_v, nham, phu)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = nham
    if phu:
        p.inputs['Coat Weight'].default_value = phu
        p.inputs['Coat Roughness'].default_value = 0.15
    uv = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (ti_le_u, ti_le_v, 1)
    ck = nt.nodes.new('ShaderNodeTexChecker')
    ck.inputs['Color1'].default_value = hexrgb(mau1)
    ck.inputs['Color2'].default_value = hexrgb(mau2)
    ck.inputs['Scale'].default_value = 1.0
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], ck.inputs['Vector'])
    nt.links.new(ck.outputs['Color'], p.inputs['Base Color'])
    _cache_mat[k] = m
    return m


def vl_cua_so(cot, hang, hat=0, mau_sang='#FFC878', mau_phu='#0A0612', cuong_do=2.2, ten='cua-so'):
    """Mặt tiền nhà: lưới cửa sổ cot x hang ô, mỗi ô sáng/tối ngẫu nhiên (Brick + UV), dùng cho mat_phang đặt trước thân nhà."""
    k = ('cua-so', cot, hang, hat, mau_sang, mau_phu, cuong_do)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexrgb('#0A0810')
    p.inputs['Roughness'].default_value = 0.6
    uv = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (cot, hang, 1)
    mp.inputs['Location'].default_value = (hat * 0.37, hat * 0.61, 0)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.26
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Bias'].default_value = 0.3
    br.inputs['Brick Width'].default_value = 1.0
    br.inputs['Row Height'].default_value = 1.0
    br.offset = 0.0
    br.inputs['Color1'].default_value = hexrgb(mau_sang)
    br.inputs['Color2'].default_value = hexrgb(mau_phu)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    # mỗi ô là một tông trộn ngẫu nhiên giữa màu sáng và màu tối; vữa (khe) đen
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = cuong_do
    _cache_mat[k] = m
    return m


def vl_gach(cot, hang, mau1='#7A3A30', mau2='#9A5040', vua='#2A1A18', hat=0, nham=0.85, ten='gach'):
    """Tường gạch: Brick + UV (cot x hang viên), màu mỗi viên trộn ngẫu nhiên giữa mau1 và mau2, mạch vữa tối."""
    k = ('gach', cot, hang, mau1, mau2, vua, hat, nham)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = nham
    uv = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (cot, hang, 1)
    mp.inputs['Location'].default_value = (hat * 0.31, hat * 0.17, 0)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.04
    br.inputs['Brick Width'].default_value = 1.0
    br.inputs['Row Height'].default_value = 1.0
    br.offset = 0.5
    br.inputs['Color1'].default_value = hexrgb(mau1)
    br.inputs['Color2'].default_value = hexrgb(mau2)
    br.inputs['Mortar'].default_value = hexrgb(vua)
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    _cache_mat[k] = m
    return m


def vl_anh_cuon(duong_dan, toc_do, cuong_do=2.0, ten='led-chay', hat=0.0):
    """Biển LED chạy chữ: ảnh lặp ngang, cuộn theo số khung (UV x = frame * toc_do + hat), driver nên chạy được khi render nền."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    uv = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    t = nt.nodes.new('ShaderNodeTexImage')
    if duong_dan and Path(duong_dan).exists():
        t.image = bpy.data.images.load(str(duong_dan), check_existing=True)
    t.extension = 'REPEAT'
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = cuong_do
    fcv = mp.inputs['Location'].driver_add('default_value', 0)
    fcv.driver.type = 'SCRIPTED'
    fcv.driver.expression = f'frame*{toc_do}+{hat}'
    return m


def ton_song(ten, rong, dai, vt, m, xoay=(0, 0, 0), bien_do=0.035, chu_ky=0.16, cha=None):
    """Tấm tôn lượn sóng (mái tôn): rộng theo X, dài theo Y, sóng chạy theo X; mặt phẳng z=0 ở tâm."""
    bm = bmesh.new()
    nx = max(8, int(rong / chu_ky * 6))
    cot = []
    for i in range(nx + 1):
        x = (i / nx - 0.5) * rong
        z = bien_do * math.sin(2 * math.pi * x / chu_ky)
        cot.append((bm.verts.new((x, -dai / 2, z)), bm.verts.new((x, dai / 2, z))))
    for (a0, a1), (b0, b1) in zip(cot[:-1], cot[1:]):
        bm.faces.new((a0, b0, b1, a1))
    bm.normal_update()
    return _obj(ten, bm, m, vt, xoay, cha=cha, muot=True)


def vl_hoa_van(duong_dan, nham=0.9, alpha=False, lap=(1, 1), ten='hoa-van', phat=0.0):
    """Hoạ tiết vẽ phẳng (chăn, gối, áo phơi): ảnh vào màu nền; alpha=True lấy kênh alpha của ảnh làm hình cắt; lap = số lần lặp UV."""
    k = ('hoa-van', str(duong_dan), nham, alpha, lap, phat)
    if k in _cache_mat:
        return _cache_mat[k]
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = nham
    t = nt.nodes.new('ShaderNodeTexImage')
    if duong_dan and Path(duong_dan).exists():
        t.image = bpy.data.images.load(str(duong_dan), check_existing=True)
        t.image.colorspace_settings.name = 'sRGB'
    else:
        print(f'CANH-BAO vl_hoa_van: không có ảnh {duong_dan}', flush=True)
    t.extension = 'REPEAT'
    if lap != (1, 1):
        uv = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (lap[0], lap[1], 1)
        nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
    if phat:
        nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = phat
    if alpha:
        nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    _cache_mat[k] = m
    return m


def ban_sao(o, vt=None, xoay=None, ti_le=None, mau=None, cha=None):
    """Bản sao liên kết dữ liệu (chung mesh) của đối tượng o: nhẹ cho đám đông / chi tiết lặp."""
    n = bpy.data.objects.new(o.name + '.s', o.data)
    n.location = vt if vt is not None else o.location
    n.rotation_euler = xoay if xoay is not None else o.rotation_euler
    n.scale = ti_le if ti_le is not None else o.scale
    if mau:
        n.color = hexrgb(mau)
    return link(n, cha)


# ---------------------------------------------------------------- khối cơ bản
def _obj(ten, bm, m, vt=(0, 0, 0), xoay=(0, 0, 0), ti_le=(1, 1, 1), cha=None, muot=True, uv=False):
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    if muot:
        me.shade_smooth()
    if m is not None:
        me.materials.append(m)
    o = bpy.data.objects.new(ten, me)
    o.location, o.rotation_euler, o.scale = vt, xoay, ti_le
    return link(o, cha)


def _smooth_chi_cong(bm, nguong=0.995):
    """Mặt phẳng lớn giữ phẳng, mặt do bo cạnh tạo ra (pháp tuyến không song song trục) thì làm mượt."""
    for f in bm.faces:
        n = f.normal
        f.smooth = max(abs(n.x), abs(n.y), abs(n.z)) < nguong


def hop(ten, kt, vt, m, bo=0.01, xoay=(0, 0, 0), cha=None, seg=2):
    """Hộp kích thước kt=(x,y,z), tâm vt; bo cạnh `bo` mét."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=kt, verts=bm.verts)
    if bo and bo > 0:
        bo = min(bo, min(kt) * 0.49)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bo, segments=seg, affect='EDGES')
    bm.normal_update()
    _smooth_chi_cong(bm)
    return _obj(ten, bm, m, vt, xoay, cha=cha, muot=False)


def mat_phang(ten, kt, vt, m, xoay=(0, 0, 0), cha=None, chia=1):
    """Mặt phẳng kt=(rộng, cao) nằm trong mặt XY (pháp tuyến +Z), tâm ở gốc, có UV 0..1."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    luoi = [[bm.verts.new(((i / chia - 0.5) * kt[0], (j / chia - 0.5) * kt[1], 0)) for j in range(chia + 1)] for i in range(chia + 1)]
    for i in range(chia):
        for j in range(chia):
            f = bm.faces.new((luoi[i][j], luoi[i + 1][j], luoi[i + 1][j + 1], luoi[i][j + 1]))
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x / kt[0] + 0.5, lp.vert.co.y / kt[1] + 0.5)
    return _obj(ten, bm, m, vt, xoay, cha=cha, muot=False)

def man_hinh_cong(ten, ban_kinh, goc_tam, goc_rong, z0, cao, m, tam=(0, 0), chia=48, cha=None):
    """Mặt cong hình trụ nhìn vào tâm (màn hình cong, tường LED). goc_tam/goc_rong tính bằng độ (90 = phía +Y);
    UV 0..1, trái -> phải theo người đứng ở tâm nhìn ra."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    t0 = math.radians(goc_tam - goc_rong / 2)
    t1 = math.radians(goc_tam + goc_rong / 2)
    cot = []
    for i in range(chia + 1):
        th = t0 + (t1 - t0) * i / chia
        x, y = tam[0] + ban_kinh * math.cos(th), tam[1] + ban_kinh * math.sin(th)
        cot.append((bm.verts.new((x, y, z0)), bm.verts.new((x, y, z0 + cao)), 1 - i / chia))
    for (a0, a1, u0), (b0, b1, u1) in zip(cot[:-1], cot[1:]):
        f = bm.faces.new((a0, a1, b1, b0))  # thứ tự cho pháp tuyến hướng vào tâm
        for lp in f.loops:
            lp[uv].uv = (u0 if lp.vert in (a0, a1) else u1, 0.0 if lp.vert in (a0, b0) else 1.0)
    bm.normal_update()
    return _obj(ten, bm, m, cha=cha, muot=True)


def cung_khoi(ten, r_trong, r_ngoai, goc0, goc1, z_day, z_tren_trong, z_tren_ngoai, m, tam=(0, 0), chia=72, cha=None):
    """Khối cung tròn (bàn móng ngựa, bậc khán đài, bục): từ góc goc0 tới goc1 (độ), giữa hai bán kính, đáy z_day, mặt trên
    nghiêng được (z_tren_trong ở bán kính trong, z_tren_ngoai ở bán kính ngoài)."""
    bm = bmesh.new()
    n = max(2, int(chia * abs(goc1 - goc0) / 360) + 1)
    cot = []
    for i in range(n + 1):
        th = math.radians(goc0 + (goc1 - goc0) * i / n)
        c, s_ = math.cos(th), math.sin(th)
        p = lambda r, z: bm.verts.new((tam[0] + r * c, tam[1] + r * s_, z))
        cot.append((p(r_trong, z_day), p(r_ngoai, z_day), p(r_trong, z_tren_trong), p(r_ngoai, z_tren_ngoai)))
    for a, b in zip(cot[:-1], cot[1:]):
        bm.faces.new((a[2], b[2], b[3], a[3]))      # mặt trên
        bm.faces.new((a[1], b[1], b[0], a[0]))      # đáy
        bm.faces.new((a[0], b[0], b[2], a[2]))      # thành trong
        bm.faces.new((a[3], b[3], b[1], a[1]))      # thành ngoài
    for e, dao in ((cot[0], False), (cot[-1], True)):
        f = (e[0], e[1], e[3], e[2])
        bm.faces.new(f[::-1] if dao else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _obj(ten, bm, m, cha=cha, muot=False)


def them_hinh(bm, kieu, kt, vt, mi, xoay=None):
    """Thêm một khối vào bmesh bm: kieu 'hop'|'cau'|'tru_x' (trụ trục X); mi = chỉ số chất liệu."""
    n0 = len(bm.faces)
    if kieu == 'hop':
        r = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=kt, verts=r['verts'])
    elif kieu == 'cau':
        r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0)
        bmesh.ops.scale(bm, vec=kt, verts=r['verts'])
    else:
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=kt[0], radius2=kt[0], depth=kt[1])
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'), verts=r['verts'])
    if xoay is not None:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(xoay[1], 3, xoay[0]), verts=r['verts'])
    bmesh.ops.translate(bm, vec=vt, verts=r['verts'])
    for f in list(bm.faces)[n0:]:
        f.material_index = mi
        f.smooth = True


def tam_dung(ten, kt, vt, m, huong_z=0.0, cha=None):
    """Tấm đứng (màn hình, biển): rộng x cao, mặt nhìn về -Y khi huong_z = 0, UV 0..1 (trái->phải, dưới->trên)."""
    return mat_phang(ten, kt, vt, m, xoay=(math.radians(90), 0, huong_z), cha=cha)


def tru(ten, r, h, vt, m, r2=None, xoay=(0, 0, 0), seg=24, cha=None, nap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=nap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal.z) < 0.9
    return _obj(ten, bm, m, vt, xoay, cha=cha, muot=False)


def cau(ten, r, vt, m, ti_le=(1, 1, 1), seg=24, cha=None, xoay=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    return _obj(ten, bm, m, vt, xoay, ti_le, cha=cha)


def vanh(ten, r_lon, r_nho, vt, m, xoay=(0, 0, 0), seg=32, seg_nho=10, cha=None, ti_le=(1, 1, 1)):
    """Vòng xuyến (lốp, vành, bánh răng tròn)."""
    bm = bmesh.new()
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(seg_nho):
            b = 2 * math.pi * j / seg_nho
            rr = r_lon + r_nho * math.cos(b)
            row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), r_nho * math.sin(b))))
        vs.append(row)
    for i in range(seg):
        for j in range(seg_nho):
            bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % seg_nho], vs[i][(j + 1) % seg_nho]))
    bm.normal_update()
    return _obj(ten, bm, m, vt, xoay, ti_le, cha=cha)


def dia_lom(ten, r, day, vt, m, xoay=(0, 0, 0), cha=None, seg=28):
    """Đĩa lõm hai mặt (hồng cầu): xoay profile quanh trục Z."""
    prof = [(0.0, day * 0.42), (r * 0.25, day * 0.30), (r * 0.55, day * 0.52), (r * 0.85, day * 0.5), (r * 1.0, day * 0.0)]
    bm = bmesh.new()
    rings = []
    pts = [(rr, z) for rr, z in prof] + [(rr, -z) for rr, z in reversed(prof[:-1])]
    for rr, z in pts:
        if rr == 0 and z > 0:
            rings.append([bm.verts.new((0, 0, z))])
        elif rr == 0:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((rr * math.cos(2 * math.pi * k / seg), rr * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[k2], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[k2], b[0]))
            else:
                bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.normal_update()
    return _obj(ten, bm, m, vt, xoay, cha=cha)


def ong(ten, a, b, r, m, cha=None, seg=12, r2=None):
    """Trụ từ điểm a tới điểm b (toạ độ thế giới)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = tru(ten, r, d.length, (a + b) / 2, m, r2=r2, seg=seg, cha=None)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if cha is not None:
        gan_cha(o, cha)
    return o


def duong_cong(ten, diem, r, m, seg=10, cha=None):
    """Ống tròn bám theo chuỗi điểm (dây điện, dây thần kinh, ống khí nén)."""
    cu = bpy.data.curves.new(ten, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = max(1, seg // 4)
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(diem) - 1)
    for p, (x, y, z) in zip(sp.points, diem):
        p.co = (x, y, z, 1)
    o = bpy.data.objects.new(ten, cu)
    cu.materials.append(m)
    return link(o, cha)


def chu(ten, noi_dung, vt, co, m, xoay=(math.radians(90), 0, 0), day=0.004, can='CENTER', cha=None, dam=True):
    """Chữ trong cảnh (Be Vietnam Pro), mặc định đứng thẳng mặt nhìn về -Y."""
    cu = bpy.data.curves.new(ten, 'FONT')
    cu.body = noi_dung
    cu.font = bpy.data.fonts.load(str(FONT if dam else FONT_VUA), check_existing=True)
    cu.size = co
    cu.align_x = can
    cu.align_y = 'CENTER'
    cu.extrude = day
    cu.space_line = 0.95
    o = bpy.data.objects.new(ten, cu)
    cu.materials.append(m)
    o.location, o.rotation_euler = vt, xoay
    return link(o, cha)


def noi_nhieu(x, y, z, hat=0, ty_le=1.0):
    """Nhiễu có hạt giống (-1..1), thay cho random."""
    return noise.noise(Vector((x * ty_le + hat * 17.3, y * ty_le + hat * 5.1, z * ty_le + hat * 9.7)))


def rng(hat):
    """Số giả ngẫu nhiên có hạt giống: trả về hàm f() -> 0..1."""
    s = [(hat * 2654435761 + 1) & 0xFFFFFFFF]

    def f():
        s[0] = (s[0] * 1664525 + 1013904223) & 0xFFFFFFFF
        return s[0] / 4294967296
    return f


# ---------------------------------------------------------------- đèn
def den(loai, vt, mau, cong_suat, kich_thuoc=0.1, nhin=None, goc=None, bong=True, ten=None, that=True, cha=None):
    """Tạo đèn. `that=True` đánh dấu là đèn thật của thế giới (custom property den_that); đèn tạm của script thử đặt that=False."""
    d = bpy.data.lights.new((ten or loai) + '-l', loai)
    d.color = hexrgb(mau)[:3]
    d.energy = cong_suat
    d.use_shadow = bong
    if loai in ('POINT', 'SPOT'):
        d.shadow_soft_size = kich_thuoc
    if loai == 'AREA':
        d.size = kich_thuoc
    if loai == 'SUN':
        d.angle = math.radians(kich_thuoc)
    if goc:
        d.spot_size = math.radians(goc)
        d.spot_blend = 0.6
    o = bpy.data.objects.new(ten or loai, d)
    o.location = vt
    if nhin is not None:
        o.rotation_euler = (Vector(nhin) - Vector(vt)).to_track_quat('-Z', 'Y').to_euler()
    o['den_that' if that else 'den_tam'] = True
    link(o, cha)
    return o


def vat_sang(ten, o_hinh, mau, cuong_do, kem_den=None):
    """Gắn đèn đi kèm vào một vật phát sáng. kem_den = dict(loai, cong_suat, kich_thuoc, nhin, goc, doi=(dx,dy,dz))."""
    if kem_den is None:
        return None
    kd = dict(kem_den)
    doi = kd.pop('doi', (0, 0, 0))
    vt = Vector(o_hinh.matrix_world.translation) + Vector(doi)
    return den(kd.pop('loai', 'POINT'), tuple(vt), kd.pop('mau', mau), kd.pop('cong_suat', 100), kd.pop('kich_thuoc', 0.1),
               nhin=kd.pop('nhin', None), goc=kd.pop('goc', None), bong=kd.pop('bong', True), ten=ten + '-den')


def tat_bong_vat_sang():
    """Vật phát sáng chứa đèn bên trong: không cho nó chắn sáng."""
    for o in coll().objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or not o.active_material or not o.active_material.use_nodes:
            continue
        p = o.active_material.node_tree.nodes.get('Principled BSDF')
        if p and p.inputs['Emission Strength'].default_value > 0.5:
            o.visible_shadow = False


# ---------------------------------------------------------------- ma-nơ-canh giữ chỗ
def ma_nom(ten, vt=(0, 0, 0), xoay_z=0.0, cao=1.1, tu_the='dung', mau='#8A8E98'):
    """Ma-nơ-canh xám cao ~1,1 m (giữ chỗ cho nhân vật Goha). tu_the: 'dung' | 'ngoi' (cao ~0,7 m, ngồi trên mặt phẳng z=vt.z)
    | 'vay' (một tay giơ). Gốc ở lòng bàn chân (hoặc mặt ngồi), quay mặt về -Y khi xoay_z = 0."""
    k = cao / 1.1
    m = vl(mau, 0.75, ten='ma-nom')
    m2 = vl(tron(mau, '#000000', 0.3), 0.75, ten='ma-nom-toi')
    goc = rong(f'MA-NOM.{ten}')  # dựng ở gốc toạ độ rồi mới dời (con giữ vị trí tương đối)
    goc['ma_nom'] = True
    if tu_the == 'ngoi':
        # mông ở gốc, đùi dài ra trước (-Y), cẳng chân thả xuống
        z0 = 0.0
        cau('than', 0.17 * k, (0, 0, z0 + 0.30 * k), m, ti_le=(1, 0.8, 1.45), cha=goc)
        cau('dau', 0.16 * k, (0, 0, z0 + 0.66 * k), m, cha=goc)
        for s in (-1, 1):
            tru('dui', 0.055 * k, 0.32 * k, (s * 0.08 * k, -0.17 * k, z0 + 0.06 * k), m, xoay=(math.radians(90), 0, 0), cha=goc)
            tru('cang', 0.05 * k, 0.34 * k, (s * 0.08 * k, -0.33 * k, z0 - 0.10 * k), m, cha=goc)
            tru('tay', 0.04 * k, 0.28 * k, (s * 0.20 * k, -0.04 * k, z0 + 0.30 * k), m, xoay=(math.radians(20), 0, 0), cha=goc)
        goc.location, goc.rotation_euler = vt, (0, 0, math.radians(xoay_z))
        return goc
    for s in (-1, 1):
        tru('chan', 0.06 * k, 0.5 * k, (s * 0.075 * k, 0, 0.25 * k), m2, cha=goc)
        cau('ban-chan', 0.065 * k, (s * 0.075 * k, -0.03 * k, 0.03 * k), m2, ti_le=(1, 1.4, 0.6), cha=goc)
    cau('than', 0.2 * k, (0, 0, 0.66 * k), m, ti_le=(0.95, 0.65, 1.25), cha=goc)
    cau('dau', 0.2 * k, (0, 0, 0.93 * k), m, cha=goc)
    for s in (-1, 1):
        if tu_the == 'vay' and s == 1:
            ong('tay', (s * 0.19 * k, 0, 0.74 * k), (s * 0.3 * k, 0, 1.08 * k), 0.04 * k, m, cha=goc)
        else:
            ong('tay', (s * 0.19 * k, 0, 0.74 * k), (s * 0.23 * k, -0.02 * k, 0.5 * k), 0.04 * k, m, cha=goc)
    goc.location, goc.rotation_euler = vt, (0, 0, math.radians(xoay_z))
    return goc


# ---------------------------------------------------------------- máy
def may(vt, nhin, tieu_cu=35, f=2.8, lay_net=None, ten='cam', that=False, ban_kinh_fstop=None):
    """Máy nhìn từ vt vào nhin; f=None tắt DOF; lay_net là điểm (toạ độ thế giới) hoặc đối tượng."""
    cd = bpy.data.cameras.new(ten)
    cd.lens = tieu_cu
    cd.clip_end = 3000
    cd.clip_start = 0.05
    cd.dof.use_dof = f is not None
    if f:
        cd.dof.aperture_fstop = f
        cd.dof.aperture_blades = 7
        if lay_net is not None and hasattr(lay_net, 'location'):
            cd.dof.focus_object = lay_net
        else:
            cd.dof.focus_distance = (Vector(lay_net or nhin) - Vector(vt)).length
    o = bpy.data.objects.new(ten, cd)
    bpy.context.scene.collection.objects.link(o)
    o.location = vt
    o.rotation_euler = (Vector(nhin) - Vector(vt)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def may_theo_goi_y(g, ten='cam', f_mac_dinh=2.8):
    """Dựng máy từ một mục gợi ý của dung(): dict(vi_tri, nhin, tieu_cu, f, lay_net)."""
    return may(g['vi_tri'], g['nhin'], g.get('tieu_cu', 35), g.get('f', f_mac_dinh), g.get('lay_net'), ten)


def goi_y(vi_tri, nhin, tieu_cu=35, f=2.8, lay_net=None, ghi_chu='', khung=None):
    """Một gợi ý máy. `khung` (tuỳ chọn): số khung nên chụp để thấy chuyển động đẹp (ô đang lật, xe đã chạy...)."""
    return dict(vi_tri=tuple(vi_tri), nhin=tuple(nhin), tieu_cu=tieu_cu, f=f, lay_net=tuple(lay_net) if lay_net else tuple(nhin),
                ghi_chu=ghi_chu, khung=khung)


def lam_muot(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def may_troi(cam, tu, den_, so_khung, khung0=1, nhin_tu=None, nhin_den=None):
    """Máy trôi từ vị trí `tu` tới `den_` trong `so_khung` khung (làm mượt đầu/cuối); hướng nhìn cũng nội suy."""
    n0, n1 = Vector(nhin_tu), Vector(nhin_den)
    p0, p1 = Vector(tu), Vector(den_)
    for i in range(so_khung + 1):
        t = lam_muot(i / so_khung)
        f = khung0 + i
        p = p0.lerp(p1, t)
        n = n0.lerp(n1, t)
        cam.location = p
        cam.rotation_euler = (n - p).to_track_quat('-Z', 'Y').to_euler()
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
    cd = cam.data
    if cd.dof.use_dof and cd.dof.focus_object is None:
        d0, d1 = (n0 - p0).length, (n1 - p1).length
        for i in (0, so_khung):
            cd.dof.focus_distance = d1 if i else d0
            cd.dof.keyframe_insert('focus_distance', frame=khung0 + i)


def dat_khung(f):
    bpy.context.scene.frame_set(f)

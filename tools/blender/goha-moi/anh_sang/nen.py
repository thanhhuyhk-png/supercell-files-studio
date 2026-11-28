"""Tiện ích nền của bộ ánh sáng: đổi màu hex, hệ toạ độ theo máy quay, đèn, vật liệu phát sáng.

Không import `goha3d`, để module này dùng độc lập (các phần A/B/C của hướng hình mới import `anh_sang` thẳng).
"""
import math

import bpy
from mathutils import Vector


def tuyen_tinh(c: float) -> float:
    """sRGB 0–1 → tuyến tính."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h: str, a: float = 1.0) -> tuple:
    """'#RRGGBB' → (r, g, b, a) tuyến tính, dùng được cho Blender."""
    h = h.lstrip('#')
    return (tuyen_tinh(int(h[0:2], 16) / 255), tuyen_tinh(int(h[2:4], 16) / 255), tuyen_tinh(int(h[4:6], 16) / 255), a)


def vec(p) -> Vector:
    """Vị trí từ đối tượng Blender hoặc bộ ba số."""
    if hasattr(p, 'matrix_world'):
        bpy.context.view_layer.update()  # vật vừa tạo/di chuyển chưa có matrix_world đúng nếu chưa cập nhật
        return Vector(p.matrix_world.translation)
    return Vector(p)


class Truc:
    """Hệ trục nằm ngang gắn với máy quay: phải / tiến (hướng máy nhìn) / lên, gốc ở điểm `tam`.
    pos(r, f, u): điểm cách tâm r mét sang phải máy, f mét xa máy hơn (f âm = về phía máy), u mét lên."""

    def __init__(self, tam, cam=None):
        self.tam = vec(tam)
        cp = vec(cam) if cam is not None else self.tam + Vector((0, -6, 0))
        f = Vector((self.tam.x - cp.x, self.tam.y - cp.y, 0))
        self.fwd = f.normalized() if f.length > 1e-6 else Vector((0, 1, 0))
        self.up = Vector((0, 0, 1))
        self.right = self.fwd.cross(self.up).normalized()

    def pos(self, r=0.0, f=0.0, u=0.0, co=1.0):
        return self.tam + (self.right * r + self.fwd * f + self.up * u) * co


def huong(o, tu, nhin):
    """Quay đối tượng `o` (đèn, máy quay) ttại `tu` nhìn về `nhin`."""
    o.rotation_euler = (vec(nhin) - vec(tu)).to_track_quat('-Z', 'Y').to_euler()


def den(sc, ten, kind, vi_tri, mau, nang, size=0.1, nhin=None, spot=None, blend=0.5, bong=True, vol=1.0, dac=1.0):
    """Một đèn Blender. kind POINT | SPOT | AREA | SUN. mau hex hoặc bộ (r,g,b) tuyến tính.
    nang: W (SUN: W/m²). size: bán kính POINT/SPOT, cạnh AREA, góc SUN (độ). spot: góc nón (độ).
    vol: hệ số tương tác với sương khối (0 = đèn không tạo tia). dac: hệ số phản xạ khuếch tán/bóng loáng."""
    d = bpy.data.lights.new(ten, kind)
    d.color = hexrgb(mau)[:3] if isinstance(mau, str) else mau
    d.energy = nang
    d.use_shadow = bong
    d.volume_factor = vol
    d.specular_factor = dac
    if kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    elif kind == 'AREA':
        d.shape = 'SQUARE'
        d.size = size
    elif kind == 'SUN':
        d.angle = math.radians(size)
    if kind == 'SPOT' and spot:
        d.spot_size = math.radians(spot)
        d.spot_blend = blend
    o = bpy.data.objects.new(ten, d)
    o.location = vec(vi_tri)
    if nhin is not None and kind != 'POINT':
        huong(o, vi_tri, nhin)
    sc.collection.objects.link(o)
    return o


def vat_lieu_sang(ten, mau, manh=3.0):
    """Vật liệu tự phát sáng (màn hình, bóng đèn, nút bấm, neon). manh > 1 thì quầng sáng hậu kỳ sẽ nở."""
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    p.inputs['Roughness'].default_value = 1.0
    p.inputs['Emission Color'].default_value = hexrgb(mau)
    p.inputs['Emission Strength'].default_value = manh
    return m


def vien_mat(doi_tuong, mau='#FFE2A8', manh=2.0, mu=3.0, de_quy=True):
    """Viền sáng mép (rim) ở mức vật liệu: thêm phát sáng theo Fresnel (mép nhìn nghiêng sáng, giữa mặt không) vào mọi
    vật liệu Principled của đối tượng (và con cháu). Bổ sung cho đèn viền của preset `can-mat`: đèn viền cho ánh sáng đổi theo
    hướng, còn Fresnel cho viền đều ôm mép dù nhân vật xoay. mu cao = viền mảnh (3–6); manh = độ sáng viền (2–6 để bloom nở).
    Bỏ qua vật liệu đã tự phát sáng (màn hình, bóng đèn). Trả về số vật liệu đã thêm viền (đã có viền thì cập nhật)."""
    n = 0
    xong = set()
    ds = [doi_tuong] + (list(doi_tuong.children_recursive) if de_quy else [])
    for o in ds:
        for slot in getattr(o, 'material_slots', []):
            m = slot.material
            if m is None or m.name in xong or not m.use_nodes:
                continue
            xong.add(m.name)
            nt = m.node_tree
            p = nt.nodes.get('Principled BSDF')
            if p is None:
                continue
            cu = nt.nodes.get('vien-mat-mu')
            if cu is None:
                if p.inputs['Emission Strength'].default_value > 0.0 or p.inputs['Emission Strength'].is_linked:
                    continue
                lw = nt.nodes.new('ShaderNodeLayerWeight')
                lw.name = 'vien-mat-lw'
                lw.inputs['Blend'].default_value = 0.5
                dao = nt.nodes.new('ShaderNodeMath')
                dao.operation = 'SUBTRACT'
                dao.inputs[0].default_value = 1.0
                nt.links.new(lw.outputs['Facing'], dao.inputs[1])
                cu = nt.nodes.new('ShaderNodeMath')
                cu.name = 'vien-mat-mu'
                cu.operation = 'POWER'
                nt.links.new(dao.outputs[0], cu.inputs[0])
                nhan = nt.nodes.new('ShaderNodeMath')
                nhan.name = 'vien-mat-manh'
                nhan.operation = 'MULTIPLY'
                nt.links.new(cu.outputs[0], nhan.inputs[0])
                nt.links.new(nhan.outputs[0], p.inputs['Emission Strength'])
            # Layer Weight 'Facing' = 1 ở giữa mặt, 0 ở mép; viền = (1 - Facing)^mu
            nt.nodes['vien-mat-mu'].inputs[1].default_value = mu
            nt.nodes['vien-mat-manh'].inputs[1].default_value = manh
            p.inputs['Emission Color'].default_value = hexrgb(mau)
            n += 1
    return n

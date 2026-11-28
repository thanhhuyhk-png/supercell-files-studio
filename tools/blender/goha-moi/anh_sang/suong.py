"""Sương khối (volume) có tia sáng cho Eevee.

Trong Eevee, volume của thế giới lan vô hạn và nuốt cả trời; nên sương là một hộp volume bao quanh bối cảnh.
Tia sáng (god rays) xuất hiện khi có đèn SPOT/POINT mạnh chiếu xuyên hộp (đèn có volume_factor > 0).
"""
import bmesh
import bpy

from .nen import hexrgb, vec


def suong_khoi(sc, mat_do=0.01, mau='#8FA8D8', tam=(0, 0, 2), co=(16, 16, 6), bat_doi=0.55, tan_xa_do=None, ten='suong'):
    """Hộp sương. mat_do: 0,003 mỏng như bụi, 0,01 phòng lớn có tia, 0,03 sương dày. bat_doi: anisotropy (0..0,9),
    càng cao tia càng tập trung về phía ánh sáng đi tới. co: kích thước hộp (m) — phải bao hết bối cảnh và máy quay
    để không thấy mép hộp. Trả về đối tượng hộp (đổi mật độ bằng `dat_mat_do`)."""
    for o in [o for o in sc.objects if o.name.startswith(ten)]:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(ten)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=co, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(ten, me)
    sc.collection.objects.link(o)
    o.location = vec(tam)
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = hexrgb(mau)
    v.inputs['Density'].default_value = mat_do
    v.inputs['Anisotropy'].default_value = bat_doi
    nt.links.new(v.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    me.materials.append(m)
    o.visible_shadow = False
    o['mat_do_goc'] = mat_do
    ee = sc.eevee
    ee.use_volumetric_shadows = True
    ee.use_volume_custom_range = True
    ee.volumetric_end = max(ee.volumetric_end, min(max(co) * 1.5, 60))
    return o


def dat_mat_do(o, mat_do):
    """Đổi mật độ sương (có thể đặt theo khung để sương dày lên/loãng đi)."""
    v = o.active_material.node_tree.nodes['Principled Volume']
    v.inputs['Density'].default_value = mat_do


def tia_sang(sc, spot_obj, mat_do_tia=1.0):
    """Làm một đèn SPOT tạo tia rõ hơn: tăng tương tác với sương. 0 = không tạo tia."""
    spot_obj.data.volume_factor = mat_do_tia
    return spot_obj

"""Look-dev library for the "Sinh tồn 365" sample frames. The toon look itself (materials, patterns, fire, signs,
Kenney props, compositor) moved into the engine as tools/blender/goha3d/toon.py on 07/11/2026; this module re-exports
it for the sample-frame scripts and keeps the helpers only they use (re-dressed named characters, crowd prototypes).

    sys.path.insert(0, <this dir>); import phong_cach as pc
"""
import sys
from pathlib import Path

import bpy

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / 'tools' / 'blender' / 'goha3d'))
import chung  # noqa: E402,F401
import nhan_vat as nv  # noqa: E402
import toon as _tn  # noqa: E402  (the module; `toon` itself is the flat-material function)
from toon import *  # noqa: E402,F401,F403
from toon import _lin4, _obj, _TOON, _KEN  # noqa: E402,F401
from nhan_vat import tron  # noqa: E402,F401

MAT_MOI = GOC / 'studio' / 'out' / 'sinh-ton-365' / 'khung-mau' / 'mat'
COL = None  # scene collection (set by moi())
VAI = nv.CAST_TOON
TEN_VAI = nv.TEN_VAI
AO_NAM, AO_NU, DA, TOC = nv.AO_NAM_T, nv.AO_NU_T, nv.DA_T, nv.TOC_T
_MAU_DD = {}


def moi():
    """Empty the factory scene and forget every cache (materials, Kenney models, crowd prototypes), so a second call
    in the same Blender session starts clean."""
    global COL
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for bo in (bpy.data.collections, bpy.data.meshes, bpy.data.materials, bpy.data.actions, bpy.data.curves):
        for d in list(bo):
            if d.users == 0:
                bo.remove(d)
    COL = bpy.context.scene.collection
    nv._MAT.clear()
    _tn.reset()
    _MAU_DD.clear()
    return bpy.context.scene


def _mat(ai, bieu):
    for p in (MAT_MOI / f'{ai}-{bieu}.png', nv.MAT_DIR / f'{ai}-{bieu}.png'):
        if p.exists():
            return p
    return nv.tim_mat(ai, bieu)


def vai_chinh(ten, loc, huong=0.0, bieu='smile', tu_the=None, phu_kien=True):
    """A named character, re-dressed (palette + pattern + identity props), toon materials. Returns nv's dict."""
    L = {**nv.CAST[ten], **nv.CAST_TOON[ten]}
    if not phu_kien:
        L['phu_kien'] = []
    a = nv.tao(ten, loc, huong, look=L, lod=0, mat_png=_mat(L['mat'], bieu))
    if not nv.TOON:  # with GOHA_LOOK=toon nv.tao has dressed it already
        _tn.mac_vai(a, 0)
    a['ten_vai'] = ten
    if tu_the:
        nv.tu_the(a, tu_the)
    for o in a['col'].objects:
        o['nv'] = ten
    return a


def dam_dong_mau(phe, k, bieu=None, tu_the=None):
    """Prototype crowd member k of a side (lod 1, patterned), built once in a hidden collection."""
    key = (phe, k, bieu, tu_the)
    if key in _MAU_DD:
        return _MAU_DD[key]
    col = bpy.data.collections.new(f'dd-{phe}-{k}-{bieu}-{tu_the}')
    bpy.context.scene.collection.children.link(col)  # evaluated while built: the hair's face cut needs it
    look = nv.dam_dong_look(phe, k)
    look.pop('hv', None)
    look.pop('phu_kien', None)
    kieu, c1, c2 = (AO_NU if phe == 'nu' else AO_NAM)[k % 8]
    look.update(ao=c1, da=DA[(k * 5) % 6], toc=TOC[k % 5], quan=['#2A3A66', '#3A2A5A', '#2A2A2A', '#4A3A6A'][k % 4],
                giay=['#F6F0E6', '#4A3428', '#E0D8F0'][k % 3], vien='#FFF4DC')
    b = bieu or ['laugh', 'smile', 'laugh', 'determined', 'smile', 'tender'][k % 6]
    a = nv.tao(f'dd{phe}{k}{bieu}{tu_the}', (0, 0, 0), 0, look=look, lod=1, col=col, mat_png=_mat('stranger', b))
    if kieu != 'tron':
        m = hoa_van(kieu, c1, c2, None, 7.0)  # noqa: F405
        for o in a['parts']:
            if '.than' in o.name:
                o.data.materials.clear()
                o.data.materials.append(m)
    if k % 4 == 3:  # a leaf hat on every fourth prototype: lighter tops in a crowd seen from above, and Vietnamese
        _tn.PHU_KIEN['non-la'](a, 1)
    nv.tu_the(a, tu_the or ['dung', 'cuoi', 'dung', 'vay', 'dung', 'chi-tay', 'cuoi', 'ngoc-len'][k % 8])
    bpy.context.scene.collection.children.unlink(col)  # only its instances render
    _MAU_DD[key] = col
    return col


def dat(col, loc, rz, s=1.0, ten='dd'):
    e = bpy.data.objects.new(f'{ten}-{len(bpy.data.objects)}', None)
    e.instance_type = 'COLLECTION'
    e.instance_collection = col
    e.location = loc
    e.rotation_euler.z = rz
    e.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    return e

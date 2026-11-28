"""Script thử một thế giới: dựng, đặt ma-nơ-canh, đèn tạm, render các máy gợi ý.

    blender -b --factory-startup --python-exit-code 1 -P thu.py -- --gioi phong_ngu_viet [--may toan,can] [--res 50]
            [--samples 48] [--tag vong1] [--out <thư mục>] [--bien-the <json>] [--bang-mau <json>] [--tex <json>] [--troi 90]

Ghi <out>/<gioi>/<tag>-<may>.png; --troi N: render N+1 khung máy trôi (kq['may']['troi']) vào <out>/<gioi>/troi-<tag>/.
Mọi thứ trong file này là của script thử: đèn tạm gắn thuộc tính den_tam, nền trời + bloom là hậu kỳ tạm (phần D sẽ thay).
"""
import json
import sys
import time
from pathlib import Path

import bpy

AQ = Path(__file__).resolve().parent
sys.path.insert(0, str(AQ.parent))
import the_gioi  # noqa: E402
from the_gioi import loi  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(ten, mac_dinh=None, kieu=str):
    return kieu(argv[argv.index(ten) + 1]) if ten in argv else mac_dinh


GIOI = arg('--gioi')
MAY = arg('--may', 'toan,can').split(',')
RES = arg('--res', 50, int)
SAMPLES = arg('--samples', 48, int)
TAG = arg('--tag', 'thu')
OUT = Path(arg('--out', str(loi.GOC / 'studio' / 'out' / 'goha-moi' / 'the-gioi'))) / GIOI
BIEN_THE = json.loads(arg('--bien-the', '{}'))
BANG_MAU = json.loads(arg('--bang-mau', '{}'))
TEX = json.loads(arg('--tex', '{}'))
TROI = arg('--troi', 0, int)


def cai_render():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = RES
    sc.render.fps = 30
    ee = sc.eevee
    ee.taa_render_samples = SAMPLES
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_volumetric_shadows = True
    ee.volumetric_samples = 48
    try:
        ee.shadow_pool_size = '2048'
    except (AttributeError, TypeError):
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    return sc


def troi_tam(sc, mau, cuong_do=0.15):
    w = bpy.data.worlds.new('troi-tam')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = loi.hexrgb(mau)
    bg.inputs['Strength'].default_value = cuong_do
    sc.world = w


def bloom_tam(sc, nguong=1.2, do=0.3):
    sc.render.use_compositing = True
    nt = bpy.data.node_groups.new('hau-ky-tam', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    vao = nt.nodes.new('CompositorNodeRLayers')
    g = nt.nodes.new('CompositorNodeGlare')
    for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
        try:
            g.inputs[k].default_value = v
        except (TypeError, KeyError):
            g.inputs[k].default_value = 'Fog Glow' if k == 'Type' else v
    if 'Threshold' in g.inputs:
        g.inputs['Threshold'].default_value = nguong
    if 'Strength' in g.inputs:
        g.inputs['Strength'].default_value = do
    if 'Size' in g.inputs:
        g.inputs['Size'].default_value = 0.7
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = nt.nodes.new('NodeGroupOutput')
    nt.links.new(vao.outputs['Image'], g.inputs['Image'])
    nt.links.new(g.outputs['Image'], out.inputs[0])


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = cai_render()
    mod = the_gioi.module(GIOI)
    kq = mod.dung(BIEN_THE or None, BANG_MAU or None, TEX or None)
    loi.bat_dau('thu-' + GIOI)  # collection riêng cho ma-nơ-canh + đèn tạm
    for c in kq['cho_dung']:
        loi.ma_nom(c['ten'], c['vi_tri'], c.get('xoay_z', 0), tu_the=c.get('tu_the', 'dung'))
    mod.den_tam(kq)
    troi_tam(sc, loi.BANG_MAU_MAC_DINH['nen'], kq.get('troi_tam_cuong_do', 0.15))
    bloom_tam(sc, **kq.get('bloom_tam', {}))
    OUT.mkdir(parents=True, exist_ok=True)
    for k in MAY:
        g = kq['may'][k]
        loi.may_theo_goi_y(g, ten='cam-' + k)
        sc.render.filepath = str(OUT / f'{TAG}-{k}.png')
        sc.frame_set(g.get('khung') or kq.get('khung_chup', 1))
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f'THOI-GIAN {GIOI}/{k}: {time.time() - t0:.1f}s ở {RES}% ({SAMPLES} mẫu)', flush=True)
    if TROI:
        g = kq['may']['troi']
        a, b = g['tu'], g['den']
        cam = loi.may(a['vi_tri'], a['nhin'], a.get('tieu_cu', 35), a.get('f', 2.8), a.get('lay_net'), 'cam-troi')
        sc.frame_start, sc.frame_end = 1, TROI + 1
        loi.may_troi(cam, a['vi_tri'], b['vi_tri'], TROI, 1, a['nhin'], b['nhin'])
        d = OUT / f'troi-{TAG}'
        d.mkdir(exist_ok=True)
        sc.render.filepath = str(d / 'f_')
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        print(f'THOI-GIAN {GIOI}/troi: {(time.time() - t0) / (TROI + 1):.2f}s mỗi khung ở {RES}% ({TROI + 1} khung)', flush=True)
    if '--luu-blend' in argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f'{TAG}.blend'))


main()

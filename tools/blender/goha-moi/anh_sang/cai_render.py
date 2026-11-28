"""Thiết lập render Eevee (Blender 5.x) theo bậc chất lượng, và đo thời gian render."""
import time

import bpy

BAC = {
    #         res%  mẫu  mẫu-sương  ô-sương  RT-scale
    'nhap': (50, 16, 32, '8', '4'),
    'thu': (50, 32, 48, '4', '2'),
    'chot': (100, 64, 64, '4', '1'),
}


def cai_render(sc, bac='thu', w=1920, h=1080, res=None, samples=None, vol=None, dai_ray=None, bong_pool='1024'):
    """Đặt engine Eevee, độ phân giải, số mẫu, raytracing, sương khối.
    bac: 'nhap' (nháp 16 mẫu) | 'thu' (vòng thử 50 %) | 'chot' (ảnh chốt 100 %). res/samples/vol ghi đè từng giá trị.
    Màu/view/hậu kỳ do `hau_ky` hoặc `ap_preset` đặt, không đặt ở đây."""
    r, s, v, tile, rt = BAC[bac]
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = res or r
    sc.render.fps = 30
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    ee = sc.eevee
    ee.taa_render_samples = samples or s
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = tile
    ee.volumetric_samples = vol or v
    ee.use_volume_custom_range = True  # không đặt thì sương trải theo cả clip_end của máy: vài mẫu dùng hết cho xa, sương nhạt như không có
    ee.volumetric_start = 0.2
    ee.volumetric_end = 30
    try:
        ee.ray_tracing_options.resolution_scale = dai_ray or rt
        ee.shadow_pool_size = bong_pool
    except (AttributeError, TypeError) as e:
        print(f'CANH-BAO cai_render: {e}', flush=True)
    return sc


def render_khung(sc, duong_dan, khung=None):
    """Render một khung ra PNG, trả về số giây đã dùng (gồm hậu kỳ)."""
    if khung is not None:
        sc.frame_set(khung)
    sc.render.filepath = str(duong_dan)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    return time.perf_counter() - t0

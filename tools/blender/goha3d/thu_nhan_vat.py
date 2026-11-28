"""Test stills for the 3D A·B characters, to judge the look before any shot is built.

  blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/thu_nhan_vat.py -- <shot> <out.png> [--res 50]
  shot: xoay (the "you" character at 0°, 35°, 90°, 180° on a studio floor) | dan (the six named cast, posed) |
        cancanh (close-up of "you", for the face and the paper hair)
Prints RESULT {...}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402

import chung  # noqa: E402
import nhan_vat as nv  # noqa: E402


def san_studio():
    m = nv.vat_lieu('#2E1E18', 'giay')
    bpy.ops.mesh.primitive_plane_add(size=60)
    bpy.context.active_object.data.materials.append(m)
    # a cyclorama wall behind, so the rim light has something dark to read against
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 12, 10), rotation=(1.5708, 0, 0))
    bpy.context.active_object.data.materials.append(nv.vat_lieu('#3A2630', 'giay'))
    chung.bau_troi('#2A1A24', '#4A3040', 0.4)
    # warm key from the front-left, violet rim from behind-right, soft fill
    chung.den('AREA', (-3.5, -4.5, 4.5), '#FFD9A8', 450, 3, nhin=(0, 0, 1.1))
    chung.den('AREA', (3.5, 4.0, 3.2), '#9C88E0', 700, 2.5, nhin=(0, 0, 1.3))
    chung.den('AREA', (4, -5, 1.5), '#C8A0B0', 60, 4, nhin=(0, 0, 1.0))


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    if len(argv) < 2:
        raise SystemExit(__doc__)
    shot, out = argv[0], Path(argv[1]).resolve()
    res = int(argv[argv.index('--res') + 1]) if '--res' in argv else 50
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = chung.cai_render(res)
    san_studio()
    if shot == 'xoay':
        for i, g in enumerate((0, 35, 90, 180)):
            a = nv.tao(f'ban{i}', ((i - 1.5) * 1.1, 0, 0), g, look=nv.CAST['ban'])
            nv.tu_the(a, 'dung')
        chung.may((0, -9.5, 1.15), (0, 0, 0.95), lens=50, fstop=None)
    elif shot == 'dan':
        dan = [('anh-gym', 'vac', 'determined'), ('anh-bep', 'cam-vat', 'smile'), ('ban', 'vay', 'smile'),
               ('co-ay', 'dung', 'tender'), ('chi-truong', 'chi-tay', 'determined'), ('chi-tho', 'cuoi', 'laugh')]
        for i, (ten, tt, bc) in enumerate(dan):
            a = nv.tao(ten, ((i - 2.5) * 1.05, 0.3 * abs(i - 2.5), 0), -10 * (i - 2.5), bieu=bc)
            nv.tu_the(a, tt)
        chung.may((0, -10, 1.3), (0, 0.4, 0.95), lens=45, fstop=None)
    elif shot == 'cancanh':
        a = nv.tao('ban', (0, 0, 0), 25, bieu='smile')
        nv.tu_the(a, 'dung')
        chung.may((-0.35, -1.6, 1.5), (0, 0, 1.38), lens=60, fstop=2.8)
    elif shot == 'thumb':
        # the "you" character pointing, on a transparent background, portrait frame: a cut-out for YouTube thumbnails
        for o in [o for o in bpy.data.objects if o.type == 'MESH']:
            bpy.data.objects.remove(o)
        a = nv.tao('ban', (0, 0, 0), float(argv[argv.index('--huong') + 1]) if '--huong' in argv else -40, look=nv.look_vai('ban'),
                   bieu=argv[argv.index('--bieu') + 1] if '--bieu' in argv else 'laugh')
        nv.tu_the(a, argv[argv.index('--tu') + 1] if '--tu' in argv else 'chi-tay')
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1200, 1600, 100
        sc.render.film_transparent = True
        sc.render.use_compositing = False  # the look's post (vignette, glow) would paint over the transparent background
        chung.may((-0.2, -3.6, 1.0), (-0.2, 0, 0.92), lens=50, fstop=None)
    else:
        raise SystemExit(f'unknown shot {shot}')
    chung.tat_bong_vat_sang()
    sc.render.filepath = str(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print('RESULT ' + json.dumps({'shot': shot, 'out': str(out), 'res': res}))


main()

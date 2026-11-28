"""Prop gallery: every hero prop of dao_cu.py laid out on sand under late-afternoon light, to judge them by eye.

  blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/thu_dao_cu.py -- <out.png> [--res 60] [--chi day-thung,ba-lo]
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402

import chung  # noqa: E402
import dao  # noqa: E402
import dao_cu as dc  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = Path(argv[0]).resolve()
    res = int(argv[argv.index('--res') + 1]) if '--res' in argv else 60
    ten = argv[argv.index('--chi') + 1].split(',') if '--chi' in argv else list(dc.TAO)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = chung.cai_render(res, 48, 32)
    dao.khoi('san', (40, 40, 0.2), (0, 0, -0.1), dao.cat_vl('#B88A62'), 0)
    chung.bau_troi('#33267A', '#F2A47E', 0.55)
    chung.den('SUN', (10, -20, 14), '#FFCC90', 4.5, 2.0, nhin=(0, 0, 0))
    chung.den('AREA', (0, -6, 5), '#FFE2C4', 120, 6, nhin=(0, 0, 0))
    cot = 5
    buoc = 1.5
    for k, t in enumerate(ten):
        x = (k % cot - (cot - 1) / 2) * buoc
        y = (k // cot) * buoc
        dc.tao(t, (x, y, 0), 0.25, 'nam' if k % 2 else 'nu', k)
        f = chung.font_dam()
        cu = bpy.data.curves.new(f'nhan{k}', 'FONT')
        cu.body, cu.font, cu.size, cu.align_x = t, f, 0.12, 'CENTER'
        o = bpy.data.objects.new(f'nhan{k}', cu)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, y - 0.55, 0.005)
        cu.materials.append(dao.vl('#2A1A1E', 0.6, ten='nhan'))
    hang = (len(ten) + cot - 1) // cot
    tam = (0, (hang - 1) * buoc / 2, 0)
    chung.may((0, tam[1] - 5.2 - hang * 0.6, 3.6 + hang * 0.5), (0, tam[1] + 0.2, 0), 40, None)
    sc.render.filepath = str(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print('RESULT ' + json.dumps({'out': str(out), 'so': len(ten)}))


main()

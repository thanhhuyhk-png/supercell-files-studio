"""Asset sheet renders of the toon look (GOHA_LOOK=toon is forced here): the six named characters from the front,
the side and the back, the hero props and set-kit pieces, and the acting library on one character.

    blender -b --factory-startup --python-exit-code 1 -P tools/blender/goha3d/to_soi.py -- <out dir> [samples] [vai|dao-cu|tu-the ...]
Writes <out>/vai-truoc.png, vai-nghieng.png, vai-sau.png, dao-cu.png, tu-the.png (1920x1080). The wide set views come
from animatic.py itself (see the report); the sheet is put together by ghep_to_soi.py.
"""
import math
import os
import sys
from pathlib import Path

os.environ['GOHA_LOOK'] = 'toon'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import chung  # noqa: E402
import dao  # noqa: E402
import dao_cu  # noqa: E402
import dien  # noqa: E402
import kho  # noqa: E402
import nhan_vat as nv  # noqa: E402
import toon  # noqa: E402

VAI = ['ban', 'co-ay', 'anh-gym', 'anh-bep', 'chi-truong', 'chi-tho']
TU_THE = ['om-dau', 'gio-hai-tay', 'chi-manh', 'khoanh-tay', 'chong-nanh', 'ngoi-phich', 'quy', 'nga-ngua', 'vay',
          'nhun-vai', 'om-nhau', 'dap-tay', 'chay']


def moi():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dao.reset()
    toon.reset()
    toon.cau_hinh(**toon.TOON_GIO['ngay'])


def san(mau_nen='#2A2040', mau_san='#4A3A5E'):
    """A studio: a floor and a back wall in dark violet (the look's dark set), a warm key, a cool fill, a sky."""
    toon.hop('san', (60, 40, 0.1), (0, 8, -0.05), toon.toon(mau_san, 'san'), 0)
    toon.hop('tuong', (60, 0.1, 20), (0, 14, 10), toon.toon(mau_nen, 'tuong'), 0)
    chung.bau_troi('#2A2040', '#3A2E50', 0.5)
    chung.den('SUN', (0, -10, 10), '#FFE2C0', 3.0, 2.0, nhin=(1.5, 0, 0))
    chung.den('AREA', (-6, -6, 4), '#9A88E8', 300, 6, nhin=(0, 0, 1), bong=False)


def chup(out, sc, ten, samples):
    toon.toon_tat_ca()
    sc.render.filepath = str(out / ten)
    bpy.ops.render.render(write_still=True)


def vai(out, samples):
    """Six roles in a row, three views (front, 90 degrees, back): the same scene, three cameras."""
    for goc, ten in ((0, 'vai-truoc.png'), (90, 'vai-nghieng.png'), (180, 'vai-sau.png')):
        moi()
        san()
        ten_root = []
        for i, k in enumerate(VAI):
            a = nv.tao(k, ((i - 2.5) * 0.95, 0, 0), goc, look=nv.look_vai(k), lod=0, bieu='smile')
            nv.tu_the(a, 'dung')
            ten_root.append(a['ten'])
        chung.may((0, -7.6, 1.2), (0, 0, 0.92), 40, None)
        sc = chung.cai_render(100, samples, 16, vai=ten_root)
        chup(out, sc, ten, samples)


def dao_cu_(out, samples):
    """Hero props and set-kit pieces in rows, with their tags and boards."""
    moi()
    san('#2E2440', '#5A4A6E')
    hang = [['ba-lo', 'can-nuoc', 'dua', 'day-thung', 'phao-do', 'khan-tim', 'non-la', 'am-nhom'],
            ['ca-kho', 'muoi', 'go', 'lich', 'be-nuoc', 'luoi', 'bat', 'ga']]
    for r, row in enumerate(hang):
        for i, k in enumerate(row):
            o = dao_cu.tao(k, ((i - 3.5) * 1.05, -1.2 + r * 1.6, 0), 0.3, 'nam', i + 10 * r)
            o.scale = (1.2, 1.2, 1.2) if k not in ('be-nuoc', 'luoi', 'go') else (0.6, 0.6, 0.6)
    # kit pieces behind: a market stall with its board and tags, a tent, a board and a tally post, a torch, bunting
    b = kho.Bo({'canh': 1, 'chu_canh': {}}, 'hoang-hon', 'bai-nam', (0, 0), 0, 'nam', [], (0, -30, 1), (0, 0, 1))
    b.p = lambda dx, dy, nuoc=False, r=0.5: Vector((dx, dy, 0.0))
    kho.sap_cho(b, -4.2, 4.6, ['CHỢ ĐỔI'], '#D8503A', ('muoi', 'dua', 'can-nuoc'), ('MUỐI', 'DỪA', 'NƯỚC'))
    kho.leu(b, 0.2, 6.0)
    kho.bang(b, 3.6, 4.2, ['ĐẢO NAM'])
    kho.vach(b, 5.0, 4.0, 12)
    kho.duoc(b, 6.2, 4.6)
    kho.day_co(b, (-1.8, 6.4), (2.2, 6.6), den=3)
    toon.lua('lua-mau', (2.0, 3.0, 0), 0.8, seed=3, den=True, khoi_cao=2.0)
    toon.kenney('pirate-kit', 'crate', (-6.6, 3.2, 0), 0.4, 1.0, bang='#E07A3A', nhuom=0.2)
    toon.kenney('pirate-kit', 'barrel', (6.8, 2.4, 0), 0.0, 1.0, bang='#E07A3A', nhuom=0.2)
    chung.may((0, -10.5, 4.2), (0, 2.2, 0.9), 32, None)
    sc = chung.cai_render(100, samples, 16)
    chup(out, sc, 'dao-cu.png', samples)


def tu_the(out, samples):
    """The acting library: each named pose on 'bạn' (hugs and high fives in pairs with 'cô ấy'), its name on the floor;
    two rows, one render each."""
    for hang in (0, 1):
        _tu_the_hang(out, samples, hang)


def _tu_the_hang(out, samples, hang):
    moi()
    san()
    m_chu = toon.toon('#FFE6B0', 'nhan')
    for i, t in enumerate(TU_THE):
        r, c = divmod(i, 7)
        if r != hang:
            continue
        x, y = (c - 3) * 1.45, 0.0
        toon.chu(f'nhan{i}', t, (x, -0.7, 0.01), 0.22, m_chu, rot=(math.radians(70), 0, 0))
        a = nv.tao(f'p{i}', (x, y, 0), 0, look=nv.look_vai('ban'), lod=0,
                   bieu={'om-dau': 'shock', 'gio-hai-tay': 'laugh', 'nga-ngua': 'shock', 'quy': 'tender'}.get(t, 'determined'))
        nv.tu_the(a, t)
        if t in ('om-nhau', 'dap-tay'):
            b2 = nv.tao(f'q{i}', (x + 0.38, y + 0.35, 0), 180 + 40, look=nv.look_vai('co-ay'), lod=0, bieu='laugh')
            nv.tu_the(b2, t)
            a['j']['root'].rotation_euler.z = math.radians(40)
    chung.may((0, -10.5, 1.6), (0, 0.3, 0.75), 32, None)
    sc = chung.cai_render(100, samples, 16)
    chup(out, sc, f'tu-the-{hang + 1}.png', samples)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = Path(argv[0]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    samples = int(argv[1]) if len(argv) > 1 else 32
    chi = argv[2:] or ['vai', 'dao-cu', 'tu-the']  # optional: render only these parts
    if 'vai' in chi:
        vai(out, samples)
    if 'dao-cu' in chi:
        dao_cu_(out, samples)
    if 'tu-the' in chi:
        tu_the(out, samples)
    print('TO-SOI xong', out, dien.DONG_TAC)


main()

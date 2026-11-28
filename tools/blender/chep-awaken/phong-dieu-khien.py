"""Bài chép nội bộ (không đăng): phòng điều khiển "Mission Control" của awaken, khung s032.

Hai chế độ trong một file:
  - Trong Blender:  blender -b --factory-startup --python-exit-code 1 -P phong-dieu-khien.py -- --vong 1 [--res 100] [--anim]
  - Ngoài Blender (python thường): --tex  (vẽ ảnh cho màn hình, bằng PIL)   |  --post N  (ghép overlay, so mẫu, đo số)
"""
import math
import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'studio' / 'out' / 'chep-awaken' / 'phong-dieu-khien'
TEX = OUT / 'tex'
MAU = ROOT / 'studio' / 'out' / 'chep-awaken' / 'goc' / 's032.jpg'
FONT = ROOT / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'
FONT2 = ROOT / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf'
BLENDER = '<THU_MUC_TOOLS>/Blender/blender.exe'

try:
    import bpy
    from mathutils import Vector, Euler
    TRONG_BLENDER = True
except ImportError:
    TRONG_BLENDER = False


# ---------------------------------------------------------------- PIL: ảnh cho màn hình, overlay, so mẫu, đo
def _pil():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    return Image, ImageDraw, ImageFont, ImageFilter


def f(path, size):
    _, _, ImageFont, _ = _pil()
    return ImageFont.truetype(str(path), size)


TEAL = (46, 214, 186)


def ve_man_hinh():
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    TEX.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(7)
    W, H = 512, 360

    def nen(d):
        d.rectangle([0, 0, W, H], fill=(8, 14, 24))
        for x in range(0, W, 16):
            d.line([x, 0, x, H], fill=(14, 26, 38))

    # biểu đồ cột (3 biến thể)
    for k in range(3):
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); nen(d)
        n = 9 + k
        bw = (W - 80) // n
        for i in range(n):
            h = rnd.randint(40, 270) if k else int(60 + i * 24)
            c = TEAL if (i + k) % 5 else (120, 235, 215)
            d.rectangle([40 + i * bw, H - 30 - h, 40 + i * bw + bw - 10, H - 30], fill=c)
        im.save(TEX / f'bar{k}.png')
    # radar (2)
    for k in range(2):
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); nen(d)
        cx, cy = W // 2 + (k * 20 - 10), H // 2
        for r in (150, 115, 80, 45, 12):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=TEAL, width=4)
        d.line([cx - 150, cy, cx + 150, cy], fill=(40, 120, 110), width=2)
        d.line([cx, cy - 150, cx, cy + 150], fill=(40, 120, 110), width=2)
        d.pieslice([cx - 150, cy - 150, cx + 150, cy + 150], -70 - 40 * k, -20 - 40 * k, fill=(40, 170, 150))
        for _ in range(4):
            a = rnd.random() * 6.28; r = rnd.randint(30, 130)
            d.ellipse([cx + r * math.cos(a) - 5, cy + r * math.sin(a) - 5, cx + r * math.cos(a) + 5, cy + r * math.sin(a) + 5], fill=(255, 255, 255))
        im.save(TEX / f'radar{k}.png')
    # danh sách (2)
    for k in range(2):
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); nen(d)
        for i in range(8):
            y = 40 + i * 38
            d.ellipse([34, y - 7, 48, y + 7], outline=TEAL, width=3)
            d.rectangle([70, y - 5, 70 + rnd.randint(150, 400), y + 5], fill=(80, 215, 195) if i % 3 else (150, 240, 225))
        im.save(TEX / f'list{k}.png')
    # sóng (2)
    for k in range(2):
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); nen(d)
        pts = []
        y = H // 2
        for x in range(20, W - 20, 6):
            y = max(90, min(H - 90, y + rnd.randint(-22, 22)))
            pts.append((x, y))
        d.line(pts, fill=(235, 245, 245), width=4)
        for gy in range(40, H, 40):
            d.line([0, gy, W, gy], fill=(18, 34, 46))
        im.save(TEX / f'wave{k}.png')

    # dải đèn LED trên mép bàn
    im = Image.new('RGB', (1024, 64), (14, 24, 52)); d = ImageDraw.Draw(im)
    cols = [(255, 140, 90), (255, 220, 110), (130, 200, 255), (255, 255, 255), (255, 140, 90), (255, 210, 120)]
    for i in range(0, 1024, 80):
        d.rectangle([i + 14, 22, i + 56, 40], fill=cols[(i // 80) % len(cols)])
    im.save(TEX / 'led.png')

    # màn hình lớn (cửa + mặt trăng + sao)
    W2, H2 = 2048, 900
    im = Image.new('RGB', (W2, H2)); px = im.load()
    for y in range(H2):
        t = y / H2
        for x in range(W2):
            px[x, y] = (int(24 + 20 * t + 10 * (x / W2)), int(26 + 18 * t), int(78 + 40 * t))
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = rnd.randint(0, W2), rnd.randint(0, H2); r = rnd.choice([2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 200, 235))
    dx0, dx1, dy0 = 760, 1290, 130
    d.rounded_rectangle([dx0, dy0, dx1, H2 + 200], radius=60, fill=(224, 226, 245))
    d.rounded_rectangle([dx0 + 38, dy0 + 38, dx1 - 38, H2 + 200], radius=34, fill=(6, 6, 12))
    mx, my = (dx0 + dx1) // 2, 330
    d.ellipse([mx - 55, my - 55, mx + 55, my + 55], fill=(205, 210, 245))
    d.ellipse([mx - 28, my - 70, mx + 85, my + 42], fill=(6, 6, 12))
    d.text((60, 52), 'EYES · LIVE', font=f(FONT, 38), fill=(120, 230, 215))
    d.ellipse([W2 - 215, 56, W2 - 195, 76], fill=(255, 70, 80))
    d.text((W2 - 185, 50), 'REC', font=f(FONT, 38), fill=(255, 70, 80))
    im.save(TEX / 'bigscreen.png')

    # biển "ngày không quyết định tệ" bên trái
    im = Image.new('RGB', (512, 360), (236, 238, 246)); d = ImageDraw.Draw(im)
    d.text((256, 70), 'DAYS WITHOUT A', font=f(FONT, 46), fill=(30, 34, 60), anchor='mm')
    d.text((256, 125), 'BAD DECISION', font=f(FONT, 46), fill=(30, 34, 60), anchor='mm')
    d.rounded_rectangle([196, 175, 316, 320], radius=18, fill=(24, 24, 40))
    d.text((256, 250), '0', font=f(FONT, 120), fill=(240, 60, 60), anchor='mm')
    im.save(TEX / 'bien.png')

    # bia phi tiêu
    S = 512
    im = Image.new('RGB', (S, S), (10, 10, 14)); d = ImageDraw.Draw(im)
    c = S // 2
    for i, (r, col) in enumerate([(250, (20, 20, 20)), (225, (40, 150, 90)), (180, (235, 225, 190)), (150, (200, 40, 50)), (110, (235, 225, 190)), (80, (40, 150, 90)), (30, (200, 40, 50))]):
        d.ellipse([c - r, c - r, c + r, c + r], fill=col)
    for a in range(0, 360, 18):
        d.line([c, c, c + 240 * math.cos(math.radians(a)), c + 240 * math.sin(math.radians(a))], fill=(25, 25, 25), width=3)
    im.save(TEX / 'phitieu.png')

    # giấy note vàng
    im = Image.new('RGB', (256, 256), (248, 232, 110)); d = ImageDraw.Draw(im)
    try:
        ft = ImageFont.truetype('C:/Windows/Fonts/segoepr.ttf', 62)
    except OSError:
        ft = f(FONT, 60)
    d.text((128, 128), 'push it', font=ft, fill=(40, 40, 60), anchor='mm')
    im.save(TEX / 'note.png')

    # lưới sàn (ô 1 m)
    G = 512
    im = Image.new('RGB', (G, G), (4, 12, 22)); d = ImageDraw.Draw(im)
    for w, col in ((6, (8, 50, 52)), (2, (40, 190, 170))):
        d.rectangle([0, 0, G - 1, G - 1], outline=col, width=w)
    im.save(TEX / 'luoi.png')

    # sọc vàng-đen quanh bệ (tuần hoàn theo chiều ngang)
    im = Image.new('RGB', (2048, 128), (14, 14, 14)); px = im.load()
    for y in range(128):
        for x in range(2048):
            if ((x + y) // 64) % 2 == 0:
                px[x, y] = (238, 196, 30)
    im.save(TEX / 'soc.png')


def ve_overlay():
    """Chữ 2D: tiêu đề cắt mép trên + bảng điểm. 1920x1080 RGBA."""
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    ov = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    glow = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov); g = ImageDraw.Draw(glow)
    for dd, col in ((g, (170, 220, 220, 200)), (d, (205, 215, 220, 255))):
        dd.text((966, 4), 'MISSION CONTROL', font=f(FONT, 48), fill=col, anchor='mm')
    d.rounded_rectangle([825, 26, 1095, 78], radius=26, fill=(8, 10, 22, 235), outline=(70, 80, 110, 255), width=2)
    d.text((865, 52), '1', font=f(FONT, 34), fill=(240, 240, 245, 255), anchor='mm')
    d.text((919, 52), 'HIS', font=f(FONT2, 22), fill=(60, 215, 190, 255), anchor='mm')
    d.line([960, 38, 960, 66], fill=(90, 100, 130, 255), width=2)
    d.text((998, 52), 'HERS', font=f(FONT2, 22), fill=(235, 90, 110, 255), anchor='mm')
    d.text((1055, 52), '0', font=f(FONT, 34), fill=(240, 240, 245, 255), anchor='mm')
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    out = Image.alpha_composite(glow, ov)
    out.save(OUT / 'overlay.png')
    return out


def do_so(arr):
    import numpy as np
    a = arr.astype('float32') / 255.0
    mx = a.max(axis=2); mn = a.min(axis=2)
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return dict(sang=float(y.mean()), toi=float((y < 0.08).mean() * 100), dam=float(((s > 0.35) & (mx > 0.25)).mean() * 100), bao_hoa=float(s.mean()))


def post(n):
    import numpy as np
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    ov = ve_overlay()
    raw = Image.open(OUT / f'raw{n}.png').convert('RGBA').resize((1920, 1080))
    full = Image.alpha_composite(raw, ov).convert('RGB')
    full.save(OUT / f'vong{n}.png')
    mau = Image.open(MAU).convert('RGB')
    sm, sv = do_so(np.array(mau)), do_so(np.array(full))
    cap = Image.new('RGB', (3840, 1080 + 60), (0, 0, 0))
    cap.paste(mau, (0, 0)); cap.paste(full, (1920, 0))
    d = ImageDraw.Draw(cap)
    t = lambda s: f'Y={s["sang"]:.3f}  Y<0.08: {s["toi"]:.1f}%  dam: {s["dam"]:.1f}%  bao hoa: {s["bao_hoa"]:.2f}'
    d.text((20, 1090), 'MAU  ' + t(sm), font=f(FONT2, 30), fill=(255, 255, 255))
    d.text((1940, 1090), f'VONG {n}  ' + t(sv), font=f(FONT2, 30), fill=(255, 255, 255))
    cap.resize((1920, 570)).save(OUT / f'so-vong{n}.jpg', quality=90)
    print('MAU', t(sm)); print('BAN', t(sv))


# ---------------------------------------------------------------- Blender
if TRONG_BLENDER:
    def hexrgb(h, a=1.0):
        h = h.lstrip('#')
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
        return (*lin, a)

    def nap_anh(ten):
        return bpy.data.images.load(str(TEX / ten), check_existing=True)

    def mat(ten, mau='#202030', tho=0.6, kim=0.0, phat=None, ps=0.0, anh=None, coat=0.0, lap=None, anh_phat=None, alpha=None):
        m = bpy.data.materials.new(ten)
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = hexrgb(mau)
        p.inputs['Roughness'].default_value = tho
        p.inputs['Metallic'].default_value = kim
        if coat:
            p.inputs['Coat Weight'].default_value = coat
            p.inputs['Coat Roughness'].default_value = 0.05
        if phat:
            p.inputs['Emission Color'].default_value = hexrgb(phat)
            p.inputs['Emission Strength'].default_value = ps
        if anh:
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = nap_anh(anh)
            t.interpolation = 'Linear'
            if lap:
                tc = nt.nodes.new('ShaderNodeTexCoord')
                mp = nt.nodes.new('ShaderNodeMapping')
                mp.inputs['Scale'].default_value = lap
                nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
                nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            if anh_phat:  # ảnh là ánh sáng tự phát
                p.inputs['Base Color'].default_value = (0, 0, 0, 1)
                nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
                p.inputs['Emission Strength'].default_value = ps
            else:
                nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
        return m

    def gan(o, m, mượt=True):
        o.data.materials.append(m)
        if mượt and o.type == 'MESH':
            for pl in o.data.polygons:
                pl.use_smooth = True
        return o

    def vat(loai, ten, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), m=None, cha=None, bevel=0.0, **kw):
        if loai == 'cube':
            bpy.ops.mesh.primitive_cube_add(size=1)
        elif loai == 'sphere':
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
        elif loai == 'cyl':
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1, depth=1)
        elif loai == 'plane':
            bpy.ops.mesh.primitive_plane_add(size=1)
        elif loai == 'torus':
            bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('R', 1), minor_radius=kw.get('r', 0.05), major_segments=48, minor_segments=12)
        o = bpy.context.active_object
        o.name = ten
        o.scale = sc
        o.rotation_euler = rot
        if cha is not None:
            o.parent = cha
        o.location = loc
        if bevel:
            b = o.modifiers.new('bv', 'BEVEL')
            b.width = bevel
            b.segments = 3
        if m is not None:
            gan(o, m, loai != 'cube' or bool(bevel))
        return o

    def trong(ten, loc=(0, 0, 0), rot=(0, 0, 0), cha=None):
        o = bpy.data.objects.new(ten, None)
        bpy.context.scene.collection.objects.link(o)
        if cha is not None:
            o.parent = cha
        o.location = loc
        o.rotation_euler = rot
        return o

    def den(loai, loc, mau, nang, co=0.3, nhin=None, goc=None, khoi=True):
        d = bpy.data.lights.new(loai, loai)
        d.color = hexrgb(mau)[:3]
        d.energy = nang
        if loai == 'AREA':
            d.size = co
        elif loai in ('POINT', 'SPOT'):
            d.shadow_soft_size = co
        if loai == 'SPOT':
            d.spot_size = math.radians(goc or 50)
            d.spot_blend = 0.7
        o = bpy.data.objects.new(loai, d)
        o.location = loc
        if nhin is not None:
            o.rotation_euler = (Vector(nhin) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)
        return o

    # ---- nhân vật đồ bay
    def phi_hanh_gia(ten, vt, yaw, co=1.0, mat_vest=None, mat_dau=None, mat_mat=None, mat_g=None, mat_den=None, mat_dai=None):
        r = trong(ten, loc=vt, rot=(0, 0, yaw))
        r.scale = (co, co, co)
        d = {'root': r}
        vat('sphere', ten + '-chau', (0, 0, 0.95), (0.2, 0.14, 0.14), m=mat_vest, cha=r)
        d['than'] = vat('sphere', ten + '-than', (0, 0, 1.26), (0.21, 0.145, 0.28), m=mat_vest, cha=r)
        vat('torus', ten + '-dai', (0, 0, 1.0), (1, 0.8, 1), m=mat_dai, cha=r, R=0.185, r=0.022)
        vat('sphere', ten + '-co', (0, 0, 1.52), (0.075, 0.075, 0.07), m=mat_den, cha=r)
        pd = trong(ten + '-dau', (0, 0, 1.76), cha=r)
        d['dau'] = pd
        vat('sphere', ten + '-cau', (0, 0, 0), (0.265, 0.265, 0.265), m=mat_dau, cha=pd)
        d['mat'] = []
        for sx in (-1, 1):
            e = vat('sphere', ten + '-mat', (sx * 0.085, -0.252, 0.035), (0.04, 0.022, 0.068), m=mat_mat, cha=pd)
            d['mat'].append(e)
        for sx in (-1, 1):
            # chân
            hip = trong(ten + '-hong', (sx * 0.1, 0, 0.92), cha=r)
            vat('cyl', ten + '-dui', (0, 0, -0.2), (0.085, 0.085, 0.4), m=mat_vest, cha=hip, bevel=0.03)
            vat('cyl', ten + '-ong', (0, 0, -0.6), (0.075, 0.075, 0.4), m=mat_vest, cha=hip, bevel=0.03)
            vat('cube', ten + '-ung', (0, -0.04, -0.87), (0.13, 0.26, 0.1), m=mat_den, cha=hip, bevel=0.03)
            # tay
            vai = trong(ten + '-vai', (sx * 0.24, 0, 1.42), cha=r)
            vat('sphere', ten + '-vai-c', (0, 0, 0), (0.085, 0.085, 0.085), m=mat_vest, cha=vai)
            vat('cyl', ten + '-tay1', (0, 0, -0.16), (0.062, 0.062, 0.32), m=mat_vest, cha=vai, bevel=0.025)
            kh = trong(ten + '-khuyu', (0, 0, -0.32), cha=vai)
            vat('cyl', ten + '-tay2', (0, 0, -0.15), (0.058, 0.058, 0.3), m=mat_vest, cha=kh, bevel=0.025)
            vat('sphere', ten + '-tayg', (0, 0, -0.33), (0.07, 0.07, 0.07), m=mat_den, cha=kh)
            d['vai' + ('P' if sx < 0 else 'T')] = vai   # P = tay phải của nhân vật (x âm khi nhìn thẳng)
            d['khuyu' + ('P' if sx < 0 else 'T')] = kh
        return d

    def huong_tay(nv, ben, mt):
        """Quay trục vai để cánh tay thẳng chỉ về điểm mt (toạ độ thế giới)."""
        bpy.context.view_layer.update()
        vai = nv['vai' + ben]
        vt = vai.matrix_world.translation
        dh = (nv['root'].matrix_world.inverted().to_3x3() @ (Vector(mt) - vt)).normalized()
        vai.rotation_euler = Vector((0, 0, -1)).rotation_difference(dh).to_euler()
        nv['khuyu' + ben].rotation_euler = (0, 0, 0)

    # ---- dựng cảnh
    def dung(res, vong, ket_cau=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'BLENDER_EEVEE'
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        sc.render.resolution_percentage = res
        sc.render.fps = 30
        ee = sc.eevee
        ee.taa_render_samples = 48
        ee.use_raytracing = True
        ee.use_shadows = True
        ee.use_volumetric_shadows = True
        ee.volumetric_tile_size = '4'
        ee.volumetric_samples = 48
        ee.volumetric_end = 60
        try:
            ee.shadow_pool_size = '1024'
        except (AttributeError, TypeError):
            pass
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.exposure = float(os.environ.get('GOHA_EXPO', '0'))
        sc.render.image_settings.file_format = 'PNG'

        # thế giới tối
        w = bpy.data.worlds.new('troi'); w.use_nodes = True
        w.node_tree.nodes['Background'].inputs['Color'].default_value = hexrgb('#05070f')
        w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.04
        sc.world = w

        # vật liệu dùng chung
        M = dict(
            suit=mat('suit', '#2fc9ad', 0.5, phat='#1fb89c', ps=0.25, coat=0.15),
            dau=mat('dau', '#06060b', 0.06, coat=1.0),
            mat=mat('matw', '#ffffff', 0.4, phat='#ffffff', ps=2.0),
            den=mat('den', '#101018', 0.45),
            dai=mat('dai', '#1a1d28', 0.4, kim=0.5),
            ban=mat('ban', '#070b1a', 0.55, kim=0.3),
            vien=mat('vien', '#16296a', 0.35, kim=0.2),
            thanh=mat('thanh', '#101a38', 0.6, kim=0.2),
            tuong=mat('tuong', '#0a1020', 0.9),
            san=mat('san', '#071420', 0.25, kim=0.0, anh='luoi.png', lap=(60, 60, 1), phat='#ffffff', ps=0.0),
            ka=mat('ka', '#9aa7b8', 0.25, kim=0.9),
            baza=mat('baza', '#0e2038', 0.3, kim=0.7, phat='#2a8cff', ps=0.15),
            thanbe=mat('thanbe', '#08080c', 0.55),
            soc=mat('soc', '#ffffff', 0.5, anh='soc.png', anh_phat=True, ps=0.9),
            nut=mat('nut', '#ff6030', 0.12, phat='#ff3d12', ps=2.2, coat=1.0),
            note=mat('note', '#f8e86e', 0.8, anh='note.png', phat='#f8e86e', ps=0.1),
            led=mat('led', '#ffffff', 0.5, anh='led.png', anh_phat=True, ps=1.4),
            vienxanh=mat('vienxanh', '#5ff0d8', 0.3, phat='#5ff0d8', ps=3.0),
            vienrb=mat('vienrb', '#e8fffa', 0.3, phat='#dffff8', ps=4.0),
            sao=mat('sao', '#ffffff', 0.5, phat='#cfd8ff', ps=2.5),
        )
        # sàn: lưới tự phát (đặt thêm nối ảnh vào Emission)
        nt = M['san'].node_tree
        p = nt.nodes['Principled BSDF']
        timg = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
        mul.inputs['Scale'].default_value = 1.6
        nt.links.new(timg.outputs['Color'], mul.inputs[0])
        nt.links.new(mul.outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 0.28
        p.inputs['Base Color'].default_value = hexrgb('#05101a')

        # sàn
        vat('plane', 'san', (0, 0, 0), (60, 60, 1), m=M['san'])
        # tường sau + hai bên (tối)
        vat('plane', 'tuong-sau', (0, 11, 6), (40, 12, 1), rot=(math.pi / 2, 0, 0), m=M['tuong'])
        vat('plane', 'tuong-T', (13, 2, 6), (40, 12, 1), rot=(math.pi / 2, 0, math.pi / 2), m=M['tuong'])
        vat('plane', 'tuong-P', (-13, 2, 6), (40, 12, 1), rot=(math.pi / 2, 0, math.pi / 2), m=M['tuong'])

        # bệ nút
        vat('cyl', 'de', (0, 0, 0.05), (0.95, 0.95, 0.1), m=M['baza'], bevel=0.02)
        vat('cyl', 'than-be', (0, 0, 0.5), (0.56, 0.56, 0.8), m=M['thanbe'], bevel=0.01)
        soc = vat('cyl', 'soc', (0, 0, 0.98), (0.575, 0.575, 0.3), m=M['soc'])
        vat('cyl', 'vanh', (0, 0, 1.17), (0.66, 0.66, 0.1), m=M['ka'], bevel=0.02)
        nut = vat('sphere', 'nut', (0, 0, 1.2), (0.52, 0.52, 0.3), m=M['nut'])
        # giấy note dán trên thân bệ (hướng ra phía máy quay, lệch phải)
        vat('plane', 'note', (0.3, -0.555, 0.62), (0.26, 0.26, 1), rot=(math.pi / 2, 0, math.radians(8)), m=M['note'])

        # bàn điều khiển cong hai tầng
        n, R1, R2 = 11, 3.5, 4.3
        for i in range(n):
            th = math.radians(-58 + 116 * i / (n - 1))
            for tang, R, zb in ((1, R1, 0.0), (2, R2, 0.0)):
                pv = trong(f'seg{tang}{i}', (R * math.sin(th), 0.6 + R * math.cos(th), 0), (0, 0, -th))
                wd = 2 * R * math.sin(math.radians(116 / (n - 1)) / 2) * 1.04
                if tang == 1:
                    vat('cube', 'bàn', (0, 0, 0.5), (wd, 0.85, 1.0), m=M['ban'], cha=pv, bevel=0.03)
                    vat('cube', 'bàn-gờ', (0, -0.05, 1.03), (wd, 0.9, 0.12), m=M['vien'], cha=pv, bevel=0.02)
                    vat('plane', 'led', (0, -0.52, 1.03), (wd * 0.95, 0.07, 1), rot=(math.pi / 2, 0, 0), m=M['led'], cha=pv)
                    zs = 1.5
                else:
                    vat('cube', 'bàn2', (0, 0, 0.95), (wd, 0.85, 1.9), m=M['ban'], cha=pv, bevel=0.03)
                    vat('cube', 'bàn2-gờ', (0, -0.05, 1.93), (wd, 0.9, 0.12), m=M['vien'], cha=pv, bevel=0.02)
                    vat('plane', 'led2', (0, -0.52, 1.93), (wd * 0.95, 0.07, 1), rot=(math.pi / 2, 0, 0), m=M['led'], cha=pv)
                    zs = 2.42
                # màn hình nghiêng ra sau
                ten = ['bar0', 'radar0', 'wave0', 'bar1', 'list0', 'wave1', 'radar1', 'bar2', 'list1'][(i + tang * 3) % 9]
                mh = mat('mh', '#000000', 0.4, anh=ten + '.png', anh_phat=True, ps=0.8)
                vat('plane', 'mh', (0, 0.12, zs), (wd * 0.92, 0.7, 1), rot=(math.radians(75), 0, 0), m=mh, cha=pv)
                vat('cube', 'mh-khung', (0, 0.14, zs), (wd * 0.96, 0.03, 0.78), rot=(math.radians(-15), 0, 0), m=M['den'], cha=pv)
        # bục hai bên (mép sáng)
        for sx in (-1, 1):
            vat('cube', 'buc', (sx * 8.2, 5.2, 0.35), (7.6, 3.2, 0.7), m=M['thanh'])
            vat('cube', 'buc-mep', (sx * 8.2, 3.6, 0.72), (7.6, 0.06, 0.05), m=M['vienrb'])

        # màn hình lớn
        mb = mat('mbig', '#000000', 0.4, anh='bigscreen.png', anh_phat=True, ps=1.0)
        vat('plane', 'man-lon', (0, 5.8, 4.5), (7.4, 3.2, 1), rot=(math.pi / 2, 0, 0), m=mb)
        for (lx, lz, sx_, sz_) in ((0, 6.7, 6.9, 0.05), (0, 3.7, 6.9, 0.05)):
            vat('cube', 'vien', (lx, 5.78, 2.9 if lz < 5 else 6.1), (7.5, 0.04, 0.05), m=M['vienxanh'])
        for sx in (-1, 1):
            vat('cube', 'vien-d', (sx * 3.725, 5.78, 4.5), (0.05, 0.04, 3.25), m=M['vienxanh'])

        # biển trái, bia phi tiêu phải
        vat('plane', 'bien', (-5.6, -0.6, 2.4), (2.0, 1.4, 1), rot=(math.pi / 2, 0, math.radians(30)), m=mat('bien', '#ffffff', 0.7, anh='bien.png', phat='#ffffff', ps=0.25))
        vat('cyl', 'phitieu', (6.6, 0.2, 2.5), (0.7, 0.7, 0.05), rot=(math.pi / 2, 0, math.radians(-30)), m=mat('pt', '#ffffff', 0.6, anh='phitieu.png', phat='#ffffff', ps=0.35))

        # nhân vật
        mk = lambda ten, vt, yaw, co=0.92: phi_hanh_gia(ten, vt, yaw, co, M['suit'], M['dau'], M['mat'], None, M['den'], M['dai'])
        chief = mk('chief', (0.98, -0.62, 0), math.radians(-35), 1.0)
        cv = [mk('c1', (-1.9, 2.6, 0), math.radians(180 + 8)),
              mk('c2', (1.55, 2.9, 0), math.radians(180 - 12)),
              mk('c3', (5.6, 3.5, 0.7), math.radians(180 - 28)),
              mk('c4', (7.8, -1.8, 0), math.radians(180 - 60), 1.0),
              mk('c5', (-3.9, 0.8, 0), math.radians(180 + 40), 0.92),
              mk('c6', (3.4, 1.4, 0), math.radians(140))]
        # mắt cười của chief + tai nghe
        for e in chief['mat']:
            e.scale = (0.042, 0.02, 0.05)
        for sx in (-1, 1):
            vat('sphere', 'cat-mat', (sx * 0.085, -0.256, -0.006), (0.05, 0.03, 0.045), m=M['dau'], cha=chief['dau'])
        vat('torus', 'tai-nghe', (0, 0, 0), (1, 0.4, 1.05), rot=(math.pi / 2, 0, 0), m=M['dai'], cha=chief['dau'], R=0.28, r=0.014)
        vat('sphere', 'tai-T', (0.275, 0, 0), (0.045, 0.07, 0.07), m=M['dai'], cha=chief['dau'])
        vat('sphere', 'led-do', (0.04, -0.27, 0.15), (0.015, 0.015, 0.015), m=mat('do', '#ff0000', phat='#ff2020', ps=6), cha=chief['dau'])
        # mắt của người quay lưng: ẩn không cần, (mắt nằm phía trước = quay lưng không thấy)

        # sao li ti trong không khí
        rnd = random.Random(3)
        for i in range(90):
            r = 0.006 + rnd.random() * 0.01
            vat('sphere', 'sao', (rnd.uniform(-9, 9), rnd.uniform(-7, 9), rnd.uniform(0.3, 7)), (r, r, r), m=M['sao'])

        # sương khối
        bpy.ops.mesh.primitive_cube_add(size=1)
        sg = bpy.context.active_object; sg.name = 'suong'
        sg.scale = (30, 30, 12); sg.location = (0, 2, 6)
        m = bpy.data.materials.new('suong'); m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes['Principled BSDF'])
        v = nt.nodes.new('ShaderNodeVolumePrincipled')
        v.inputs['Color'].default_value = hexrgb('#5aa8b8')
        v.inputs['Density'].default_value = float(os.environ.get('GOHA_SUONG', '0.006'))
        v.inputs['Anisotropy'].default_value = 0.35
        nt.links.new(v.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
        sg.data.materials.append(m)
        sg.visible_shadow = False

        # đèn
        E = float(os.environ.get('GOHA_DEN', '1'))
        den('POINT', (0, -0.1, 2.4), '#ff6a30', 180 * E, co=0.3)                       # ấm: nút
        den('AREA', (0, 5.8, 4.8), '#6a6cff', 200 * E, co=6, nhin=(0, -2, 1.0))       # màn lớn đổ xuống
        den('AREA', (-5.5, -3.0, 1.8), '#22d6b8', 90 * E, co=3, nhin=(-1.5, 0, 0))    # vũng teal trái
        den('AREA', (5.5, -3.0, 1.8), '#2a50ff', 110 * E, co=3, nhin=(1.5, 0, 0))      # vũng xanh phải
        den('SPOT', (-4.5, -4.5, 8.5), '#3affd8', 2200 * E, co=0.4, nhin=(-1.2, 0.5, 0.3), goc=30)   # tia sáng
        den('SPOT', (4.0, 4.5, 8.5), '#7a8cff', 1200 * E, co=0.4, nhin=(1.4, -0.5, 0.3), goc=30)
        den('POINT', (1.8, -2.2, 2.8), '#8ff0e0', 160 * E, co=0.3)                     # viền mép chief
        for s in cv:
            pass

        # máy quay
        cd = bpy.data.cameras.new('cam')
        cd.lens = 30
        cd.clip_end = 400
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = 5.6
        cam = bpy.data.objects.new('cam', cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.location = (0.15, -8.2, 4.1)
        nhin = Vector((0.1, 1.5, 2.45))
        cam.rotation_euler = (nhin - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cd.dof.focus_distance = (Vector((0.5, 0, 1.2)) - cam.location).length

        # hậu kỳ: bloom
        sc.render.use_compositing = True
        nt = bpy.data.node_groups.new('toa-sang', 'CompositorNodeTree')
        sc.compositing_node_group = nt
        vao = nt.nodes.new('CompositorNodeRLayers')
        g = nt.nodes.new('CompositorNodeGlare')
        for k, v in (('Type', 'Bloom'), ('Quality', 'High')):
            try:
                g.inputs[k].default_value = v
            except (TypeError, KeyError):
                g.inputs[k].default_value = 'Fog Glow' if k == 'Type' else v
        if 'Threshold' in g.inputs:
            g.inputs['Threshold'].default_value = float(os.environ.get('GOHA_NGUONG', '1.0'))
        if 'Strength' in g.inputs:
            g.inputs['Strength'].default_value = float(os.environ.get('GOHA_GLARE', '0.4'))
        if 'Size' in g.inputs:
            g.inputs['Size'].default_value = 0.55
        nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        out = nt.nodes.new('NodeGroupOutput')
        nt.links.new(vao.outputs['Image'], g.inputs['Image'])
        nt.links.new(g.outputs['Image'], out.inputs[0])

        return sc, cam, chief, cv, nut

    # ---- tư thế + chuyển động
    def tu_the(chief, cv, t, nut):
        """t = giây (0..3). Đặt tư thế các nhân vật tại thời điểm t."""
        ph = nut.location
        # chief: tay phải vươn tới nút, chạm lúc 1.6–2.0 s; tay trái chống hông
        cao = 1.56 + 0.04 * math.sin(t * 5) * 0
        chạm = 0.0
        if 1.5 <= t <= 2.1:
            chạm = math.sin((t - 1.5) / 0.6 * math.pi)
        muctieu = (0.22, -0.12, 1.57 + 0.18 - 0.13 * chạm)
        huong_tay(chief, 'P', muctieu)
        chief['khuyuP'].rotation_euler = (-0.35 + 0.1 * chạm, 0, 0)
        chief['vaiT'].rotation_euler = (0.25, 0, math.radians(-38))
        chief['khuyuT'].rotation_euler = (0, math.radians(112), 0)
        nut.location.z = 1.2 - 0.07 * chạm
        # thở + quay đầu nhẹ
        s = 1 + 0.012 * math.sin(t * 2.6)
        chief['root'].scale = (1.0, 1.0, 1.0 * s)
        chief['dau'].rotation_euler = (0, 0, math.radians(28 + 5 * math.sin(t * 1.1)))
        # chớp mắt
        for e in chief['mat']:
            e.scale.z = 0.05 * (0.15 if (0.95 < t < 1.05 or 2.4 < t < 2.5) else 1)
        for k, nv in enumerate(cv):
            ph_ = k * 1.3
            nv['root'].scale.z = nv['root'].scale.x * (1 + 0.012 * math.sin(t * 2.4 + ph_))
            nv['dau'].rotation_euler = (math.radians(-8 + 3 * math.sin(t * 0.9 + ph_)), 0, math.radians(8 * math.sin(t * 0.8 + ph_)))
            for ben in ('P', 'T'):
                nv['vai' + ben].rotation_euler = (math.radians(-62 + 10 * math.sin(t * 3.0 + ph_ + (ben == 'T'))), 0, math.radians(10 if ben == 'T' else -10))
                nv['khuyu' + ben].rotation_euler = (math.radians(-40 + 12 * math.sin(t * 4 + ph_)), 0, 0)
        # c3 (bên phải, trên bục) vẫy tay
        c3 = cv[2]
        c3['vaiT'].rotation_euler = (0, 0, math.radians(-150 + 12 * math.sin(t * 6)))
        c3['khuyuT'].rotation_euler = (0, math.radians(-30 + 15 * math.sin(t * 6)), 0)
        # c4, c6: tay buông / chống
        for nv in (cv[3], cv[5]):
            for ben in ('P', 'T'):
                nv['vai' + ben].rotation_euler = (0, 0, math.radians(8 if ben == 'T' else -8))
                nv['khuyu' + ben].rotation_euler = (math.radians(-12), 0, 0)

    def may_quay(cam, t):
        k = t / 3.0
        # máy hạ cẩu chậm về phía nút
        cam.location = (0.15 - 0.2 * k, -8.2 + 1.4 * k, 4.1 - 0.5 * k)
        nhin = Vector((0.1 + 0.05 * k, 1.5, 2.45 - 0.05 * k))
        cam.rotation_euler = (nhin - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.dof.focus_distance = (Vector((0.5, 0, 1.2)) - cam.location).length

    def chinh():
        a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
        g = lambda k, d=None: a[a.index(k) + 1] if k in a else d
        vong = int(g('--vong', 1))
        res = int(g('--res', 100))
        if not (TEX / 'bar0.png').exists():
            subprocess.check_call(['python', str(Path(__file__).resolve()), '--tex'])
        sc, cam, chief, cv, nut = dung(res, vong)
        import time
        if '--anim' in a:
            fr = OUT / 'frames'
            fr.mkdir(exist_ok=True)
            sc.render.filepath = ''
            t0 = time.time()
            for i in range(90):
                t = i / 30
                tu_the(chief, cv, t, nut)
                may_quay(cam, t)
                sc.render.filepath = str(fr / f'f{i:03d}.png')
                bpy.ops.render.render(write_still=True)
                print(f'KHUNG {i} {time.time() - t0:.1f}s', flush=True)
            print(f'TONG {time.time() - t0:.1f}s / 90 khung', flush=True)
        else:
            t = float(g('--t', 1.0))
            tu_the(chief, cv, t, nut)
            may_quay(cam, t * 0.0)  # khung tĩnh: máy ở vị trí đầu (khớp mẫu)
            sc.render.filepath = str(OUT / f'raw{vong}.png')
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f'RENDER {time.time() - t0:.1f}s', flush=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'canh.blend'))


if __name__ == '__main__':
    if TRONG_BLENDER:
        chinh()
    else:
        a = sys.argv[1:]
        if '--tex' in a:
            ve_man_hinh()
        elif '--post' in a:
            post(int(a[a.index('--post') + 1]))

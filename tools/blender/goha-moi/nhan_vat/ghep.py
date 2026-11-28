"""Ghép ảnh thử nhân vật thành bảng, đo sáng tối, ghép mp4 (Python thường: PIL + numpy + ffmpeg, không cần Blender).

  python ghep.py --vong 1 [--huong banh-bao lat-dat den-long]
Ghi vào studio/out/goha-moi/nhan-vat/<huong>/: bang-a-xoay-vongN.jpg, bang-b-bieu-cam-vongN.jpg, bang-c-bong-den-vongN.jpg,
bang-d-dien-thoai-vongN.jpg, so-vongN.jpg (cận tối cạnh awaken), vongN.png, nhan-vat-3s-vongN.mp4, bang-f-vongN.jpg,
so-do-vongN.json.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'nhan-vat'
AWAKEN = Path('<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s')
FONT = GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'
FONT2 = GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf'
NEN = (24, 18, 28)
TEN_HUONG = {'banh-bao': 'Hướng 1 · Bánh Bao', 'lat-dat': 'Hướng 2 · Lật Đật', 'den-long': 'Hướng 3 · Đèn Lồng'}
TEN_BC = {'vui': 'vui', 'buon': 'buồn', 'so': 'sợ', 'ngac-nhien': 'ngạc nhiên', 'gian': 'giận', 'nguong': 'ngượng'}
TEN_DANG = {'dung': 'đứng', 'vui': 'mừng', 'buon': 'buồn', 'so': 'sợ', 'vay': 'vẫy'}


def font(co, dam=True):
    return ImageFont.truetype(str(FONT if dam else FONT2), co)


def do(anh):
    """Số đo theo brief: Y trung bình, % Y < 0,08, % điểm màu đậm (S > 0,35 và max > 0,25)."""
    a = np.asarray(anh.convert('RGB'), np.float32) / 255
    Y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return dict(y_tb=round(float(Y.mean()), 3), gan_den=round(float((Y < 0.08).mean() * 100), 1),
                mau_dam=round(float(((S > 0.35) & (mx > 0.25)).mean() * 100), 1))


def chu(d, xy, s, co=28, mau=(240, 232, 220), dam=True):
    d.text(xy, s, font=font(co, dam), fill=mau)


def vua(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def bang_a(h, v):
    d0 = RA / h / 'a'
    hang = []
    for g in ('nam', 'nu'):
        hang.append([vua(Image.open(d0 / f'{g}-{a:03d}.png').convert('RGB'), 450) for a in (0, 45, 90, 180)])
    lks = [lk for lk in ('xanh', 'hong', 'tim', 'nau', 'xam') if (d0 / f'nam-look-{lk}.png').exists()]
    o = W_O = 1200 // (2 * len(lks))
    look = [vua(Image.open(d0 / f'{g}-look-{lk}.png').convert('RGB'), round(o * 1.5)) for g in ('nam', 'nu')
            for lk in lks]
    W = 300 * 4
    c = Image.new('RGB', (W, 70 + 450 * 2 + 50 + 225), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN_HUONG[h]} — (a) xoay 4 góc: trước · 3/4 · ngang · sau', 30)
    for r, row in enumerate(hang):
        for k, im in enumerate(row):
            c.paste(im, (k * 300 + (300 - im.width) // 2, 70 + r * 450))
    chu(dr, (20, 70 + 900 + 10), 'Một rig, nhiều Look: ' + ' · '.join(lks) + ' (xam = phe mất màu khi buồn)', 24)
    for k, im in enumerate(look):
        c.paste(im, (k * W_O + (W_O - im.width) // 2, 70 + 900 + 50))
    c.save(RA / h / f'bang-a-xoay-vong{v}.jpg', quality=90)


def bang_b(h, v):
    d0 = RA / h / 'b'
    ds = ('vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong')
    c = Image.new('RGB', (300 * 6, 70 + 2 * 340), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN_HUONG[h]} — (b) 6 biểu cảm (nam trên, nữ dưới)', 30)
    for r, g in enumerate(('nam', 'nu')):
        for k, t in enumerate(ds):
            im = Image.open(d0 / f'{g}-{t}.png').convert('RGB').resize((300, 300), Image.LANCZOS)
            c.paste(im, (k * 300, 70 + r * 340))
            chu(dr, (k * 300 + 12, 70 + r * 340 + 302), TEN_BC[t], 26)
    c.save(RA / h / f'bang-b-bieu-cam-vong{v}.jpg', quality=90)


def bang_c(h, v):
    d0 = RA / h / 'c'
    ds = ('dung', 'vui', 'buon', 'so', 'vay')
    c = Image.new('RGB', (240 * 5, 70 + 2 * 400), (232, 228, 220))
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN_HUONG[h]} — (c) bóng đen: dáng đọc được không cần mặt', 30, (30, 24, 34))
    for r, g in enumerate(('nam', 'nu')):
        for k, t in enumerate(ds):
            im = Image.open(d0 / f'{g}-{t}.png').convert('RGBA')
            a = np.asarray(im)[..., 3] > 127
            sil = np.where(a[..., None], np.array([20, 16, 22], np.uint8), np.array([232, 228, 220], np.uint8))
            sim = vua(Image.fromarray(sil.astype(np.uint8)), 360)
            c.paste(sim, (k * 240 + (240 - sim.width) // 2, 70 + r * 400))
            chu(dr, (k * 240 + 12, 70 + r * 400 + 360), TEN_DANG[t], 24, (30, 24, 34))
    c.save(RA / h / f'bang-c-bong-den-vong{v}.jpg', quality=90)


def bang_d(h, v, so):
    ta = Image.open(RA / h / 'd' / 'khung-1080.png').convert('RGB')
    aw = Image.open(AWAKEN / 's223.jpg').convert('RGB')
    so['d_goha'], so['d_awaken_s223'] = do(ta), do(aw)
    nho = [x.resize((360, 203), Image.LANCZOS) for x in (aw, ta)]
    c = Image.new('RGB', (40 + 360 * 2 + 40 + 720 * 2 + 40, 640), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN_HUONG[h]} — (d) cỡ điện thoại: khung 1920×1080 thu còn 360 px rộng', 28)
    chu(dr, (40, 70), 'awaken s223 (1:1)', 20, dam=False)
    chu(dr, (420, 70), 'Goha (1:1)', 20, dam=False)
    c.paste(nho[0], (40, 100))
    c.paste(nho[1], (420, 100))
    for k, x in enumerate(nho):
        c.paste(x.resize((720, 406), Image.BICUBIC), (820 + k * 740, 100))
    chu(dr, (820, 70), 'cùng ảnh 360 px phóng 2× để soi (awaken | Goha)', 20, dam=False)
    a, g = so['d_awaken_s223'], so['d_goha']
    chu(dr, (40, 530), f"awaken: Y {a['y_tb']} · gần đen {a['gan_den']} % · màu đậm {a['mau_dam']} %", 22, dam=False)
    chu(dr, (40, 570), f"Goha:   Y {g['y_tb']} · gần đen {g['gan_den']} % · màu đậm {g['mau_dam']} %", 22, dam=False)
    c.save(RA / h / f'bang-d-dien-thoai-vong{v}.jpg', quality=90)


def so_e(h, v, so):
    aw = Image.open(AWAKEN / 's001.jpg').convert('RGB')
    so['e_awaken_s001'] = do(aw)
    cat_aw = vua(aw.crop((140, 120, 900, 1080)), 600)
    o = []
    for g in ('nam', 'nu'):
        ta = Image.open(RA / h / 'e' / f'{g}-can-toi.png').convert('RGB')
        so[f'e_goha_{g}'] = do(ta)
        W, H = ta.size
        o.append(vua(ta.crop((int(W * 0.3), int(H * 0.0), int(W * 0.7), H)), 600))
    c = Image.new('RGB', (cat_aw.width + sum(x.width for x in o) + 80, 600 + 130), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN_HUONG[h]} — (e) cận mặt trong tối, một nguồn sáng (màn hình điện thoại)', 28)
    x = 20
    for im, nhan in [(cat_aw, 'awaken s001 (giây 0)')] + [(o[0], 'Goha nam'), (o[1], 'Goha nữ')]:
        c.paste(im, (x, 60))
        chu(dr, (x + 8, 66), nhan, 22)
        x += im.width + 20
    a = so['e_awaken_s001']
    gn = so['e_goha_nam']
    chu(dr, (20, 672), f"awaken s001 cả khung: Y {a['y_tb']} · gần đen {a['gan_den']} % · màu đậm {a['mau_dam']} %   |   "
        f"Goha nam cả khung: Y {gn['y_tb']} · gần đen {gn['gan_den']} % · màu đậm {gn['mau_dam']} %", 20, dam=False)
    c.save(RA / h / f'so-vong{v}.jpg', quality=90)
    Image.open(RA / h / 'e' / 'nam-can-toi.png').save(RA / h / f'vong{v}.png')


def phan_f(h, v):
    d0 = RA / h / 'f' / 'khung'
    if not (d0 / 'f001.png').exists():
        return
    mp4 = RA / h / f'nhan-vat-3s-vong{v}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(d0 / 'f%03d.png'), '-c:v',
                    'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', str(mp4)], check=True)
    ks = [1, 15, 30, 45, 60, 75, 90]
    ims = [Image.open(d0 / f'f{k:03d}.png').convert('RGB').resize((480, 270), Image.LANCZOS) for k in ks]
    c = Image.new('RGB', (480 * 4, 60 + 270 * 2), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN_HUONG[h]} — (f) 3 s 30 fps: thở, chớp mắt, quay đầu, vẫy tay, đi tại chỗ, đổi biểu cảm', 26)
    for i, (k, im) in enumerate(zip(ks, ims)):
        c.paste(im, ((i % 4) * 480, 60 + (i // 4) * 270))
        chu(dr, ((i % 4) * 480 + 8, 60 + (i // 4) * 270 + 6), f'khung {k}', 20, dam=False)
    c.save(RA / h / f'bang-f-vong{v}.jpg', quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vong', type=int, default=1)
    ap.add_argument('--huong', nargs='*', default=['banh-bao', 'lat-dat', 'den-long'])
    a = ap.parse_args()
    for h in a.huong:
        so = {}
        for f in (bang_a, bang_b, bang_c):
            f(h, a.vong)
        bang_d(h, a.vong, so)
        so_e(h, a.vong, so)
        phan_f(h, a.vong)
        (RA / h / f'so-do-vong{a.vong}.json').write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding='utf-8')
        print(h, json.dumps(so, ensure_ascii=False))


if __name__ == '__main__':
    main()

"""Ghép bảng kiểm Đèn Lồng chốt (Python thường + PIL + ffmpeg): studio/out/goha-moi/nhan-vat/den-long-chot/.

  python ghep_chot.py
Ra: bang-xoay.jpg, bang-bieu-cam.jpg, bang-bong-den.jpg, bang-360.jpg, so-can-toi.jpg, ngoi-5s.mp4, di-3s.mp4,
bang-ngoi-5s.jpg, bang-di-3s.jpg, so-do.json.
"""
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from ghep import AWAKEN, NEN, RA, TEN_BC, TEN_DANG, chu, do, vua

D = RA / 'den-long-chot'
TEN = 'Đèn Lồng (chốt, 3D khối)'


def bang_xoay():
    d0 = D / 'xoay'
    hang = [[vua(Image.open(d0 / f'{g}-{a:03d}.png').convert('RGB'), 450) for a in (0, 45, 90, 180)] for g in ('nam', 'nu')]
    lks = [lk for lk in ('xanh', 'hong', 'tim', 'nau', 'xam') if (d0 / f'nam-look-{lk}.png').exists()]
    o = 1200 // (2 * len(lks))
    look = [vua(Image.open(d0 / f'{g}-look-{lk}.png').convert('RGB'), round(o * 1.5)) for g in ('nam', 'nu') for lk in lks]
    c = Image.new('RGB', (1200, 70 + 900 + 50 + round(o * 1.5)), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN} — xoay 4 góc: trước · 3/4 · ngang · sau', 30)
    for r, row in enumerate(hang):
        for k, im in enumerate(row):
            c.paste(im, (k * 300 + (300 - im.width) // 2, 70 + r * 450))
    chu(dr, (20, 980), 'Look theo phe: ' + ' · '.join(lks) + ' (lụa đèn đổi theo màu phe)', 22)
    for k, im in enumerate(look):
        c.paste(im, (k * o + (o - im.width) // 2, 1020))
    c.save(D / 'bang-xoay.jpg', quality=90)


def bang_bieu_cam():
    d0 = D / 'bieu-cam'
    ds = ('vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong')
    c = Image.new('RGB', (300 * 6, 70 + 2 * 340), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN} — 6 biểu cảm: ánh đèn đổi theo cảm xúc (nam xanh trên, nữ hồng dưới)', 28)
    for r, g in enumerate(('nam', 'nu')):
        for k, t in enumerate(ds):
            c.paste(Image.open(d0 / f'{g}-{t}.png').convert('RGB').resize((300, 300), Image.LANCZOS), (k * 300, 70 + r * 340))
            chu(dr, (k * 300 + 12, 70 + r * 340 + 302), TEN_BC[t], 26)
    c.save(D / 'bang-bieu-cam.jpg', quality=90)


def bang_bong():
    d0 = D / 'bong'
    ds = ('dung', 'vui', 'buon', 'so', 'vay')
    c = Image.new('RGB', (240 * 5, 70 + 2 * 400), (232, 228, 220))
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 18), f'{TEN} — bóng đen 5 dáng', 30, (30, 24, 34))
    for r, g in enumerate(('nam', 'nu')):
        for k, t in enumerate(ds):
            a = np.asarray(Image.open(d0 / f'{g}-{t}.png').convert('RGBA'))[..., 3] > 127
            sil = np.where(a[..., None], np.array([20, 16, 22], np.uint8), np.array([232, 228, 220], np.uint8))
            sim = vua(Image.fromarray(sil.astype(np.uint8)), 360)
            c.paste(sim, (k * 240 + (240 - sim.width) // 2, 70 + r * 400))
            chu(dr, (k * 240 + 12, 70 + r * 400 + 360), TEN_DANG[t], 24, (30, 24, 34))
    c.save(D / 'bang-bong-den.jpg', quality=90)


def bang_360(so):
    ta = Image.open(D / 'dt360' / 'khung-1080.png').convert('RGB')
    aw = Image.open(AWAKEN / 's223.jpg').convert('RGB')
    so['dt360_goha'], so['dt360_awaken_s223'] = do(ta), do(aw)
    nho = [x.resize((360, 203), Image.LANCZOS) for x in (aw, ta)]
    c = Image.new('RGB', (40 + 360 * 2 + 40 + 720 * 2 + 40, 620), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN} — cỡ điện thoại: 1920×1080 thu còn 360 px (trái 1:1, phải phóng 2× để soi)', 26)
    c.paste(nho[0], (40, 100))
    c.paste(nho[1], (420, 100))
    for k, x in enumerate(nho):
        c.paste(x.resize((720, 406), Image.BICUBIC), (820 + k * 740, 100))
    chu(dr, (40, 70), 'awaken s223', 20, dam=False)
    chu(dr, (420, 70), 'Goha', 20, dam=False)
    a, g = so['dt360_awaken_s223'], so['dt360_goha']
    chu(dr, (40, 530), f"awaken: Y {a['y_tb']} · gần đen {a['gan_den']} % · màu đậm {a['mau_dam']} %", 22, dam=False)
    chu(dr, (40, 566), f"Goha:   Y {g['y_tb']} · gần đen {g['gan_den']} % · màu đậm {g['mau_dam']} %", 22, dam=False)
    c.save(D / 'bang-360.jpg', quality=90)


def so_can_toi(so):
    aw = Image.open(AWAKEN / 's001.jpg').convert('RGB')
    so['can_toi_awaken_s001'] = do(aw)
    hinh = [(vua(aw.crop((0, 0, 960, 1080)), 600), 'awaken s001')]
    for g in ('nam', 'nu'):
        ta = Image.open(D / 'can-toi' / f'{g}-can-toi.png').convert('RGB')
        so[f'can_toi_goha_{g}'] = do(ta)
        W, H = ta.size
        hinh.append((vua(ta.crop((int(W * 0.22), 0, int(W * 0.78), H)), 600), f'Goha {"nữ" if g == "nu" else "nam"}'))
    c = Image.new('RGB', (sum(h.width for h, _ in hinh) + 20 * (len(hinh) + 1), 600 + 130), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN} — cận tối ngồi giường, điện thoại là nguồn sáng chính', 28)
    x = 20
    for im, nhan in hinh:
        c.paste(im, (x, 60))
        chu(dr, (x + 8, 66), nhan, 22)
        x += im.width + 20
    a, gn = so['can_toi_awaken_s001'], so['can_toi_goha_nam']
    chu(dr, (20, 672), f"awaken s001: Y {a['y_tb']} · gần đen {a['gan_den']} % · màu đậm {a['mau_dam']} %   |   Goha nam: "
        f"Y {gn['y_tb']} · gần đen {gn['gan_den']} % · màu đậm {gn['mau_dam']} %", 20, dam=False)
    c.save(D / 'so-can-toi.jpg', quality=90)


def doan(ten, nhan, ks):
    d0 = D / ten / 'khung'
    if not (d0 / 'f001.png').exists():
        return
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(d0 / 'f%03d.png'), '-c:v',
                    'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', str(D / f'{ten}.mp4')], check=True)
    ims = [Image.open(d0 / f'f{k:03d}.png').convert('RGB').resize((480, 270), Image.LANCZOS) for k in ks]
    c = Image.new('RGB', (480 * 4, 60 + 270 * 2), NEN)
    dr = ImageDraw.Draw(c)
    chu(dr, (20, 14), f'{TEN} — {nhan}', 26)
    for i, (k, im) in enumerate(zip(ks, ims)):
        c.paste(im, ((i % 4) * 480, 60 + (i // 4) * 270))
        chu(dr, ((i % 4) * 480 + 8, 60 + (i // 4) * 270 + 6), f'khung {k}', 20, dam=False)
    c.save(D / f'bang-{ten}.jpg', quality=88)


def main():
    so = {}
    bang_xoay()
    bang_bieu_cam()
    bang_bong()
    bang_360(so)
    so_can_toi(so)
    doan('ngoi-5s', '5 s: bấm điện thoại → ngẩng lên lo → thở dài → ôm gối', [1, 30, 58, 80, 96, 112, 130, 150])
    doan('di-3s', '3 s đi bộ: luôn một chân chạm đất, tay đánh ngược pha', [1, 13, 26, 39, 52, 65, 78, 90])
    (D / 'so-do.json').write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(so, ensure_ascii=False))


if __name__ == '__main__':
    main()

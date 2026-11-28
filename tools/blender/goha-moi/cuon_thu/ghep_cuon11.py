"""Ghép cuộn demo 12 s v11 (từ ghep_cuon10; lớp UI ui-v11-en, hoà tan s2->s3a 4 khung). Bản v8 (chữ tiếng Anh; chuyển s2 -> s3a giữ chữ MOM nguyên trong khung): nối các cảnh Blender, nhoè hướng ở hai đầu cú lia, chồng lớp UI Remotion, mã hoá H.264, đo ảnh.

    python -I ghep_cuon.py            # ra cuon-12s.mp4, luoi.jpg, so-nhip.jpg, so-do.json trong studio/out/goha-moi/cuon-thu/
Số khung mỗi cảnh phải khớp SHOTS trong cuon.py.
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu'
REN = RA / 'render'
UI = RA / 'ui-v11-en'
SUF = '-v11'
AWAKEN = Path('<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s')
W, H, FPS = 1920, 1080, 30

DAN = [('s1', 54), ('s1b', 18), ('s2', 30), ('s3a', 38), ('s3b', 22), ('s4', 66), ('s5', 36), ('s6', 54), ('s7', 42)]
CHUYEN = 4  # v11: hoà tan nhanh hơn (QC 14 #136: 6 khung chồng chữ MOM lên nhân viên trực rối); khung đầu s3a phủ ảnh màn hình điện thoại (khung cuối s2) phóng to dần rồi tan: máy xuyên qua màn hình
# nhoè hướng (độ dài kernel ngang, px) cho các khung cuối s2 và đầu s3a: cú lia nhoè qua mép cắt
NHOE = {}


def duong_khung():
    ds, meta = [], []
    for ten, n in DAN:
        for i in range(n):
            ds.append(REN / (ten + '_v11') / f'f_{i:04d}.png')
            meta.append((ten, i))
    return ds, meta


def doc(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255.0


def do_anh(a):
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx = a.max(-1)
    mn = a.min(-1)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return float(y.mean()), float((y < 0.08).mean() * 100), float(((s > 0.35) & (mx > 0.25)).mean() * 100)


def main():
    ds, meta = duong_khung()
    thieu = [p for p in ds if not p.exists()]
    if thieu:
        sys.exit(f'thiếu {len(thieu)} khung, ví dụ {thieu[0]}')
    mp4 = RA / f'cuon-12s{SUF}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(mp4)],
                          stdin=subprocess.PIPE)
    tb = []
    thumbs = {}
    for k, (p, (ten, i)) in enumerate(zip(ds, meta)):
        a = doc(p)
        L = NHOE.get(ten, {}).get(i)
        if L:
            a = cv2.blur(a, (L, 1), borderType=cv2.BORDER_REPLICATE)
        if ten == 's3a' and i < CHUYEN:
            man = doc(REN / 's2_v11' / 'f_0029.png')
            z = 1.0 + 0.04 * i
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            mz = cv2.warpAffine(man, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
            al = (1 - i / CHUYEN) ** 1.4
            a = a * (1 - al) + mz * al
        # hạt phim: render đã tắt hạt (hạt 4D của hậu kỳ lệch trung bình theo khung gây sáng lên xuống +-2 %); thêm hạt trung bình 0 ở đây,
        # nhân 0,977 để giữ độ sáng trung bình như v8 (hạt cũ có trung bình hơi dưới 1)
        rng = np.random.default_rng(1000 + k)
        a = a * 0.977 * (1.0 + 0.1 * (rng.random(a.shape[:2], dtype=np.float32) - 0.5))[..., None]
        ui = UI / f'element-{k:03d}.png'
        if ui.exists():
            u = np.asarray(Image.open(ui).convert('RGBA'), dtype=np.float32) / 255.0
            al = u[..., 3:4]
            a = a * (1 - al) + u[..., :3] * al
        a8 = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
        ff.stdin.write(a8.tobytes())
        tb.append(do_anh(a))
        if k % 12 == 0 or k % 30 == 0 or k % 3 == 0:
            thumbs[k] = Image.fromarray(a8).resize((480, 270), Image.LANCZOS)
    ff.stdin.close()
    ff.wait()
    tb = np.array(tb)
    cat = []
    k = 0
    for ten, n in DAN:
        cat.append(k)
        k += n
    # soát nhấp nháy: nhảy tương đối của Y trung bình giữa hai khung liền > 8 % mà không phải mép cắt/khung nhoè
    loi, nhoe_kh = [], set()
    k = 0
    for ten, n in DAN:
        for i in NHOE.get(ten, {}):
            nhoe_kh.add(k + i)
        k += n
    for k in range(1, len(tb)):
        if k in cat:
            continue
        d = abs(tb[k, 0] - tb[k - 1, 0]) / max(tb[k - 1, 0], 1e-6)
        if d > 0.08:
            loi.append((k, round(float(d) * 100, 1), 'chuyển' if (cat[3] <= k <= cat[3] + CHUYEN) else 'LỖI'))
    # awaken s001-s012
    aw = [do_anh(doc(AWAKEN / f's{s:03d}.jpg')) for s in range(1, 13)]
    aw = np.array(aw)
    # mine tại cùng giây (khung 30*s) và cả cuộn
    sec = np.array([tb[min(359, s * 30)] for s in range(12)])
    so = {
        'awaken_s001_s012': [round(float(x), 3) for x in aw.mean(0)],
        'cuon_ca_cuon': [round(float(x), 3) for x in tb.mean(0)],
        'cuon_moi_giay': [round(float(x), 3) for x in sec.mean(0)],
        'y_tung_khung_min_max': [round(float(tb[:, 0].min()), 3), round(float(tb[:, 0].max()), 3)],
        'mep_cat_khung': cat[1:],
        'nhay_Y_gt_8pct': loi,
        'y_tung_canh': {ten: round(float(tb[c:c + n, 0].mean()), 3) for (ten, n), c in zip(DAN, cat)},
    }
    json.dump(so, open(RA / f'so-do{SUF}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for sh in range(2):
        g2 = Image.new('RGB', (240 * 8, 135 * 8))
        for j in range(64):
            k = (sh * 64 + j) * 3
            if k < 360:
                g2.paste(thumbs[k].resize((240, 135)), ((j % 8) * 240, (j // 8) * 135))
                ImageDraw.Draw(g2).text(((j % 8) * 240 + 4, (j // 8) * 135 + 3), str(k), fill=(255, 255, 0))
        g2.save(RA / 'tmp' / f'bam-v11-{sh + 1}.jpg', quality=88)
    # lưới 1 khung / 0,5 s
    cw, ch = 480, 270
    g = Image.new('RGB', (cw * 6, ch * 4))
    for j in range(24):
        k = min(359, j * 15)
        if k not in thumbs:
            thumbs[k] = Image.fromarray((np.clip(doc(ds[k]), 0, 1) * 255).astype(np.uint8))
        g.paste(thumbs[k].resize((cw, ch)), ((j % 6) * cw, (j // 6) * ch))
        ImageDraw.Draw(g).text(((j % 6) * cw + 6, (j // 6) * ch + 4), f'{j * 0.5:.1f}s', fill=(255, 255, 255))
    g.save(RA / f'luoi{SUF}.jpg', quality=88)
    # ảnh so nhịp: hàng trên awaken s001–s012, hàng dưới cuộn mình cùng giây
    tw, th = 320, 180
    s = Image.new('RGB', (tw * 12, th * 2))
    d = ImageDraw.Draw(s)
    for j in range(12):
        s.paste(Image.open(AWAKEN / f's{j + 1:03d}.jpg').convert('RGB').resize((tw, th)), (j * tw, 0))
        k = min(359, j * 30)
        s.paste(thumbs.get(k, Image.fromarray((np.clip(doc(ds[k]), 0, 1) * 255).astype(np.uint8))).resize((tw, th)), (j * tw, th))
        d.text((j * tw + 4, 3), f'awaken {j}s', fill=(255, 255, 0))
        d.text((j * tw + 4, th + 3), f'cuon {j}s', fill=(255, 255, 0))
    s.save(RA / f'so-nhip{SUF}.jpg', quality=88)
    print(json.dumps(so, ensure_ascii=True))


main()

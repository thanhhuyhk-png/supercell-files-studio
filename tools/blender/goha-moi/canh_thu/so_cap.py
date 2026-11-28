"""Ảnh so: trái khung awaken (ghi giây), phải bản ghép + số đo. python -I so_cap.py <anh.png> <sNNN> <ten> <ghi chu>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
GOC = Path(__file__).resolve().parents[4]
AW = Path('<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s')
FONT = str(GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf')


def do(im):
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return float(y.mean()), float((y < 0.08).mean() * 100), float(((s > 0.35) & (mx > 0.25)).mean() * 100)


if __name__ == '__main__':
    anh, sn, ten, ghi = sys.argv[1], int(sys.argv[2].lstrip('s')), sys.argv[3], sys.argv[4]
    out = sys.argv[5] if len(sys.argv) > 5 else str(GOC / 'studio/out/goha-moi/canh-thu' / f'so-{ten}.jpg')
    a = Image.open(AW / f's{sn:03d}.jpg').convert('RGB').resize((960, 540))
    b = Image.open(anh).convert('RGB').resize((960, 540))
    f = ImageFont.truetype(FONT, 17)
    sh = Image.new('RGB', (1920, 600)); sh.paste(a, (0, 0)); sh.paste(b, (960, 0))
    d = ImageDraw.Draw(sh)
    ya, ba, da = do(a); yb, bb, db = do(b)
    d.text((10, 543), f'MẪU awaken s{sn:03d} (giây {sn - 1}): {ghi}', font=f, fill=(255, 255, 255))
    d.text((10, 569), f'Y={ya:.3f} · Y<0,08: {ba:.1f}% · màu đậm: {da:.1f}%', font=f, fill=(200, 200, 200))
    d.text((970, 543), f'Goha ghép {ten}', font=f, fill=(255, 220, 160))
    d.text((970, 569), f'Y={yb:.3f} · Y<0,08: {bb:.1f}% · màu đậm: {db:.1f}%', font=f, fill=(255, 220, 160))
    sh.save(out, quality=90)
    print(f'mau Y={ya:.3f} den={ba:.1f} dam={da:.1f} | minh Y={yb:.3f} den={bb:.1f} dam={db:.1f}')

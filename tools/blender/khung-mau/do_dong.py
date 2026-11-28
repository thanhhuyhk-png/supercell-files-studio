"""Compare the moving shot with the benchmark at the same seconds (plain Python + ffmpeg + Pillow/numpy).

    python -I do_dong.py <mau.mp4> <goha.mp4> <out_dir>

Writes into out_dir:
  so-dong-129.mp4     benchmark left, Goha right, 10 s, 1920x540 per side scaled into a 3840x1080 frame
  luoi-4fps.jpg       a row per second, four frames per second: benchmark (left four) | Goha (right four)
  do-4fps.json        per side: steps at 0.25 s, the mean |pixel difference| on 320x180 grey (0..255), the share of
                      steps under 3 ("little change", the in-shot scale of the do-dien-xuat-trong-canh-4fps memo), the
                      median, and the same numbers with cut steps (difference > 40) left out
"""
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

NGUONG, CAT = 3.0, 40.0


def khung(video, tmp, fps=4, w=480):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-vf', f'fps={fps},scale={w}:-2', '-q:v', '3',
                    str(tmp / '%04d.jpg')], check=True)
    return sorted(tmp.glob('*.jpg'))[:40]


def do(fs):
    xs = [np.asarray(Image.open(f).convert('L').resize((320, 180)), dtype=np.float32) for f in fs]
    lech = [float(np.abs(b - a).mean()) for a, b in zip(xs, xs[1:])]
    trong = [v for v in lech if v <= CAT]
    return {'so_buoc': len(lech), 'ti_le_it_doi': round(sum(v < NGUONG for v in lech) / len(lech), 3),
            'trung_vi': round(statistics.median(lech), 2), 'so_buoc_cat_canh': len(lech) - len(trong),
            'ti_le_it_doi_bo_cat': round(sum(v < NGUONG for v in trong) / max(1, len(trong)), 3),
            'trung_vi_bo_cat': round(statistics.median(trong), 2) if trong else None,
            'lech': [round(v, 2) for v in lech]}


def luoi(a, b, out):
    W, H = Image.open(a[0]).size
    w, h = 240, round(240 * H / W)
    s = Image.new('RGB', (8 * w + 40 + 20, 10 * h), (14, 10, 22))
    d = ImageDraw.Draw(s)
    try:
        f = ImageFont.truetype('arial.ttf', 16)
    except OSError:
        f = ImageFont.load_default()
    for r in range(10):
        d.text((4, r * h + h // 2 - 8), f'{r}s', fill=(240, 220, 160), font=f)
        for c in range(4):
            for side, fs, x0 in ((0, a, 40), (1, b, 40 + 4 * w + 20)):
                i = r * 4 + c
                if i < len(fs):
                    s.paste(Image.open(fs[i]).convert('RGB').resize((w, h)), (x0 + c * w, r * h))
    s.save(out, quality=86)


def nhay(thu_muc):
    """Flicker/jump check on every frame: consecutive-frame difference (160x90 grey); prints the frames whose jump is
    over 3x the shot's median (a pop, a flash or a jitter) so they can be looked at one by one."""
    fs = sorted(Path(thu_muc).glob('f*.png'))
    xs = [np.asarray(Image.open(f).convert('L').resize((160, 90)), dtype=np.float32) for f in fs]
    d = [float(np.abs(b - a).mean()) for a, b in zip(xs, xs[1:])]
    med = statistics.median(d)
    gai = [(fs[i + 1].stem, round(v, 2)) for i, v in enumerate(d) if v > 3 * med]
    print(json.dumps({'so_khung': len(fs), 'trung_vi_moi_khung': round(med, 3), 'max': round(max(d), 2), 'gai': gai},
                     ensure_ascii=False))


def dem_cat(video):
    """Count transitions at 30 fps: a frame whose difference to the previous one is > 25 and > 4x the median is a cut
    frame; consecutive cut frames (a whip pan smeared over 2–4 frames) count as one transition."""
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-vf', 'scale=160:90', str(Path(t) / '%04d.png')], check=True)
        fs = sorted(Path(t).glob('*.png'))
        xs = [np.asarray(Image.open(f).convert('L'), dtype=np.float32) for f in fs]
    d = [float(np.abs(b - a).mean()) for a, b in zip(xs, xs[1:])]
    med = statistics.median(d)
    cat = [i + 1 for i, v in enumerate(d) if v > 25 and v > 4 * med]
    nhom = []
    for c in cat:
        if nhom and c - nhom[-1][-1] <= 2:
            nhom[-1].append(c)
        else:
            nhom.append([c])
    return {'so_lan_chuyen_canh': len(nhom), 'quet_nhoe': sum(len(g) > 1 for g in nhom), 'cat_thang': sum(len(g) == 1 for g in nhom),
            'moc_giay': [round(g[0] / 30, 2) for g in nhom]}


def main():
    if sys.argv[1] == 'cat':
        print(json.dumps({Path(v).name: dem_cat(v) for v in sys.argv[2:]}, ensure_ascii=False))
        return
    if sys.argv[1] == 'nhay':
        nhay(sys.argv[2])
        return
    mau, goha, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mau), '-i', str(goha), '-filter_complex',
                    '[0:v]scale=1920:1080,setsar=1,fps=30[a];[1:v]scale=1920:1080,setsar=1,fps=30[b];[a][b]hstack=2[v]',
                    '-map', '[v]', '-t', '10', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                    str(out / 'so-dong-129.mp4')], check=True)
    with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
        a, b = khung(mau, Path(t1)), khung(goha, Path(t2))
        luoi(a, b, out / 'luoi-4fps.jpg')
        kq = {'mau': do(a), 'goha': do(b), 'nguong_it_doi': NGUONG, 'nguong_cat_canh': CAT}
    (out / 'do-4fps.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf-8')
    for k in ('mau', 'goha'):
        r = kq[k]
        print(k, {x: r[x] for x in r if x != 'lech'})


if __name__ == '__main__':
    main()

"""Băm video thành khung theo nhịp cố định rồi ghép bảng tiếp xúc có mốc giờ, để soi nhịp và kỹ thuật dựng.

python -X utf8 tools/kiem/bam-khung.py <video> <thư mục ra> [--fps 1] [--from 0] [--to <giây>] [--cols 5] [--rows 4] [--w 480]
Ghi <ra>/f/<giây>.jpg và <ra>/bang-NNN.jpg (cols×rows khung mỗi bảng, góc trái ghi mm:ss.s).
"""
import argparse, pathlib, subprocess

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('out')
ap.add_argument('--fps', type=float, default=1); ap.add_argument('--from', dest='a', type=float, default=0)
ap.add_argument('--to', type=float, default=None); ap.add_argument('--cols', type=int, default=5)
ap.add_argument('--rows', type=int, default=4); ap.add_argument('--w', type=int, default=480)
o = ap.parse_args()
out = pathlib.Path(o.out); fd = out / 'f'; fd.mkdir(parents=True, exist_ok=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o.video], capture_output=True, text=True).stdout)
b = min(o.to or dur, dur)
cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(o.a), '-to', str(b), '-i', o.video, '-vf', f'fps={o.fps},scale={o.w}:-2', '-q:v', '4', str(fd / '%05d.jpg')]
subprocess.run(cmd, check=True)
files = sorted(fd.glob('*.jpg'))
font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 20)
per = o.cols * o.rows
for s in range(0, len(files), per):
    chunk = files[s:s + per]
    im0 = Image.open(chunk[0]); W, H = im0.size
    sheet = Image.new('RGB', (W * o.cols, H * o.rows), (16, 16, 16))
    for i, p in enumerate(chunk):
        t = o.a + (int(p.stem) - 1) / o.fps
        im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im)
        d.text((5, 3), f'{int(t // 60):02d}:{t % 60:04.1f}', font=font, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        sheet.paste(im, ((i % o.cols) * W, (i // o.cols) * H))
    sheet.save(out / f'bang-{s // per + 1:03d}.jpg', quality=82)
print(len(files), 'khung,', (len(files) + per - 1) // per, 'bảng ->', out)

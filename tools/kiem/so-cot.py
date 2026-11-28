"""Đặt nhiều dãy khung đã băm (bam-khung.py, thư mục f/) thành cột cạnh nhau, cùng số thứ tự = cùng thời điểm.

python -X utf8 -I tools/kiem/so-cot.py <thu-muc-ra> <ten-tep> <so-hang-moi-bang> <nhan1>=<thu-muc-f-1> <nhan2>=<thu-muc-f-2> ...
Ghi <thu-muc-ra>/<ten-tep>-1.jpg, -2.jpg… mỗi bảng <so-hang> hàng; dừng ở hết dãy ngắn nhất.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, PAD, TOP = 480, 270, 8, 46


def main() -> None:
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    ra, ten, hang = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    cot = []
    for a in sys.argv[4:]:
        nhan, _, d = a.partition('=')
        files = sorted(Path(d).glob('*.jpg'))
        if not files:
            raise SystemExit(f'không có khung trong {d}')
        cot.append((nhan, files))
    ra.mkdir(parents=True, exist_ok=True)
    n = min(len(f) for _, f in cot)  # chỉ so tới hết dãy ngắn nhất (video mẫu thường dài hơn bản thử)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 24)
    for b, s in enumerate(range(0, n, hang), 1):
        rows = min(hang, n - s)
        o = Image.new('RGB', (len(cot) * (W + PAD) + PAD, TOP + rows * (H + PAD) + PAD), (20, 16, 18))
        d = ImageDraw.Draw(o)
        for c, (nhan, files) in enumerate(cot):
            d.text((PAD + c * (W + PAD), 10), nhan, fill=(234, 212, 186), font=font)
            for r in range(rows):
                i = s + r
                if i < len(files):
                    o.paste(Image.open(files[i]).convert('RGB').resize((W, H), Image.LANCZOS), (PAD + c * (W + PAD), TOP + r * (H + PAD)))
        o.save(ra / f'{ten}-{b}.jpg', quality=88)
    print('xong:', ra)


if __name__ == '__main__':
    main()

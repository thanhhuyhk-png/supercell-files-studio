"""Ảnh so cạnh: trái = khung awaken cùng loại cảnh (ghi giây), phải = bản render của mình, kèm số đo hai bên.
Chạy bằng Python hệ thống (PIL + numpy):

    python so_anh.py <gioi> <tag> [may,...]          ghi so-<tag>-<may>.jpg vào studio/out/goha-moi/the-gioi/<gioi>/
    python so_anh.py --do <anh.png ...>              chỉ in số đo

Đo: Y = 0,2126R + 0,7152G + 0,0722B (sRGB 0..1), % điểm ảnh Y < 0,08, % điểm màu đậm (S > 0,35 và max > 0,25).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[4]
AW = Path('<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s')
OUT = GOC / 'studio' / 'out' / 'goha-moi' / 'the-gioi'
FONT = str(GOC / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-SemiBold.ttf')

# (gioi, may) -> (số khung sNNN, giây hiển thị, ghi chú loại cảnh). sNNN = giây NNN-1.
MAU = {
    ('phong_ngu_viet', 'toan'): (22, '0:21', 'phòng ngủ đôi, đèn ngủ + điện thoại'),
    ('phong_ngu_viet', 'trung'): (1, '0:00', 'phòng ngủ: nhân vật trên giường, ánh điện thoại'),
    ('phong_ngu_viet', 'can'): (1, '0:00', 'phòng ngủ: cận điện thoại'),
    ('tram_nao', 'toan'): (31, '0:30', 'phòng điều khiển: toàn cảnh, màn lớn'),
    ('tram_nao', 'trung'): (33, '0:32', 'phòng điều khiển: bàn + nút lớn'),
    ('tram_nao', 'can'): (33, '0:32', 'phòng điều khiển: cận nút bấm'),
    ('giao_thong_co_the', 'toan'): (74, '1:13', 'mạch máu thành đường cao tốc'),
    ('giao_thong_co_the', 'trung'): (78, '1:17', 'xe chạy trong mạch, tháp'),
    ('giao_thong_co_the', 'can'): (78, '1:17', 'xe chạy trong mạch'),
    ('bien_dong_nguoi', 'toan'): (354, '5:53', 'biển đám đông + thành phố đêm'),
    ('bien_dong_nguoi', 'trung'): (388, '6:27', 'biển giường 800 (con số lớn)'),
    ('bien_dong_nguoi', 'can'): (119, '1:58', 'khán đài 70 chuyên gia (cận đám đông)'),
    ('truong_quay', 'toan'): (125, '2:04', 'game show: tường LED, bục, nút bấm'),
    ('truong_quay', 'trung'): (125, '2:04', 'game show'),
    ('truong_quay', 'can'): (119, '1:58', 'khán đài + bảng'),
    ('bang_lat', 'toan'): (296, '4:55', 'ga: bảng ARRIVALS + nhân vật'),
    ('bang_lat', 'trung'): (292, '4:51', 'bảng ARRIVALS lật chữ'),
    ('bang_lat', 'can'): (328, '5:27', 'cận ô chữ lật'),
}


def do(im):
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return float(y.mean()), float((y < 0.08).mean() * 100), float(((s > 0.35) & (mx > 0.25)).mean() * 100)


def chu(d, xy, s, co=20, mau=(255, 255, 255)):
    d.text(xy, s, font=ImageFont.truetype(FONT, co), fill=mau)


def so(gioi, tag, may):
    sn, giay, ghi = MAU[(gioi, may)]
    a = Image.open(AW / f's{sn:03d}.jpg').convert('RGB').resize((960, 540))
    b = Image.open(OUT / gioi / f'{tag}-{may}.png').convert('RGB').resize((960, 540))
    ya, db_a, dm_a = do(a)
    yb, db_b, dm_b = do(b)
    sheet = Image.new('RGB', (1920, 600), (0, 0, 0))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (960, 0))
    d = ImageDraw.Draw(sheet)
    chu(d, (10, 543), f'MẪU awaken s{sn:03d} (giây {giay}): {ghi}', 17)
    chu(d, (10, 569), f'Y={ya:.3f} · Y<0,08: {db_a:.1f}% · màu đậm: {dm_a:.1f}%', 17, (200, 200, 200))
    chu(d, (970, 543), f'Goha {gioi}/{may} ({tag})', 17, (255, 220, 160))
    chu(d, (970, 569), f'Y={yb:.3f} · Y<0,08: {db_b:.1f}% · màu đậm: {dm_b:.1f}%', 17, (255, 220, 160))
    out = OUT / gioi / f'so-{tag}-{may}.jpg'
    sheet.save(out, quality=90)
    return dict(gioi=gioi, may=may, tag=tag, mau=f's{sn:03d}', giay=giay, mau_Y=round(ya, 3), mau_toi=round(db_a, 1), mau_dam=round(dm_a, 1),
                Y=round(yb, 3), toi=round(db_b, 1), dam=round(dm_b, 1), anh=str(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == '--do':
        for p in sys.argv[2:]:
            print(p, [round(v, 3) for v in do(Image.open(p))])
        sys.exit()
    gioi, tag = sys.argv[1], sys.argv[2]
    ds = sys.argv[3].split(',') if len(sys.argv) > 3 else ['toan', 'trung', 'can']
    kq = [so(gioi, tag, m) for m in ds]
    json.dump(kq, open(OUT / gioi / f'so-{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k in kq:
        print(k['may'], f"mẫu Y={k['mau_Y']} tối={k['mau_toi']}% đậm={k['mau_dam']}% | mình Y={k['Y']} tối={k['toi']}% đậm={k['dam']}%")

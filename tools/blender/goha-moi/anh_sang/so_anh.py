"""Ảnh so cạnh: [khung awaken cùng loại] [bản mình] [khung awaken thứ hai nếu có] + dòng số đo, và bảng đạt/không đạt ±20 %.

Dùng như thư viện (chay_vong.py gọi) hoặc: python -I so_anh.py <preset> <anh.png> <ra.jpg>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import do_anh  # noqa: E402

AWAKEN = Path('<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s')
FONT = Path(__file__).resolve().parents[4] / 'studio' / 'public' / 'fonts' / 'BeVietnamPro-ExtraBold.ttf'

# preset -> các khung awaken làm đích (id giây, cắt (x0,y0,x1,y1 theo tỉ lệ) hoặc None) + nhãn loại cảnh
DICH = {
    'dem-mot-den': dict(loai='phòng tối một đèn', khung=[(157, None), (222, None)]),
    'phong-lon-suong': dict(loai='phòng lớn có sương (phòng điều khiển)', khung=[(32, None)]),
    'san-khau': dict(loai='sân khấu (quiz)', khung=[(115, None)]),
    'ngoai-troi-dem': dict(loai='ngoài trời đêm', khung=[(354, None), (470, None)]),
    'can-mat': dict(loai='cận nhân vật, nền tối (nửa trái s001)', khung=[(1, (0, 0, 0.5, 1))]),
}
# sai số cho phép: ±20 % giá trị đích. Sàn tuyệt đối (Y 0,01; điểm % 3) CHỈ áp cho đích rất nhỏ (Y < 0,05 hoặc % < 5),
# nơi 20 % nhỏ hơn nhiễu đo; đích lớn hơn không có sàn, nên lệch −20,1 % là trượt.
SAN = dict(y=0.01, gan_den=3.0, dam=3.0)
NHO = dict(y=0.05, gan_den=5.0, dam=5.0)


def tol(k, dich):
    return max(0.2 * dich, SAN[k]) if dich < NHO[k] else 0.2 * dich


def mm_ss(giay_id: int) -> str:
    s = giay_id - 1  # sNNN = giây NNN-1
    return f'{s // 60}:{s % 60:02d}'


def anh_awaken(i, cat=None):
    im = Image.open(AWAKEN / f's{i:03d}.jpg').convert('RGB')
    if cat:
        w, h = im.size
        im = im.crop((int(cat[0] * w), int(cat[1] * h), int(cat[2] * w), int(cat[3] * h)))
    return im


def dich_so(ten):
    """Số đo đích = trung bình các khung awaken của loại cảnh."""
    ds = [do_anh.do(anh_awaken(i, c)) for i, c in DICH[ten]['khung']]
    return {k: sum(d[k] for d in ds) / len(ds) for k in ('y', 'gan_den', 'dam')} | {
        'vung': {z: sum(d['vung'][z] for d in ds) / len(ds) for z in ds[0]['vung']}}


def dat(ten, d):
    """So số đo d (từ do_anh.do) với đích. Trả về (bảng từng chỉ số, đạt cả ba hay không)."""
    t = dich_so(ten)
    kq = {}
    for k in ('y', 'gan_den', 'dam'):
        dung = abs(d[k] - t[k]) <= tol(k, t[k])
        kq[k] = dict(mine=d[k], dich=t[k], lech_pct=(d[k] / t[k] - 1) * 100 if t[k] else 0.0, dat=dung)
    return kq, all(v['dat'] for v in kq.values())


def so(ten, png, ra, nhan=''):
    d = do_anh.do(png)
    kq, ok = dat(ten, d)
    cot = []
    for i, c in DICH[ten]['khung']:
        cot.append((anh_awaken(i, c), f'awaken s{i:03d} = {mm_ss(i)}' + (' (nửa trái)' if c else ''), do_anh.do(anh_awaken(i, c))))
    mine = Image.open(png).convert('RGB')
    gio = [cot[0], (mine, f'Goha D · {ten}{" · " + nhan if nhan else ""}', d)] + cot[1:]
    W, H = 640, 360
    f1, f2 = ImageFont.truetype(str(FONT), 17), ImageFont.truetype(str(FONT), 15)
    tam = Image.new('RGB', (W * len(gio), H + 86), (14, 14, 18))
    dr = ImageDraw.Draw(tam)
    for k, (im, ten_, dd) in enumerate(gio):
        x = k * W
        tam.paste(im.resize((W, H)), (x, 0))
        dr.rectangle((x, 0, x + W, 26), fill=(0, 0, 0))
        dr.text((x + 8, 4), ten_, font=f1, fill=(255, 255, 255))
        v = dd['vung']
        dr.text((x + 8, H + 6), f"Y {dd['y']:.3f} · gần đen {dd['gan_den']:.1f}% · màu đậm {dd['dam']:.1f}%", font=f2, fill=(230, 230, 230))
        dr.text((x + 8, H + 28), f"vùng tâm {v['tam']:.2f} trên {v['tren']:.2f} dưới {v['duoi']:.2f} trái {v['trai']:.2f} phải {v['phai']:.2f}",
                font=f2, fill=(170, 170, 180))
        dr.text((x + 8, H + 50), 'biểu đồ Y <.08|.2|.4|.7|≥ (%): ' + ' '.join(f'{h:.0f}' for h in dd['hist']), font=f2, fill=(170, 170, 180))
    t = kq
    dong = (f"đích {DICH[ten]['loai']}: Y {t['y']['dich']:.3f} · đen {t['gan_den']['dich']:.1f}% · đậm {t['dam']['dich']:.1f}%  —  "
            f"lệch Y {t['y']['lech_pct']:+.0f}% · đen {t['gan_den']['lech_pct']:+.0f}% · đậm {t['dam']['lech_pct']:+.0f}%  "
            f"{('ĐẠT SÁT BIÊN ±20%' if max(abs(v['lech_pct']) for v in t.values()) >= 17 else 'ĐẠT ±20%') if ok else 'TRƯỢT'}")
    dr.rectangle((0, H + 70, tam.width, H + 86), fill=(30, 90, 50) if ok else (110, 40, 40))
    dr.text((8, H + 70), dong, font=f2, fill=(255, 255, 255))
    tam.convert('RGB').save(ra, quality=90)
    return kq, ok, d


if __name__ == '__main__':
    print(so(sys.argv[1], sys.argv[2], sys.argv[3]))

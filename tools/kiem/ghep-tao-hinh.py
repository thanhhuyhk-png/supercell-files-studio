"""Ghép ảnh xem thử tạo hình 3 hướng (A, B, C) cho anh chọn.

Đầu vào: khung render của composition XemTaoHinh3Huong (20 khung, khung = hướng * 5 + trang, hướng A B C D;
trang 0 dàn, 1 biểu cảm, 2 tư thế, 3 bóng đen, 4 hành lang) và một khung gốc awaken để so cùng cỡ.
Đầu ra trong thư mục tao-hinh:
  <H>-1-dan.jpg ... <H>-5-hanh-lang.jpg       ảnh từng trang của mỗi hướng
  <H>-dien-thoai.jpg                           dàn, biểu cảm, hành lang thu về bề rộng 400 px (cỡ điện thoại)
  <H>-so-awaken.jpg                            hành lang của hướng cạnh khung awaken, cùng tỉ lệ
  bang-chon-huong.jpg                          bảng tổng A, B, C (3 cột x 4 hàng)
  bang-A-va-AB.jpg                             A cạnh hướng đã chọn A·B (D)

  python tools/kiem/ghep-tao-hinh.py <thu-muc-khung> <thu-muc-ra> <anh-awaken.png>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HUONG = ['A', 'B', 'C', 'D']  # D = A + tóc giấy cắt của B (anh chọn 06/11/2026)
TEN = {'A': 'A · Đầu màu da một khối', 'B': 'B · Con rối giấy cắt', 'C': 'C · Một họ màu cho cả người',
       'D': 'A·B · Da A + tóc giấy cắt B'}
TRANG = ['1-dan', '2-bieu-cam', '3-tu-the', '4-bong-den', '5-hanh-lang']
NEN = (246, 239, 226)
MUC = (42, 30, 46)


def font(cm: int) -> ImageFont.FreeTypeFont:
    for p in ['C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf']:
        if Path(p).exists():
            return ImageFont.truetype(p, cm)
    return ImageFont.load_default()


def khung(thu_muc: Path, h: str, trang: int) -> Image.Image:
    i = HUONG.index(h) * 5 + trang
    p = thu_muc / f'element-{i:02d}.jpeg'
    if not p.exists():
        raise SystemExit(f'thiếu khung {p}')
    return Image.open(p).convert('RGB')


def dien_thoai(thu_muc: Path, ra: Path, h: str) -> None:
    anh = [khung(thu_muc, h, t).resize((400, 225), Image.LANCZOS) for t in (0, 1, 4)]
    w, pad = 400 * 3 + 40 * 4, 40
    o = Image.new('RGB', (w, 90 + 225 + 60 + 450 + 40), NEN)
    d = ImageDraw.Draw(o)
    d.text((pad, 24), f'Hướng {TEN[h]} · cỡ điện thoại (bề rộng 400 px, đúng điểm ảnh)', fill=MUC, font=font(30))
    for i, a in enumerate(anh):
        o.paste(a, (pad + i * 440, 90))
    d.text((pad, 90 + 225 + 14), 'Dưới: cùng ảnh 400 px phóng 2 lần để soi (không thêm chi tiết)', fill=MUC, font=font(24))
    for i, a in enumerate(anh[:2]):
        o.paste(a.resize((800, 450), Image.NEAREST), (pad + i * 840, 90 + 225 + 60))
    o.save(ra / f'{h}-dien-thoai.jpg', quality=92)


def so_awaken(thu_muc: Path, ra: Path, h: str, awaken: Image.Image) -> None:
    w, hh = 1200, 675
    o = Image.new('RGB', (w * 2 + 60, hh + 110), NEN)
    d = ImageDraw.Draw(o)
    d.text((20, 22), f'Hướng {TEN[h]} trong hành lang', fill=MUC, font=font(32))
    d.text((w + 40, 22), 'awaken 6oZ 06:27 (cùng tỉ lệ thu nhỏ)', fill=MUC, font=font(32))
    o.paste(khung(thu_muc, h, 4).resize((w, hh), Image.LANCZOS), (20, 80))
    o.paste(awaken.resize((w, hh), Image.LANCZOS), (w + 40, 80))
    o.save(ra / f'{h}-so-awaken.jpg', quality=92)


def bang(thu_muc: Path, ra: Path, cot: list[str], ten_file: str) -> None:
    cw, ch, pad, lab = 620, 349, 20, 150
    hang = [(0, 'Dàn'), (1, 'Biểu cảm'), (4, 'Hành lang'), (3, 'Bóng đen')]
    o = Image.new('RGB', (lab + len(cot) * (cw + pad) + pad, 110 + len(hang) * (ch + pad) + pad), NEN)
    d = ImageDraw.Draw(o)
    for c, h in enumerate(cot):
        d.text((lab + pad + c * (cw + pad), 40), TEN[h], fill=MUC, font=font(34))
    for r, (t, ten) in enumerate(hang):
        y = 110 + r * (ch + pad)
        d.text((pad, y + ch // 2 - 18), ten, fill=MUC, font=font(30))
        for c, h in enumerate(cot):
            o.paste(khung(thu_muc, h, t).resize((cw, ch), Image.LANCZOS), (lab + pad + c * (cw + pad), y))
    o.save(ra / ten_file, quality=92)


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    thu_muc, ra, awaken_p = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ra.mkdir(parents=True, exist_ok=True)
    awaken = Image.open(awaken_p).convert('RGB')
    for h in HUONG:
        for t, ten in enumerate(TRANG):
            khung(thu_muc, h, t).save(ra / f'{h}-{ten}.jpg', quality=92)
        dien_thoai(thu_muc, ra, h)
        so_awaken(thu_muc, ra, h, awaken)
    bang(thu_muc, ra, ['A', 'B', 'C'], 'bang-chon-huong.jpg')
    bang(thu_muc, ra, ['A', 'D'], 'bang-A-va-AB.jpg')
    print('xong:', ra)


if __name__ == '__main__':
    main()

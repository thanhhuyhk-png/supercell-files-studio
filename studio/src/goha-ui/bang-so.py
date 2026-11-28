"""Builds the comparison sheet out/goha-moi/ui/bang-ui.jpg: for each kit component, the awaken frame of the same kind
(left, with its second) next to the Goha still (right). Run from studio/:  python src/goha-ui/bang-so.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AW = Path("<THU_MUC_NGHIEN_CUU>/awaken.studios/bam-UY0-1s")
OUT = Path("out/goha-moi/ui")
FONT = "public/fonts/BeVietnamPro-ExtraBold.ttf"
FONT2 = "public/fonts/BeVietnamPro-SemiBold.ttf"

# (awaken file, awaken caption, Goha still, Goha caption)
PAIRS = [
    ("s019", "bảng điểm nhỏ, giây 18", "01-bang-diem-nho", "bảng điểm nhỏ (góc trái)"),
    ("s208", "bảng điểm bật to, giây 207", "02-bang-diem-to", "bảng điểm lật to"),
    ("s069", "thẻ chương, giây 68", "03-the-chuong", "thẻ chương"),
    ("s300", "chip số liệu, giây 299", "04-chip-so-lieu", "chip số liệu (đếm số)"),
    ("s057", "chip suy nghĩ + thanh tụt, giây 56", "05-chip-nghi", "bong bóng nghĩ + thanh dọc"),
    ("s044", "bảng tên nhân vật, giây 43", "06-bang-ten", "thẻ tên (biệt danh + thói quen)"),
    ("s022", "dấu đóng, giây 21", "07-dau-dong", "dấu đóng"),
    ("s447", "đồng hồ kim, giây 446", "08-dong-ho-kim", "đồng hồ kim"),
    ("s290", "bảng lật chữ, giây 289", "10-bang-lat-xong", "bảng lật chữ"),
    ("s019", "khung chia đôi, giây 18", "11-chia-doi", "khung chia đôi"),
]

W, H, CAP, PAD = 576, 324, 40, 14
COLS = 2
ROWS = (len(PAIRS) + COLS - 1) // COLS
cell_w = 2 * W + PAD
cell_h = H + CAP
sheet = Image.new("RGB", (COLS * cell_w + (COLS + 1) * PAD, ROWS * cell_h + (ROWS + 1) * PAD + 60), (14, 10, 22))
d = ImageDraw.Draw(sheet)
f_cap = ImageFont.truetype(FONT2, 22)
f_head = ImageFont.truetype(FONT, 30)
d.text((PAD, 14), "Bộ UI Goha (phải) đặt cạnh khung UI cùng loại của awaken (trái, ghi giây)", font=f_head, fill=(246, 239, 230))

for i, (aw, aw_cap, mine, my_cap) in enumerate(PAIRS):
    r, c = divmod(i, COLS)
    x = PAD + c * (cell_w + PAD)
    y = 60 + PAD + r * (cell_h + PAD)
    a = Image.open(AW / f"{aw}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    m = Image.open(OUT / f"{mine}.png").convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(a, (x, y))
    sheet.paste(m, (x + W + PAD, y))
    d.text((x + 6, y + H + 6), f"awaken {aw}: {aw_cap}", font=f_cap, fill=(200, 190, 215))
    d.text((x + W + PAD + 6, y + H + 6), f"Goha: {my_cap}", font=f_cap, fill=(255, 196, 120))

sheet.save(OUT / "bang-ui.jpg", quality=88)
print(sheet.size)

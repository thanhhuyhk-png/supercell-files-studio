"""Bảng chọn tổng 3 hướng nhân vật đặt cạnh nhau (Python thường + PIL), ghi studio/out/goha-moi/nhan-vat/bang-chon.jpg.

  python bang_chon.py --vong-a 3 --vong-b 4 --vong-c 3   (vòng chốt của từng hướng, theo thứ tự banh-bao, lat-dat, den-long)
"""
import argparse
import json

from PIL import Image, ImageDraw

from ghep import NEN, RA, TEN_HUONG, chu, vua

Y_TUONG = {
    'banh-bao': 'Chibi đầu tròn bè má, da ấm, chỏm tóc dựng hình dấu «?» (dấu ấn What-If).',
    'lat-dat': 'Đầu thân liền một khối hoodie trùm mũ, mặt trong vành mũ, dây mũ đung đưa.',
    'den-long': 'Đầu đèn lồng lụa màu phe tự sáng, nét mặt mực; sáng, màu đổi theo cảm xúc.',
}
UU_NHUOC = {
    'banh-bao': (['Gần người thật nhất: da, tóc, mắt to, má hồng; nữ mái lệch, hai búi.',
                  'Mặt diễn đủ 6 cảm xúc, tay chân đủ dài để diễn dáng; chỏm «?» dễ nhớ.'],
                 ['Dễ lẫn với avatar chibi 3D game di động, khó nhớ hơn Đèn Lồng.',
                  'Cận tối mặt da vẫn tối hơn mẫu (tâm Y 0,33, mẫu s001 0,54).']),
    'lat-dat': (['Dễ thương, cả người là màu phe.'],
                ['LOẠI: trùng hình bóng Fall Guys (QC chặn), hơi Among Us.',
                 'Tay ngắn: bóng đen 5 dáng gần giống nhau; mặt tối nhất trong cận.']),
    'den-long': (['Riêng nhất, chất Việt: đèn lồng lụa 8 múi, nắp gỗ tiện, tua dưới đáy.',
                  'Đầu tự là nguồn sáng: đọc trong tối tốt nhất; cảm xúc thành ánh sáng.'],
                 ['Ít «người»: không da, không tóc, khó đồng cảm như nhân vật người.',
                  'Đầu là đèn nên dễ cháy hình, phải giữ phơi sáng từng cảnh.']),
}
DIEM = {'banh-bao': 'QC 6,8 · tự chấm 7,4', 'lat-dat': 'QC 6,5 · đã loại', 'den-long': 'QC 7,3 · tự chấm 8,0'}


def cot(h, v, so):
    W = 800
    c = Image.new('RGB', (W, 1380), NEN)
    d = ImageDraw.Draw(c)
    chu(d, (24, 18), TEN_HUONG[h], 40)
    chu(d, (24, 74), Y_TUONG[h], 19, dam=False)
    hero = Image.open(RA / h / 'd' / 'khung-1080.png').convert('RGB').crop((330, 120, 1590, 1000))
    c.paste(vua(hero, 548).crop((0, 0, W - 0, 548)).resize((W - 0, 548)), (0, 112))
    y = 672
    for k, t in enumerate(('vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong')):
        f = Image.open(RA / h / 'b' / f'nam-{t}.png').convert('RGB').resize((133, 133), Image.LANCZOS)
        c.paste(f, (k * 133 + 1, y))
    y += 140
    for k, g in enumerate(('nam', 'nu')):
        e = Image.open(RA / h / 'e' / f'{g}-can-toi.png').convert('RGB')
        w, hh = e.size
        e = e.crop((int(w * 0.3), 0, int(w * 0.7), hh)).resize((260, 365), Image.LANCZOS)
        c.paste(e, (k * 265, y))
    sil = Image.open(RA / h / f'bang-c-bong-den-vong{v}.jpg').convert('RGB')
    sil = sil.crop((0, 60, sil.width, 60 + 400))
    c.paste(vua(sil, 175).crop((0, 0, 270, 175)), (530, y))
    sil2 = Image.open(RA / h / f'bang-c-bong-den-vong{v}.jpg').convert('RGB').crop((0, 60, 1200, 460))
    c.paste(vua(sil2, 175).crop((270, 0, 540, 175)), (530, y + 190))
    y += 380
    uu, nhuoc = UU_NHUOC[h]
    for s in uu:
        chu(d, (24, y), '+ ' + s, 19, (170, 230, 190), dam=False)
        y += 30
    for s in nhuoc:
        chu(d, (24, y), '− ' + s, 19, (240, 160, 160), dam=False)
        y += 30
    e = so['e_goha_nam']
    chu(d, (24, y + 8), f"Cận tối: Y {e['y_tb']} · gần đen {e['gan_den']} %  |  Điểm: {DIEM[h]}", 20)
    if h == 'lat-dat':  # đã loại: phủ mờ và gạch chữ
        mo = Image.new('RGB', c.size, (0, 0, 0))
        c = Image.blend(c, mo, 0.55)
        d = ImageDraw.Draw(c)
        chu(d, (60, 520), 'ĐÃ LOẠI', 90, (255, 110, 110))
        chu(d, (60, 640), 'trùng hình bóng Fall Guys', 34, (255, 170, 170))
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vong', nargs=3, type=int, default=[8, 6, 8])
    a = ap.parse_args()
    cols = []
    for h, v in zip(('banh-bao', 'lat-dat', 'den-long'), a.vong):
        so = json.loads((RA / h / f'so-do-vong{v}.json').read_text(encoding='utf-8'))
        cols.append(cot(h, v, so))
    W = sum(x.width for x in cols) + 40 * 4
    out = Image.new('RGB', (W, 1380 + 190), NEN)
    d = ImageDraw.Draw(out)
    chu(d, (40, 24), 'Goha — chọn hướng tạo hình nhân vật mới (bài thử nội bộ, không đăng)', 44)
    chu(d, (40, 86), 'Mỗi cột: cảnh thử 1920×1080 · 6 biểu cảm (vui, buồn, sợ, ngạc nhiên, giận, ngượng) · cận tối nam/nữ '
            '· bóng đen · ưu (+) nhược (−)', 22, dam=False)
    x = 40
    for col in cols:
        out.paste(col, (x, 140))
        x += col.width + 40
    chu(d, (40, 1380 + 150), 'Đề xuất (người làm + QC): Hướng 3 Đèn Lồng làm nhân vật chính. Dự phòng: Hướng 1 Bánh Bao. '
            'Hướng 2 Lật Đật đã loại.', 24,
        (255, 214, 130))
    out.save(RA / 'bang-chon.jpg', quality=90)
    print(RA / 'bang-chon.jpg', out.size)


if __name__ == '__main__':
    main()

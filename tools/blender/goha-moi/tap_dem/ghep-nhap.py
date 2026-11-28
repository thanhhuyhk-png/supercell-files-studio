"""Ghép các cảnh đã render của tập "Thức trắng đêm trước ngày lớn" thành một video theo nhip.json, kèm giọng đã chèn lặng.

    python -I ghep-nhap.py [--bac nhap|chot] [--ra nhap-40.mp4] [--can-sang] [--den S27:71]

Đọc studio/out/goha-moi/tap-dem/canh/<bac>/<Sxx>/f_NNNN.png. Cảnh thiếu khung (chưa render, hoặc render theo --buoc) thì
giữ khung gần nhất phía trước; cảnh chưa có khung nào thì là khung đen, để vẫn xem được nhịp cả phim.
--can-sang: cân độ sáng trung bình từng khung về trung bình trượt CUA_SO khung TRONG cùng cảnh (hệ số kẹp ±KEP). Lớp hạt phim
  (anh_sang/hau_ky.py, nút `hat-w` lấy số khung làm W) làm lệch độ sáng cả khung theo số khung (±4–6 %, QC bản chốt v1 #6); thay đổi
  ánh sáng chậm có chủ ý (tủ lạnh khép, bình minh) dài hơn cửa sổ nên giữ nguyên. Bỏ qua cảnh trong GIU (S07: đèn đầu chớp có chủ ý).
--den Sxx:k: từ khung cục bộ k của cảnh Sxx tới hết phim là khung đen (cắt đen cuối phim; âm thanh vẫn chạy).
Ra: studio/out/goha-moi/tap-dem/<ra> (30 fps, H.264 crf 16, giọng AAC) và in danh sách cảnh còn thiếu.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GOC = Path(__file__).resolve().parents[4]
TAP = GOC / 'studio' / 'out' / 'goha-moi' / 'tap-dem'
CUA_SO = 9
KEP = 0.12
GIU = {'S07'}


def arg(ten, mac_dinh):
    return sys.argv[sys.argv.index(ten) + 1] if ten in sys.argv else mac_dinh


def danh_sach(nhip, bac):
    """[(id cảnh, đường dẫn hoặc None)] cho từng khung toàn cục; danh sách cảnh thiếu."""
    dong, thieu = [], []
    for c in nhip['canh']:
        d = TAP / 'canh' / bac / c['id']
        so = {int(p.stem[2:]): p for p in d.glob('f_*.png')} if d.exists() else {}
        if not so:
            thieu.append(c['id'])
            dong += [(c['id'], None)] * c['n']
            continue
        cuoi = so[min(so)]
        for i in range(c['n']):
            cuoi = so.get(i, cuoi)
            dong.append((c['id'], cuoi))
        if len(so) < c['n']:
            thieu.append(f"{c['id']} ({len(so)}/{c['n']} khung)")
    return dong, thieu


def he_so_sang(dong):
    """Hệ số nhân độ sáng cho từng khung (1.0 nếu không cân)."""
    sang = np.array([np.asarray(Image.open(p).convert('L').resize((192, 108)), dtype=float).mean() if p else 0.0 for _, p in dong])
    hs = np.ones(len(dong))
    i = 0
    while i < len(dong):
        j = i
        while j < len(dong) and dong[j][0] == dong[i][0]:
            j += 1
        if dong[i][0] not in GIU and dong[i][1] is not None:
            s = sang[i:j]
            k = min(CUA_SO, len(s))
            pad = np.pad(s, (k // 2, k - 1 - k // 2), mode='edge')
            tb = np.convolve(pad, np.ones(k) / k, mode='valid')
            hs[i:j] = np.clip(tb / np.maximum(s, 1e-3), 1 - KEP, 1 + KEP)
        i = j
    return hs, sang


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bac, ra = arg('--bac', 'nhap'), TAP / arg('--ra', 'nhap-40.mp4')
    nhip = json.loads((TAP / 'nhip.json').read_text(encoding='utf-8'))
    dong, thieu = danh_sach(nhip, bac)
    p0 = next((p for _, p in dong if p), None)
    w, h = Image.open(p0).size if p0 else (768, 432)
    hs = np.ones(len(dong))
    if '--can-sang' in sys.argv:
        hs, sang = he_so_sang(dong)
        print(f'CAN-SANG: hệ số {hs.min():.3f}..{hs.max():.3f}, '
              f'dao động khung liền nhau trước {np.abs(np.diff(sang)).mean() / sang.mean() * 100:.2f} %')
    den_tu = len(dong)
    if arg('--den', None):
        s, k = arg('--den', None).split(':')
        c = next(x for x in nhip['canh'] if x['id'] == s)
        den_tu = c['f0'] + int(k)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(nhip['fps']), '-i', '-',
           '-i', str(TAP / nhip['giong']), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16',
           '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(ra)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    den = np.zeros((h, w, 3), dtype=np.uint8)
    sau = []
    for i, (_, p) in enumerate(dong):
        if p is None or i >= den_tu:
            a = den
        else:
            a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32)
            if hs[i] != 1.0:
                a = a * hs[i]
            a = np.clip(a + 0.5, 0, 255).astype(np.uint8)
            if '--can-sang' in sys.argv and i % 1 == 0:
                sau.append(a[::10, ::10].mean())
        ff.stdin.write(a.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit('ffmpeg lỗi khi ghép')
    if sau:
        s = np.array(sau)
        print(f'CAN-SANG: dao động khung liền nhau sau {np.abs(np.diff(s)).mean() / s.mean() * 100:.2f} % (gồm cả mốc cắt cảnh)')
    print(f'RA {ra} ({len(dong)} khung, {w}x{h}, đen từ khung {den_tu})')
    print('THIEU: ' + (', '.join(thieu) if thieu else 'không'))


main()

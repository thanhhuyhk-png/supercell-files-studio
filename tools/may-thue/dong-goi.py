"""Đóng gói những gì máy GPU thuê cần để dựng và render animatic (không kèm khoá, .env hay dữ liệu riêng).

  python -X utf8 -I tools/may-thue/dong-goi.py [ra.tar.gz]     (chạy từ gốc repo)
Gồm: script Blender goha3d, bảng cảnh và máy tay của tập, ảnh mặt nhân vật, font Be Vietnam Pro (OFL), đồ vật Kenney (CC0)
và nhịp cắt cho look toon, script chạy trên máy thuê. Kiểm không có file nào trùng mẫu vùng cấm trước khi ghi.
"""
import fnmatch
import sys
import tarfile
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
CHON = [
    'tools/blender/goha3d/*.py',
    'tools/may-thue/kiem-gpu.py',
    'tools/may-thue/chay-tren-may-thue.sh',
    'tap/sinh-ton-365/ke-hoach/animatic-canh.json',
    'tap/sinh-ton-365/ke-hoach/may-tay.json',
    'tap/sinh-ton-365/ke-hoach/en/animatic-canh-en.json',  # bản tiếng Anh: chữ trong cảnh 3D
    'tap/sinh-ton-365/ke-hoach/en/may-tay-en.json',
    'studio/out/doi-chung/mat/*.png',
    'studio/public/fonts/BeVietnamPro-ExtraBold.ttf',
    'studio/public/fonts/OFL-BeVietnamPro-IBMPlexMono.txt',
    # look toon: đồ vật CC0 của Kenney (glb, texture, giấy phép) và nhịp cắt cú máy theo mẫu
    'tai-san/cc0/kenney/*/nguon.txt',
    'tai-san/cc0/kenney/*/Models/GLB format/**/*',
    'studio/out/sinh-ton-365/nhap-toon/do/cat-mau.json',
]
CAM = ['*.env', '.env*', '*key*', '*cookie*', '*secret*', '*token*']


def main() -> None:
    ra = Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / 'studio' / 'out' / 'goi-may-thue.tar.gz'
    ds = sorted({p for m in CHON for p in GOC.glob(m) if p.is_file()})
    # mô hình 3D CC0 có tên đồ ăn như cookie.glb, turkey.glb: không phải bí mật, nên không soát tên (mọi file khác vẫn soát)
    mo_hinh = [p for p in ds if p.suffix.lower() == '.glb' and (GOC / 'tai-san' / 'cc0') in p.parents]
    cam = [p for p in ds if p not in mo_hinh and any(fnmatch.fnmatch(p.name.lower(), m) for m in CAM)]
    if cam:
        raise SystemExit(f'dừng: có file vùng cấm {[str(p) for p in cam]}')
    if not any(p.name == 'animatic.py' for p in ds):
        raise SystemExit('thiếu animatic.py')
    ra.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(ra, 'w:gz') as t:
        for p in ds:
            t.add(p, arcname=p.relative_to(GOC).as_posix())
    print(f'{len(ds)} file, {ra.stat().st_size / 1e6:.1f} MB -> {ra}')


main()

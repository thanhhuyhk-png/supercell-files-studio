"""Bản tiếng Anh của dữ liệu chữ "Sinh tồn 365": lấy dữ liệu Việt đã duyệt, thay mọi chữ cho người xem bằng bảng dịch
tap/sinh-ton-365/ke-hoach/en/chu-en.json, ghi ra file riêng (không đụng file Việt):
  en/animatic-canh-en.json  chữ trong cảnh 3D (chu_canh), bảng đếm (bang_dem), chữ cảnh (chu)
  en/may-tay-en.json        biển gỗ đặt tay (bien[].chu)
  en/lop-phu-en.json        lớp phủ Remotion (canh[].chu, do_hoa) + mac_dinh (nhãn viết sẵn trong mã)
Chuỗi có chữ cái mà thiếu bản dịch thì dừng và liệt kê. Chuỗi chỉ có số đổi ngăn nghìn sang dấu phẩy (1.400 -> 1,400).
  python -X utf8 -I tools/dich/ap-chu-en.py        (từ gốc repo)
"""
import copy
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
K = GOC / 'tap/sinh-ton-365/ke-hoach'
E = K / 'en'
CHU = re.compile(r'[A-Za-zÀ-ỹĐđ]')
NGHIN = re.compile(r'(?<![\d.])\d{1,3}(?:\.\d{3})+(?![\d.])')


def doc(p):
    return json.loads(p.read_text(encoding='utf-8'))


def ghi(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


def so_anh(s):
    return NGHIN.sub(lambda m: m.group(0).replace('.', ','), s)


def thay(v, bang, thieu, bo_qua=()):
    """Every string in v translated through bang (exact match); keys in bo_qua kept as they are."""
    if isinstance(v, str):
        if not CHU.search(v):
            return so_anh(v)
        if v in bang:
            return bang[v]
        thieu.add(v)
        return v
    if isinstance(v, list):
        return [thay(x, bang, thieu, bo_qua) for x in v]
    if isinstance(v, dict):
        return {k: (x if k in bo_qua else thay(x, bang, thieu, bo_qua)) for k, x in v.items()}
    return v


def main():
    d = doc(E / 'chu-en.json')
    b3, blp = d['chu_3d'], d['lop_phu']
    thieu = set()
    canh = doc(K / 'animatic-canh.json')
    for c in canh:
        if c.get('chu_canh'):
            c['chu_canh'] = thay(c['chu_canh'], b3, thieu, bo_qua=('vach',))
        for k in ('bang_dem', 'chu'):
            if c.get(k):
                c[k] = thay(c[k], {**b3, **blp}, thieu)
    mt = doc(K / 'may-tay.json')
    for k, v in mt.items():
        if isinstance(v, dict):
            for bb in v.get('bien', []):
                bb['chu'] = thay(bb['chu'], b3, thieu)
    lp = doc(K / 'lop-phu.json')
    for k, ds in lp['canh'].items():
        for m in ds:
            if m.get('chu'):
                m['chu'] = thay(m['chu'], blp, thieu)
    dh = copy.deepcopy(lp['do_hoa'])
    for k, v in dh.items():
        en = d['do_hoa'].get(k)
        if en is None:
            thieu.add(f'do_hoa {k}')
            continue
        for f in ('tieu_de', 'nhan', 'so'):
            if f in v:
                if f not in en or (isinstance(v[f], list) and len(en[f]) != len(v[f])):
                    thieu.add(f'do_hoa {k}.{f}')
                    continue
                v[f] = en[f]
    lp['do_hoa'] = dh
    lp['mac_dinh'] = d['mac_dinh_trong_ma']
    lp['_doc'] = 'BẢN TIẾNG ANH, sinh bằng tools/dich/ap-chu-en.py từ lop-phu.json + en/chu-en.json; sửa chữ ở chu-en.json rồi chạy lại.'
    if thieu:
        raise SystemExit('Thiếu bản dịch cho:\n  ' + '\n  '.join(sorted(thieu)))
    ghi(E / 'animatic-canh-en.json', canh)
    ghi(E / 'may-tay-en.json', mt)
    ghi(E / 'lop-phu-en.json', lp)
    con = sorted({m.group(0) for p in ('animatic-canh-en.json', 'lop-phu-en.json', 'may-tay-en.json')
                  for m in re.finditer(r'[À-ỹĐđ]+', (E / p).read_text(encoding='utf-8'))
                  if not m.group(0).isascii()})
    print(f'{len(canh)} cảnh -> {E}; dấu tiếng Việt còn trong file Anh (thường chỉ ở ghi chú/nguồn): {len(con)} từ')


if __name__ == '__main__':
    sys.exit(main())

"""Thư viện "thế giới ẩn dụ" của Goha (Blender 5.x, Eevee). Dùng:

    import sys; sys.path.insert(0, '<repo>/tools/blender/goha-moi')
    from the_gioi import dung, DANH_SACH
    kq = dung('phong_ngu_viet', bien_the={...}, bang_mau={...}, tex={...})

`dung` trả về dict: ten, may {toan, trung, can, (troi)}, cho_dung [..], den_that [tên đèn], vat_sang [tên vật sáng],
bien_the (các tuỳ chọn hiểu được), kich_thuoc. Mỗi module cũng có `den_tam(kq)` (đèn tạm cho script thử, không thuộc thế giới).
Xem docs trong bao-cao.md ở studio/out/goha-moi/the-gioi/.
"""
import importlib

DANH_SACH = ['phong_ngu_viet', 'tram_nao', 'giao_thong_co_the', 'bien_dong_nguoi', 'truong_quay', 'bang_lat']


def module(ten):
    if ten not in DANH_SACH:
        raise ValueError(f'thế giới không có: {ten}; chọn trong {DANH_SACH}')
    return importlib.import_module(f'{__name__}.{ten}')


def dung(ten, bien_the=None, bang_mau=None, tex=None):
    return module(ten).dung(bien_the, bang_mau, tex)


def den_tam(ten, kq):
    return module(ten).den_tam(kq)

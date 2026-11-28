"""Nhân vật Goha mới (Blender, điều khiển bằng code). Cách dùng trong script Blender:

    import sys; sys.path.insert(0, r'<THU_MUC_DU_AN>/tools/blender/goha-moi')
    from nhan_vat import tao_nhan_vat, dat_bieu_cam, tho, tu_chop, vay_tay, di_tai_cho, quay_dau, tu_the, doi_look
    rig = tao_nhan_vat('banh-bao', 'nam', look='xanh', vi_tri=(0, 0, 0), xoay_z=0)
    tho(rig, 1, 90); tu_chop(rig, 1, 90, seed=3); dat_bieu_cam(rig, 'vui', 40)

Lưu ý: thư mục goha3d cũng có module nhan_vat.py; đặt goha-moi lên đầu sys.path trước khi import.
"""
from .hinh import DANH_SACH, LOOK, doi_look, tao_nhan_vat
from .khoi import dat_vien
from .rig import (TU_THE, Rig, chop_mat, dat_bieu_cam, quay_dau, tho, tu_chop, tu_the, vay_tay)
from .dien import (TU_THE_DIEN, bam_dien_thoai, dat_tu_the, di_bo, di_tai_cho, doi_trong_tam, gan_dien_thoai, om_goi,
                   tho_dai)
from .ve_mat import BIEU_CAM

HUONG = ('banh-bao', 'lat-dat', 'den-long')

__all__ = ['tao_nhan_vat', 'dat_bieu_cam', 'chop_mat', 'tu_chop', 'tho', 'quay_dau', 'vay_tay', 'di_tai_cho',
           'tu_the', 'doi_look', 'dat_vien', 'Rig', 'LOOK', 'TU_THE', 'BIEU_CAM', 'HUONG', 'DANH_SACH',
           'TU_THE_DIEN', 'dat_tu_the', 'di_bo', 'tho_dai', 'doi_trong_tam', 'bam_dien_thoai', 'gan_dien_thoai', 'om_goi']

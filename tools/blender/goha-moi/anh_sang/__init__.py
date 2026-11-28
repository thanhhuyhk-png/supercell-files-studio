"""anh_sang — preset ánh sáng + hậu kỳ dùng chung cho hướng hình mới của kênh Goha (Blender 5.x, Eevee).

Dùng trong script Blender:
    import sys; sys.path.insert(0, '<THU_MUC_DU_AN>/tools/blender/goha-moi')
    import anh_sang as AS
    AS.cai_render(sc, 'thu')                                   # bậc chất lượng
    kq = AS.ap_preset(sc, 'dem-mot-den', tam=nhan_vat, cam=may, nguon=den_ban)   # đèn + thế giới + sương + hậu kỳ
    AS.dof(may, nhan_vat, kq['cfg']['fstop'])                  # nhoè tiền/hậu cảnh
Xem docstring từng hàm; bảng API đầy đủ ở studio/out/goha-moi/anh-sang/bao-cao.md.
"""
from .cai_render import BAC, cai_render, render_khung
from .dof import dof, fstop_cho_nhoe, keo_net, khoang_cach, net_tai_khung
from .hau_ky import MAC_DINH as HAU_KY_MAC_DINH
from .hau_ky import ap_view, dat_khung_hat, hau_ky
from .nen import Truc, den, hexrgb, vat_lieu_sang, vien_mat
from .preset import PRESETS, ap_preset, den_vien, don_preset, ten_presets
from .suong import dat_mat_do, suong_khoi, tia_sang

__all__ = [
    'BAC', 'cai_render', 'render_khung', 'dof', 'fstop_cho_nhoe', 'keo_net', 'khoang_cach', 'net_tai_khung', 'HAU_KY_MAC_DINH', 'ap_view',
    'dat_khung_hat', 'hau_ky', 'Truc', 'den', 'hexrgb', 'vat_lieu_sang', 'vien_mat', 'PRESETS', 'ap_preset', 'den_vien', 'don_preset',
    'ten_presets', 'dat_mat_do', 'suong_khoi', 'tia_sang',
]

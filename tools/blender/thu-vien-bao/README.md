# Thư viện 3D bão (Blender, dùng chung mọi tập)

Dựng ngày 2026-11-28 từ mã 3D của EP001 Joplin (`tap/EP001-joplin-2011/3d/`). Toàn bộ là code, không tài sản ngoài, không AI,
không logo, 0 credit. Kiểu toon màu phẳng của `tools/blender/goha3d`, màu theo bảng nhận diện kênh.

## Module
| Tệp | Có gì |
|---|---|
| `nen.py` | `khoi_tao()`, bảng màu `P`, vật liệu phễu trong suốt `vl_mo` và thể tích `vl_khoi`, `tien` (khối tiện, uốn trục được), `khoi`, `gom`, khóa hình `kf`; **4 kiểu ánh sáng** `anh_sang('bao_chieu' \| 'hoang_hon' \| 'dem_set' \| 'sau_bao')`, tia chớp `chop()`; **máy quay có chuyển động** `may_quay('day_vao' \| 'lia' \| 'quay_quanh' \| 'nang', rung=…)`; `render_anh`, `render_khung` |
| `loc.py` | `loc(kieu)` **4 dạng lốc**: `nem` (nêm rộng bị mưa bọc), `non` (nón cổ điển), `day` (dây thừng uốn), `nhieu_xoay` (nhiều xoáy con); bụi chân, màn mưa, mảnh vụn bay; `quay()` xoay ngược kim đồng hồ + trôi; `may_bao()` chân mây + mây tường |
| `nha.py` | **5 kiểu công trình × 3 mức hư hại** (`hu=0` nguyên, `1` mất mái, `2` đổ): `nha_go`, `nha_di_dong`, `cua_hang_hop` (tường tilt-up đổ quanh chân theo NIST), `truong_hoc`, `benh_vien` (khung không sập, vỏ vỡ); `mai_bay()` hoạt hình mái bị giật |
| `pho.py` | `xe` (đứng/lật), `cay_la`, `cay_tro` (vỏ bị tước), `cot_dien` (dây võng), `duong`, `hang_cay`, `vun`, `nen_dat` |
| `sa_ban.py` | `mat_cat(cho_tru='tang_ham' \| 'phong_an_toan' \| 'khong')` — sa bàn cắt ngang "soi xuyên tường", viền teal; `bong_nguoi(tu_the='ngoi' \| 'dung' \| 'cui')` bóng người trắng không mặt |
| `bang_mau.py` | Render bảng mẫu từng nhóm để kiểm sau khi sửa |
| `canh_mau.py` | **Khuôn cảnh động** để chép cho từng tập (hoàng hôn, lốc nêm trôi tới, mái bay, máy đẩy vào có rung) |

## Chạy
```powershell
$env:GOHA_LOOK="toon"
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 -P tools/blender/thu-vien-bao/canh_mau.py -- _tam/3d/canh-mau --res 50 --n 72
```
- `--res 50` để thử nhanh (khoảng 1–3 giây/khung trên RTX 5060), `--res 100` cho bản ghép phim.
- Bảng mẫu: `bang_mau.py -- <nhóm> <thư mục>`; nhóm: `loc`, `nha0`, `nha1`, `nha2`, `dao_cu`, `sa_ban_tang_ham`, `sa_ban_phong_an_toan`, `sa_ban_khong`, `sang_bao_chieu`, `sang_hoang_hon`, `sang_dem_set`, `sang_sau_bao`.

## Ghép vào phim Remotion
Render khung PNG → đổi sang JPG vào `studio/public/<tập>/3d/<cảnh>/0001.jpg…` → trong `shots.tsx` dùng `<foreignObject>` + `<Img src={staticFile(...)}/>` theo khung (xem `S.O1i` của EP001).

## Lưu ý
- Script cảnh của tập chỉ `import nen, loc, nha, pho, sa_ban` rồi sắp đặt; **không sửa thư viện cho riêng một tập**. Cần kiểu mới thì thêm hàm/tham số và chạy lại `bang_mau.py`.
- Dạng lốc phải đúng báo cáo NWS của cơn đó (vd Joplin: `nem` bị mưa bọc). Nhận xét chung của phản biện B8 EP001: phễu sai dạng dễ bị khán giả soi.
- Luật kênh: không người thật, không tên công trình thật, bóng người không mặt, không dựng cảnh bị thương.
- Tên module `pho.py` (không đặt `dao_cu.py`): `goha3d` đã có `dao_cu.py`, trùng tên sẽ bị che.

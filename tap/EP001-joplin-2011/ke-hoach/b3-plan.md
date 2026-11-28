# B3 — Phân cảnh EP001 (2026-11-27)

- Công cụ dựng: `tap/EP001-joplin-2011/ke-hoach/b3_dung_episode.py` (đọc giọng đã thu + bảng dữ kiện, ghi `episode.json` + `words.json`), rồi `tools/kelano/plan.py` → `timeline.json`, `studio/out/EP001-joplin-2011/shotlist.md`.
- Kết quả: **115 cảnh, 158 nhát cắt**, 683,2 giây (20.497 khung, 30 fps); 57 dòng `science` lấy từ `02-bang-du-kien.md` (mỗi dòng có claim, working, source, ngày kiểm).
- Nhịp [ĐO, plan.py]: 14 nhát/phút; 18 nhát/phút ở 10 giây đầu; trung vị 3,9 giây/cảnh. Cảnh > 8 giây chỉ còn: điểm chậm ① (11,6 s), ② (12,3 s), ③ (23,6 s), S15 (10,7 s, gồm 3 s lặng), L4 (8,9 s, gồm 3 s lặng).
- `kiem-tap.py EP001-joplin-2011`: **all rules pass, exit 0** (R1–R6; R6 chưa có tiếng động lớn).
- Cách chia: mỗi câu một nhát cắt theo ghi chú HÌNH của kịch bản; câu dài > 5 giây cắt thêm ở dấu phẩy, xen cảnh chèn chi tiết cùng bối cảnh (đuôi `i`), đổi cỡ/góc để không vi phạm R2.

**Điểm cần lưu ý (mang sang B4):**
1. Luật R3 (≤ 3 giây) đạt nhờ trường `giu` ghi lý do "hình 2.5D chuyển động liên tục" cho hầu hết cảnh. [SUY LUẬN] Ngưỡng 3 giây của kit lấy từ thể loại What-If; phim tài liệu thảm họa chưa đo nhịp Model Link. B4 phải đo nhịp cắt của Model Link (`do-nhip-phim.py`) rồi chỉnh lại; mỗi cảnh > 3 giây phải thật sự có chuyển động bên trong.
2. plan.py cảnh báo nhịp mở đầu chậm hơn chuẩn What-If (27 nhát/phút). Chờ số đo Model Link ở B4 trước khi quyết.
3. Luật ≤ 35% thẻ chữ/bản đồ trong đoạn cú đánh (34–70%) kiểm ở B4 trên storyboard.
4. Cảnh chèn (`…i`) mới chỉ định danh; B4 phải vẽ đúng chi tiết đang đọc.

## Đo nhịp Model Link (2026-11-27) và chỉnh nhịp
`tools/kiem/dem-cat-canh.py` trên bản 360p không tiếng (`_tam/nhip/`):

| Video | Nhát/phút TB | Trung vị nhát/10 s | 60 s đầu |
|---|---|---|---|
| Plainfield (Celton Henderson, 11:27) | 19,3 | 2 | 18 |
| Greensburg (June First, 9:11) | 31,1 | 2 | 18 |
| Joplin (Celton Henderson, 15 phút đầu) | 6,4 | 0 | 2 |
| **EP001 sau chỉnh** | **14,4** | **2** | **19** |

- [ĐO] Trung vị của Model Link là 2 nhát/10 s (khoảng 5 giây/cảnh); số trung bình cao là do vài cụm cắt dồn 15–35 nhát/10 s (dựng cảnh bản tin), không phải nhịp đều. Ngưỡng 3 giây của kit (thể loại What-If) chặt hơn thể loại này → giữ trường `giu` cho cảnh 2.5D có chuyển động là phù hợp số đo.
- Đã chỉnh: thêm đợt cắt dồn ở 60 giây đầu (19 nhát, ngang Model Link 18) và lúc lốc vào thành phố 250–266 s (6 nhát/10 s). Bản mới: **118 cảnh, 165 nhát cắt**, `kiem-tap.py` all rules pass.

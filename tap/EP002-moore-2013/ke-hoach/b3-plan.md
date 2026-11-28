# B3 — Phân cảnh EP002 (2026-11-28)

- Công cụ dựng: `tap/EP002-moore-2013/phan-canh/dung_episode.py` (đọc kịch bản bản 9 + mốc chữ bản thu `giong/words_raw.json` + bảng dữ kiện; ghi `studio/src/episodes/EP002-moore-2013/episode.json` + `words.json`), rồi `tools/kelano/plan.py` → `timeline.json`, `studio/out/EP002-moore-2013/shotlist.md`.
- Kết quả: **82 cảnh gốc + 55 cảnh chèn = 137 cảnh, 173 nhát cắt**, 616,6 giây (30 fps); 71 dòng `science` lấy từ `02-bang-du-kien.md`.
- Mỗi nhát cắt neo vào đúng chữ của bản thu (cue `chữ#n` đếm từ nhát trước, lùi 2 khung).
- Mỗi cảnh có trường `loai` (`canh` bối cảnh / `ban_do` bản đồ / `the` thẻ chữ-số) để đo luật 35% ở B4.

## Nhịp [ĐO, plan.py + timeline.json]
| Chỉ số | EP002 | EP001 | Model Link (đo 2026-11-27) |
|---|---|---|---|
| Nhát/phút trung bình | 17 | 14,4 | Plainfield 19,3; Greensburg 31,1 |
| Trung vị giây/cảnh | 3,4 | 3,9 | khoảng 5 (2 nhát/10 s) |
| Nhát trong 60 giây đầu | 22 | 19 | 18 |

- Cách chia: mỗi câu (hoặc cụm câu ngắn) một cảnh gốc theo ghi chú HÌNH. Nhát dài được chẻ đều, chèn cảnh chi tiết cùng bối cảnh (đuôi `i`) ở chữ gần mốc nhất, ưu tiên sau dấu phẩy. Cắt dày (≈ 3 giây/mảnh) ở 60 giây mở phim và đoạn 294–330 giây (phễu vào nam OKC); các đoạn khác ≈ 4,6 giây/mảnh.
- Giữ trọn, không chẻ: S8 (7 chấm sáng, 4,8 s) và N2 (tưởng niệm cuối, 13,3 s), trường `giu` ghi lý do.

## Luật 35% thẻ/bản đồ [ĐO, theo thời lượng trong timeline]
| Vùng | Bối cảnh | Bản đồ | Thẻ |
|---|---|---|---|
| Cú đánh 45–62% (277–382 s) | 80,6% | 19,4% | 0% |
| Cả Đoạn 4 (271–419 s) | 86,3% | 13,7% | 0% |
| Cả phim | 79,0% | 13,9% | 7,0% |
→ thẻ + bản đồ ở đoạn cú đánh **19,4% ≤ 35%: ĐẠT**. B4 đo lại trên storyboard thật.

## Kiểm
- `kiem-tap.py EP002-moore-2013`: **all rules pass, exit 0** (R1–R6; R4 lời đọc khớp kịch bản; R6 chưa có tiếng động lớn).
- plan.py cảnh báo 9 cảnh giữ > 4 giây (đa phần vì có khoảng `(lặng)` 3 s cuối đoạn); tất cả có trường `giu`. B4 phải cho mỗi cảnh này chuyển động thật bên trong (đẩy máy, đổi ánh sáng).

**Mang sang B4:**
1. Viết `shots.tsx` + `index.tsx` và đăng ký tập trong `studio/src/episodes/index.ts`.
2. Cảnh chèn (`…i`) mới chỉ định danh; vẽ đúng chi tiết đang đọc.
3. Cảnh nhạy cảm (S7, S8, S9, F14, M7, H9, N2): hình trung tính, không dựng cảnh sụp, không người có mặt.
4. Không dùng mặt cắt tường kiểu EP001 (F4, F6, F8, F13 vẽ từ bên ngoài).

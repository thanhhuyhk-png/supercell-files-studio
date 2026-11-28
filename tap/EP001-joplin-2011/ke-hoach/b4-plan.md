# B4 — Storyboard EP001 (2026-11-27) — **chủ kênh duyệt bố cục 2026-11-27** ✅

## Đầu ra
- Mã cảnh: `studio/src/episodes/EP001-joplin-2011/kit.tsx` (bộ khối hình dùng chung: nền bão, bản đồ 2.5D, mặt cắt nhà gỗ, cửa hàng hộp, bệnh viện, khung thép, radar, cánh–mái, thang EF, thang báo động, còi, phòng an toàn, bóng người không mặt, thẻ số, đồng hồ) và `shots.tsx` (118 cảnh). Đã đăng ký trong `episodes/index.ts`; `npx tsc --noEmit` sạch.
- Ảnh: `studio/out/EP001-joplin-2011/board/*.png` (118 ảnh), tờ tổng `storyboard.jpg`, lưới xem nhanh `luoi-1..4.jpg`.
- `stills.mjs EP001-joplin-2011 --stale --dry` → **0 of 118** ảnh cũ. ✅

## Nhịp cắt [ĐO, dem-cat-canh.py trên Model Link]
Trung vị 2 nhát/10 s ngang Plainfield & Greensburg; 60 s đầu 19 nhát (Model Link 18). Chi tiết ở `b3-plan.md`.

## Thẻ chữ / bản đồ trong đoạn cú đánh [ĐO]
- 45–62% (luật kit ≤ 35%): **15,9%** ✅
- Cả Đoạn 4, 34–70% (kế hoạch ≤ 35%): **30,1%** ✅ (đã bỏ thẻ ở 8 cảnh chèn của đoạn này, để con số nằm trên hiện trường).

## Tự soát 11 điểm
1. Không tên nạn nhân, bệnh viện, doanh nghiệp; cửa hàng không logo, màu trung tính ✅
2. Không dựng cái chết; số người mất chỉ bằng chấm sáng (Q1, A3, K5) — đã sửa A3 từ hình người sang chấm sáng ✅
3. Hình người: bóng không mặt, chỉ vị trí/tư thế, không hộ gia đình hư cấu ✅
4. Không từ cấm trên hình (killed/dead/collapse) ✅
5. Mọi con số trên thẻ khớp `02-bang-du-kien.md` (158, 1,000+, 50,175, 4 in 10, 1971, 182, 80 mi | 129 km, 82%, 17 vs 14, 5:09/5:11/5:17/5:34/5:36/5:38/5:50, 115–120 mph | 185–193 km/h, 22+ mi | 35+ km, 1 mi | 1.6 km, 7,400+/550+/3,000+, 10 of 20, ~4×, 60+ mi | 95+ km, 5,000 ft | 1,500 m, 200+ / ~175 ±25%, up to 90%, 16, 3 areas) ✅
6. Đơn vị song song mph | km/h, dặm | km ✅
7. Đồng hồ chạy liên tục trong đoạn cú đánh, mốc 5:34 / 5:36 / 5:38 / 5:50 theo giọng thật ✅
8. Ba điểm quay chậm mỗi điểm một cơ chế, có nhãn SLOW ✅
9. Mã quy chuẩn (ASCE 7-22, IBC 2024, ICC 500-2023) chỉ hiện trên hình, gắn công trình công cộng/phòng an toàn, không gắn nhà gỗ ✅
10. Cảnh chèn không còn thẻ chữ vô nghĩa (đã thay trích tự động bằng thẻ viết tay) ✅
11. Màu/font đúng nhận diện kênh ✅

## Còn TREO / rủi ro (chưa chặn duyệt bố cục, phải xong trước B5 render)
- **Bản đồ là sơ đồ**: ranh giới thành phố và dải đường đi vẽ tượng trưng (tây → đông). Phải đối chiếu hình dải và ranh giới với bản đồ khảo sát thiệt hại chính thức của NWS trước khi render, để tránh bị chê "AI slop".
- Nhà gỗ đang là khung (chưa có tấm tường), cửa hàng hộp và bệnh viện còn đơn giản: đây là bố cục, chi tiết và chuyển động làm ở B5.
- Chân lốc/bụi/mảnh vỡ chưa có bảng đích đo độ sáng/độ rộng; Model Link không phải hoạt họa nên không có khung cùng loại để so — cần chọn 1 phim hoạt họa lốc làm mốc so ở B5.
- Phụ đề lời đọc (Model Link có phụ đề cứng): chưa quyết.
- `kiem-lech-tai-lieu` chạy bằng tay (đối chiếu số trên thẻ với bảng), chưa chạy phản biện Swarm cho storyboard.

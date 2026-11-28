---
name: goha-ho-so-kenh
description: Bước K2 (chạy 1 lần cho mỗi kênh mới): phối hợp tu-duy-top-20-ytb, rea-video và goha-brand để chốt ngách tài liệu/giải thích, đối thủ chuẩn (Model Link), từ khóa chính của kênh, giọng đọc ElevenLabs, bảng màu nhận diện và tạo ho-so-kenh/ho-so.md. Dùng khi K1 đã xong nhưng chưa có ho-so-kenh/ho-so.md (Trạng thái: đã duyệt).
---

# Skill K2 — Lập Hồ Sơ Kênh & Model Link (`goha-ho-so-kenh`)

## Mục tiêu
Khóa 1 nguồn sự thật duy nhất tại `ho-so-kenh/ho-so.md` trước khi bắt đầu **B1 (chọn đề tài)**, để mọi quyết định về từ khóa chính, độ dài tập, giọng đọc, phong cách hình Remotion và luật chính sách đều dựa trên số đo thị trường thay vì cảm tính.

## Nguyên tắc bắt buộc ("Lựa chọn đúng hơn nỗ lực")
- **Tư duy số đo trước cảm tính:** luôn chạy `tu-duy-top-20-ytb` khảo sát 20 kênh trong ngách, chấm chọn 1 **Model Link** rõ ràng theo số liệu (Outlier, tốc độ tăng trưởng, độ dài trung bình, tỷ lệ giữ chân) và chạy `rea-video` phân tích cấu trúc ít nhất 3 video thắng.
- **Khóa từ khóa chính của kênh:** ghi rõ 1–3 từ khóa trụ cột (ví dụ ngách khí tượng Mỹ là `tornado`, `hurricane`, `flash flood`…) để Cổng Soát Điểm Mù ở B1 luôn đối chiếu trước khi chốt đề.
- **An toàn trước sáng tạo:** khóa chặt luật chống giật tít, luật tôn trọng nạn nhân (không dùng tên nạn nhân thật, không dựng cái chết người thật có tên), luật chống "AI slop" / lặp khuôn, CTA trung tính trước khi bật kiếm tiền, không chèn URL ngoài trước khi kênh xác minh xanh bước 3, và tuyệt đối không xóa video đã đăng ở kênh mới.

## Trình tự thực hiện
1. Hỏi người dùng ngắn gọn 4 thông tin nền (nếu họ chưa cung cấp):
   - Thị trường & ngôn ngữ kênh (ví dụ: Mỹ tiếng Anh, Úc/Anh, Việt Nam…)
   - Ngách tài liệu / giải thích muốn làm (ví dụ: thảm họa khí tượng có thật, sự cố hàng không/kỹ thuật, bí ẩn khoa học, lịch sử địa chất…)
   - Độ tuổi khán giả mục tiêu & kênh đã có sẵn hay lập mới hoàn toàn?
   - Phong cách hoạt hình ưu tiên trong Remotion Studio (2D SVG người que + bản đồ/radar, 2.5D parallax, hay kết hợp 3D/Blender).
2. Chạy `tu-duy-top-20-ytb` → `rea-video` → `goha-brand` để chốt:
   - Model Link số 1 & ứng viên số 2 (kèm ngày đo lại sau 30 ngày).
   - Tên kênh, handle, mô tả kênh, 10 từ khóa kênh, 10 thẻ cố định, danh mục YouTube và Quốc gia cư trú khớp thị trường mục tiêu.
   - Giọng đọc chính (ElevenLabs `voice_id`, `eleven_v4`) và độ dài mục tiêu mỗi tập (ví dụ 12–20 phút tùy lượng tư liệu).
   - Bộ màu, font chữ và nhận diện đồ họa cố định (giữ nhất quán thương hiệu nhưng **không lặp công thức thumbnail/tiêu đề** giữa các tập).
3. Tạo thư mục `ho-so-kenh/` và ghi đầy đủ vào `ho-so-kenh/ho-so.md` (thêm dòng `Trạng thái: đã duyệt` sau khi người dùng xác nhận).
4. Tạo sổ chống trùng đề tại `ho-so-kenh/so-chu-de.tsv` (chép khung từ `kit/so-chu-de-cam.tsv`).
5. Sau khi chốt K2, mời người dùng bắt đầu **B1 — Chọn đề tài & Bảng dữ kiện chính thức** cho tập đầu tiên.

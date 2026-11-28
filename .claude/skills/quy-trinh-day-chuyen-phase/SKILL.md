---
name: quy-trinh-day-chuyen-phase
description: Thiết kế và vận hành quy trình đa phase liên kết dữ liệu.
---

# Quy Trình Dây Chuyền Đa Phase (Inter-Phase Data Contract)

Hướng dẫn xây dựng, kiểm định và bàn giao các dự án sản xuất nhiều công đoạn (như dây chuyền làm phim/video từ nghiên cứu, kịch bản, thu âm, storyboard đến dựng hậu kỳ) với từng phase chi tiết, chính xác và nối khép kín bằng hợp đồng dữ liệu. Skill này không thay thế hướng dẫn nghiệp vụ chi tiết của từng phase riêng lẻ; nó khóa kiến trúc liên kết giữa các phase và chuẩn bàn giao giữa các phiên làm việc.

## When to Use
- Khi khởi tạo quy trình sản xuất hoặc SOP nhiều bước/nhiều phase cho một dự án hoặc kênh mới.
- Khi chuẩn hóa bảng Hợp đồng Dữ liệu Liên Phase (đầu ra của phase trước làm đầu vào bắt buộc của phase sau).
- Khi kiểm định chuyển tiếp giữa hai phase (ví dụ P2 → P3, P3 → P4, P4 → P5/P6).
- Khi tạm dừng công việc để bàn giao sang phiên chat mới mà vẫn giữ nguyên trạng thái dây chuyền.

## Procedure

1. **Chia dây chuyền thành các phase có ranh giới trách nhiệm rõ ràng (`P0..Pn`):**
   - Mỗi phase sở hữu một thư mục đầu ra cố định trong cấu trúc dự án và một tài liệu SOP chi tiết riêng (ví dụ trong `quy-trinh/`).
   - Không gộp nhiều công đoạn khác bản chất vào một bước làm đại khái; mỗi phase phải có mục tiêu đơn nhất và danh sách tệp sản phẩm định danh rõ.

2. **Lập bảng Hợp đồng Dữ liệu Liên Phase (`Input Contract` → `Output Contract`) ngay trong tài liệu tổng của quy trình (như `quy-trinh/README.md`):**
   - Với từng phase `Pk`, định nghĩa rõ 4 cột: **Đầu vào bắt buộc (từ `P0..P(k-1)`)**, **Tệp đầu ra có cấu trúc (JSON/TSV/SRT/MD + tệp media thật)**, **Cổng kiểm định máy/người để PASS**, và **Phase tiêu thụ trực tiếp (`P(k+1)..`)**.
   - Khóa chuẩn định danh dùng chung xuyên suốt toàn dây chuyền (ví dụ mã nguồn `SRC-xx`, mã cảnh `c01..cN`, mã tài sản `@NV_`/`@BG_`/`@DC_`, mốc thời gian SRT) để dữ liệu chạy thẳng từ đầu đến cuối không cần ánh xạ lại bằng tay.
   - Với dây chuyền có giọng đọc và dựng hình/hậu kỳ: bắt buộc dùng mốc thời gian thật từ **ElevenLabs** (`/with-timestamps` + Scribe `.words.json`) hoặc bóc băng bằng **Deepgram** làm nguồn sự thật duy nhất nối từ phase thu âm sang phase chia phân cảnh và Edit hậu kỳ.

3. **Cài cổng kiểm định đầu vào và đầu ra bằng máy trước khi mở phase kế tiếp:**
   - Trước khi bắt đầu `Pk`, kiểm tra đủ tệp đầu vào và trạng thái PASS của `P(k-1)` trong `progress.md` / `checks.md`; thiếu bất kỳ tệp bắt buộc nào thì dừng lại hoàn thiện phase trước thay vì làm tiếp trên dữ liệu ước lượng.
   - Cuối mỗi phase, viết hoặc chạy script kiểm định tự động (schema JSON, đủ trường bắt buộc, không rỗng, khớp số lượng phần tử với phase trước, sạch lỗi chính sách/định dạng) rồi lưu báo cáo kết quả vào thư mục của phase.
   - Chỉ đánh dấu hoàn thành phase sau khi cổng máy PASS 100% và bước duyệt/phản biện độc lập (nếu quy định) đã xử lý xong toàn bộ hạng mục.

4. **Đóng gói bàn giao liền mạch khi chuyển phase hoặc sang phiên chat mới:**
   - Cập nhật đồng bộ nhật ký kiểm định (`checks.md`) và trạng thái từng hạng mục (`progress.md`).
   - Tạo tệp bàn giao trong `plans/handoffs/` ghi rõ: (a) bảng Hợp đồng Dữ liệu Liên Phase đang áp dụng, (b) danh sách tệp nền tảng đã hoàn thành kèm đường dẫn thật, (c) phần còn dở dang và điều kiện PASS cụ thể, (d) trình tự các bước chạy tiếp theo.
   - Commit/push toàn bộ tệp thay đổi lên Git và cung cấp đúng một đoạn lệnh khởi động lại ngắn gọn trỏ thẳng vào tệp bàn giao để phiên mới chạy nối tiếp ngay.

## Pitfalls
- Cho phase sau khởi chạy bằng dữ liệu nháp, văn xuôi tự do hoặc số liệu tự ước lượng (như ước lượng thời lượng cảnh từ chữ thay vì lấy SRT thật từ ElevenLabs/Deepgram): sai lệch nhỏ ở đầu dây chuyền sẽ nhân rộng và làm vỡ đồng bộ ở các bước sinh hình và dựng hậu kỳ; luôn khóa tệp có cấu trúc và chạy cổng kiểm trước khi chuyển tiếp.
- Thay đổi tên trường, mã cảnh hoặc đường dẫn tệp giữa các phase mà không cập nhật hợp đồng chung: khiến script tự động ở phase sau hỏng hoặc phải sửa tay tốn thời gian; luôn giữ một chuẩn định danh thống nhất và cập nhật bảng Hợp đồng Dữ liệu Liên Phase khi điều chỉnh schema.
- Kết thúc phiên làm việc giữa chừng mà chỉ tóm tắt miệng trên khung chat, không ghi tệp bàn giao và không cập nhật `progress.md`: phiên mới dễ bỏ sót bối cảnh hoặc làm lại từ đầu; luôn khóa trạng thái vào tệp bàn giao, cập nhật sổ tiến độ và commit Git trước khi dừng.

## Verification
- Tài liệu quy trình có đủ bảng Hợp đồng Dữ liệu Liên Phase với đường dẫn và định danh khớp 1:1 giữa đầu ra `Pk` và đầu vào `P(k+1)`, script kiểm định cổng phase chạy PASS 100%, và khi chuyển phiên đã có tệp bàn giao + `progress.md` đồng bộ trên Git.

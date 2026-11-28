---
name: tu-duy-top-20-ytb
description: Nghiên cứu ngách YouTube và phân tích Top 20 kênh đối thủ.
---

# Tư Duy Top 20 YouTube

Nghiên cứu thị trường và bóc tách ngách YouTube qua công cụ Auto Trend Studio kết hợp vidIQ để tìm kênh Model Link, danh sách Top 20 đối thủ thắng, video đột biến (outlier) và bộ từ khóa có số đo thực tế. Kỹ năng này không làm nội dung phỏng đoán theo cảm tính và không tạo brand hay xuất bản video khi chưa có dữ liệu đo lường thị trường.

## When to Use
- Khi người dùng nói "tư duy Top 20", "nghiên cứu ngách", "tìm Model Link", "tìm Top 20", "chạy Auto Trend Studio", "phân tích đối thủ YouTube".
- Khi khảo sát một ngách nội dung hoặc thị trường mới cần xác định độ lớn nhu cầu, kênh đối thủ mẫu và bộ từ khóa mục tiêu.

## Procedure
1. Kết nối công cụ và khởi tạo dự án:
   - Mở môi trường Auto Trend Studio tại thư mục mã nguồn (ví dụ: `<THU_MUC_AUTO_TREND_STUDIO>\.venv\Scripts\python.exe`).
   - Tách các cụm từ khóa hạt giống từ video mẫu hoặc ý tưởng khởi đầu theo ngôn ngữ và mã quốc gia mục tiêu (ví dụ: `ja` / `JP`).
   - Khởi tạo dự án nghiên cứu trên hệ thống để lưu trữ lịch sử quét.
2. Quét kênh và phân tầng Track đối thủ:
   - Quét tối thiểu 2-3 vòng để mở rộng phổ kênh liên quan trong ngách.
   - Phân loại danh sách kênh vào các nhóm: Track 1 (kênh đối thủ cốt lõi cùng định dạng và tệp khán giả), Track 1b (kênh nhỏ mới nổi có đà tăng trưởng mạnh), Track 1c (kênh siêu mới thử nghiệm). Lọc bỏ triệt để các kênh tạp hoặc lệch ngách.
   - Chọn kênh Model Link chuẩn nhất làm thước đo chuẩn mực về hình ảnh, nhịp độ dựng và cấu trúc nội dung.
3. Đo lường chỉ số tìm kiếm và cạnh tranh bằng vidIQ:
   - Luôn sử dụng vidIQ để đo số liệu chính xác thay vì chỉ dựa vào gợi ý tìm kiếm YouTube.
   - Kiểm tra số dư credit và chạy kiểm tra trước (preflight) để duyệt hạn mức credit: `python -m autotrend.cli vidiq preflight --purpose keyword_demand --project <project_name> --phrases <ds_tu_khoa>`.
   - Chạy lệnh thu thập chỉ số từ khóa: `python -m autotrend.cli vidiq keyword-demand --project <project_name> --preflight <preflight_id>`.
   - Bóc tách các chỉ số: Lượt tìm kiếm/tháng (Search Volume), Điểm cạnh tranh (Competition score), Điểm cơ hội tổng thể (Overall score), Tỷ lệ tăng trưởng xu hướng (%), và Tỷ trọng quốc gia tìm kiếm (`topMarkets`).
4. Quét video đột biến (Outlier) và phát hiện cơ hội vùng xanh:
   - Truy xuất danh sách video Outlier (video có lượt xem/ngày hoặc tỷ lệ view vượt trội so với trung bình kênh) qua vidIQ và metadata YouTube.
   - Soát tỷ trọng thị trường (`topMarkets`): Tách riêng lượng tìm kiếm từ thị trường bản địa với lượng tìm kiếm từ Việt Nam để nhận diện các từ khóa đang bị cạnh tranh cục bộ; ưu tiên chọn từ khóa có tỷ trọng bản địa áp đảo và điểm cạnh tranh thấp.
   - Lựa chọn danh mục 3 tập thử nghiệm (pilot) dựa trên các cụm từ khóa xác nhận kép (có tăng trưởng dương trên vidIQ và có video Outlier chứng minh lực hút).
5. Đồng bộ cơ sở dữ liệu và xuất báo cáo:
   - Lưu trữ toàn bộ kênh, video và từ khóa vào cơ sở dữ liệu SQLite của dự án.
   - Xuất báo cáo Markdown tổng kết kèm file Excel đa tab (Top 20, Model Link, Outlier, Từ khóa vidIQ, Track phân tầng) để làm dữ liệu đầu vào cho bước xây dựng thương hiệu và sản xuất.

## Pitfalls
- Bỏ qua đo lường vidIQ khi nghiên cứu ngách: Gợi ý tìm kiếm YouTube thông thường không cung cấp lượng tìm kiếm hàng tháng và mức độ cạnh tranh, dễ dẫn đến nhận định sai về độ lớn thị trường; luôn đối chiếu bằng vidIQ trước khi chốt chủ đề.
- Không kiểm tra tỷ trọng quốc gia (`topMarkets`) trong kết quả vidIQ: Nhiều từ khóa có lượng tìm kiếm lớn thực chất do các đội sản xuất từ Việt Nam tra cứu nhiều chứ không phải khán giả bản địa; phải kiểm tra tỷ trọng bản địa để tránh nhảy vào vùng cạnh tranh ảo.
- Chạy API vidIQ trực tiếp mà không qua bước duyệt preflight: Tiêu tốn credit ngoài kế hoạch khi danh sách từ khóa chưa lọc sạch; luôn chạy preflight kiểm tra số dư và duyệt hạn mức trước khi gọi API.
- Giữ lại kênh đa chủ đề trong danh sách Top 20: Kênh tổng hợp có chỉ số lượt xem không phản ánh đúng nhu cầu ngách; phải rà soát và loại bỏ các kênh không thuần ngách qua tối thiểu 2 vòng lọc.
- Chọn chủ đề trụ cột theo làn sóng phim ngắn hạn đang hạ nhiệt: Các từ khóa bám theo phim truyền hình có thể đang giảm mạnh lượng tìm kiếm và có độ cạnh tranh đỏ rực; luôn kiểm tra tỷ lệ tăng trưởng trên vidIQ để tránh xây kênh trên nền xu hướng thoái trào.

## Verification
- File báo cáo Markdown và bảng tính Excel hoàn chỉnh (chứa đủ danh sách Model Link, Top 20 kênh, video Outlier và bảng từ khóa vidIQ có số đo Search Volume/Competition/topMarkets) được tạo thành công và đồng bộ vào dự án.

---
name: loc-kho-tai-lieu
description: Lọc và tinh gọn kho tài liệu thành thư viện tái sử dụng.
---

# Lọc & Tinh Gọn Kho Tài Liệu

Kiểm kê và chắt lọc một thư mục khóa học hoặc kho dữ liệu thô dung lượng lớn thành một thư viện tinh hoa gọn nhẹ, phân nhóm theo chức năng để tái sử dụng cho nhiều dự án và huấn luyện skill. Kỹ năng này chỉ sao chép chọn lọc sang thư mục con mới, không xóa, di chuyển hay sửa tệp gốc và không chuyển đổi nội dung video.

## When to Use
- Khi người dùng yêu cầu "lọc khóa học", "lọc kho dữ liệu", "gom tài liệu tinh hoa" hoặc "tách dữ liệu quan trọng để tái sử dụng / huấn luyện skill".
- Khi cần làm sạch một thư mục tài nguyên hàng chục đến hàng trăm GB chứa lẫn video, bộ cài, tài liệu chữ, prompt và tệp trùng lặp.

## Procedure
1. Kiểm kê cấu trúc và dung lượng ban đầu:
   - Liệt kê tầng gốc bằng `Get-ChildItem -LiteralPath "<thư-mục-gốc>" -Force`.
   - Chạy script `python -X utf8` thống kê số lượng tệp, tổng dung lượng và phân bố đuôi tệp theo từng thư mục con trước khi quyết định giữ hay loại.
2. Xác định bộ lọc giữ/loại rõ ràng:
   - Giữ lại tài liệu tri thức có giá trị tái sử dụng: ghi chú, tài liệu chữ (`.md`, `.txt`, `.pdf`, `.docx`, `.xlsx`), bộ prompt, kịch bản mẫu, skill mẫu, cấu hình và bộ dữ liệu tham chiếu gọn nhẹ.
   - Loại bỏ hoàn toàn: video bài giảng dung lượng lớn, bộ cài/thư viện thực thi (`.exe`, `.dll`, `.pak`), trọng số mô hình AI (`.safetensors`, `.ckpt`), cookie/phiên đăng nhập/thông tin nhạy cảm cá nhân, tài liệu lệch lĩnh vực và các bản sao trùng lặp (chỉ giữ một bản sạch mới nhất).
3. Sao chép không phá hủy và tái cấu trúc theo công năng:
   - Tạo một thư mục con mới ngay trong kho đích (ví dụ `_KHO_TINH_HOA_...`) và chỉ sao chép tệp đã lọc sang đó bằng script `python -X utf8`, giữ nguyên 100% thư mục gốc.
   - Gom tệp vào các thư mục đánh số theo mảng nghiệp vụ hoặc từng pha sản xuất thay vì giữ nguyên cây thư mục rời rạc theo tên tác giả hay bản tải về.
4. Lập mục lục tổng và lưu vết tái sử dụng:
   - Tạo tệp mục lục `00-INDEX-*.md` ở gốc thư mục tinh hoa ghi rõ số tệp gốc vs sau lọc, tỷ lệ tinh gọn, cấu trúc từng thư mục con và các nguồn trọng tâm.
   - Ghi đường dẫn và cấu trúc thư viện mới vào bộ nhớ bằng `agents_memory_update`, đính kèm tệp mục lục qua `agents_attach_file`, và mở sẵn bằng `Start-Process` nếu người dùng cần xem trực tiếp.

## Pitfalls
- Xóa hoặc di chuyển tệp gốc khi lọc: dễ mất dữ liệu không thể khôi phục nếu cần đối chiếu lại; luôn sao chép sang thư mục con mới và giữ nguyên bản gốc.
- Sao chép mù quáng cả thư mục chứa cookie hoặc tệp cấu hình cá nhân: làm rò rỉ thông tin nhạy cảm sang thư viện dùng chung cho các dự án; luôn lọc bỏ tệp cookie, token và phiên trình duyệt.
- Giữ lại tệp nhị phân nặng và bản trùng lặp nhiều phiên bản: làm phình kho tài liệu và gây nhiễu khi tra cứu hoặc huấn luyện skill; luôn lọc bỏ video/bộ cài/model weights và gộp trùng còn một bản chuẩn.
- Sao chép nguyên cấu trúc lộn xộn của thư mục gốc: khiến các dự án sau mất thời gian mò tìm theo tên khóa học; luôn phân loại lại thành các thư mục đánh số theo chức năng.

## Verification
- Thư mục gốc còn nguyên vẹn 100%, thư mục tinh hoa mới chỉ chứa tài liệu/mẫu gọn nhẹ đã phân nhóm rõ ràng kèm `00-INDEX-*.md` khớp số lượng tệp thực tế, không sót tệp nhị phân nặng hay cookie cá nhân.

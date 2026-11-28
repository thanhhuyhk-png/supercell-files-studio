---
name: ban-giao-kiem-toan-phien-moi
description: Lập hồ sơ nền và prompt kiểm toán quy trình sang phiên mới.
---

# Bàn Giao Kiểm Toán & Phản Biện Quy Trình Sang Phiên Mới

Chuẩn bị hồ sơ nền xác thực trên đĩa và khung prompt sao chép sẵn (tích hợp AK Kit) để chuyển giao phiên kiểm toán, phản biện và đề xuất nâng cấp quy trình sang một cửa sổ AI mới. Kỹ năng này bổ trợ cho `phan-bien-doc-lap` và `quy-trinh-day-chuyen-phase`; không trực tiếp sửa mã nguồn hay tài liệu quy trình trong phiên hiện tại.

## When to Use
- Khi người dùng yêu cầu viết prompt sang phiên chat mới (như Claude Opus dùng AK Kit) để phân tích, phản biện và tìm lỗ hổng quy trình.
- Khi cần lập hồ sơ bàn giao bối cảnh cho một phiên kiểm toán độc lập trong lúc phiên khác đang chạy song song hoặc nâng cấp repo/ứng dụng liên quan.

## Procedure
1. Kiểm tra thực tế cấu trúc dự án và danh mục AK Kit trên máy:
   - Rà soát cây thư mục dự án, `CLAUDE.md`, tài liệu quy trình (như `quy-trinh/README.md`), sổ tay chuẩn và các script kiểm máy chính trong `tools/` bằng công cụ đọc tệp và terminal.
   - Kiểm tra trực tiếp các mô-đun AK Kit đang cài tại `$env:USERPROFILE\.agentkit`, `$env:USERPROFILE\.claude\commands` và `$env:USERPROFILE\.claude\skills` để chỉ định đúng tên kỹ năng có thật (ví dụ `ak-scout`, `ak-analyze`, `ak-sequential-thinking`, `ak-code-review`, `ak-plan`, kèm mô-đun chuyên ngành phù hợp như `ak-filmmaking`, `ak-youtube`).
2. Gom điểm vênh thực tế trực tiếp từ tệp nguồn:
   - Đọc nhanh các tệp quy trình và script cổng kiểm đang vận hành để ghi nhận trước những điểm lệch giữa tài liệu và thực thi (kèm đúng đường dẫn tệp) thay vì chỉ tóm tắt theo trí nhớ.
3. Lưu hồ sơ nền lên đĩa trước khi viết prompt:
   - Tạo tệp bàn giao có cấu trúc trong `plans/handoffs/` của dự án, tổng hợp mục tiêu kiểm toán, bản đồ tệp cần đối chiếu, kết quả chạy thử gần nhất và các điểm vênh đã soi thấy.
4. Soạn khung prompt sao chép sẵn với đủ 3 rào chắn bắt buộc:
   - **Cô lập phiên song song:** cấm tuyệt đối đọc-refactor hoặc sửa mã các repo/ứng dụng đang được phiên khác nâng cấp (chỉ đánh giá giao tiếp API từ phía dự án chính) và cấm tự khởi chạy lô tác vụ nền.
   - **Cổng 2 giai đoạn:** khóa cứng Giai đoạn 1 chỉ kiểm toán, lập báo cáo và đề xuất lộ trình nâng cấp rồi **dừng chờ người dùng duyệt**, chưa được sửa mã hay tài liệu quy trình trước khi qua Giai đoạn 2.
   - **Kỷ luật bằng chứng:** yêu cầu phiên mới tự đọc trực tiếp toàn bộ tệp gốc trên đĩa (không chỉ tin hồ sơ tóm tắt), tách bạch rõ `[ĐO]` (dẫn đường dẫn tệp + dòng/giá trị thực tế) và `[SUY LUẬN]`, phản biện thẳng vào lỗ hổng chất lượng, tốc độ và bản quyền.
5. Trả lời ngắn gọn kèm liên kết tới tệp hồ sơ nền và khối markdown sẵn sàng sao chép sang phiên mới.

## Pitfalls
- Tự đoán tên kỹ năng hoặc lệnh AK Kit mà không kiểm tra thư mục cài đặt: dễ tạo prompt gọi mô-đun không tồn tại hoặc bỏ sót công cụ mạnh sẵn có; luôn kiểm tra `$env:USERPROFILE\.agentkit`, `$env:USERPROFILE\.claude\commands` và `$env:USERPROFILE\.claude\skills` trước.
- Viết prompt kiểm toán chung chung mà không đọc tệp dự án và không lưu hồ sơ nền: phiên mới thiếu ngữ cảnh thực chiến và dễ bỏ lọt các điểm vênh giữa tài liệu quy trình với script; luôn soi thực tế các tệp cốt lõi và lưu bản tóm tắt vào `plans/handoffs/` trước.
- Thiếu ranh giới cô lập phiên song song hoặc thiếu cổng dừng sau Giai đoạn 1: phiên kiểm toán có thể đụng chạm mã nguồn đang được phiên khác sửa hoặc tự ý chỉnh quy trình khi chưa được duyệt; luôn ghi rõ phạm vi cấm đụng và yêu cầu dừng chờ duyệt sau Giai đoạn 1.
- Không ép kiểm chứng trực tiếp trên đĩa và phân tách `[ĐO]` với `[SUY LUẬN]`: phản biện dễ biến thành nhận xét xã giao hoặc lặp lại điểm mù của phiên trước; luôn yêu cầu dẫn đường dẫn tệp và số liệu thực đọc được.

## Verification
- Tệp hồ sơ nền đã được lưu trong `plans/handoffs/` với các điểm vênh đối chiếu từ tệp thật, mọi mô-đun AK Kit nêu trong prompt đều khớp danh sách cài đặt trên máy, và khung prompt dán tay có đủ 3 rào chắn (cô lập phiên song song, cổng dừng Giai đoạn 1, tách `[ĐO]` / `[SUY LUẬN]`).

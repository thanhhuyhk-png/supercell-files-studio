# Khuôn brief giao phiên con / agent (dựng cảnh, QC, viết kịch bản)

Lập 09/11/2026 sau khi anh nhắc: bài học chỉ nằm ở bộ nhớ của phiên chính thì phiên con và agent không thấy, nên làm đúng quy trình mà
nhắm sai chuẩn. Mọi brief chép khối "Đọc trước" và "Chuẩn đo" dưới đây, rồi thêm phần việc riêng. Ví dụ đầy đủ đã chạy:
`plans/261108-1723-tap-that-dem-truoc-ngay-lon/buoc4/brief-chung.md`, `sua-vong1.md`.

## Đọc trước (bắt buộc, chép nguyên vào brief)
- `CLAUDE.md` (Hồ sơ dự án, luật cứng, vùng cấm, bước tốn phí).
- `docs/tinh-hoa-what-if.md`, nhất là mục 3 (hình) và **mục 8 (bài học so kênh mẫu awaken)**.
- Kịch bản và plan của tập; storyboard đã duyệt.
- Trước khi chốt thế giới, bối cảnh, UI mới: tra mục 2 và 4 của `plans/reports/bang-cu-may-uy0-261108.md` (không trùng dấu riêng kênh mẫu).

## Chuẩn đo (chép vào brief)
- Chuẩn là **kênh mẫu**, không phải bản trước của mình. Video mẫu: `<THU_MUC_NGHIEN_CUU>/awaken.studios/` (XbX, UY0).
- Kịch bản/storyboard: mỗi khoảng 3 s một ý hình mới; cận tay + màn hình ≤ 1/4 số cảnh; mặc định cỡ trung/rộng, nhân vật trọn dáng;
  thế giới ẩn dụ riêng 20–30 % thời lượng; 2–3 nguồn sáng nhấn mỗi khung.
- Mọi cảnh có nhân vật hoặc dấu vết rõ và chuyển động liên tục; chữ trên hình đúng ngôn ngữ của bản, đúng kịch bản.
- QC: đặt cạnh kênh mẫu cùng giây (băm 1 khung/giây, `tools/kiem/do-lech-1s.py`, `tools/kiem/dem-cat-canh.py`), chấm "khung này có sống,
  hấp dẫn bằng khung cùng loại của họ không", cộng bảng lỗi CHẶN/NẶNG/NHẸ; "0 CHẶN" không đủ để nói đạt.

## Phần việc riêng (điền)
- Việc, cảnh/khâu phụ trách; file được sửa/tạo (mỗi phiên sở hữu file riêng); file chỉ đọc.
- Tiêu chí xong đo được; hạn; nơi ghi báo cáo.
- Giới hạn: không tiêu tiền, không tải gì, không commit (trừ khi brief ghi rõ), không file nặng trong `studio/public/`, một tiến trình
  Blender mỗi lúc qua lệnh chờ VRAM.
- Báo cáo theo từng tiêu chí đạt/chưa, liệt kê quyết định và giả định tự đưa ra, kết `Status: DONE | DONE_WITH_CONCERNS | BLOCKED |
  NEEDS_CONTEXT` kèm model thật.

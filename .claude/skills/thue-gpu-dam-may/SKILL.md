---
name: thue-gpu-dam-may
description: Thuê GPU đám mây để dựng phim và chạy tác vụ nặng.
---

# Thuê GPU Đám Mây

Thuê và quản lý máy ảo GPU trên đám mây (RunPod) để dựng phim và xử lý tác vụ nặng, giải phóng hoàn toàn tài nguyên cho máy cục bộ của người dùng. Kỹ năng này không can thiệp vào máy ảo của các dự án khác đang chạy chung tài khoản.

## When to Use
- Khi cần render video dài, dựng nhiều phân đoạn song song hoặc xuất hàng loạt ảnh tĩnh nặng.
- Khi người dùng yêu cầu "thuê GPU", "render đám mây", "dùng RunPod", hoặc nhắc nhở không render trên máy cục bộ làm đơ máy.
- Khi máy tính cục bộ đang bận nhiều tác vụ và cần dọn dẹp tiến trình nặng.

## Procedure
1. Kiểm tra tài nguyên và báo trước:
   - Kiểm tra GPU máy nhà (`nvidia-smi`) và danh sách pod đang chạy qua `python -X utf8 -I tools/may-thue/runpod.py ds`.
   - Báo trước cho người dùng loại GPU, mức giá ước tính (USD/giờ), thời lượng và các phân đoạn cần dựng trước khi khởi tạo.
2. Khởi tạo máy ảo:
   - Chọn pod Secure Cloud (RTX 3090, RTX 4000 Ada hoặc tương đương) phù hợp với ngân sách.
   - Kiểm tra kết nối SSH ngay khi pod sẵn sàng (`ssh -i ... -o ConnectTimeout=10`). Nếu treo khởi động SSH, xoá ngay lập tức và tạo pod khác.
3. Đóng gói và đẩy dữ liệu:
   - Tạo bundle mã nguồn tinh gọn và tệp cấu hình cần thiết, tránh tải lên các tệp nặng không dùng đến.
   - Đẩy bundle lên máy ảo qua SSH/SCP.
4. Điều tiết tải render trên máy ảo:
   - Giới hạn số luồng và độ song song (ví dụ: tối đa 2 luồng × concurrency 6) để GPU máy thuê không bị quá nhiệt hoặc quá tải (giữ mức tải mát dưới 70°C).
   - Chạy dựng các phân đoạn video hoặc ảnh tĩnh theo từng đợt có giám sát.
5. Thu hồi sản phẩm và xoá máy:
   - Tải toàn bộ tệp kết quả về máy cục bộ và kiểm tra tính toàn vẹn.
   - Xoá hẳn pod vừa dùng ngay sau khi kéo xong tệp. Tuyệt đối không để máy ảo chạy nhàn rỗi làm phát sinh chi phí.
   - Báo cáo số dư tài khoản và chi phí thực tế cho đợt chạy.

## Pitfalls
- Render tác vụ nặng trực tiếp trên máy cục bộ: Gây đơ máy và gián đoạn công việc của người dùng; phải chủ động đề xuất hoặc chuyển sang thuê GPU đám mây.
- Thuê máy mà không báo trước: Luôn báo rõ cấu hình, ước tính chi phí và thời gian để người dùng chủ động điều hành.
- Gửi quá nhiều luồng render cùng lúc: Làm GPU máy ảo bị quá tải, sập tiến trình hoặc tăng nhiệt độ quá mức; phải giới hạn concurrency và luồng chạy vừa phải.
- Quên xoá pod sau khi xong việc: Máy ảo tiếp tục tính phí theo thời gian chạy dù không có tác vụ; phải xoá pod ngay khi vừa tải xong dữ liệu.
- Xoá nhầm pod của dự án khác: Tài khoản có thể dùng chung cho nhiều dự án song song; chỉ được thao tác đúng ID của pod mình vừa tạo.

## Verification
- Toàn bộ video/ảnh tĩnh được render thành công, tải đủ về máy cục bộ, và lệnh liệt kê pod xác nhận pod đã được xoá sạch (0 pod nhàn rỗi của dự án).
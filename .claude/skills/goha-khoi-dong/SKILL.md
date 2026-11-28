---
name: goha-khoi-dong
description: Bước K1 (chạy 1 lần trên mỗi máy): kiểm tra máy tính, phần mềm nền (Python 3.10+, FFmpeg, Node.js 20+, Remotion Studio, Blender tùy chọn), thiết lập tệp khóa .env từ khoa-api.mau, kiểm tra thư viện Python/Node và ghi dấu hoàn tất K1 vào kiem-may.md. Dùng khi người dùng gõ "bắt đầu", "kiểm máy", hoặc khi kiem-may.md chưa có dòng "K1: xong".
---

# Skill K1 — Khởi động & Kiểm tra máy (`goha-khoi-dong`)

## Mục tiêu
Đảm bảo máy tính của hội viên đủ phần mềm, thư viện và khóa API an toàn để chạy mượt toàn bộ quy trình làm phim tài liệu 2D/2.5D/3D bằng Remotion (`B0 → B8`) mà không vấp lỗi môi trường giữa chừng.

## Quy tắc bảo mật cứng
- **KHÔNG BAO GIỜ** đọc nội dung tệp `.env` hay in giá trị khóa API ra màn hình. Chỉ kiểm tra trạng thái `CO` / `THIEU` thông qua script `tools/kiem-may/kiem-may.py`.
- Luôn hỏi xác nhận trước khi cài gói lớn (`pip install`, `npm install`).

## Trình tự thực hiện
1. Chạy từ thư mục gốc của kit:
   ```powershell
   python tools/kiem-may/kiem-may.py
   ```
2. Đọc bảng kết quả và giải thích ngắn gọn bằng tiếng Việt đời thường:
   - **Bắt buộc cho dây chuyền lõi (`B0 → B8`):**
     - Python `3.10+` và các thư viện trong `requirements.txt`.
     - FFmpeg + FFprobe (có trong `PATH`) để xử lý giọng, trộn SFX/nhạc và chuẩn hóa `-14 LUFS`.
     - Node.js `20+` + `npm` để cài và chạy **Remotion Studio** trong `studio/`.
     - Tệp `.env` (chép từ `khoa-api.mau`) có `GEMINI_API_KEY` (phản biện chéo, QC thị giác/âm thanh) và `ELEVENLABS_API_KEY` (thu giọng `eleven_v4`, xuất mốc chữ, tạo SFX).
   - **Khuyến nghị khi render tập dài 12–20 phút:** `RUNPOD_API_KEY` trong `.env` + khóa SSH để chạy `tools/may-thue/runpod.py` (thuê GPU RTX 3090/4090 chỉ ~0,50 USD/tập, không làm đơ máy nhà).
   - **Tùy chọn mở rộng:**
     - **Blender** nếu bạn dùng nhánh dựng 2.5D/3D trong `tools/blender/`.
     - **GPM Login** (cổng `19995`) nếu muốn chạy script hỗ trợ tải lên ở `tools/gpm/` (hoặc tự tải tay lên YouTube Studio).
3. Nếu thiếu thư viện Python: đề xuất chạy `pip install -r requirements.txt` (chạy sau khi người dùng đồng ý).
4. Nếu chưa cài `studio/node_modules`: đề xuất chạy `npm install` trong thư mục `studio/` và kiểm tra `npm run typecheck`.
5. Nếu chưa có `.env`: hướng dẫn người dùng tự chép `khoa-api.mau` thành `.env` rồi dán khóa API vào máy họ (tuyệt đối không bảo người dùng dán khóa vào khung chat!).
6. Khi mọi mục bắt buộc đều đạt, chạy lại:
   ```powershell
   python tools/kiem-may/kiem-may.py --ghi-ket-qua
   ```
   để tạo `kiem-may.md` có dòng `K1: xong`.
7. Báo gọn kết quả K1 và chuyển ngay sang **K2 (`goha-ho-so-kenh`)**.

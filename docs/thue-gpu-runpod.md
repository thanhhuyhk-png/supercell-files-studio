# Phương án Render Remotion & Blender: PC cá nhân hoặc tùy chọn GPU đám mây (RunPod)

Một tập phim tài liệu hoạt họa dài 12–20 phút (20.000–36.000 khung hình Full HD 30fps) có **2 phương án triển khai linh hoạt**:
1. **Phương án 1 — Chạy 100% trên PC cá nhân:** nếu máy tính của bạn có CPU/GPU đủ mạnh, bạn hoàn toàn không cần thuê hạ tầng ngoài — chỉ cần chạy thẳng `master.py` hoặc `npx remotion render` trên máy.
2. **Phương án 2 — Tùy chọn đẩy lên GPU đám mây (RunPod):** nếu máy cá nhân cấu hình vừa phải hoặc bạn muốn giữ máy nhà chạy mượt cho công việc khác, có thể đóng gói bundle gọn đẩy lên pod GPU đám mây, render xong kéo file về rồi **xóa pod ngay lập tức**.

---

## 1. Quy tắc duyệt chi & an toàn tải GPU
- **Luôn duyệt chi trước khi chạy:** luôn chạy lệnh kiểm tra cấu hình (`runpod.py gia` / `runpod.py thue <card>` không kèm `--dong-y`, chưa phát sinh chi phí) để chủ kênh duyệt trước trong chat; chỉ thêm `--dong-y` sau khi đã được xác nhận.
- **Không làm quá tải GPU/CPU:** giữ số luồng render song song vừa sức pod (**2–3 luồng** cho Remotion hoặc **3–6 luồng** cho Blender tùy số nhân vCPU), kiểm tra tải GPU/RAM trước và trong khi chạy.
- **Xóa pod ngay khi xong:** chỉ bấm *Stop* vẫn giữ ổ đĩa; bắt buộc gọi `runpod.py xoa <pod_id>` (hoặc bấm **Terminate** trên bảng điều khiển RunPod) ngay sau khi tải xong file cuối.

---

## 2. Kinh nghiệm thực chiến render Remotion 2D/2.5D SVG trên đám mây
- **Chọn cấu hình ổn định (Secure Cloud On-Demand):**
  - Ưu tiên pod nhiều vCPU (như RTX 3090 32 vCPU hoặc RTX 4090 16+ vCPU).
  - Luôn chọn **On-Demand** (không chọn Spot) để tránh bị thu hồi pod giữa chừng.
- **Đóng gói bundle Remotion nhẹ (~20–26 MB):**
  - Bundle sẵn trên máy nhà (`npx remotion bundle`), kèm tệp `.map` nếu bundle dùng source map.
  - Đẩy gói lên pod qua SSH/SCP.
- **Chạy render song song có kiểm soát:**
  - Chia tập thành nhiều khúc khung hình cân đều, chạy **2–3 luồng song song** với cờ **`--gl=angle`** (đặc biệt hiệu quả khi cảnh có bộ lọc nhiễu SVG `feTurbulence`).
- **Kéo file theo từng khúc:** khúc nào xong tải ngay về máy để giảm rủi ro, kéo xong khúc cuối là xóa pod tức thì.

---

## 3. Thiết lập RunPod lần đầu (chỉ cần nếu dùng Phương án 2)
1. **Tạo tài khoản:** đăng ký tại https://www.runpod.io và nạp hạn mức theo nhu cầu sử dụng thực tế.
2. **Lưu khóa API an toàn:** tạo khóa tại **Settings → API Keys**, sau đó thêm `RUNPOD_API_KEY` vào **Goha Key Vault** (khuyên dùng, chạy qua `gk run -- ...`) hoặc dòng `RUNPOD_API_KEY=` trong tệp `.env` dự phòng.
3. **Tạo cặp khóa SSH trên máy bạn:**
   ```powershell
   ssh-keygen -t ed25519 -f "$HOME\.ssh\goha_runpod" -C "my-runpod-key"
   ```
   Mở tệp khóa **công khai** `~/.ssh/goha_runpod.pub` (tuyệt đối không gửi tệp khóa bí mật không có đuôi `.pub`!), dán nội dung vào RunPod **Settings → SSH Public Keys → Save**.

---

## 4. Điều khiển RunPod bằng dòng lệnh (`tools/may-thue/runpod.py`)
Tất cả lệnh chạy từ thư mục gốc của kit (bọc qua `gk run --` khi dùng Goha Key Vault), dùng thuần thư viện chuẩn Python và **không bao giờ in khóa API**:

```powershell
# 1. Xem danh sách máy còn trống trên Secure Cloud (chưa phát sinh phí)
gk run -- python -X utf8 -I tools/may-thue/runpod.py gia 3090
gk run -- python -X utf8 -I tools/may-thue/runpod.py gia 4090

# 2. Chạy thử xem thông số trước khi duyệt chi (CHƯA thuê)
gk run -- python -X utf8 -I tools/may-thue/runpod.py thue 4090

# 3. Khởi tạo pod thật (chỉ chạy sau khi chủ kênh duyệt chi)
gk run -- python -X utf8 -I tools/may-thue/runpod.py thue 4090 --dong-y

# 4. Chờ pod khởi động và lấy câu lệnh SSH
gk run -- python -X utf8 -I tools/may-thue/runpod.py cho <pod_id>

# 5. Xem danh sách pod đang chạy (nhớ kiểm tra để không quên tắt!)
gk run -- python -X utf8 -I tools/may-thue/runpod.py ds

# 6. XÓA HẲN pod ngay khi xong để ngắt phiên đám mây
gk run -- python -X utf8 -I tools/may-thue/runpod.py xoa <pod_id>
```

---

## 5. Nhánh render Blender 3D / Eevee trên RunPod (tùy chọn)
Nếu bạn dùng các script dựng bối cảnh 3D trong `tools/blender/`:
- Bắt buộc đặt biến môi trường **`NVIDIA_DRIVER_CAPABILITIES=all`** (`runpod.py` đã tự đặt sẵn). Nếu thiếu, Blender sẽ rơi về CPU (`llvmpipe`).
- Trước khi chạy lô render, luôn kiểm GPU bằng `tools/may-thue/kiem-gpu.py` (tự thoát mã 1 nếu phát hiện software renderer).
- Đóng gói script sạch bằng `python -X utf8 -I tools/may-thue/dong-goi.py` (script tự chặn các tệp thuộc vùng cấm `.env`, `*key*`, `cookies/`).
- Lưu ý file `.sh` (`chay-tren-may-thue.sh`) luôn giữ chuẩn xuống dòng **LF** (CRLF sẽ làm bash trên Ubuntu báo lỗi `set: pipefail`).

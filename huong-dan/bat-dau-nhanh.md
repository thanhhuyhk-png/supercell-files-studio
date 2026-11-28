# Bắt đầu nhanh trong 5 phút (`v1.1.0`)

Tóm tắt gọn nhất từ lúc tải kit về máy tới khi mở được Remotion Studio và chạy tập đầu tiên. Nếu bạn không quen dòng lệnh và dùng **Antigravity App** hoặc **Claude Desktop App**, xem thêm hướng dẫn chi tiết từng cú click ở `huong-dan/dung-app-claude.md`.

## 1. Tải kit về máy
- **Cách 1 — Tải file ZIP (nhanh nhất, không cần Git):**
  Tải file ZIP từ bài hướng dẫn hội viên trên `nguyenhieuai.com` hoặc từ `https://github.com/goha-members/goha-tham-hoa-us-kit` (**Code → Download ZIP**), rồi giải nén vào một thư mục ngắn gọn, không dấu tiếng Việt, ví dụ:
  `D:\ThamHoaUSKit`
  *(Kiểm tra bên trong thư mục đó thấy ngay `CLAUDE.md`, `README.md` và `.claude/` — tránh để lồng 2 lớp thư mục).*
- **Cách 2 — Dùng Git (kéo bản cập nhật sau này chỉ bằng 1 lệnh):**
  ```powershell
  mkdir D:\ThamHoaUSKit
  cd D:\ThamHoaUSKit
  git init -b main
  git remote add kit https://github.com/goha-members/goha-tham-hoa-us-kit.git
  git pull kit main
  ```

## 2. Thiết lập khóa API an toàn (`Goha Key Vault` khuyên dùng)
- **Khuyên dùng (Hệ thống Goha):** mở app **Goha Key Vault**, lưu `GEMINI_API_KEY`, `ELEVENLABS_API_KEY` (và tùy chọn `RUNPOD_API_KEY` nếu dùng GPU đám mây), cấp quyền cho thư mục `D:\ThamHoaUSKit`, rồi chạy lệnh gọi API qua `gk run -- <lệnh>` để tự động che `[REDACTED]` trên log.
- **Dự phòng (dùng độc lập):** chép `khoa-api.mau` thành `.env` ngay tại thư mục gốc của kit, dán khóa rồi lưu lại (`.claude/settings.json` tự chặn AI đọc `.env`).

## 3. Cài thư viện nền (làm 1 lần)
```powershell
pip install -r requirements.txt
cd studio
npm install
npm run typecheck
cd ..
python tools/kiem-may/kiem-may.py --ghi-ket-qua
```

## 4. Mở App AI đúng thư mục kit và gõ `bắt đầu`
- **Trên Antigravity App (PC):** chọn **Open Folder** → chọn thư mục `D:\ThamHoaUSKit` (chọn model **`Gemini 4 NEON` mức suy luận `Extra High`** để tận dụng tối đa Phản biện Swarm) → gõ `bắt đầu`.
- **Trên Claude Desktop App:** mở tab **Code** → bấm **+ New** → chọn thư mục `D:\ThamHoaUSKit` → gõ `bắt đầu`.

AI sẽ xác nhận bước **K1** (máy đã đủ công cụ & kiểm trạng thái Goha Key Vault / `.env`) → dẫn bạn hoàn tất **K2** (chốt ngách, Top 20, Model Link, lưu `ho-so-kenh/ho-so.md`) → bước vào **`B1`** (kèm **Swarm Voi–Cá Vàng + TRIZ** & **`kiem-lech-tai-lieu`**) cho tập đầu tiên và tự dừng chờ bạn duyệt ở mỗi cổng **🛑**.

## 5. Xem thử Remotion Studio ngay lập tức
Trong thư mục `studio/`, chạy:
```powershell
npm run studio
```
Mở `http://localhost:3430` để xem tập demo 2D SVG `Rewind`, bảng nhân vật `Cast`, kiểm font `KiemChu` và các mẫu đồ họa `GohaUi`.

## 6. Cập nhật kit mà không mất dữ liệu riêng
- Luật riêng của kênh đặt ở `rieng/ghi-de.md`.
- Skill tùy biến đặt ở `.claude/skills/rieng-<tên>/`.
- Khi có bản cập nhật mới: chạy `git pull kit main` (hoặc giải nén ZIP mới đè các thư mục kit nhưng **giữ nguyên** `.env`, `kiem-may.md`, `rieng/`, `ho-so-kenh/`, `tap/`, `.claude/skills/rieng-*/`).

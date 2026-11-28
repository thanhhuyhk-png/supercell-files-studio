# Dùng Kit bằng File ZIP trên Antigravity App & Claude Desktop App (Không cần Git)

Hướng dẫn từng bước cho người mới: chỉ cần tải file ZIP, giải nén, kết nối **Goha Key Vault** và mở trực tiếp bằng **Antigravity App** hoặc **Claude Desktop App (tab Code)** trên PC.

---

## Bước 1: Tải file ZIP & giải nén đúng lớp thư mục
1. Tải file ZIP bộ Kit (`v1.1.0`) từ trang hội viên **`nguyenhieuai.com`** (hoặc chấp nhận lời mời vào tổ chức GitHub `goha-members`, vào `https://github.com/goha-members/goha-tham-hoa-us-kit` → bấm nút xanh **Code** → **Download ZIP**).
2. Giải nén vào một thư mục ngắn gọn, **không dấu tiếng Việt, không khoảng trắng dài**, ví dụ:
   `D:\ThamHoaUSKit`
3. **Kiểm tra rất quan trọng:** mở thư mục `D:\ThamHoaUSKit` ra, bạn phải thấy **ngay ở bên trong** có tệp `CLAUDE.md`, `README.md`, thư mục `.claude/`, `studio/`, `tools/`.
   - Nếu giải nén ra bị lồng thêm một lớp `goha-tham-hoa-us-kit-main`, hãy cắt toàn bộ tệp bên trong dán ra ngoài hoặc trỏ app thẳng vào thư mục chứa `CLAUDE.md`.

---

## Bước 2: Thiết lập khóa API an toàn (`Goha Key Vault` khuyên dùng)

### Cách A — Khuyên dùng: Quản lý tập trung bằng `Goha Key Vault`
1. Cài và mở **Goha Key Vault** từ gói công cụ Hệ thống Goha trên **`nguyenhieuai.com`**.
2. Nhập khóa API (`GEMINI_API_KEY`, `ELEVENLABS_API_KEY` và tùy chọn `RUNPOD_API_KEY`) vào đúng nhóm Preset có sẵn; kho tự mã hóa bằng **`AES-256-GCM` + `Windows DPAPI`**.
3. Chọn thư mục `D:\ThamHoaUSKit` trong tab **Dự Án & Phân Quyền** (chế độ *Hỏi Popup 1 chạm* hoặc *Cho phiên 8 giờ*).
4. Khi chạy lệnh gọi API trong dây chuyền, bọc qua `gk run -- <lệnh>`: khóa được nạp trực tiếp vào bộ nhớ và tự che thành `[REDACTED]` trên luồng log — AI Agent không bao giờ thấy khóa thật.

### Cách B — Dự phòng (nếu dùng độc lập chưa cài Goha Key Vault): Tệp `.env`
1. Tìm tệp `khoa-api.mau` ngay ở thư mục gốc của kit.
2. Sao chép và đổi tên thành `.env` (có dấu chấm ở đầu, **không có đuôi `.txt`**).
   - *Mẹo nhanh trên Windows:* mở Notepad → **File → Open** chọn `khoa-api.mau` → dán khóa sau dấu `=` → **File → Save As** → đổi *Save as type* thành **All Files (`*.*`)** → đặt tên `.env` → bấm **Save**.
3. Tuyệt đối không gửi `.env` cho người khác và không dán khóa API trực tiếp vào khung chat AI.

---

## Bước 3A: Mở và chạy ngay trên Antigravity App (PC — tận dụng `Gemini 4 NEON Extra High`)
1. Cài và mở **Antigravity App** trên PC.
2. Chọn **File → Open Folder** → trỏ đúng vào thư mục `D:\ThamHoaUSKit`.
3. Kiểm tra khung Workspace đã nhận đúng thư mục có `CLAUDE.md` và `.claude/skills/` (**22 Skill**). Chọn mô hình **`Gemini 4 NEON` mức suy luận `Extra High`** cho khâu nghiên cứu và phản biện Swarm.
4. Nhập câu lệnh khởi động vào khung chat:
   > `Đọc CLAUDE.md và chạy bước K1 kiểm máy bằng python tools/kiem-may/kiem-may.py, sau đó hướng dẫn tôi lập hồ sơ kênh K2.`
5. Khi bắt đầu làm từng tập, gọi thẳng theo bước, ví dụ:
   - `Bắt đầu B1 chọn đề tài cho tập EP001, chạy Cổng Soát Điểm Mù 4 câu, Swarm Voi–Cá Vàng (swarm-phan-bien-egm) và kiểm lệch tài liệu (kiem-lech-tai-lieu)`
   - `Chạy B4 xuất storyboard ảnh tĩnh và kiểm định khung hình`
   - `Chạy B8 QC Swarm độc lập cho bản Master trước khi đóng gói Postpack`

---

## Bước 3B: Mở và chạy ngay trên Claude Desktop App (tab Code / Local)
1. Cài và mở **Claude Desktop App** trên Windows/macOS (bản hỗ trợ tab **Code**).
2. Chọn tab **Code** ở thanh điều hướng → bấm **+ New** để mở phiên làm việc mới.
3. Bấm biểu tượng **chọn thư mục (Folder)** ở dưới ô nhập liệu → trỏ đúng vào `D:\ThamHoaUSKit` (thư mục có `CLAUDE.md` và `.claude/settings.json`).
4. Gõ đúng hai chữ: **`bắt đầu`** rồi nhấn Enter.

Claude sẽ tự chạy `python tools/kiem-may/kiem-may.py` kiểm tra Python, Node.js, FFmpeg, Goha Key Vault / `.env`, Remotion và hướng dẫn bạn hoàn tất K1 → K2 → B1. Anh em cũng có thể mở **song song cả Antigravity (`Gemini 4 NEON Extra High`) lẫn Claude Desktop** trên cùng thư mục kit để phản biện chéo đa họ.

---

## Bước 4: Cập nhật khi chủ kit ra phiên bản mới (không mất dữ liệu riêng)
1. Tải bản ZIP mới nhất và giải nén vào một thư mục tạm.
2. Chép các thư mục/tệp của kit (`CLAUDE.md`, `README.md`, `HUONG-DAN.md`, `huong-dan/`, `docs/`, `tools/`, `.claude/settings.json`, các skill gốc trong `.claude/skills/`, và phần lõi `studio/src/engine/`, `engine3d/`, `goha-nv2d/`, `goha-ui/`, `goha-cuon-thu/`) đè sang thư mục làm việc của bạn.
3. **TUYỆT ĐỐI GIỮ NGUYÊN KHÔNG XÓA/KHÔNG ĐÈ:**
   - `.env` (nếu bạn đang dùng phương án khóa dự phòng)
   - `kiem-may.md`
   - `ho-so-kenh/` (hồ sơ kênh & Model Link của bạn)
   - `rieng/` (luật ghi đè riêng của bạn)
   - `tap/` và các tập riêng của bạn trong `studio/src/episodes/<slug>/`
   - `.claude/skills/rieng-*/` (các skill bạn tự tùy biến)
4. Đóng và mở lại phiên mới trên Antigravity / Claude Desktop để nạp đủ **22 Skill** bản mới nhất.

# Kit Goha Thảm Họa US (`v1.1.0`) — Làm Phim Tài Liệu Hoạt Họa 2D/2.5D/3D Bằng Remotion (`B0 → B8`)

Trọn bộ quy trình thực chiến **`B0 → B8`**, **22 Skill cho Claude Code / Antigravity** (tích hợp **Phản biện Swarm Voi–Cá Vàng + TRIZ** tận dụng **`Gemini 4 NEON` mức suy luận `Extra High`** và **Soi lệch tài liệu tự động**), quản lý API key an toàn cùng **Goha Key Vault**, **Remotion Studio 2D/2.5D/3D** vẽ khung hình bằng code (React + SVG + Three.js), bộ **~20 script QC tự động** và hai phương án render linh hoạt (chạy 100% trên PC mạnh hoặc đẩy GPU đám mây có cổng duyệt chi trước).

Bộ kit trao trọn vẹn tinh hoa sản xuất thật — chỉ lược bỏ tên kênh, logo, tập phim thật, khóa API và dữ liệu riêng — để bạn giải nén dùng ngay trên máy tính cá nhân và lắp đúng thương hiệu, ngách và ngôn ngữ của riêng mình.

> **Không quen dòng lệnh hay Git?** Đọc ngay `huong-dan/dung-app-claude.md`: chỉ cần **tải file ZIP**, giải nén rồi mở thẳng bằng **Claude Desktop App (tab Code)** hoặc **Antigravity App** trên PC — không cần gõ lệnh Git phức tạp.

---

## Bạn nhận được gì trong bộ Kit `v1.1.0`?

| Thành phần | Vị trí trong kit | Giá trị thực chiến |
|---|---|---|
| **Hiến pháp & Quy trình `B0 → B8`** | `CLAUDE.md` + `docs/` | Cổng Soát Điểm Mù 4 câu, luật nguồn dữ kiện NWS/NOAA/FEMA/USGS, luật tôn trọng nạn nhân, luật chống lặp khuôn, sổ tái sử dụng âm thanh/hình ảnh (`docs/tai-su-dung.md`) và hướng dẫn tùy chọn GPU đám mây (`docs/thue-gpu-runpod.md`). |
| **22 Skill thực chiến (nâng cấp Swarm + TRIZ)** | `.claude/skills/` | Mở app đúng thư mục kit là nạp ngay: `goha-khoi-dong`, `goha-ho-so-kenh`, `tu-duy-top-20-ytb`, `rea-video`, `goha-brand`, `what-if-animation`, `kich-ban-pro`, `mkt-hook-kallaway`, `humanizer`, `phan-bien-doc-lap`, **`swarm-phan-bien-egm`**, **`kiem-lech-tai-lieu`**, `sound-design`, `ak-youtube-thumbnail-design`, `thue-gpu-dam-may`, `goha-upload-video`, `san-xuat-youtube-shorts`, `dieu-phoi-san-xuat-tap-tu-dong`, `quy-trinh-day-chuyen-phase`, `kiem-toan-quy-trinh-san-xuat`, `ban-giao-kiem-toan-phien-moi`, `loc-kho-tai-lieu`. |
| **Remotion Studio 2D / 2.5D / 3D** | `studio/` | Toàn bộ lõi engine vẽ nhân vật người que 2D (`goha-nv2d`, `engine`), bối cảnh 2.5D/3D (`engine3d`, `kiem-boi-canh`), bộ đồ họa thẻ/số liệu (`goha-ui`, `goha-cuon-thu`, `lop-phu`), bộ font SIL OFL cài sẵn (`studio/public/fonts/`) cùng 2 tập demo sạch (`rewind`, `copy-paste`) chạy thử ngay được bằng `npm run studio`. |
| **~20 Script QC & Dây chuyền tự động** | `tools/` | `tools/kelano/` (thu giọng có mốc từng chữ, chia timeline, xuất storyboard, tạo & tái sử dụng SFX, mixcheck, master −14 LUFS); `tools/kiem/` (~20 script đo chuyển động, nhịp phim, độ sáng, lệch 1s, mật độ chữ/đồ họa, diễn xuất, kiểm tập đột biến); `tools/may-thue/` (tùy chọn GPU đám mây RunPod); `tools/blender/` (nhánh 3D tùy chọn); `tools/nghien-cuu/`; `tools/gpm/`; `tools/kiem-may/kiem-may.py`. |
| **Khuôn mẫu tập & Bảo vệ khóa (`Goha Key Vault`)** | `tap/_mau-tap/`, `.claude/settings.json`, `khoa-api.mau` | Khung thư mục chuẩn cho tập mới + kết nối **Goha Key Vault (`gk run`)** cấp quyền khóa 1 chạm & tự che `[REDACTED]` (kèm lớp chặn `.claude/settings.json` khi dùng `.env` dự phòng). |
| **Vùng riêng không mất khi cập nhật** | `rieng/`, `ho-so-kenh/`, `tap/`, `.claude/skills/rieng-*` | Toàn bộ dữ liệu kênh, tập phim và tùy biến riêng của bạn nằm ở đây — cập nhật bản kit mới sẽ không bao giờ ghi đè. |

---

## Bắt đầu nhanh trong 3 bước

1. **Lấy kit về máy:** tải file ZIP từ `nguyenhieuai.com` hoặc từ repo `https://github.com/goha-members/goha-tham-hoa-us-kit` (**Code → Download ZIP**), giải nén vào thư mục ngắn gọn không dấu (ví dụ `D:\ThamHoaUSKit`) sao cho thấy ngay `CLAUDE.md` ở bên trong.
2. **Thiết lập khóa API an toàn:**
   - **Khuyên dùng (Hệ thống Goha):** mở **Goha Key Vault**, thêm khóa `GEMINI_API_KEY`, `ELEVENLABS_API_KEY` (và tùy chọn `RUNPOD_API_KEY` nếu dùng GPU đám mây), rồi bọc lệnh qua `gk run -- <lệnh>` để cấp quyền 1 chạm và tự che khóa trên log.
   - **Dự phòng (dùng độc lập):** chép `khoa-api.mau` thành `.env`, dán khóa và lưu lại (`.claude/settings.json` đã chặn AI đọc trực tiếp).
3. **Mở đúng thư mục kit và gõ `bắt đầu`:**
   - **Trên Claude Desktop App:** vào tab **Code** → **+ New** → chọn thư mục `D:\ThamHoaUSKit` → gõ `bắt đầu`.
   - **Trên Antigravity App (PC):** chọn **Open Folder** → trỏ tới `D:\ThamHoaUSKit` → gõ `bắt đầu` (nên bật **`Gemini 4 NEON` mức `Extra High`** cho khâu nghiên cứu và phản biện Swarm).

AI sẽ tự chạy `python tools/kiem-may/kiem-may.py` (bước **K1**) kiểm tra máy tính, hướng dẫn cài thư viện còn thiếu, sau đó dẫn bạn qua **K2** (chốt ngách, Top 20, Model Link, hồ sơ kênh) rồi bước vào **B1 → B8** cho tập đầu tiên.

---

## Đường đi tổng quát

```text
Làm 1 lần:   K1 kiểm máy (Goha Key Vault / .env, Python, Node, FFmpeg) → K2 chốt ngách, Top 20, Model Link
Mỗi tập:     B1 chọn đề (Soát điểm mù + Fact-sheet nguồn chính thức + Swarm Voi–Cá Vàng TRIZ & Drift Check) 🛑
          →  B2 thu giọng ElevenLabs + mốc từng chữ (khớp STT ≥ 97%, có duyệt chi trước) 🛑
          →  B3 phân cảnh neo mốc chữ (kiem-tap.py)
          →  B4 Storyboard ảnh tĩnh mọi cảnh + so cạnh Model Link + kiểm lệch tài liệu 🛑
          →  B5 chuyển động + quét lỗi khung + render trên PC mạnh hoặc tùy chọn GPU đám mây (duyệt chi trước)
          →  B6 âm thanh (tái sử dụng SFX/nhạc trước, chỉ tạo phần thiếu)
          →  B7 Master −14 LUFS + kiểm STT bản trộn ≥ 97%
          →  B8 QC Swarm độc lập (chống Churn) + Thumbnail + Postpack 0 đỏ + tải Riêng tư 🛑
          →  B9 đọc YouTube Studio sau 48h & 7 ngày → nạp ngược vào B1 tập sau
```

Chi tiết từng bước, yêu cầu phần mềm, cách cài Remotion và phương án render: đọc `HUONG-DAN.md` và `huong-dan/bat-dau-nhanh.md`.

---

## Nếu bạn dùng Git để kéo cập nhật tự động (tùy chọn)

Repo `goha-members/goha-tham-hoa-us-kit` là repo **Private chỉ đọc (Read-only)** dành riêng cho hội viên. Dữ liệu kênh của bạn nên lưu ở một repo **Private riêng** trên tài khoản GitHub cá nhân:

```powershell
# 1. Tạo thư mục kênh của bạn và kéo kit về qua remote tên "kit"
mkdir D:\ThamHoaUSKit
cd D:\ThamHoaUSKit
git init -b main
git remote add kit https://github.com/goha-members/goha-tham-hoa-us-kit.git
git pull kit main

# 2. Khi có bản cập nhật mới từ chủ kit:
git pull kit main
```

Mọi tùy biến đặt trong `rieng/`, `ho-so-kenh/`, `tap/` và `.claude/skills/rieng-*/` luôn được giữ nguyên an toàn.

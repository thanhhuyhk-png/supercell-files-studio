# Hướng dẫn vận hành đầy đủ — Kit Goha Thảm Họa US `v1.1.0` (`B0 → B8`)

Tài liệu này gom toàn bộ yêu cầu máy tính, cách thiết lập **Goha Key Vault**, quy trình sản xuất từng bước kết hợp **Phản biện Swarm Voi–Cá Vàng (`Gemini 4 NEON Extra High`)** và cách tùy biến sang ngách khác.

---

## 1. Phần mềm & tài khoản cần chuẩn bị

### Phần mềm cài trên máy tính
| Công cụ | Bắt buộc? | Dùng làm gì | Trang tải chính thức |
|---|---|---|---|
| **Antigravity App** hoặc **Claude Desktop App** (tab Code) | Bắt buộc (chọn 1 hoặc kết hợp cả 2) | Điều phối toàn bộ quy trình `B0 → B8`, tận dụng **`Gemini 4 NEON` (`Extra High`)** cho nghiên cứu/Swarm phản biện, viết kịch bản, vẽ code cảnh Remotion và chạy script QC | https://antigravity.google · https://claude.ai/download |
| **Goha Key Vault** | **Khuyên dùng** | Quản lý toàn bộ khóa API an toàn trên 1 app desktop (mã hóa AES-256-GCM + Windows DPAPI, cấp quyền 1 chạm theo dự án và tự che `[REDACTED]` trên log) | Tab **Tải App** hội viên tại `nguyenhieuai.com` |
| **Python 3.10+** | Bắt buộc | Chạy ~20 script QC (`tools/kiem/`), giọng/SFX/master (`tools/kelano/`), tùy chọn GPU đám mây (`tools/may-thue/`) | https://www.python.org/downloads/ |
| **Node.js 20 LTS+** | Bắt buộc | Chạy **Remotion Studio** (`studio/`) để xem trước, xuất storyboard và render hoạt họa 2D/2.5D/3D | https://nodejs.org |
| **FFmpeg & FFprobe** | Bắt buộc | Ghép âm thanh, trộn SFX/nhạc nền, chuẩn hóa **−14 LUFS**, cắt khung kiểm định | https://www.gyan.dev/ffmpeg/builds/ (hoặc `winget install Gyan.FFmpeg`) |
| **Git** | Tùy chọn | Kéo bản cập nhật kit tự động bằng `git pull kit main` (nếu dùng ZIP thì không bắt buộc) | https://git-scm.com/downloads |
| **Blender 4.x / 5.x** | Tùy chọn | Chỉ cần khi bạn khai thác nhánh dựng bối cảnh 3D trong `tools/blender/` | https://www.blender.org/download/ |

### Tài khoản & khóa API (quản lý an toàn trong **Goha Key Vault** hoặc `.env` dự phòng)
- **Google AI Studio (`GEMINI_API_KEY`):** dùng cho nghiên cứu dữ liệu công khai, phản biện Swarm ở `B1`, soát hình ảnh ở `B4/B8` và giám khảo nghe âm thanh ở `B6/B8` (tận dụng `Gemini 4 NEON Extra High` / `Argon` / `Hydrogen`).
- **ElevenLabs (`ELEVENLABS_API_KEY`):** dùng để thu giọng đọc tiếng Anh (`eleven_v4`) có mốc từng chữ (`words.json`) và tạo các clip SFX chưa có trong thư viện.
- **RunPod (`RUNPOD_API_KEY`, hoàn toàn tùy chọn):** chỉ cần khi bạn muốn đẩy render tập dài lên GPU đám mây thay vì render trực tiếp trên PC cá nhân; mọi thao tác thuê đều có bước duyệt chi trước khi chạy.
- **Anthropic (`ANTHROPIC_API_KEY`, tùy chọn):** chỉ cần nếu bạn muốn gọi script phản biện đa họ qua API riêng.
- **GPM Login *(tùy chọn)*:** chỉ cần nếu muốn dùng bộ script hỗ trợ tải lên chế độ Riêng tư trong `tools/gpm/`; bạn hoàn toàn có thể tự tải tay lên YouTube Studio.

---

## 2. Thiết lập lần đầu (5–10 phút)

### Bước 1: Thiết lập khóa API an toàn
- **Phương án 1 — Khuyên dùng (`Goha Key Vault`):**
  1. Mở app **Goha Key Vault** trên PC (cổng nội bộ `127.0.0.1:19876`, mã hóa khóa bằng `AES-256-GCM` + `Windows DPAPI`).
  2. Thêm khóa `GEMINI_API_KEY`, `ELEVENLABS_API_KEY` (và tùy chọn `RUNPOD_API_KEY`), gán chính sách cho thư mục dự án của bạn (`Hỏi Popup 1 chạm` hoặc `Cho phiên 8 giờ`).
  3. Khi chạy các lệnh gọi API, bọc qua `gk run -- <lệnh>` — khóa được bơm trực tiếp vào bộ nhớ tiến trình con và tự động che thành `[REDACTED]` trên terminal, không bao giờ lộ ra khung chat AI.
- **Phương án 2 — Dự phòng (nếu dùng độc lập chưa cài Goha Key Vault):**
  1. Chép `khoa-api.mau` thành `.env` ngay tại thư mục gốc của kit.
  2. Mở `.env` bằng Notepad, dán khóa sau dấu `=` rồi lưu lại. `.env` đã nằm trong `.gitignore` và bị `.claude/settings.json` chặn đọc trực tiếp.

### Bước 2: Cài thư viện Python & kiểm máy (`K1`)
Mở Terminal (hoặc để AI chạy giúp khi gõ `bắt đầu`):
```powershell
pip install -r requirements.txt
python tools/kiem-may/kiem-may.py --ghi-ket-qua
```

### Bước 3: Cài Remotion Studio & kiểm biên dịch
```powershell
cd studio
npm install
npm run typecheck
```
Để mở giao diện xem trước hoạt họa 2D SVG (tập demo `Rewind` có sẵn):
```powershell
npm run studio
```
Trình duyệt sẽ mở Remotion Studio tại `http://localhost:3430`.

### Bước 4: Lập hồ sơ kênh & Model Link (`K2`)
Gõ `bắt đầu` trong **Antigravity App** (chọn `Gemini 4 NEON Extra High`) hoặc **Claude Desktop App**: AI sẽ gọi `goha-ho-so-kenh` (`tu-duy-top-20-ytb` + `rea-video` + `goha-brand`) để cùng bạn chốt ngách, từ khóa chính, đối thủ chuẩn và lưu vào `ho-so-kenh/ho-so.md`.

---

## 3. Luồng lệnh sản xuất cốt lõi (chạy trong `studio/`)

| Bước | Lệnh chính | Mục đích |
|---|---|---|
| **B1 — Phản biện Swarm** | Gọi skill `swarm-phan-bien-egm` + `kiem-lech-tai-lieu` | Chạy Đàn Cá Vàng ngữ cảnh trắng 5 ống kính + TRIZ (`Gemini 4 NEON Extra High` + đa họ) & soi lệch dữ kiện trước khi thu giọng |
| **B2 — Thu giọng** | `gk run -- python ../tools/kelano/voice.py <slug>` | Thu giọng ElevenLabs + tạo `words.json` mốc từng chữ (có cổng duyệt chi trước khi chạy) |
| **B3 — Cắt timeline** | `python ../tools/kelano/plan.py <slug>` | Neo toàn bộ nhát cắt trong `episode.json` vào mốc chữ thật (`timeline.json`) |
| **B3 — Kiểm 6 luật** | `python ../tools/kiem/kiem-tap.py <slug>` | Kiểm tập theo 6 luật cứng (thoát mã 1 nếu có lỗi) |
| **B4 — Storyboard** | `node ../tools/kelano/stills.mjs <slug>` rồi `python ../tools/kelano/board.py <slug>` | Xuất ảnh tĩnh mọi cảnh + ghép bảng storyboard kiểm mắt |
| **B4 — Kiểm ảnh cũ** | `node ../tools/kelano/stills.mjs <slug> --stale --dry` | Đảm bảo 0 ảnh tĩnh bị cũ hơn mã vẽ cảnh |
| **B5 — Kiểm đồ họa & nhịp** | `python ../tools/kiem/kiem-do-hoa.py <slug>` · `python ../tools/kiem/do-nhip-phim.py <slug>` | Đo mật độ chữ, độ phủ đồ họa, nhịp cắt cảnh |
| **B6 — Xem trước SFX** | `python ../tools/kelano/sfx.py <slug> --dry` | Kiểm clip nào đã có sẵn trong `studio/library/sfx/` (0 credit), clip nào cần tạo mới |
| **B6 — Tạo SFX & trộn** | `gk run -- python ../tools/kelano/sfx.py <slug>` rồi `python ../tools/kelano/mixcheck.py <slug>` | Tạo phần SFX còn thiếu (sau khi duyệt chi) và kiểm xung đột âm lượng với giọng |
| **B7 — Master −14 LUFS** | `python ../tools/kelano/master.py <slug>` | Render cục bộ trên PC (hoặc ghép từ khúc đã render đám mây) và chuẩn hóa −14 LUFS |
| **Tùy chọn GPU đám mây** | `gk run -- python -X utf8 -I ../tools/may-thue/runpod.py gia 4090` | Kiểm tình trạng GPU đám mây; bước thuê thật chỉ chạy sau khi chủ kênh duyệt chi |

---

## 4. Hai phương án triển khai Render linh hoạt (PC mạnh hoặc GPU đám mây)
Một tập dài 12–20 phút (20.000–36.000 khung hình 1080p) có thể triển khai theo 2 cách tùy cấu hình máy bạn:
- **Cách 1 — Chạy 100% trên PC cá nhân:** nếu máy của bạn có CPU/GPU đủ mạnh, chạy thẳng `master.py` trên máy mà không cần thuê thêm dịch vụ ngoài.
- **Cách 2 — Đẩy lên GPU đám mây RunPod (tùy chọn giải phóng máy nhà, xem `docs/thue-gpu-runpod.md`):**
  1. Đóng gói bundle Remotion gọn (~20–26 MB).
  2. Trình duyệt chi trong chat trước khi mở pod (**Secure Cloud On-Demand**).
  3. Chia tập thành nhiều khúc, chạy song song vừa sức (**2–3 luồng** với `--gl=angle`).
  4. Kéo xong file về máy → gọi `runpod.py xoa <pod_id>` (hoặc Terminate) **ngay lập tức** để ngắt phiên đám mây.

---

## 5. Tùy biến kit sang ngách khác mà không mất khi cập nhật
Bộ kit này thiết kế ban đầu cho phim tài liệu thảm họa Mỹ, nhưng toàn bộ động cơ Remotion 2D/2.5D/3D, quy trình `B0 → B8`, Phản biện Swarm Voi–Cá Vàng, cổng Soát Điểm Mù và ~20 script QC đều dùng tốt cho mọi ngách tài liệu/giải thích (sự cố hàng không, kỹ thuật công trình, khoa học tự nhiên, địa lý, lịch sử kinh tế…):
- Luật riêng của kênh bạn đặt trong `rieng/ghi-de.md`.
- Skill tự chế hoặc tùy biến đặt trong `.claude/skills/rieng-<tên>/SKILL.md` (không sửa đè skill gốc của kit).
- Hồ sơ kênh đặt ở `ho-so-kenh/ho-so.md`; mỗi tập đặt ở `tap/<slug>/` và `studio/src/episodes/<slug>/`.
- Khi có bản kit mới: giữ nguyên `.env` (nếu dùng), `kiem-may.md`, `rieng/`, `ho-so-kenh/`, `tap/`, `.claude/skills/rieng-*/` và các tập của bạn trong `studio/src/episodes/`.

---

## 6. Xử lý lỗi thường gặp
- **AI không thấy 22 skill:** kiểm tra xem bạn đã mở Claude Desktop / Antigravity **đúng thư mục chứa `CLAUDE.md` và `.claude/`** chưa (nhiều bạn giải nén ZIP bị lồng 2 lớp thư mục `goha-tham-hoa-us-kit-main/goha-tham-hoa-us-kit-main/`).
- **`ffmpeg` không tìm thấy:** cài bằng `winget install Gyan.FFmpeg` rồi đóng mở lại terminal/app để Windows nạp `PATH` mới.
- **Lỗi thiếu khóa API:** kiểm tra app **Goha Key Vault** đã bật và đã cấp quyền cho thư mục dự án (hoặc kiểm tra `.env` nếu dùng phương án dự phòng — không đặt nhầm thành `.env.txt`).
- Cần hỗ trợ thêm trong quá trình cài đặt & chạy tập đầu tiên: trao đổi trực tiếp trong cộng đồng hội viên **`nguyenhieuai.com`**.

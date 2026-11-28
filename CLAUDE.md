# Kit Goha Thảm Họa US — Dây Chuyền Làm Phim Tài Liệu Hoạt Họa 2D/2.5D/3D Bằng Remotion (`B0 → B8`)

Bộ kit thực chiến phiên bản **`v1.1.0`** giúp bạn tự vận hành kênh YouTube phim tài liệu hoạt họa 2D/2.5D/3D bằng code (**Remotion + SVG + Blender tùy chọn**), giọng và âm thanh **ElevenLabs**, **22 Skill** tích hợp **Phản biện Swarm Voi–Cá Vàng + TRIZ** (tận dụng **`Gemini 4 NEON` mức suy luận `Extra High`**), quản lý khóa API an toàn với **Goha Key Vault**, kiểm định tự động với **~20 script QC** và tùy chọn render ngay trên PC mạnh hoặc đẩy lên **GPU đám mây (RunPod)** khi tập dài.

> **Bảo vệ tùy biến khi cập nhật kit:**
> - Toàn bộ dữ liệu riêng của bạn đặt ở: `ho-so-kenh/`, `tap/`, `rieng/`, `.env` (nếu dùng dự phòng), `kiem-may.md`, và `.claude/skills/rieng-*/`.
> - Nếu có `rieng/ghi-de.md`, đọc tệp đó sau `CLAUDE.md` để áp dụng luật riêng của kênh bạn (không sửa thẳng vào tệp gốc của kit để sau này cập nhật không bị xung đột).

---

## 0. Luật khởi động (chạy tự động khi người dùng gõ `bắt đầu`)
1. Kiểm tra `kiem-may.md` ở gốc dự án: nếu chưa có dòng `K1: xong`, chạy skill **`goha-khoi-dong`** (`python tools/kiem-may/kiem-may.py`) rồi ghi kết quả.
2. Kiểm tra `ho-so-kenh/ho-so.md`: nếu chưa có dòng `Trạng thái: đã duyệt`, chạy skill **`goha-ho-so-kenh`** (`tu-duy-top-20-ytb` + `rea-video` + `goha-brand`) để chốt ngách, từ khóa chính, Model Link, giọng đọc và nhận diện kênh.
3. Chỉ khi đủ cả `K1` và `K2` mới bắt đầu sản xuất tập đầu tiên theo dây chuyền **`B0 → B8`**.

---

## 1. Tài liệu đọc trước mỗi việc
- `README.md` và `HUONG-DAN.md`: cấu trúc thư mục, bảng lệnh và cách vận hành.
- `docs/tinh-hoa-what-if.md`: luật nghề hình, âm, giọng, nhịp phim và cổng kiểm định.
- `docs/tai-su-dung.md`: sổ tái sử dụng tiếng động, nhạc nền, đạo cụ hình, script — **tra trước mỗi bước để không tốn credit làm lại thứ đã có**.
- `docs/thue-gpu-runpod.md`: phương án tùy chọn render trên GPU đám mây RunPod khi tập dài (nếu máy nhà đủ mạnh có thể render hoàn toàn cục bộ).
- `docs/khuon-brief-phien-con.md`: khuôn giao việc chuẩn khi tách sub-agent.

---

## 2. Nguyên tắc số 1: "Lựa chọn đúng hơn nỗ lực" & Phản Biện Swarm
- **Bước chọn đề (`B1`) là bước quan trọng nhất của mỗi tập.** Chọn đúng chủ đề người xem đang có cầu thật thì YouTube đẩy rất nhanh; chọn sai đề thì video làm đẹp đến mấy cũng khó bật.
- Mọi quyết định phải dựa trên **số đo thực tế**, không cảm tính. Thiếu dữ liệu thì thu thập thêm (search, yt-dlp, phụ đề đối thủ, báo cáo chính thức) rồi mới kết luận.
- **Tận dụng `Gemini 4 NEON` mức suy luận `Extra High` + Phản biện Swarm (`swarm-phan-bien-egm`, `phan-bien-doc-lap`, `kiem-lech-tai-lieu`):** tách bạch phiên làm việc chính (**Voi**) khỏi **Đàn Cá Vàng ngữ cảnh trắng** (5 ống kính gồm Tối giản YAGNI, Phản biện dữ liệu & chính sách, Xúc tác TRIZ phá thỏa hiệp giả, Khán giả xem lần đầu & Soi lệch tài liệu) phối hợp đa họ mô hình (Gemini 4 NEON Extra High + Claude Opus 5.5 / Codex / Argon). Hai bên lệch nhau thì phân xử bằng số đo và bằng chứng kiểm chứng được.

---

## 3. Quy trình sản xuất một tập (`B0 → B8` + `B9` sau đăng)
Đi đúng thứ tự, **không nhảy bước**. Dấu **🛑** = dừng chờ chủ kênh duyệt trước khi đi tiếp.

| Bước | Việc chính | Đầu ra bắt buộc | Cổng kiểm |
|---|---|---|---|
| **B0** | Chốt đề cương tổng thể & hồ sơ kênh (từ K2), chọn giọng, đọc số đo tập trước (`so-do-sau-dang.md`) | `ho-so-kenh/ho-so.md` | Khớp từ khóa chính & Model Link |
| **B1 🛑** | Chọn đề bằng số đo → đo "cái thắng của loại đề" (≥ 5 video cùng loại) → `00-cam-xuc.md` → `01-khung-suon.md` (có mục giá trị mới & bảng so đối thủ) → `02-bang-du-kien.md` có nguồn chính thức → kịch bản đầy đủ | `tap/<slug>/ke-hoach/` | **Cổng Soát Điểm Mù 4 câu** + **Swarm Voi–Cá Vàng (`Gemini 4 NEON Extra High`)** + `kiem-lech-tai-lieu` + 0 dòng `TREO` |
| **B2 🛑** | Thu giọng mẫu ngắn duyệt sắc thái trước → thu cả bài (`eleven_v4`) kèm mốc từng chữ (`words.json`) | `tap/<slug>/giong/` & `studio/public/<slug>/voice.wav` | STT đối chiếu bản đọc khớp **≥ 97%** |
| **B3** | Phân cảnh trong `studio/src/episodes/<slug>/episode.json`, cắt neo chính xác vào mốc chữ (`plan.py`) | `episode.json`, `timeline.json` | `python ../tools/kiem/kiem-tap.py <slug>` (exit 0) |
| **B4 🛑** | Vẽ mã cảnh Remotion, xuất Storyboard ảnh tĩnh mọi cảnh (`stills.mjs` + `board.py`), tự soát 11 điểm, đo tỷ lệ khung/thẻ/bản đồ, đặt cạnh Model Link cùng loại khung | `studio/out/<slug>/board/` | `stills.mjs <slug> --stale --dry` báo `0` ảnh cũ; thẻ/bản đồ đoạn cú đánh **≤ 35%**; `kiem-lech-tai-lieu` sạch |
| **B5** | Dựng chuyển động, quét lỗi khung đứng/nhấp nháy (`do-chuyen-dong.py`, `kiem-chuyen-dong.py`, `kiem-do-hoa.py`), render bản hình không tiếng (tự render trên PC mạnh hoặc chọn phương án GPU đám mây **RunPod** có duyệt chi trước) | Bản hình 1080p 30fps không tiếng | Lưới khung sạch, 0 cảnh đứng hình bất thường |
| **B6** | Âm thanh: tra `docs/tai-su-dung.md` trước, chỉ tạo SFX/nhạc phần thiếu (`sfx.py --dry` trước khi chạy thật), trộn nền + ducking dưới giọng | `tap/<slug>/am-thanh/` & `sfx.wav`, `music.wav` | Hai giám khảo nghe độc lập; `mixcheck.py` đạt |
| **B7** | Ghép hình + tiếng, chuẩn hóa âm lượng **−14 LUFS** (`master.py`) | `tap/<slug>/Final/<ten-tap>.mp4` | Đo loudness −14 LUFS, true peak ≤ −1 dBTP, STT bản trộn **≥ 97%** |
| **B8 🛑** | **QC Swarm độc lập** (phiên/model khác ngữ cảnh trắng, chống Churn) so cạnh Model Link cùng mốc %, thiết kế Thumbnail, viết Postpack SEO (tiêu đề, mô tả, 18 thẻ, hashtag) và tải lên chế độ **Riêng tư** | `Final/` (Video, Thumbnail, Postpack) | Quét bộ lọc chính sách **0 đỏ**; `kiem-lech-tai-lieu` sạch; xem bằng mắt trước khi chốt |
| **B9** | Sau khi công khai 48 giờ và 7 ngày: đọc YouTube Studio (CTR, giữ chân theo đoạn, nguồn xem) ghi vào `so-do-sau-dang.md` để `B1` tập sau đọc lại | `tap/<slug>/Final/so-do-sau-dang.md` | Nạp ngược vào vòng lặp cải tiến tập kế tiếp |

*Mạch cảm xúc tham khảo (linh hoạt theo tư liệu, không ép cứng số phần):* `0–8%` mở lạnh (ngày, giờ, địa điểm ngay giây 0) · `8–25%` vì sao xảy ra · `25–45%` leo thang theo mốc giờ · `45–62%` cú đánh chính · `62–82%` con người & cứu hộ · `82–95%` con số & báo cáo điều tra · `95–100%` bài học an toàn & tưởng niệm.

---

## 4. Cổng "Soát điểm mù" (bắt buộc trước mỗi cổng 🛑)
Trước khi trình duyệt ở bất kỳ cổng **🛑** nào, phải tự trả lời bằng số và ghi rõ vào `plan.md` của bước:
1. **Từ khóa chính của kênh** (trong `ho-so-kenh/ho-so.md`) có xuất hiện trong đề tài và tiêu đề không? Nếu không, lý do bằng số là gì?
2. **Top 20 và Model Link nói gì về loại đề này?** Video thắng của nhóm đầu đạt hiệu suất bao nhiêu? Quyết định hiện tại có đi ngược số đo không?
3. **Phán đoán hay số đo?** Mọi kết luận phải gắn nhãn `[ĐO]` hoặc `[SUY LUẬN]`; nếu `[SUY LUẬN]` ghi đè `[ĐO]` phải chỉ rõ để chủ kênh duyệt.
4. **Phản biện Swarm độc lập:** kích hoạt Đàn Cá Vàng ngữ cảnh trắng (`swarm-phan-bien-egm`, tận dụng **`Gemini 4 NEON Extra High`** phối hợp đa họ) đọc dữ liệu nghiên cứu và chấm riêng câu hỏi *"Quyết định này có khớp với số liệu nghiên cứu không?"* — kèm `kiem-lech-tai-lieu`, không chỉ soát lỗi chính tả.

---

## 5. Luật cứng (bảo vệ kênh & tuân thủ chính sách YouTube)
1. **Nguồn dữ kiện chính thức 100%:** mọi con số, mốc giờ, địa danh phải có dòng `science` kèm nguồn chính thức (NWS, NOAA, FEMA, USGS, NTSB, báo cáo điều tra công khai) đã mở kiểm và ghi ngày kiểm trước khi vào lời đọc. Dòng chưa kiểm xong gắn nhãn `TREO` và **chưa được thu giọng**. Kiểm địa danh và bản đồ thật kỹ để tránh bị khán giả gắn mác "AI slop".
2. **Tôn trọng nạn nhân:** không dựng cái chết của người thật có tên, không dùng tên nạn nhân thật; số thương vong thể hiện bằng ẩn dụ thị giác trang trọng (ví dụ chấm sáng tắt dần). Gia đình nhân vật người que là hư cấu đại diện và phải ghi rõ điều đó trên phim lẫn trong mô tả.
3. **Không giật tít & an toàn chính sách:** tiêu đề và ảnh bìa tuyệt đối không dùng `"dead"`, `"killed"`, tận thế, `"collapse"`, `"they don't want you to know"`, hạn chót bịa hay hướng dẫn nguy hiểm. Không làm thảm họa quá mới (dưới ~2 năm). Không quy lỗi chính trị hay chỉ trích vô căn cứ báo cáo chính thức.
4. **Chống lặp khuôn ("Repetitious / Inauthentic Content"):**
   - Không ép cứng cùng một khung sườn cho mọi tập; trước khi viết phải so khung sườn với **3 tập gần nhất**, nếu trùng cấu trúc thì phải đổi.
   - Mỗi tập phải ghi rõ trong `01-khung-suon.md` ít nhất **1 giá trị mới** so với video đối thủ cùng đề kèm bảng đối chiếu.
   - Không lặp công thức tiêu đề và bố cục thumbnail giữa các tập (chỉ giữ cố định màu nhận diện, font chữ và phong cách vẽ).
5. **Bản quyền sạch:** không chép tên, tạo hình, câu chữ của kênh khác; không dùng âm thanh bản tin hay cảnh quay có bản quyền. Ảnh cơ quan liên bang Mỹ (NOAA/NWS) chỉ dùng sau khi kiểm điều khoản công cộng của từng tệp.
6. **Quy tắc thực chiến trên cảnh & chuyển động:**
   - Trong đoạn cao trào / cú đánh (`45–62%`), thẻ chữ/số và bản đồ **không vượt quá 35% thời lượng**; ưu tiên đặt con số lên trực tiếp bối cảnh bão/hiện trường thay vì cắt sang thẻ trống.
   - Các chi tiết khó (chân lốc, bụi, mảnh vỡ) phải có bảng đích đo độ sáng/độ rộng ngay từ `B4` so cạnh Model Link; lỗi ở `B8` chấm theo bảng đích và áp dụng luật chống Churn trong `swarm-phan-bien-egm`.
7. **Quy tắc YouTube cho kênh mới:**
   - Mặc định mọi script tải lên chỉ đặt chế độ **Riêng tư (`PRIVATE`)**; chủ kênh tự kiểm và bấm Công khai bằng tay.
   - **Không xóa video** đã tải trên kênh mới; luôn kiểm danh sách video hiện có để không tải trùng.
   - Kênh chưa xác minh xanh bước 3 (*Advanced Features*) **không chèn link URL ngoài** (`http://`, `https://`) vào phần mô tả video — chỉ ghi tên cơ quan và tên báo cáo dạng văn bản thuần.
   - Trước khi bật kiếm tiền, lời kêu gọi đăng ký kênh nên để trung tính.

---

## 6. Duyệt chi, Phương án Render & An toàn bí mật (`Goha Key Vault`)
- **Bước tốn phí luôn có cổng duyệt chi trước khi chạy:** mọi bước phát sinh credit/chi phí (ElevenLabs giọng/SFX/STT, API tạo nhạc, vidIQ, hoặc tùy chọn GPU đám mây) chỉ chạy sau khi chủ kênh đồng ý trong chat; chạy xong báo rõ mức tiêu thụ thực tế.
- **Hai phương án triển khai Render linh hoạt:**
  - **Phương án 1 (Trên PC cá nhân):** nếu máy tính của bạn có cấu hình đủ mạnh, có thể chạy và render 100% ngay trên máy mà không cần thuê hạ tầng ngoài.
  - **Phương án 2 (GPU đám mây RunPod — tùy chọn khi tập dài):** nếu muốn giải phóng máy nhà khỏi hàng chục nghìn khung hình Remotion, đóng gói bundle và chạy qua `tools/may-thue/runpod.py` (`docs/thue-gpu-runpod.md`), giữ 2–3 luồng vừa sức và **xóa pod ngay khi kéo xong file**.
- **Quản lý API key an toàn — Khuyên dùng `Goha Key Vault`:** ưu tiên lưu toàn bộ khóa API trong app **Goha Key Vault** (mã hóa `AES-256-GCM` + `Windows DPAPI`, cấp quyền 1 chạm theo dự án qua Popup và tự che `[REDACTED]` trên log khi chạy `gk run -- <lệnh>`). Nếu chưa cài Goha Key Vault, dùng phương án dự phòng `.env` (chép từ `khoa-api.mau`).
- **Vùng cấm tuyệt đối:** không đọc, in hay chép `.env`, mọi tệp `*key*`, `*secret*`, `*token*`, `cookies/`. File `.claude/settings.json` đã khóa sẵn lớp bảo vệ này.
- **Chỗ để tệp tạm:** mọi tệp tạm (bundle Remotion, ảnh ghép, log đo) đặt trong `_tam/` ngay trong thư mục dự án (đã nằm trong `.gitignore`), tránh làm đầy ổ hệ thống.
- **Tác phong báo cáo:** giao tiếp bằng tiếng Việt đời thường, rõ ràng; xong việc báo ngắn gọn: đã làm gì, tệp ở đâu, mức tiêu thụ thực tế, còn gì đang treo.

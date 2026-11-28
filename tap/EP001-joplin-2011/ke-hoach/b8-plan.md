# B8 — QC bản cuối, thumbnail, postpack EP001 Joplin 2011 (chờ chủ kênh duyệt 🛑)

Ngày: 2026-11-28

## 1. QC kỹ thuật bản cuối `[ĐO]`
- `tap/EP001-joplin-2011/Final/EP001-joplin-2011.mp4`: H.264 1920×1080 30 fps, AAC 48 kHz stereo, 683,23 s (11:23).
- Từ B7: −14,0 LUFS, đỉnh thật −1,65 dBTP, STT bản trộn 98,94 %.
- Quét toàn phim: 0 đoạn đen ≥ 1,5 s, 0 đoạn đứng hình ≥ 4 s (ffmpeg blackdetect + freezedetect).
- **Chưa làm:** so cạnh Model Link cùng mốc % (cần tải video đối thủ, chưa xin phép); giám khảo độc lập khác họ mô hình (Gemini) — cần chủ kênh đồng ý gửi hình/âm lên API → `not run`, không tính là 0 lỗi.

## 2. Thumbnail (0 credit)
- `tap/EP001-joplin-2011/thumbnail/ve_bia.py` → `bia-1280.jpg` (1280×720, 114 KB), `bia-320.png`.
- Vẽ từ hình của chính phim: trái khung 3D O1i (khung 100) — lốc ập vào khu dân cư, đồng hồ 5:34 PM; phải khung O4 của bản 1080p (khung 510) — mặt cắt nhà gỗ, tầng hầm viền teal là chỗ duy nhất sáng, bóng người không mặt.
- Chữ: `17 MIN` / `WARNING` (3 chữ, ≤ 4) + `5:34 PM`. Màu nhận diện amber `#F2A93B`, teal `#3FD1C7`, font Montserrat Black / IBM Plex Mono. Đọc được ở 320×180 `[ĐO bằng mắt]`.
- Đồng hồ để 5:34 (lúc chạm đất) cho khớp mốc 17 phút (#11, #13), không dùng 5:38 như phác thảo B1.
- Thumbnail không lặp chữ tiêu đề; chưa có tập cũ để so chống lặp bố cục.

## 3. Postpack SEO
Tệp: `Kenh/01-supercell-files/03-Tap/EP001-joplin-2011/Final/EP001. Joplin Tornado 2011 - 17 Minutes, Nowhere to Hide - Postpack.md` (cùng thư mục có video — liên kết cứng tới bản Final, không tốn thêm ổ — và thumbnail).
- Tiêu đề `Joplin Tornado 2011: 17 Minutes, Nowhere to Hide` — 48 ký tự. Rút từ cặp 1 của B1 (60 ký tự) xuống mức 48. Mở bằng cụm gợi ý tìm kiếm nguyên văn "joplin tornado 2011" `[ĐO gợi ý YouTube US 2026-11-28]`; có mức độ/nghịch lý như 7/7 video thắng `[ĐO B1]`. "Nowhere to Hide" dựa #26 (82 % nhà không tầng hầm) và #27 (không có chỗ trú công cộng).
- 8 thẻ riêng lấy từ gợi ý YouTube US 2026-11-28; bỏ các gợi ý sai nội dung (footage, news coverage, reaction, edit, gas station, butterfly people). 18 thẻ, 373 ký tự tính theo YouTube (< 500), 0 trùng.
- Mô tả 1.909 ký tự, 0 URL, 0 chữ tiếng Việt; 8 chương lấy từ timeline.json bản render cuối (đoạn ngắn nhất 19 s ≥ 10 s; chương cuối 10:40 < 11:23).
- Hashtag `#joplin #tornado #ef5 #missouri #documentary #supercellfiles`: chữ thường, cách bằng dấu cách, tên kênh cuối.
- Nội dung chỉnh sửa: Không (hoạt họa vẽ bằng mã); giọng AI khai tự nguyện trong mô tả.

## 4. Quét chính sách và soi lệch
- `quet.py --vi-tri metadata` (bộ lọc YouTube dùng chung, lấy từ kit Goha Lịch Sử vì kit này không kèm): **0 CHẶN, 0 CẢNH BÁO** `[ĐO]`. Không có dead/killed/collapse.
- `doc_postpack.py`: đọc đủ 5 khối.
- Soi lệch postpack ↔ `02-bang-du-kien.md`: 5:34 (#11), 6 dặm (#5), 158 và hơn 1.000 (#17, #18), 17 phút (#13), 16 khuyến nghị (#33), lần đầu có tải trọng lốc trong tiêu chuẩn (#34), hướng dẫn trú ẩn (#55, #60): khớp. Bệnh viện không nêu tên; không tên nạn nhân.

## 5. Còn treo
1. Chủ kênh xem bản cuối bằng mắt và duyệt tiêu đề + thumbnail.
2. Giám khảo độc lập Gemini (hình + âm + gói) — chờ đồng ý.
3. Tải lên Riêng tư qua GPM (`goha-upload-video`) — cần profile GPM của kênh Supercell Files và lệnh cho phép đăng.
4. Bình luận ghim chỉ đăng sau khi công khai.

## 6. Thumbnail bản 3D (chủ kênh yêu cầu 2026-11-28, 0 credit)
- `3d/bia_3d.py` (Blender 5.3, Eevee toon, dùng lại vật liệu phễu/mưa/nhà/cây của `lo_o1i.py`) → `thumbnail/bia-3d-render.png` 1920×1080; `thumbnail/ve_bia_3d.py` ghép chữ → `bia-3d-1280.jpg`, `bia-3d-320.png`.
- Một khung duy nhất kể cả câu chuyện: sa bàn cắt ngang — mái nhà gỗ đang bị lốc giật, mặt đất cắt lộ tầng hầm sáng ấm viền teal, bóng người không mặt ngồi trong; phễu EF5 bị mưa bọc phía sau. Chữ giữ nguyên `17 MIN` / `WARNING` / `5:34 PM`.
- So ở 320×180: bản 3D đọc rõ hơn bản ghép đôi (một điểm nhìn, tầng hầm sáng nổi bật trên nền đất tối) `[SUY LUẬN, xem bằng mắt]`.
- Lưu ý: cảnh sa bàn này không có y nguyên trong phim; nó ghép phễu 3D của O1i với ý mặt cắt tầng hầm của O4/O5, nên vẫn đúng nội dung phim.
- Muse (AI trong GOHA) chưa dùng: tốn phí, cần chủ kênh duyệt; AI dễ vẽ chi tiết sai/không khớp phong cách phim.

## 7. Thumbnail bản Muse AI (chủ kênh duyệt 1 lượt, 2026-11-28)
- Muse GOHA, job `job_bd48fad468ad`, tài khoản `wws4xfrdu2o-mailto-plus`: **1 lượt tạo ảnh** (0 credit Flow, 0 đồng) `[ĐO]`. Ảnh gốc 1280×720 không chữ → `thumbnail/bia-muse-goc.png`; ghép chữ bằng `thumbnail/ve_bia_muse.py` → `bia-muse-1280.jpg`, `bia-muse-320.png`.
- Mạnh: bắt mắt nhất trong 3 bản ở 320 px; tầng hầm cam sáng, mặt cắt đất rõ, nhà đang bị xé rõ ràng.
- Rủi ro `[SUY LUẬN]`:
  - Lệch phong cách phim (vẽ tay nhiều chi tiết vs hoạt họa phẳng) → người xem bấm vào có thể thấy hụt kỳ vọng.
  - Phễu là hình nón xoắn hẹp, rõ nét; lốc Joplin thật là phễu nêm rất rộng bị mưa bọc [#4, #54] → sai về hình dạng, dễ bị dân mê thời tiết soi.
  - Nhà hai mặt gable kiểu sách tranh, không phải mặt cắt kiểu pháp y của kênh.
- Bóng người không mặt, không thương tích, không chữ thừa: đạt luật kênh.

## 8. Chốt thumbnail (chủ kênh, 2026-11-28)
- Chủ kênh chọn **bản Muse** (`bia-muse-1280.jpg`, 205 KB < 2 MB) sau khi đã được báo rủi ro lệch phong cách và phễu không đúng dạng nêm bị mưa bọc. Đã chép vào `Final/... - Thumbnail.jpg`. Hai bản kia giữ trong `thumbnail/` để thử A/B sau (Test & Compare của YouTube).

## 9. Phản biện độc lập Gemini (chủ kênh duyệt chạy, 2026-11-28)
- Mô hình: Gemini 4 Neon / Argon / 3.1 Pro bị **hạn mức 0 trên gói miễn phí** của khóa (HTTP 429); Gemini 4 Hydrogen quá tải (503, thử 2 lần). Chạy được: **Gemini 3.8 Flash** (thinking high), ngữ cảnh trắng, 0 đồng (gói miễn phí). Đây là mô hình thấp hơn mức kit khuyên (Neon Extra High) → ghi rõ, chưa đạt yêu cầu "đa họ cờ đầu".
- Giám khảo 1 (hình + thumbnail + gói đăng): xem bản 480p 15 fps có tiếng + thumbnail Muse; 86k token. Kết luận **PASS WITH CONDITIONS**. Biên bản: `b8-phan-bien/gemini-3.8-flash-hinh-goi.md`.
- Giám khảo 2 (âm thanh): nghe MP3 bản trộn; 26k token. Kết luận **PASS WITH CONDITIONS**; xác nhận tiếng lốc **không** giống tàu hỏa, tiếng phố 0:45–1:10 **không** có tiếng trẻ con (2 điểm treo từ B6 đã đóng). Biên bản: `b8-phan-bien/gemini-3.8-flash-am-thanh.md`.
- Công cụ gọi: `b8-phan-bien/gm.py` (qua `gk run`, không in khóa).

### Phân xử
| # | Phát hiện | Mức | Nhãn | Bằng chứng / việc đã làm |
|---|---|---|---|---|
| H1 | L4 10:32–10:40: khung trống 8 s chỉ có nhãn ICC 500-2023 | 🟡 | **PROPOSE FIX — đã sửa** | Xác nhận bằng khung hình. Thêm bóng người trú bên trong, 3 mũi tên gió dội vào tường, chú thích "storm shelter standard · tornado wind loads" [#34]. Render lại khung 18951–19217, ghép vào bản hình (20.497 khung, đủ) |
| H2 | Thumbnail: phễu nón hẹp, không phải nêm bị mưa bọc; lệch phong cách; cầu thang tầng hầm cụt | 🟡 | **ESCALATE** | Đúng như đã báo trước khi chủ kênh chọn. Sửa = 1 lượt Muse nữa, hoặc dùng bản 3D |
| H3 | Tiêu đề "Nowhere to Hide" vs thumbnail có người trú an toàn | 🟡 | **CONTEST một phần / ESCALATE** | Nghịch lý có chủ đích (tầng hầm giữ được người, nhưng 82 % nhà không có [#26, #28]); phim giải đúng điều này. Chủ kênh quyết có đổi không |
| H4 | 0:58–1:07 cảnh đứng | 🟢 | DECLINE | Khung 60 s / 65 s có dịch chuyển; cổng chuyển động B5 đã qua |
| H5 | Bản đồ S/C/F không có chú giải | 🟢 | DECLINE (tập sau) | Lời đọc nói rõ schools, churches, fire stations |
| H6 | Tên đường mờ dưới vùng cảnh báo đỏ | 🟢 | DECLINE (tập sau) | |
| H7 | Bệnh viện 6:22–6:30 ít chuyển động | 🟢 | DECLINE | Có mảnh vụn bay, đồng hồ chạy |
| A1 | Tiếng bão "thở" theo ducking giữa các cụm câu | 🟡 | **PROPOSE FIX — đã sửa** | `duck.py --giu 0.45 --nha 1.0` (giữ 250 → 450 ms, nhả 450 → 1.000 ms) |
| A2 | Tiếng vút ở nhát cắt lặp, rẻ | 🟡 | **PROPOSE FIX một phần — đã sửa** | Vẫn giữ âm ở mọi nhát cắt (cổng ≥ 60 %), nhưng hạ: whoosh 0,12 → 0,07 (62 chỗ), trượt bản đồ 0,2 → 0,12 (11 chỗ) |
| A3 | Còi lần 2 lấn chữ "severe" (262,9 s) | 🟡 | **PROPOSE FIX — đã sửa** | Còi lần 2: 0,24 → 0,17 |
| A4 | Kính vỡ lấn "exterior" ở 5:46 | 🟡 | **CONTEST** | Kính vỡ đặt ở S7+20 = 298 s, không phải 346 s; ở 346 s chỉ có tiếng nhát cắt |
| A5 | "Dead air" ở 0:28 và 3:54 | 🟢 | **CONTEST** | Đo bản trộn: 0:28–0:31 từ −22,9 tới −13,6 dBFS; 3:54–3:56 −35 dBFS; 0 cửa sổ 0,1 s dưới −45 dBFS ngoài đoạn tắt dần cuối phim. Câu "Where would you go?" nằm ở 11:00, không phải 3:54 |
| A6 | Tiếng va lấn "toppled" (417,5 s) | 🟢 | DECLINE | Tiếng động −5 dB dưới giọng; mixcheck không cờ |
| A7 | Dế vào sớm ở 10:41 lúc nói chuyện ban ngày | 🟢 | **PROPOSE FIX — đã sửa** | Dế chuyển sang 657,3 s ("Picture your own home", ngay trước "tonight") |

### Sau khi sửa `[ĐO]`
- `sfx.py`: 0 clip phải tạo (0 credit). `mixcheck.py`: 9 → **6 cửa sổ** trong 3 dB của giọng, không chỗ nào vượt giọng (cao nhất −0,6 dB ở O4i).
- Master lại (`master.py --skip-render`): **−13,9 LUFS, đỉnh thật −1,7 dBTP**, stereo, 683,23 s. Bản cũ lưu ở `_tam/b8/final-truoc-b8.mp4`; bản hình cũ `_tam/b8/hinh-1080p-truoc-L4.mp4`; `episode.json` cũ `_tam/b8/episode-truoc-b8.json`.
- Bản cuối mới đã thay ở `tap/.../Final/EP001-joplin-2011.mp4` và liên kết lại vào thư mục `Kenh/.../Final/`.
- **Chưa chạy lại STT** trên bản trộn mới (Deepgram, vài cent). Bản mới chỉ hạ tiếng nền nên khó tụt dưới 98,94 %, nhưng đây là suy luận, chưa đo.

## 10. STT bản trộn B8 (chủ kênh duyệt, 2026-11-28)
- Deepgram nova-3 trên MP3 32k 16 kHz của bản cuối mới: **khớp 99,00 %** (1.678/1.695 chữ, 17 chỗ lệch) ≥ 97 % `[ĐO]`, nhích lên so với 98,94 % ở B7. Các chỗ lệch là cách đọc số/chữ viết tắt ("May 22" → "five…", "EF" → "e f"), không phải bị tiếng nền che.
- Biên bản: `giong/stt-doi-chieu-b8-ban-tron.md` (`stt-doi-chieu.md` giữ bản B2). Chi phí: ~11 phút âm thanh Deepgram, vài cent.

## 11. Đăng (2026-11-28)
- Chủ kênh tự tải lên bằng tay (không dùng GPM). Dùng đúng 3 tệp trong `Kenh/01-supercell-files/03-Tap/EP001-joplin-2011/Final/`.
- Sau khi đăng: ghi liên kết + chế độ vào cuối Postpack và mục EP001 trong file SEO kênh; B9 đọc số đo sau 48 giờ và 7 ngày công khai.

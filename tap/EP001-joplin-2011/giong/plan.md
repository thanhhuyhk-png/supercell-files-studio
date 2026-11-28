# B2 — Giọng EP001
## Giọng mẫu (2026-11-27)
- Tệp: `mau-thu-quentin.mp3` (43,7 giây), lời: `mau-thu.txt` (592 ký tự), mốc chữ: `mau-thu-quentin.align.json`.
- Giọng Quentin `Aa6nEBJJMKJwJkCx8VU2`, `eleven_v4`, en, stability 0.5 / similarity 0.8 / style 0.3, không thẻ nhịp.
- Chi phí thực: **260 credit** (header `character-cost`), chủ kênh duyệt trần 600.
- Đo: khoảng 144 từ/phút [ĐO]; −23,6 LUFS bản thô; LRA 4,0.
- Nghe kiểm (Gemini 4 Neon XHigh qua agy): EF0 "E-F zero", EF5 "E-F five", 5:09 "five oh nine", 5:34 p.m. "five thirty-four P-M", U.S. "U-S", 158 "one hundred fifty-eight", 2011 "twenty eleven" — đều đúng; không vấp chữ. Nhận xét: nhịp hơi đều ở câu hỏi kết và trước số 158 → xử lý bằng khoảng lặng ở B3.
- Máy chưa có STT cục bộ (faster-whisper chưa cài); cổng STT ≥ 97% của bản thu cả bài cần cài faster-whisper.
- Trạng thái: **chủ kênh duyệt giọng mẫu 2026-11-27.**

## Thu cả bài (2026-11-27)
- Công cụ: `tools/giong/thu-ca-bai.py` (17 khối = phần lời giữa hai `(lặng)`; mỗi `(lặng)` chèn 3,0 giây im; cuối bài 0,6 giây).
- Văn bản: `ke-hoach/03-kich-ban.md` bản 6 (đã duyệt B1), 9.744 ký tự.
- Chi phí thực: **4.288 credit ElevenLabs** (tổng header `character-cost` 17 khối; chi tiết `chi-phi.tsv`), trần duyệt 9.800. Cộng bản mẫu 260 → B2 tốn **4.548 credit**.
- Đầu ra: `voice.wav` 680,8 giây (11 phút 21 giây), 48 kHz mono; `words_raw.json` 1.657 chữ có mốc giờ; bản chép vào `studio/public/EP001-joplin-2011/voice.wav`.
- Đo: −23,7 LUFS (thô, chuẩn hóa −14 ở B7); LRA 4,0 LU; 16 khoảng lặng ≥ 1,2 giây đúng 16 `(lặng)`.
- **Cổng STT:** Deepgram nova-3 (`tools/giong/stt-deepgram.py`, gửi bản MP3 64k vì WAV 65 MB quá giờ tải lên) → **khớp 99,29%** (1.683/1.695 chữ sau khi quy số về chữ) — **ĐẠT** (≥ 97%). Chi tiết `stt-doi-chieu.md`.
- Phân xử chỗ lệch: "decades", "sirens" — Gemini nghe lại xác nhận đọc đúng (Deepgram nghe nhầm số ít). "550": Deepgram nghe "five fifty", Gemini nghe "five hundred fifty" → chủ kênh nghe `nghe-kiem-550.mp3` và xác nhận đọc "five hundred fifty" (2026-11-27). Không thu lại.
- Ghi chú độ dài: lời 11 phút 21 giây; phim dự kiến khoảng 12,5 phút sau khi ba điểm quay chậm và cảnh không lời ở B3–B4 kéo dài hình.

**B2: XONG (2026-11-27).** Cổng STT đạt 99,29%, chủ kênh duyệt giọng mẫu và xác nhận chỗ nghi ngờ duy nhất.

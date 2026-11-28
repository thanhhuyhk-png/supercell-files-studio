# B2 — Giọng EP002
## Giọng mẫu = khối 1 của bài (2026-11-28)
- Chủ kênh duyệt chi B2 (ước khoảng 4.150 credit) ngày 2026-11-28.
- Thay vì thu đoạn mẫu riêng như EP001, thu **khối 1 (mở phim, 717 ký tự)** làm mẫu: đoạn này nằm luôn trong bản cuối nên không tốn thêm credit.
- Giọng Quentin `Aa6nEBJJMKJwJkCx8VU2`, `eleven_v4`, en, stability 0.5 / similarity 0.8 / style 0.3 (giống hệt EP001).
- Chi phí thực: **315 credit** (header `character-cost`). Số dư không xem được: khóa ElevenLabs trả 401 ở `/v1/user/subscription` (khóa thiếu quyền đọc tài khoản).
- Tệp: `khoi-01.mp3`, dài 53,2 giây.
- STT Deepgram nova-3: khớp 98,43% (125/127 chữ). 2 chỗ lệch là do Deepgram tự viết số ("05/20/2013", "3,000"), không phải đọc sai; bản chép đầy đủ "monday 05/20/2013 03:01 … more than 3,000 homes …" khớp nguyên văn kịch bản.
- Trạng thái: **chủ kênh duyệt giọng mẫu 2026-11-28** ("Thu tiếp cả bài").

## Thu cả bài (2026-11-28)
- Công cụ `tools/giong/thu-ca-bai.py`: 11 khối (phần lời giữa hai `(lặng)`), mỗi `(lặng)` chèn 3,0 giây im, giữa khối 0,6 giây.
- Văn bản: `ke-hoach/03-kich-ban.md` bản 9 (đã duyệt B1), 8.797 ký tự.
- Chi phí thực: khối 1 = 315 credit + 10 khối còn lại = 3.552 credit → **B2 tốn 3.867 credit ElevenLabs** (header `character-cost`; chi tiết `chi-phi.tsv`), dưới mức duyệt khoảng 4.150.
- Đầu ra: `voice.wav` 614,1 giây (10 phút 14 giây), 48 kHz mono; `words_raw.json` 1.548 chữ có mốc giờ; bản chép ở `studio/public/EP002-moore-2013/voice.wav`.
- Đo: −23,9 LUFS (thô, chuẩn hóa −14 ở B7); LRA 3,9 LU; 6 khoảng lặng ≥ 1,2 giây đúng 6 `(lặng)` trong kịch bản.
- **Cổng STT:** Deepgram nova-3 trên bản MP3 64k → **khớp 98,42%** (1.558/1.583 chữ) — **ĐẠT** (≥ 97%). Chi tiết `stt-doi-chieu.md`.
- Phân xử chỗ lệch:
  - Phần lớn do Deepgram tự viết số/ngày: "May" → "05/..", "three thousand" → "3,000", "eleven hundred" → "1,100", "two billion dollars", "fifty-eight thousand", "ten thousand"; "EF" → "E F"; "dryline" → "dry line"; "Del" → "Dell". Không phải đọc sai.
  - "Moore" nghe thành "more" (đồng âm) ở 3 chỗ: không phải lỗi.
  - **2 chỗ Deepgram mất chữ "Moore"** ("struck Moore again", "inside Moore", giây 129–138): cắt `nghe-kiem-moore-2003.mp3`, Gemini 4 Neon XHigh (agy) nghe lại → **cả hai đều đọc rõ "Moore", tin cậy 99%** (`nghe-kiem-moore-2003-gemini.md`). Không thu lại.

**B2: XONG (2026-11-28).**

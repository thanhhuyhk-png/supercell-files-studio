# B7 — Master EP001 Joplin 2011

Ngày: 2026-11-28 · chủ kênh duyệt bản trộn B6.

- Bản thô: ghép `EP001-joplin-2011-hinh-1080p.mp4` (đã có O1i 3D) với bản trộn B6 (giọng 0,8 · tiếng động 0,1652 · nhạc 0,094, đúng mức Remotion dùng), tiếng ALAC không nén, **stereo**, đệm im tới đúng 683,23 s. Không render lại Remotion (tiết kiệm ~1 giờ; hình y hệt).
- Lần 1 ra mono (1 kênh) → làm lại stereo để YouTube đo loudness đúng như khi phát 2 loa.
- `master.py --skip-render`: tăng cố định +12,00 dB, limiter 0,800, hội tụ ở lượt 2/2 → **−14,0 LUFS, đỉnh thật −1,65 dBTP**, AAC 320k 48 kHz stereo, 683,23 s, 165 đoạn (14,4 nhát cắt/phút) `[ĐO]`. Báo cáo: `studio/out/EP001-joplin-2011/report.json`.
- STT bản trộn (Deepgram nova-3, gửi MP3 32k 16 kHz vì bản 64k bị hết giờ tải lên): **khớp 98,94 %** (1.677/1.695 chữ, 17 chỗ lệch) ≥ 97 % `[ĐO]` → `giong/stt-doi-chieu-b7-ban-tron.md` (biên bản B2 giữ nguyên ở `stt-doi-chieu.md`).
- Bản cuối: `tap/EP001-joplin-2011/Final/EP001-joplin-2011.mp4`.
- Chi phí B7: 0 credit ElevenLabs; Deepgram ~11 phút âm thanh (vài cent theo bảng giá nova-3, chưa đọc số dư). Tổng ElevenLabs của tập: 6.616 credit (B2 4.548 + B6 2.068).
- Còn treo sang B8: QC Swarm độc lập so cạnh Model Link, thumbnail, postpack SEO, quét chính sách, tải lên chế độ Riêng tư; `kiem-do-hoa.py` (not run, thiếu graphics.json); giám khảo nghe thứ hai.

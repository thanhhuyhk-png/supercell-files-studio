# B6 — Âm thanh EP001 Joplin 2011 (bản lập, chờ duyệt chi)

Ngày: 2026-11-28

## 1. Tra kho tái sử dụng `[ĐO]`
- `studio/library/sfx/`: trống (0 clip) → không có gì dùng lại từ tập trước.
- Bộ Earshot (252 âm, tổng hợp tại máy, giấy phép MIT, 0 credit): chỉ có âm đồ họa/chuyển nhịp (whoosh, sub_drop, impact, tick, riser…), không có gió/mưa/sấm/lốc.

## 2. Chia nguồn
| Nguồn | Dùng cho | Chi phí |
|---|---|---|
| Earshot | vút khi đổi cảnh, cú trầm dưới thẻ số, tích tắc đồng hồ HUD, trượt bản đồ | 0 |
| Python tự tổng hợp | còi báo động (2 lần), bíp đài thời tiết 3 nhịp (tránh tần số EAS 853/960 Hz), **nhạc nền 5 sắc thái** (pad hợp âm trầm, theo mạch cảm xúc, như cách `tools/blender/goha-moi/tap_dem/am-thanh.py` đã làm) | 0 |
| ElevenLabs Sound Effects | 15 tiếng thật khó tổng hợp (bảng dưới), tổng 188 s | chờ duyệt |

15 clip (đã ghi vào `episode.json` → `sound.clips`, mọi prompt có "no voices, no speech, no music"):
amb_town 20 · wind_soft 20 · wind_rise 12 · rain_heavy 20 · hail_tick 8 · thunder_far 8 · thunder_close 7 · tornado_roar 20 ·
debris_wood 5 · glass_break 4 · metal_scrape 5 · store_hum 15 · power_out 4 · night_crickets 20 · wind_memorial 20 (giây).

`sfx.py --dry`: 15 clip, 0 có sẵn, 15 phải tạo `[ĐO]`.

## 3. Ước credit ElevenLabs `[SUY LUẬN]`
Tài liệu ElevenLabs ghi 3 mức khác nhau cho SFX có đặt độ dài: 11, 20 hoặc 40 credit/giây.
→ 188 s ≈ **2.070 / 3.760 / 7.520 credit**. Khóa hiện tại thiếu quyền `user_read` nên không đọc được số dư.

Đề xuất: tạo thử 1 clip `tornado_roar` (20 s, tốn 220–800 credit) để đo mức thật qua bộ đếm của `sfx.py` và nghe chất lượng clip quan trọng nhất, rồi mới chạy 14 clip còn lại.

## 4. Sau khi có clip
Đặt sự kiện theo mốc chữ (`events`), trộn nền + ducking dưới giọng (nhạc thấp hơn giọng ~9,5 LU), `mixcheck.py`, `kiem-do-hoa.py`, hai giám khảo nghe độc lập.

## 5. Clip thử tornado_roar (2026-11-28, chủ kênh duyệt)
- Tạo 1 clip 20 s: **220 credit = 11 credit/giây** (header `character-cost`) `[ĐO]`. Lưu `studio/library/sfx/tornado_roar-68840199.mp3` (sfx.py nhận là đã có). Sổ chi phí tập: `studio/out/EP001-joplin-2011/costs.json`.
- Earshot `[ĐO]`: −15,0 LUFS, đỉnh thật −1,4 dBTP, 0 mẫu bị xén, đỉnh ở giây 7,2 rồi lắng dần; AudioSet "Train" 0,90 (đúng mô tả "như tàu hỏa"), gió giật z +3,2; nhóm giọng người đều thấp (cao nhất "person breathing" z 0,74, không khớp) → không lẫn giọng.
- Lưu ý: AudioSet "Clickety-clack" 0,47 — có thể nghe ra nhịp ray tàu; cần tai người nghe.
- 14 clip còn lại: 168 s × 11 = **1.848 credit** `[ĐO theo mức thật]`. Tổng B6 nếu làm hết: 2.068 credit.

## 6. Tạo đủ clip + trộn (2026-11-28, chủ kênh duyệt 1.848 credit)
- 14 clip ElevenLabs: **1.848 credit** đúng dự tính (11 credit/giây). **Tổng B6: 2.068 credit** `[ĐO]` (sổ `studio/out/EP001-joplin-2011/costs.json`).
- Quét Earshot 15 clip: không clip nào có giọng người rõ (cao nhất "children laughing" z 2,35 ở `amb_town`, mức yếu). Tốt: tornado_roar, rain_heavy, thunder_close/far, wind_rise/soft, night_crickets, glass_break, store_hum. Yếu, **không dùng**: debris_wood (như tiếng lép nhép), power_out (như máy khoan), wind_memorial (−59 LUFS, gần im). Dùng mức thấp: hail_tick, metal_scrape, amb_town.
- 0 credit: `am-thanh/tong_hop.py` → 5 bản nhạc (bed_open 102,6 s · bed_tension 121,8 · bed_hit 234,8 · bed_human 138,9 · bed_memorial 82,1), còi xoay, bíp 1080 Hz, mất điện; EAS 853/960/1050 Hz ở còi/bíp −24…−107 dB tương đối `[ĐO]`. Earshot: whoosh_big/gust, pro_sub_drop/soft, cut_hit/rumble, swipe/paper (đều "clean").
- `am-thanh/b6_dung_sound.py` → episode.json `sound`: 24 clip, 183 sự kiện (164 ở nhát cắt = mọi nhát cắt có âm; 19 nền/kể chuyện), nhạc 5 phần nối chéo. Còi đặt ở lần đọc "sirens" thứ 1 (157,5 s) và thứ 4 (260,0 s); bíp ở E4 (NWS phát cảnh báo).
- `sfx.py`: 0 clip phải tạo. Mức: tiếng động −9 LU, nhạc −11 LU so với giọng; `am-thanh/duck.py` hạ nhạc 7 dB, tiếng động 5 dB khi đang nói (84 % thời lượng). **Phải chạy lại duck.py sau mỗi lần sfx.py.**
- `mixcheck.py`: 893 → 74 → **9 cửa sổ** trong 3 dB của giọng (8 tiếng ở nhát cắt, 1 nhạc), lấn nhiều nhất +1,1 dB (O4i) `[ĐO]`.
- Bản trộn thử: −22,8 LUFS, đỉnh thật −6,5 dBTP, LRA 4,0 LU, 0 mẫu bị xén; **0 khoảng im < −55 dBFS dài quá 0,3 s** `[ĐO]`. Bản nghe: `am-thanh/nghe-thu-b6.mp4`, đoạn cú đánh 50 s: `am-thanh/nghe-thu-b6-cu-danh.mp4`.
- **Chưa chạy:** `kiem-do-hoa.py` (cần `graphics.json` — tập này không có lớp đồ họa riêng) → ghi `not run`; giám khảo nghe thứ 2 (Gemini qua Earshot `llm_critique` phải tải âm thanh lên, cần chủ kênh đồng ý). Tai người: cần nghe `amb_town` (Q3, ~51 s) xem có tiếng trẻ con và tiếng lốc có giống tàu hỏa quá không.

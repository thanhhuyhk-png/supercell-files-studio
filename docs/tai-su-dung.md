# Sổ tái sử dụng — Làm Phim Tài Liệu Hoạt Họa (`B0 → B8`)

Nguyên tắc tiết kiệm chi phí: **tái sử dụng trước, tạo mới sau.**
Trước mỗi bước, tra sổ này để không tốn credit ElevenLabs tạo lại những tiếng động, nhạc nền hay đạo cụ hình đã có. Tập nào tạo ra tài sản dùng lại được thì ghi bổ sung vào đây (hoặc vào `rieng/tai-su-dung-rieng.md`).

## Giới hạn (luật chống lặp vẫn đứng trên)
- **Được dùng lại:** tiếng động (SFX), bản nhạc nền không lời (có đổi điểm bắt đầu `at_s` và đoạn nối), đạo cụ và lõi hình, script kiểm định, quy trình render.
- **Không dùng lại:** khung sườn kịch bản, bố cục cảnh người xem nhận ra, bộ cảnh nhà của gia đình nhân vật, bố cục thumbnail, công thức tiêu đề.

## 1. Tiếng động (0 credit khi dùng lại)
Công cụ `tools/kelano/sfx.py` tự lưu bộ nhớ đệm trong `studio/library/sfx/`, nhận diện bằng **tên + mô tả + độ dài**.
- Muốn tái sử dụng: chép **nguyên dòng** mô tả clip từ mục `sound.clips` của tập trước sang tập mới.
- Kiểm trước khi gọi API: `python ../tools/kelano/sfx.py <slug> --dry` phải báo `"already in the library"`. Đổi một chữ trong mô tả là thành clip mới và tốn credit.

### Bộ 41 nhóm tiếng động đã kiểm chứng cho phim tài liệu khí tượng / thảm họa
| Nhóm | Tên clip gợi ý | Khi nào dùng |
|---|---|---|
| **Thời tiết & bão** | `wind_rise`, `wind_soft`, `rain_heavy`, `hail_tick`, `thunder_far`, `thunder_close`, `tornado_roar`, `drizzle_quiet`, `wind_turbine`, `summer_field`, `night_crickets` | Mọi tập lốc xoáy, bão lớn, trời nắng trước bão, cảnh tưởng niệm ban đêm |
| **Cảnh báo & cứu hộ** | `siren_far` (khuyến nghị tự tổng hợp bằng Python để tránh tiếng người lẫn vào), `weather_radio_alert` (3 nhịp bíp 1080 Hz chung, tuyệt đối tránh tần số EAS thật 853/960 Hz), `ambulance_far` | Cảnh còi báo động, đài thời tiết NOAA, cứu hộ sau bão |
| **Đồ họa & chuyển nhịp** | `pencil_scratch`, `page_turn`, `data_tick`, `whoosh`, `sub_hit`, `clock_tick`, `teletype` | Thẻ số liệu, bản đồ, máy telex dự báo, chuyển chương |
| **Xe cộ & đường phố** | `car_interior_rain`, `car_pass_wet`, `gear_shift`, `traffic_rain` *(ghi rõ `"no single car passing close"` để nền xa lộ đều)*, `truck_convoy`, `water_rush` | Cảnh di tản bằng xe, kẹt xe dưới mưa, ngập nước, dọn dẹp hậu bão |
| **Trong nhà & va đập** | `room_rain`, `amb_town`, `hospital_hum`, `store_hum`, `phone_ring`, `power_out`, `steel_door_close`, `debris_wood`, `glass_break`, `metal_scrape`, `door_burst`, `nail_pull`, `shovel_work`, `wind_memorial` | Cảnh trong nhà, hầm trú bão, mất điện, hư hại kết cấu, tưởng niệm |

> **Bài học tránh tốn credit thử sai với ElevenLabs SFX:**
> - Tránh viết `"descending hum"` hay từ gợi giọng người vào prompt (dễ sinh tiếng ngân giống giọng người).
> - Không dùng ElevenLabs tạo tiếng bíp đài thời tiết / còi báo động vì dễ ra nhạc chuông hoặc tiếng hú giống người; hãy tổng hợp bằng Python (`scipy`/`numpy`, 0 credit) và kiểm tránh dải tần EAS thật.
> - Luôn chấm mỗi clip mới bằng 2 giám khảo nghe độc lập (ví dụ Gemini 4 Argon + Carbon) trước khi cho vào bản trộn.

## 2. Nhạc nền không lời (5 sắc thái cốt lõi)
Dựng một bộ 5 bản nhạc nền không lời phủ trọn mạch cảm xúc của tập dài 12–20 phút để tái sử dụng dài hạn:

| Bản | Độ dài gợi ý | Sắc thái |
|---|---|---|
| `bed_open` | ~220–240 s | Mở lạnh yên tĩnh, hơi bất an |
| `bed_tension` | ~200–220 s | Căng dần theo mốc giờ leo thang |
| `bed_hit` | ~170–180 s | Nền trầm, nặng lúc cú đánh chính và ngay sau đó |
| `bed_human` | ~55–65 s | Ấm, nhịp con người & cứu hộ |
| `bed_memorial` | ~110–120 s | Lắng sâu, bài học & tưởng niệm |

*Chống lặp âm thanh:* giữa hai tập liền nhau, đổi thứ tự, điểm bắt đầu (`at_s`) và đoạn chuyển nhạc theo mạch cảm xúc riêng của từng tập.

## 3. Lõi hình ảnh tái sử dụng trong `studio/src/`
| Thành phần | Vị trí | Cách dùng |
|---|---|---|
| Nhân vật người que 2D (dáng, mặt, tư thế) | `studio/src/engine/goha-nv.tsx`, `goha-cast.ts`, `studio/src/goha-nv2d/` | Mỗi tập tạo dàn nhân vật và màu áo riêng trên cùng lõi xương |
| Thẻ đồ họa, số liệu, đồng hồ, bảng điểm | `studio/src/engine/goha-gfx.tsx`, `studio/src/goha-ui/`, `studio/src/goha-cuon-thu/` | Giữ thống nhất hệ font/màu thương hiệu, đổi bố cục giữa các tập |
| Máy quay 2.5D & bối cảnh mẫu | `studio/src/engine/xem-may25d.tsx`, `studio/src/kiem-boi-canh/`, `studio/src/engine3d/` | Tạo độ sâu parallax và góc máy đa dạng |

## 4. Công cụ & mẹo render nhanh
- **Bộ dùng chung sẵn:** `tools/kelano/` (voice, plan, stills, board, sfx, mixcheck, master) và `tools/kiem/` (~20 script đo tập, nhịp phim, chuyển động, độ sáng, đồ họa, diễn xuất).
- **Khe im khi chuyển cảnh:** `sfx.py` hỗ trợ tham số thứ 6 là giây tắt dần sau điểm cắt (nền nên để `1,2 s` để không bị hẫng im lặng).
- **Tăng tốc render bộ lọc SVG (`feTurbulence`):** thêm cờ `--gl=angle` khi render Remotion trên GPU — nhanh gấp ~5 lần render phần mềm mà hình ảnh giống hệt.
- **Tập dài 12–20 phút:** xem `docs/thue-gpu-runpod.md` để đẩy bundle Remotion lên RunPod render song song 2–3 luồng (~0,50 USD/tập), tránh đơ máy cá nhân.

## 5. Thư viện 3D bão (Blender, 0 credit)
- `tools/blender/thu-vien-bao/` (xem README cùng thư mục): 4 dạng lốc, 5 kiểu công trình × 3 mức hư hại, đạo cụ phố, sa bàn cắt ngang + bóng người, 4 kiểu ánh sáng, máy quay có chuyển động, khuôn cảnh động `canh_mau.py`. Dựng 2026-11-28 từ EP001.
- Tra ở đây trước khi dựng cảnh 3D mới; tập mới chỉ viết script sắp đặt, không chép lại hàm.

## 6. Thư viện 2D vector + bộ hiệu ứng không khí (Remotion, 0 credit)
- `studio/src/thu-vien-2d/` (xem README cùng thư mục): nhà thuộc địa, cây, xe, mây, lốc, nền phố; hiệu ứng sương lớp, vân hạt, chớp ngược sáng, quầng đèn, đèn chập chờn/mất điện, dây điện lắc, lá bay, mưa bắn, rèm mưa. Khuôn cảnh: `ThuPhoTruocBaoV2.tsx`. Dựng 2026-11-28.
- Đợt 2 (2026-11-28): `studio/src/thu-vien-2d/dung-phim.tsx` — bảng màu theo đoạn phim, kéo nét/làm mờ, rung máy, đèn cứu hộ, chuyển cảnh iris/zoom/gạt mây; nhà hư hại liền mạch `hu=0..2`; khuôn cảnh có tham số `CanhPho` (ThuDot2.tsx).

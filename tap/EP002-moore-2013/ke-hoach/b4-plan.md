# B4 — Storyboard EP002 (2026-11-28) — **BẢN NHÁP, chưa trình duyệt**

## Đầu ra hiện có
- Mã cảnh: `studio/src/episodes/EP002-moore-2013/k.tsx` (bản đồ trung Oklahoma, trường, xe buýt, nắp hầm, màn hình cảnh báo, chấm sáng tưởng niệm, bồn chứa, phòng bê tông, bệnh viện thấp tầng, thang F/EF, dải số trên cảnh) + `shots.tsx` (82 cảnh gốc + 55 cảnh chèn). Đăng ký trong `episodes/index.ts`; `npx tsc --noEmit` sạch.
- Ảnh: `studio/out/EP002-moore-2013/board/*.png` (137), `storyboard.jpg`, lưới `luoi-1..6.jpg`. `stills.mjs --stale --dry` → **0 of 137** ảnh cũ.
- `kiem-tap.py EP002-moore-2013`: all rules pass.

## Đã sửa sau tự soát vòng 1
Giờ "3:00" lệch ở M1 · cảnh chèn cắt chữ (đổi tâm phóng) · nhãn Del City/Midwest City chồng nhau · thang 1999 ghi "EF" → thang F · phễu dạng "cái xô" → phễu Pheu · bệnh viện cao tầng → khu nhà 1–2 tầng (NIST 4.1) · số chồng ở C9 · cửa phòng an toàn xoay sai (F7) · H6/H7 quá tối · thêm đơn vị song song mph | km/h, dặm | km như EP001 · lớp hoàn thiện chung (tông màu theo đoạn, ánh sáng trên, sương chân khung, viền tối góc) cho mọi cảnh.

## Thẻ/bản đồ đoạn cú đánh [ĐO, theo timeline]
45–62%: **19,4%** (≤ 35%) ✅

## Vấn đề chủ kênh chỉ ra (2026-11-28): nhiều cảnh chưa áp công thức hình mới [ĐO]
| Nhóm | Số cảnh gốc | Cảnh |
|---|---|---|
| Đủ công thức (CanhPho: bảng màu, sương, quầng đèn, độ sâu, vân hạt) | 14 | M4 M5 M9 T1 T5 D2 D8 D13 C1 C9 F1 F11 A1 N1 |
| Một phần (trời + sương, thiếu nguồn sáng/độ sâu) | 32 | các cảnh dùng DongBang |
| Phẳng | 36 | M1 M7 H1 H2 H3 H8 H9 T2 T3 T4 T6 K1 K2 D1 D3 D7 C5 C6 S1–S5 S8 S9 F2 F3 F4 F5 F9 F10 F12 F14 A2 A4 N2 |
- Nguyên nhân: công thức nằm trong khuôn cảnh phố, không phải lớp chung; cảnh mới vẽ ngoài phố không tự hưởng.
- Lớp hoàn thiện chung đã thêm, nhưng thử 3 cảnh (S3, H2, F4) cho thấy chỉ cải thiện nhẹ → cần vẽ lại từng cảnh: nguồn sáng thật (cửa sổ, đèn trần, quầng QuangDen), lớp tiền cảnh mờ (LayNet), vân bề mặt, mưa/bụi theo đoạn.

## Còn TREO
- Bản đồ là sơ đồ (tọa độ gần đúng, ghi chú trên hình); đối chiếu bản đồ đường lốc NWS Norman trước B5.
- Chưa tự soát 11 điểm bản cuối, chưa phản biện Swarm storyboard.

## Nâng 36 cảnh phẳng (2026-11-28, chủ kênh chọn làm trước)
- Bộ ánh sáng mới `k2.tsx`: `Quang` (quầng sáng màu), `TiaSang` (tia qua cửa sổ), `BuiBay` (bụi lơ lửng), `TienCanhMo`/`KhungTienCanh` (tiền cảnh mờ), `Phong` (khuôn nội thất: tường có vân, cửa sổ bão + mưa, đèn trần, sàn phản chiếu, đèn khẩn cấp), `Vet` (vân bề mặt mềm), `DoiXa` (đồi chân trời).
- Nâng khuôn **bản đồ** (`BanDoOK`): nền địa hình mờ, sông Canadian + North Canadian, hồ Thunderbird/Stanley Draper (vị trí gần đúng), đường lốc phát sáng, quầng thành phố, bóng mây trôi, mây mỏng tiền cảnh → H1 H2 H8 T4 T6 K1 D1 C5 S1.
- Nâng khuôn **trời tưởng niệm** (`TroiTron`): chân trời sáng, sương, đồi xa, đốm sáng mờ, bụi → M7 H9 S8 C6 N2.
- Vẽ lại riêng 22 cảnh (`shots-nang.tsx`): M1 H3 T2 T3 K2 D3 D7 S2 S3 S4 S5 S9 F2 F3 F4 F5 F9 F10 F12 F14 A2 A4.
- Tự soát sau nâng, đã sửa: vân bề mặt loang lổ → làm mờ mạnh; màn hình H3/T3/D3 bị lệch góc → đặt lại giữa phòng; bỏ phản chiếu "3:01" ở M1; đồi xa gợn như mây → sườn thoải; chữ email D3 tràn mép → rút gọn.
- Ảnh so trước/sau: `studio/out/EP002-moore-2013/so-truoc-sau-1..2.jpg`. `stills.mjs --stale --dry` → 0 of 137; `kiem-tap.py` all rules pass.
- **Còn lại:** 32 cảnh "một phần" (trời + sương nhưng thiếu nguồn sáng/độ sâu), chưa nâng.

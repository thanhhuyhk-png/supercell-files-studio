# B5 — Chuyển động & bản hình EP001 (bắt đầu 2026-11-27)

## 1. Bản đồ dựng lại từ dữ liệu chính thức (gỡ TREO của B4)
- Công cụ: `tap/EP001-joplin-2011/ke-hoach/b5_ban_do.py` → `studio/src/episodes/EP001-joplin-2011/bando-data.ts`.
- Ranh giới thành phố: Census 2010 TIGER (TIGERweb `tigerWMS_Census2010` lớp 34, GEOID 2937592), bản gần nhất trước 5/2011 → `nguon/joplin-ranh-gioi-2010.geojson`.
- Đường phố có tên thật (26th St, 20th St, Main St, Schifferdecker Ave, Range Line Rd, I-44): Census TIGER Transportation → `nguon/tiger-duong-*.geojson`.
- Đầu/cuối đường đi: SPC tornado database 1950–2023, bản ghi om 296616 (16:34 CST = 5:34 CDT; 37.0524,-94.5932 → 36.9838,-94.2213; 21,62 dặm; rộng 1.600 yard; 158 người mất, 1.150 bị thương) → `nguon/spc-tornadoes.csv`.
- Lộ trình giữa hai đầu theo NIST NCSTAR 3 chương 1 (tr. 8–15): đông-đông bắc tới Schifferdecker → due east dọc 26th St qua Maiden Ln tới Main St → rẽ đông bắc lên 20th St → due east tới Range Line Rd (tâm lốc ngay bắc 20th) → đông nam qua Duquesne, cắt I-44 gần Hwy 249 (giao lộ tính từ TIGER: 37.0616,-94.4271).
- Kiểm [ĐO]: đường gấp khúc **22,05 dặm** (NIST 22,1; SPC 21,62); trong ranh giới 2010 **6,78 dặm** (NIST: 6 — chênh do ranh giới lồi lõm); điểm chạm đất **nằm ngoài** ranh giới phía tây (khớp "just west of the city limits").
- [SUY LUẬN] Chỗ cắt Schifferdecker và chỗ rẽ lên 20th là nội suy giữa các mốc NIST có tên; dải vẽ rộng cố định 1.600 yard (thật ra hẹp hơn lúc đầu và cuối).
- Cảnh cảnh báo E4: không vẽ đa giác cảnh báo giả; 5:09 tô phần thành phố phía bắc đường đi kèm chữ "western Jasper County · northeast Joplin", 5:17 tô cả ranh giới thành phố.

## 2. Chi tiết và chuyển động
- Thêm "máy quay thở" cho cả 118 cảnh (đẩy vào chậm + trượt ngang theo đồng hồ riêng của cảnh); cảnh chèn có thêm lia ngang và thẻ nhấp nhẹ.
- Chi tiết: nhà gỗ có tấm tường bán trong suốt, cửa sổ, cửa; cửa hàng hộp có mặt tiền, cửa, mái hiên (không chữ, không logo); chân lốc có đám bụi và mảnh vụn xoáy; màn mưa mờ dần ra rìa (bỏ mép chữ nhật).
- Tia chớp: đổi từ lóe khoảng 0,6 giây/lần sang chớp mềm khoảng 4 giây/lần, lên xuống trong 0,5 giây — giảm giật và an toàn cho người nhạy cảm ánh sáng.
- Hạt sỏi bay (S14) mờ dần ở mép thay vì nhảy từ mép phải sang mép trái.

## 3. Quét lỗi chuyển động (bản nháp 960×540, không tiếng)
- `kiem-chuyen-dong.py`: lần 1 **73/118** cảnh đứng hình > 1 s → sau máy quay thở **1/118** (K4i) → sau lia cảnh chèn **0/118**, exit 0 ✅
- `do-chuyen-dong.py`: lần 1 **36 cờ GIẬT** (tia chớp dày) → sau chớp mềm **6 cờ** (1–6 khung mỗi chỗ: cột thang EF hiện ra, chớp mềm, sỏi S14 — đã sửa sỏi). Không cờ TĨNH, không khung đen.
- `kiem-do-hoa.py`: **chưa chạy** — cổng này chấm cả mật độ nhãn đồng bộ chữ và tiếng động mỗi phút, cần `graphics.json` và bản trộn tiếng → chạy ở B6.
- Thời gian render [ĐO]: bản nháp nửa độ phân giải 891 s; ước bản 1080p khoảng 70 phút trên máy nhà (RTX 5060), không cần thuê GPU.

## 4. Sửa sau bản 1080p đầu và bản cuối
- Đồng hồ góc màn hình bị lớp máy quay cắt mép → tách đồng hồ ra lớp HUD đứng yên trên màn hình.
- Máy quay đổi sang sóng tam giác có giới hạn (phóng 1,04–1,09; trượt ≤ 26 px ngang, ≤ 9 px dọc, luôn nhỏ hơn phần dư do phóng) → không lộ mép nền, không quãng chậm.
- Mặt đất của mọi khối hình nới rộng 6.000 px để không hở dải tối khi máy trượt.
- K5 (tưởng niệm cuối) thêm đẩy chậm và đổi góc nghiêng; render lại riêng 221 khung cuối và ghép vào bản 1080p (mã hóa lại libx264 crf 18).

## 5. Kết quả B5 [ĐO]
- Bản hình: `studio/out/EP001-joplin-2011/EP001-joplin-2011-hinh-1080p.mp4` — **1920×1080, 30 fps, 20.497 khung, 683,2 s, không tiếng**.
- `kiem-chuyen-dong.py` trên bản 1080p: **0/118 cảnh đứng hình > 1 s, exit 0** ✅
- `do-chuyen-dong.py` trên bản 1080p: không cờ TĨNH, không khung đen; 4 cờ GIẬT nhỏ (Q6 1 khung — cột EF hiện ra; S14/S14i 4–6 khung — đám sỏi; A10i 3 khung — chớp mềm). Chấp nhận, ghi để giám khảo B8 xem lại.
- `kiem-do-hoa.py`: chuyển sang B6 (cần âm thanh).
- Thời gian render 1080p trên máy nhà: 3.162 s (53 phút). Chi phí: 0.
- Khung mẫu: `studio/out/EP001-joplin-2011/khung-mau-b5.jpg`.

## 6. Nhánh 3D Blender thử (2026-11-28, chưa đưa vào phim)
- Cài Blender 5.3.0 (winget, bản chính thức); GPU RTX 5060 nhận OPTIX + CUDA `[ĐO]`.
- Meshy API từ chối tạo mẫu ở gói free (lỗi 402) → không tốn credit (số dư vẫn 25); chuyển sang dựng bằng code.
- `tap/EP001-joplin-2011/3d/dao_cu_ep001.py`: xe con 4 cửa không logo/chữ (1.752 tam giác), cây trơ cành bị tước vỏ có mấu gãy (940–1.248 tam giác), ván gỗ vụn; kiểu toon goha3d, màu bảng P của phim. Lưu `dao-cu-ep001.blend` để tái dùng.
- Ảnh thử 1080p Eevee: `3d/thu-dao-cu.png`, 2,2 s/khung khi đã nạp shader `[ĐO]`. Chi phí 0.
- Còn treo: cảnh lốc 3D cho khúc mở đầu; quyết định cảnh nào dùng đạo cụ 3D; duyệt lại bố cục đoạn đổi (cổng B4).
- 2026-11-28 — cảnh lốc 3D O1i (`3d/lo_o1i.py`): rìa khu dân cư nhìn về phía tây; lốc chạm đất ngoài thị trấn [#11], bị mưa bọc [#54]; phễu toon trong suốt 2 lớp xoay ngược chiều kim đồng hồ, bụi thể tích + 70 mảnh vụn bay vòng ở chân, chân mây thấp; không người/chữ/logo. 110 khung 1080p, 1,2–3,3 s/khung (~3 phút cả cảnh) `[ĐO]`. Quét: chuyển động/khung min 0,29 · TB 0,75 (không đứng hình); độ sáng 67,7–69,3, bước nhảy lớn nhất 0,09 (không nhấp nháy) `[ĐO]`. Sửa qua 6 lần render: lốc quá gần/nhỏ, sọc li ti, mưa thành khối cầu cứng, sọc caro do 2 lớp dải xoắn chồng nhau. Video thử `3d/thu-lo-o1i.mp4`. **Chưa ghép vào phim** — chờ chủ kênh duyệt hình; khi ghép phải đổi thẻ O1i (hiện phủ tối 72% toàn khung, sẽ che lốc) sang dải chữ thấp, rồi xuất lại ảnh tĩnh O1i cho cổng B4.
- 2026-11-28 — **Đã ghép O1i 3D vào phim** (chủ kênh duyệt hình): khung JPG ở `studio/public/EP001-joplin-2011/3d/o1i/` (110 tệp, 9,6 MB); `shots.tsx` có `S.O1i` riêng (Img trong foreignObject + dải chữ thấp "5:34 PM · Sunday · May 22, 2011" thay lớp phủ tối 72%). `tsc` sạch; ảnh tĩnh khung 58/110/160 đúng. Render lại khung 57–160 rồi ghép vào `EP001-joplin-2011-hinh-1080p.mp4` (20.497 khung, giữ nguyên tổng). Bản cũ sao lưu `_tam/3d/hinh-1080p-truoc-3d.mp4`. `kiem-chuyen-dong.py`: O1i ok (đứng 0,00 s, chuyển động TB 12,1), **all 118 shots keep moving, exit 0** `[ĐO]`. Storyboard `board/` chưa xuất lại ảnh O1i (đã kiểm bằng ảnh tĩnh riêng).

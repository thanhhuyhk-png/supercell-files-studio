# Remotion Studio 2D / 2.5D / 3D — Kit Goha Thảm Họa US

Toàn bộ khung hình hoạt họa 2D/2.5D/3D được vẽ bằng code (React + SVG + Three.js trên Remotion) và neo chính xác vào mốc từng chữ của giọng đọc (`words.json`).

## Cài đặt & chạy thử (làm 1 lần)
```powershell
cd studio
npm install
npm run typecheck
npm run studio
```
Mở `http://localhost:3430` trên trình duyệt để xem trước:
- Tập demo có sẵn: `Rewind`, `RewindBoard`, `CopyPaste`, `CopyPasteBoard`
- Thư viện nhân vật & dáng 2D/3D: `Cast`, `CastVN`, `XemNv2`, `XemNv2Dong`, `XemNv2D`, `Cast3D`
- Thư viện đồ họa thẻ/số liệu: nhóm `GohaUi`, `KiemChu`

## Cấu trúc thư mục `src/`
- `engine/`: động cơ timeline, cue âm thanh, lớp chuyển cảnh, tạo hình người que, máy quay 2.5D và bộ đồ họa thẻ (`goha-gfx.tsx`).
- `engine3d/`: động cơ React Three Fiber / Three.js + HUD 3D.
- `goha-nv2d/`: nhân vật 2D vector (đầu, mặt, thân, tư thế).
- `goha-ui/`, `goha-cuon-thu/`, `lop-phu/`: hệ thống thẻ thông số, đồng hồ, bảng điểm, thẻ chương, chia đôi màn hình.
- `kiem-boi-canh/`: bộ bối cảnh mẫu (nhà, phòng, đường phố, điện thoại, vật dụng).
- `episodes/`: nơi chứa từng tập phim (`<slug>/episode.json`, `index.tsx`, `shots*.tsx`, `words.json`, `timeline.json`) và sổ đăng ký `episodes/index.ts`.

## Font chữ mở (SIL OFL) đã cài sẵn
Thư mục `public/fonts/` đã kèm sẵn bộ font miễn phí bản quyền SIL OFL (`BeVietnamPro`, `IBMPlexMono`, `Montserrat`) để hiển thị sắc nét cả tiếng Anh lẫn tiếng Việt mà không cần tải thêm.

## Khi tạo tập mới
1. Tạo thư mục `studio/src/episodes/<slug>/` gồm `episode.json`, `index.tsx`, `shots.tsx` (tham khảo mẫu `rewind/`).
2. Đăng ký tập mới trong `studio/src/episodes/index.ts`.
3. Chạy các lệnh kiểm định từ `studio/`:
   - `python ../tools/kelano/plan.py <slug>`
   - `python ../tools/kiem/kiem-tap.py <slug>`
   - `node ../tools/kelano/stills.mjs <slug>`
   - `python ../tools/kelano/board.py <slug>`

---
name: kiem-lech-tai-lieu
description: Soi lệch chéo (Drift Check) giữa bảng dữ kiện nguồn, kịch bản, phân cảnh episode.json, mã Remotion và tài liệu quy trình để chặn sai số liệu, sai địa danh và sai mốc thời gian trước khi thu giọng/render.
---

# Kiểm Lệch Tài Liệu & Mã Nguồn (Cross-Artifact Drift Check)

Chắt lọc tinh hoa từ `egm-drift-report` của `google/elephant-goldfish-model` (Apache 2.0), chuyên dùng để đối chiếu nhất quán giữa **hồ sơ sự thật** và **thành phẩm thực thi** trong dây chuyền phim tài liệu hoạt họa (`B1 → B8`).

## Nguyên Tắc Làm Việc
- **Chỉ báo cáo điểm lệch (`Differences Only`)**: không viết dài dòng kể lại những phần đã khớp. Nếu mọi hạng mục khớp 100%, xuất đúng một dòng: `"Không phát hiện sai lệch (No drift detected)."`
- **Đọc trực tiếp tệp thật**: luôn đọc trạng thái hiện tại của từng tệp trên ổ đĩa, không bao giờ đối chiếu theo trí nhớ chat cũ.
- **Phân định rõ hiện tại vs kế hoạch**: tệp/cảnh được ghi rõ là *"sẽ tạo ở bước sau"* không phải lỗi lệch; chỉ gắn cờ `🔴 Blocker` khi tài liệu khẳng định đã có hoặc đưa số liệu/mốc giờ mâu thuẫn với nguồn gốc.

## When to Use
- Cuối **`B1`** (trước cổng thu giọng `B2`): đối chiếu `02-bang-du-kien.md` ↔ kịch bản tiếng Anh ↔ `01-khung-suon.md`.
- Cuối **`B3` / `B4`** (trước render `B5`): đối chiếu kịch bản đã thu (`words.json`) ↔ `episode.json` ↔ mã cảnh trong `studio/src/episodes/<slug>/`.
- Cuối **`B8`** (trước tải Riêng tư): đối chiếu Video bản cuối + Phụ đề `.srt` ↔ Thumbnail ↔ Postpack SEO (`tiêu đề, mô tả, 18 thẻ, hashtag`).
- Khi cập nhật phiên bản Bộ Kit hoặc sửa luật trong `CLAUDE.md` / `HUONG-DAN.md` / `README.md` / `bai-web.md`.

## 5 Trục Đối Chiếu Bắt Buộc

1. **Lệch Số Liệu & Nguồn (`Fact Drift`)**:
   - Mọi con số (tốc độ gió, độ rộng, ngày giờ theo múi giờ địa phương, khoảng cách, thương vong, thiệt hại) trong kịch bản, thẻ đồ họa Remotion và Postpack phải khớp tuyệt đối với `02-bang-du-kien.md` (đã có nguồn NWS/NOAA/FEMA/USGS và ngày kiểm, `0` dòng `TREO`).
2. **Lệch Địa Danh & Bản Đồ (`Geo Drift`)**:
   - Tên bang, hạt, thị trấn, tuyến đường, hướng di chuyển bão trong lời đọc ↔ nhãn trên bản đồ SVG/2.5D ↔ chú thích trong `episode.json`.
3. **Lệch Nhịp & Mốc Thời Gian (`Timeline Drift`)**:
   - Mốc giây, tên cảnh, tỷ lệ thẻ chữ/bản đồ ở đoạn cú đánh (≤ 35%) giữa `timeline.json`, `episode.json` và ảnh Storyboard (`stills.mjs --stale --dry` phải bằng `0`).
4. **Lệch Truyền Thông & Chính Sách (`Metadata Drift`)**:
   - Con số/tuyên bố trên Thumbnail, Tiêu đề, Mô tả và Phụ đề `.srt` phải khớp nội dung video thật (không giật tít, không lệch phiên bản/số lượng skill/công cụ).
5. **Lệch Quy Trình & Công Cụ (`Docs-vs-Code Drift`)**:
   - Tên lệnh CLI, tên biến môi trường, cấu hình **Goha Key Vault (`gk run`)** vs `.env`, danh sách skill và đường dẫn trong `CLAUDE.md` / `HUONG-DAN.md` / `README.md` phải khớp 100% tệp thật trên máy.

## Định Dạng Báo Cáo Chuẩn (`DRIFT_REPORT.md`)

```markdown
# Báo Cáo Kiểm Lệch (Drift Report)
- Phạm vi đối chiếu: [Danh sách tệp]
- Mô hình kiểm: Gemini 4 NEON (Extra High) / Độc lập

## <TÊN_TỆP_HOẶC_CẶP_ĐỐI_CHIẾU>
- [🔴 Blocker | 🟡 Major | 🟢 Nit] **Vị trí:** `<file>:<dòng/cảnh>`
  - **Nguồn chuẩn ghi:** ...
  - **Bản thực thi ghi:** ...
  - **Hướng vá đồng bộ:** ...
```

## Pitfalls
- Đối chiếu dựa vào bản tóm tắt cũ thay vì mở đọc tệp mới nhất → bỏ sót lỗi vừa phát sinh sau lần sửa gần nhất.
- Gộp quá nhiều tệp khổng lồ vào một lượt gọi khiến mất chi tiết dòng → tách theo từng cặp đối chiếu rõ ràng rồi gộp vào một tệp báo cáo duy nhất.
- Sửa xong kịch bản hoặc `CLAUDE.md` nhưng quên vá đồng bộ các tệp ăn theo (`episode.json`, `HUONG-DAN.md`, `Postpack`) → luôn chạy lại kiểm lệch 1 lượt sau khi vá.

## Verification
- Mọi mục `🔴 Blocker` và `🟡 Major` trong báo cáo lệch đã được vá đồng bộ ở toàn bộ tệp liên quan và lần kiểm lại xác nhận `"Không phát hiện sai lệch (No drift detected)."`.

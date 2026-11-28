---
name: goha-upload-video
description: Đăng một tập video lên YouTube Studio ở chế độ Riêng tư bằng trình duyệt GPM Login (điều khiển như người thật qua API GPM + Playwright CDP), lấy toàn bộ chữ từ file Postpack của tập: tiêu đề, mô tả, ảnh bìa, playlist (tự tạo nếu chưa có), không dành cho trẻ em, không quảng cáo trả phí, khai báo nội dung chỉnh sửa, 18 thẻ đúng thứ tự; sau khi công khai thì đăng và ghim bình luận. Dùng khi anh Goha nói "Goha Upload Video", "đăng video", "up video lên kênh", "tải tập lên YouTube", "đăng EPxxx", hoặc khi một tập đã có Final + Postpack và anh cho đăng.
---

# Goha Upload Video

Đã chạy thật lần đầu ngày 13/11/2026: EP001 Joplin lên kênh <TEN_KENH_CUA_BAN> (https://youtu.be/mMWlsNMP6-E). Các bước 01–07 đã chạy đúng như mã trong `tools/gpm/dang/`. Bước 08 và 09 đã viết theo đúng thao tác đó nhưng chưa chạy thành file riêng: lần đầu dùng phải chụp ảnh và soát.

## Luật cứng
- Chỉ đăng khi anh cho phép trong chat. Video **luôn để Riêng tư**. Chỉ chuyển Công khai hoặc đặt lịch khi anh nói rõ.
- Mỗi lần chỉ đăng một video trên một kênh. Không chạy ẩn, dùng đúng proxy của profile GPM.
- Trước khi điền bất cứ gì, kiểm profile đang đăng nhập **đúng kênh** (`xem-kenh.py`). Sai kênh thì dừng.
- Chữ đăng lên lấy **nguyên văn từ Postpack**, không gõ tay. Postpack phải quét chính sách 0 đỏ trước đó (`python -I <THU_MUC_CONG_CU_BO_TRO>/tools/loc-chinh-sach-yt/quet.py <file> --vi-tri metadata`).
- Không đọc hay in mật khẩu, cookie, proxy của profile. Kết quả API GPM có chứa proxy: không chép vào báo cáo.

## Điều kiện vào
1. Thư mục `Kenh/<kênh>/03-Tap/EPxxx-<slug>/Final/` có đủ 3 tệp, đặt tên theo số tập + tiêu đề (dấu hai chấm đổi thành " - "):
   - `EPxxx. <Tiêu đề>.mp4`
   - `EPxxx. <Tiêu đề> - Thumbnail.jpg`
   - `EPxxx. <Tiêu đề> - Postpack.md`
2. Trong Postpack có các khối để sao chép với đúng tên mục: `## Tiêu đề`, `## Mô tả`, `## Thẻ video (tag)`, `## Thêm vào playlist`, `## Bình luận ghim …`. Kiểm bằng `python -I -X utf8 tools/gpm/doc_postpack.py "<Postpack>"`.
3. Mốc chương trong mô tả không vượt độ dài video (đo bằng ffprobe).

## Công cụ (repo Tham Hoa US)
- `tools/gpm/buoc.py <cdp> <lệnh.py> [ảnh.png]`: nối vào tab Studio của profile đang mở, chạy một bước, rồi chụp ảnh. Có sẵn các hàm `bam` (rê chuột tới điểm ngẫu nhiên rồi bấm) và `go` (gõ từng cụm 1–4 ký tự, trễ 30–90 ms mỗi phím).
- `tools/gpm/doc_postpack.py`: đọc các khối trong Postpack.
- `tools/gpm/xem-kenh.py <cdp> <ảnh>`: in tên kênh đang đăng nhập.
- `tools/gpm/dang/01…09-*.py`: từng bước, đọc biến môi trường.

## Các bước
```bash
export NO_PROXY=127.0.0.1
curl -s "http://127.0.0.1:14229/api/v3/profiles/start/<PROFILE_ID>"   # lấy remote_debugging_address (không in phần proxy)
export GPM_TOOLS="<THU_MUC_DU_AN>\tools\gpm" GPM_KENH_ID=<UC…>
export GPM_VIDEO="<…>.mp4" GPM_THUMB="<…> - Thumbnail.jpg" GPM_POSTPACK="<…> - Postpack.md"
export GPM_PLAYLIST_MOTA="<mô tả playlist trong file SEO kênh, chỉ cần khi playlist chưa có>"
python -I -X utf8 tools/gpm/buoc.py <cdp> tools/gpm/dang/0N-….py "<Final>/dang/N-….png"
```
Mỗi bước phải đọc ảnh chụp và dòng in ra rồi mới sang bước sau.

| Bước | Việc | Phải in ra |
|---|---|---|
| 0 | `xem-kenh.py` | đúng tên kênh |
| 01 | mở hộp tải lên qua URL `/videos/upload?d=ud` (nút Tạo mới không còn `#create-icon`) | có hộp tải, 1 ô chọn tệp |
| 02 | gắn video bằng `DOM.setFileInputFiles` (Playwright chặn tệp trên 50 MB qua CDP) | % tải lên |
| 03 | tiêu đề, mô tả, ảnh bìa | cả hai dòng "khớp: True" |
| 04 | playlist: có thì tích, chưa có thì tạo mới (playlist mới tự được tích) | tên playlist |
| 05 | không dành cho trẻ em, Hiện thêm, không quảng cáo trả phí, nội dung chỉnh sửa = Không (hoạt hình 2D vẽ bằng code). Danh mục lấy từ cài đặt kênh | các ô đã chọn, danh mục Giáo dục |
| 06 | thẻ: kênh có thẻ mặc định nên phải **Xoá tất cả** rồi gõ lại theo thứ tự Postpack | 18 thẻ, đúng thứ tự True |
| 07 | Tiếp ×3, chọn Riêng tư | PRIVATE, liên kết youtu.be, "Đã kiểm tra xong. Không phát hiện vấn đề nào." |
| 08 | Lưu, rồi xem dòng video ở trang Nội dung | Riêng tư |
| 09 | **chỉ khi đã công khai**: đăng bình luận ghim từ Postpack rồi ghim | có huy hiệu ghim |

Video riêng tư không nhận bình luận ("Bình luận không được hỗ trợ trên video riêng tư"), nên bước 09 làm sau khi anh cho công khai.

## Sau khi đăng
- Ghi mục `## Trạng thái đăng` vào cuối Postpack và cuối mục tập trong file SEO kênh: ngày, profile, liên kết, chế độ, kết quả kiểm bản quyền, playlist, bình luận ghim.
- Ảnh chụp từng bước để ở `Final/dang/`.
- Báo anh ngắn gọn: liên kết, đang Riêng tư, những gì còn treo (công khai, bình luận ghim, màn hình kết thúc khi kênh có video thứ hai).
- Có số liệu trong Studio thì chuyển sang skill Goha Analytics (tạo sau khi kênh có dữ liệu).

## Lỗi đã gặp
- `#create-icon` không còn → mở hộp bằng URL.
- "Cannot transfer files larger than 50Mb" → dùng `DOM.setFileInputFiles`.
- Thẻ mặc định của kênh chen lên trước thẻ riêng của tập → Xoá tất cả rồi gõ lại.
- Giao diện Studio của profile là tiếng Việt: bộ chọn chữ dùng "Tạo danh sách phát", "Danh sách phát mới", "Tạo", "Xong"; bộ chọn theo `name` của ô chọn thì không phụ thuộc ngôn ngữ.

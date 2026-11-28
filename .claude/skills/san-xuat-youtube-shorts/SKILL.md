---
name: san-xuat-youtube-shorts
description: Sản xuất, kiểm định và đăng YouTube Shorts 9:16 đa kênh.
---

# Sản Xuất & Đăng YouTube Shorts 9:16 Đa Kênh

Tái chế kho tài sản sạch từ tập video dài thành loạt YouTube Shorts dọc 9:16 (`1080×1920`, `35–58s`) tách bạch 100% cho từng kênh, kèm ảnh bìa (thumbnail) riêng, kiểm định đa phương thức, kiểm chính sách và tải Riêng tư qua GPM. Kỹ năng này bổ trợ cho `goha-brand`, `goha-upload-video` và `dieu-phoi-san-xuat-tap-tu-dong`; không thay thế dây chuyền dựng tập dài 16:9 hay tự bấm Công khai video khi chưa được duyệt.

## When to Use
- Khi người dùng yêu cầu làm loạt YouTube Shorts (`9:16`, `1080×1920`, `35–58s`) từ kho tài sản sạch của một tập phim.
- Khi cần dựng Shorts tách bạch giọng đọc, góc mở đầu, khung cắt và bộ đóng gói cho nhiều kênh rồi tải chế độ Riêng tư (`非公開`).
- Khi cần chạy vòng QC thị giác/âm thanh cho Shorts, sửa phụ đề/khung cắt 9:16 và đẩy lên YouTube Studio qua GPM.

## Procedure
1. Đo chuẩn ngách và chốt cấu trúc tách bạch đa kênh:
   - Tham chiếu số liệu đo thực tế từ các kênh và Shorts cùng ngách, chạy phản biện chéo đa model để chốt cấu trúc kịch bản và hook 2 giây đầu tách bạch 100% giữa các kênh (mỗi kênh dùng giọng đọc, góc kể và tệp đóng gói riêng).
   - Kiểm tra độ dài kịch bản trước khi thu giọng để bám khung thời lượng `35–58s` và không lẫn nội dung giữa các kênh.
2. Thu giọng, dựng video 9:16 và làm thumbnail bắt buộc cho từng Short:
   - Lấy khóa API qua `agents_request_credential` và chạy `python -X utf8 tools/build_short.py --all --eleven-key-file <key-file>` để thu giọng riêng từng kênh và dựng trọn bộ 1080×1920 đạt chuẩn âm lượng (~`-14 LUFS`), `0` đoạn im chết và phát âm chuẩn (xác thực qua ASR).
   - Thiết kế và xuất **thumbnail dọc 9:16 (`1080×1920`) riêng cho từng Short** bằng `python -X utf8 tools/tao_thumbnail_short.py` theo kỷ luật `goha-brand`; tuyệt đối không bỏ qua ảnh bìa chỉ vì là video Shorts.
   - Chạy QC thị giác toàn bộ ảnh bìa Shorts bằng Gemini 4 Argon (lấy khóa Google AI Studio qua `agents_request_credential`), chỉnh lại vị trí chữ (`text_y`) và bố cục trong `tools/tao_thumbnail_short.py` tới khi đạt `PASS` 100%, đồng thời ghép ảnh xem nhanh tổng hợp (như `shorts_thumbnails_preview.jpg`) để duyệt trực quan trước khi bàn giao.
3. Chạy vòng QC đa phương thức và sửa lỗi tận gốc:
   - Chạy `python -X utf8 tools/qc_shorts_argon.py` cho toàn bộ lô, và chạy lại đích danh các mã vừa sửa bằng `python -X utf8 tools/qc_shorts_argon.py <ID_1> <ID_2> ...`.
   - Sửa triệt để các nhóm lỗi đặc thù của Shorts 9:16: loại lớp tiếng nền gây rè cao tần, đưa cảnh hành động rõ lên 2 giây đầu làm hook thị giác, tinh chỉnh tọa độ cắt dọc (`crop_overrides`) cho các cảnh lệch chủ thể, và khóa danh sách cụm từ nguyên tử (từ ghép, số đếm, thuật ngữ cổ) để bộ ngắt dòng phụ đề không tách đôi giữa từ.
   - Lặp kiểm tra tới khi toàn bộ Shorts sạch lỗi phát âm, tạp âm, vùng an toàn phụ đề và bố cục khung hình.
4. Kiểm chính sách và tải Riêng tư chống trùng lặp qua GPM:
   - Chạy `python -X utf8 tools/kiem_chinh_sach_yt.py <postpack-1.md> <postpack-2.md> ...` xác nhận sạch lỗi chính sách trước khi mở trình duyệt.
   - Kiểm tra trạng thái profile qua GPM API (`http://127.0.0.1:14229/api/v3/profiles?per_page=100`) và kiểm tra danh sách nội dung hiện có trên YouTube Studio trước khi chạy `python -X utf8 tools/gpm/dang-short-youtube.py --channel ALL` ở chế độ Riêng tư (`非公開`).
   - Nếu script gặp lỗi hoặc phải sửa giữa chừng, **tuyệt đối không chạy lại `--channel ALL` mù**: phải đối chiếu YouTube Studio trước và dùng cờ chỉ định từng kênh (`python -X utf8 tools/gpm/dang-short-youtube.py --channel <K1|K2>`) để chỉ tải phần chưa có kèm ảnh bìa dọc `1080×1920`, tránh tải trùng 2 lần.
   - Khi thao tác tự động qua Playwright/CDP trên trình duyệt GPM đang mở sẵn, giữ nguyên các cửa sổ/tab xác minh tài khoản của người dùng (không đóng trình duyệt hay đụng vào tab xác minh).
   - Xác nhận đã gắn đủ thumbnail dọc `1080×1920` cho mọi Short (0 bản trùng trên Studio), đồng thời rà soát bảo đảm video dài liên kết trên kênh đã có Playlist series thật (chế độ Công khai) được tạo và gắn trên YouTube Studio mà vẫn giữ nguyên các video/playlist công khai cũ của kênh.
   - Đọc trước rồi cập nhật đủ các tab theo dõi trên Google Sheet (`Tổng quan` và `Theo dõi sau đăng`) qua Composio; kiểm tra `.gitignore`, `git status -u`, rà soát không đẩy tệp media nặng (`> 2MB`) và dùng `Select-String` quét lộ khóa API trong các script mới/vừa sửa trước khi commit và push lên Git.

## Pitfalls
- Bỏ qua bước tạo ảnh bìa (thumbnail) hoặc không QC thị giác ảnh bìa dọc `1080×1920` cho YouTube Shorts: làm thiếu bộ nhận diện trên trang kênh, chữ bị khuất/lệch vùng an toàn Shorts và giảm tỷ lệ nhấp; luôn xuất bằng `tools/tao_thumbnail_short.py`, chấm QC Gemini 4 Argon (chỉnh `text_y` nếu lệch) và gắn đủ cho 100% Short trước khi chốt bàn giao.
- Chạy lại nguyên lệnh `python -X utf8 tools/gpm/dang-short-youtube.py --channel ALL` sau khi chỉnh sửa script hoặc gián đoạn: gây tải trùng lặp video hai lần trên YouTube Studio; luôn kiểm tra danh sách video đã có trên Studio trước mọi lượt chạy lại và dùng cờ đơn kênh `--channel <K1|K2>` để chỉ tải phần còn thiếu.
- Đóng cửa sổ trình duyệt GPM hoặc thao tác nhầm vào tab xác minh tài khoản đang mở sẵn khi chạy Playwright/CDP: làm mất phiên xác minh thủ công của người dùng; chỉ thao tác trên tab YouTube Studio đích và giữ nguyên toàn bộ tab xác minh hiện có.
- Để bộ ngắt dòng tự động tách đôi cụm từ nguyên tử (từ ghép, số đếm, thuật ngữ bản địa) trên phụ đề 9:16: gây đứt nghĩa và mất chuyên nghiệp; luôn khóa cụm từ nguyên tử trong cấu hình phụ đề trước khi xuất lại.
- Dùng cắt giữa mặc định từ khung 16:9 sang 9:16 mà không soi từng cảnh: dễ cắt mất chủ thể hoặc hành động chính ở rìa khung; luôn chạy QC thị giác và điều chỉnh `crop_overrides` cho từng cảnh lệch.
- Giữ lớp âm nền bị rè cao tần hoặc mở đầu 2 giây bằng cảnh tĩnh: làm người xem vuốt bỏ ngay đầu Short; luôn thay bằng cảnh hành động ở 2 giây đầu và gỡ lớp âm nền nhiễu khi QC báo lỗi.
- Chạy `git add -A` và push ngay sau khi dựng/đăng mà không lọc tệp nặng và quét khóa: dễ đẩy nhầm file media `> 2MB` hoặc làm lộ API key trong script mới; luôn kiểm `.gitignore`, rà tệp `> 2MB` và chạy `Select-String` quét khóa trên `tools/` trước khi commit.

## Verification
- Toàn bộ Shorts đạt `PASS` vòng QC cuối (`tools/qc_shorts_argon.py`), toàn bộ thumbnail dọc `1080×1920` đạt `PASS` QC thị giác kèm ảnh ghép xem nhanh, sạch cổng chính sách (`tools/kiem_chinh_sach_yt.py`), mỗi Short có đúng 1 bản Riêng tư duy nhất trên đúng kênh YouTube Studio kèm thumbnail riêng (0 bản trùng), video dài trên kênh đã gắn Playlist thật, Google Sheet đã cập nhật đủ 2 tab theo dõi và bản commit/push Git không chứa tệp media nặng hay khóa bí mật.

---
name: goha-brand
description: Làm Brand và SEO kênh YouTube (giới thiệu kênh, từ khoá kênh, thẻ cố định, playlist, liên kết, banner, trailer, mẫu mô tả, bảng cài đặt kênh) và SEO từng video (tiêu đề, mô tả, hashtag, thẻ, playlist) từ dữ liệu của skill tư duy Top 20, viết thành MỘT file .md cho mỗi kênh, sao chép là dùng, không spam từ khoá. Dùng khi anh Goha nói "Goha Brand", "làm brand kênh", "SEO kênh", "cài đặt kênh", "từ khoá kênh", "thẻ video", "hashtag", "playlist", "giới thiệu kênh", "đồng bộ SEO các kênh", "kiểm toán kênh cũ", "audit kênh", hoặc chuẩn bị đăng một video mới.
---

# Goha Brand

Mục tiêu: bộ thông số kênh và từng video **chuẩn, vừa đủ, có số đo, không spam**. Mỗi con số chọn phải truy được về dữ liệu tư duy Top 20 hoặc vidIQ; chỗ nào là suy luận thì ghi rõ.

## 0. Đầu vào (bắt buộc có trước khi viết)
Lấy từ skill `tu-duy-top-20-ytb` (đọc nó nếu chưa có dữ liệu):
- Model Link và TOP 20 của ngách: danh sách kênh, video thắng (view/ngày), tab `13. Từ khoá & Khuôn tiêu đề`.
- Metadata video thắng (`yt-dlp -j`): tiêu đề, mô tả, `tags`, hashtag, `categories`, số chương.
- Gợi ý tìm kiếm YouTube (`suggestqueries ds=yt`, gl theo thị trường) cho các cụm hạt giống.
- Số vidIQ (lượt tìm/tháng, cạnh tranh, `topMarkets` thị trường bản địa ≥ 85%) nếu có; không gọi vidIQ khi chưa được duyệt credit.
- Danh sách kênh (tên, handle, tagline banner) của dự án.
Thiếu dữ liệu thì tự cào bổ sung (yt-dlp chạy tuần tự), không đoán.

## 0.5. Kiểm toán kênh cũ (khi cân nhắc tái sử dụng kênh có sẵn)
Khi được giao kiểm tra kênh cũ để quyết định giữ nguyên làm tiếp hay làm mới:
- **Cào dữ liệu & lịch sử đăng:** Dùng `yt-dlp` lấy toàn bộ danh mục video, ngày tải lên, chu kỳ đăng dồn và khoảng thời gian ngủ đông (dormancy), tổng lượt xem và người đăng ký.
- **Phát hiện dị thường tương tác (dấu vết buff SMM/bot):** Tính tỷ lệ Like/View từng video (nếu vọt bất thường > 5–10% nhưng rất ít bình luận) và kiểm tra mẫu bình luận. Nếu bình luận chủ yếu từ tài khoản ngoại quốc lặp nguyên văn các câu cảm thán rập khuôn bằng ngôn ngữ đích, kết luận kênh dính tương tác ảo làm hỏng tệp khán giả thuật toán.
- **Rà soát nguy cơ YPP & cửa sổ 365 ngày:** Xác định mốc giờ xem cũ hết hạn theo cửa sổ 365 ngày lăn. Kiểm tra dạng video cũ: nếu là tranh động AI lặp lại + nhạc không lời dẫn (`en [music]`), kênh có nguy cơ cao bị từ chối duyệt kiếm tiền YPP do vi phạm `Inauthentic / Repetitious Content`.
- **Đo mức đứt gãy Brand & SEO:** Đối chiếu tên kênh vs handle vs mô tả vs thẻ từ khóa; phát hiện từ khóa sai ngôn ngữ đích hoặc chữ sót mẫu nháp (`[LINK]`, template chưa điền).
- **Quyết định dứt khoát:** Nếu kênh dính tương tác ảo, đứt gãy nhận diện và rủi ro YPP cao, **tuyệt đối không làm tiếp trên vỏ cũ**. Lập kênh mới tinh (handle trống 100%), chỉ giữ kênh cũ làm vệ tinh kéo khán giả thật (đăng bài Community, gắn End Screen trên các video top có lượt xem tự nhiên trỏ sang EP001 của kênh mới).
- **Chiến lược test song song 2 kênh (khi chưa BKT):** Sửa lại kênh cũ cho phù hợp và dọn sạch bình luận của bot/tương tác ảo; lập kênh thương hiệu mới song song. Tuyệt đối **không chuyển video cũ sang riêng tư, phải để nguyên** (chỉ xử lý video cũ sau khi video mới đã lên và có số đo). Video sản xuất ra đăng cả 2 kênh để test: **ưu tiên đăng trên kênh mới trước, kênh cũ đăng sau đúng 1 ngày**; làm khác nhau nhẹ về Hook mở đầu, nhịp dựng và bộ đóng gói (tiêu đề, thumbnail) để đo lường 2 góc tiếp cận thuật toán mà không sợ trùng lặp khi chưa BKT; ẩn hoặc xóa video trên kênh kém hơn trước khi nộp BKT (YPP).

## 1. Cấu trúc thư mục
`Kenh/NN-<slug-kenh>/` cho mỗi kênh, gồm:
- `01-Brand/` avatar, banner, mã vẽ, và file cấu hình `thuong-hieu.json` (tên, chữ phụ/furigana, handle, khẩu hiệu, màu sắc, font chữ OFL).
- `02-SEO-kenh/SEO-<slug>.md` — **một file duy nhất** chứa toàn bộ SEO kênh và SEO của từng tập (mỗi tập một phần mới ở cuối).
- `03-Tap/EPxxx-<slug-tap>/Final/` chỉ video cuối và ảnh bìa.
Nhiều kênh cùng ngách: mọi thứ giống nhau, **chỉ thay tên kênh, handle, tagline banner** (tên kênh xuất hiện ở tên, handle, giới thiệu, cuối từ khoá kênh, cuối thẻ cố định, cuối hashtag). Khi xuất nhận diện (`thuong_hieu.py`), tách file cấu hình nhận diện riêng của kênh (như `nhan-dien-kenh.js`) đặt trong `01-Brand/`, cách ly 100%, không dùng chung hay ghi đè lên file cấu hình của kênh khác trong cùng dự án.

## 2. Luật định dạng (anh đã chốt — không được sai)
- Mỗi mục để trong khung code riêng để bấm sao chép. Không giải thích lan man trong file; lý do và số đo để ở báo cáo `plans/`.
- **Tên kênh & Handle:** Tên dễ nhớ, tính duy nhất cao, có phiên âm chữ phụ (furigana) nếu là tiếng nước ngoài; handle kiểm tra trực tiếp trên YouTube đảm bảo trống 100%.
- **Bảng màu nhận diện:** Kiểm tra độ tương phản và góc lệch màu (hue angle) qua script kiểm tra màu để đảm bảo tách biệt nhận diện thị giác với đối thủ.
- **Ảnh gốc Avatar & Banner:** Khi tạo bằng AI để làm phôi cho script vẽ nhận diện, ảnh gốc phải **hoàn toàn không có chữ** và tuân thủ đúng phong cách/văn hóa của thị trường bản địa (tránh lai tạp phong cách vùng khác), để script chèn chữ và định vị chuẩn không bị rối mắt.
- **Từ khoá kênh:** đúng **10** cụm, một dòng, cách nhau bằng `, `; **tên kênh viết thường đặt cuối**. Không cụm trùng nghĩa (số ít/số nhiều), không cụm riêng của một tập, không cụm bị âm thanh ngủ/bài hát/game chiếm kết quả, không tên kênh đối thủ. Lọc bỏ các từ khóa bị nhiễm traffic ngoài thị trường mục tiêu.
- **Thẻ video cố định:** đúng **10** thẻ dùng cho mọi video, chủ đề chung của kênh (không chứa loại thảm hoạ riêng nếu kênh phủ nhiều loại), **tên kênh đặt cuối**.
- **Thẻ video mỗi tập:** **8 thẻ riêng đúng chủ đề tập** đặt trước + 10 thẻ cố định = **18 thẻ**, dưới 500 ký tự (YouTube tính thêm 2 ký tự cho thẻ có dấu cách). Thẻ riêng lấy từ gợi ý tìm kiếm đứng đầu của đề, không lặp ý, không thẻ sai nội dung (vd "footage" khi phim là hoạt hình).
- **Hashtag:** chữ thường, cách nhau bằng **dấu cách** (không dấu phẩy), 5 hashtag chủ đề + **#tênkênhviếtliền ở cuối**. Đặt ở dòng cuối mô tả. Đo 13/11/2026: 31/31 video lốc đối thủ ngăn bằng dấu cách; 8/8 video hashtag nhiều view nhất viết chữ thường.
- **Giới thiệu kênh:** ≤ **1000 ký tự** (đếm cả xuống dòng), câu đầu chứa từ khoá chính, kết bằng dòng hashtag `#tukhoachinh #tenkenh`. Tuyệt đối không để sót chữ placeholder (`[LINK]`, template chưa điền) hay từ khoá sai ngôn ngữ mục tiêu.
- **Danh mục:** chọn theo danh mục số đông kênh Model Link/đối thủ cùng dạng (bắt buộc cào và đếm `categories` của các video Top/triệu view bằng `yt-dlp`), không suy đoán theo cảm tính.

## 3. Tiêu đề và mô tả video
- Tiêu đề mở bằng **cụm gợi ý tìm kiếm nguyên văn** (vd "Joplin Tornado 2011"), sau dấu hai chấm là phần móc; công thức phần móc **không lặp** giữa các tập; ≤ 48 ký tự nếu được.
- Chỉ dùng so sánh nhất (Worst, Ever Recorded, in US History…) khi có nguồn chính thức và phim nói đúng câu đó.
- Cấm trên tiêu đề, ảnh bìa: "dead", "killed", "collapse", tận thế, hạn chót bịa; không tên nạn nhân.
- Mô tả: câu đầu mở bằng cụm từ khoá chính + ngày + nơi + quy mô; đoạn góc kể riêng của tập; dòng ghi nhân vật hư cấu (nếu có); **chương lấy mốc từ dòng thời gian của bản render cuối**, không lấy từ bản nháp; nguồn chính thức; một câu an toàn; câu mời người xem kể chuyện; dòng hashtag; khai báo rõ hình ảnh hoặc giọng đọc AI khớp chính xác cơ chế và mốc hiển thị nhãn AI trên màn hình của bản Master/SSOT (nếu áp dụng). Không để sót chữ nháp hay link chờ dạng `[LINK]`.
- Ảnh bìa: bố cục theo số đo ảnh thắng (ghép lưới ảnh bìa có nhãn view/ngày rồi xem), ≤ 4 chữ to (với kênh tiếng Nhật/tượng hình: ≤ 14 ký tự phân bố tối đa 2 dòng), vẽ từ hình của chính phim, không chép tạo hình đối thủ; chữ ảnh bìa không lặp giữa các tập. Cả video dài lẫn YouTube Shorts đều bắt buộc làm ảnh bìa (thumbnail) riêng đạt chuẩn, không bỏ qua thumbnail cho Shorts.

## 4. Playlist
- Chỉ tạo playlist khi kênh đã có **≥ 1 video thuộc loại đó**. Không tạo playlist rỗng, không tạo playlist trùng tab Videos.
- Đặt tên theo cụm tìm kiếm có số đo (vd "Tornado Documentaries").
- **Mỗi tập phải ghi mục "Thêm vào playlist"** với đúng 1 playlist cụ thể.
- Ngay khi tải video dài lên kênh, bắt buộc tạo Playlist thật trên YouTube Studio và gắn video vào đúng playlist đã chốt (không chỉ ghi trên file SEO rồi bỏ sót trên kênh).

## 5. Bảng cài đặt kênh (ghi đủ trong file)
Name, Handle, Description, Keywords, Links (tối đa 4, nguồn chính thức), Contact email, Picture, Banner, Watermark, Trailer, Featured video, Home sections, Country of residence (bắt buộc đặt theo quốc gia thị trường mục tiêu, ví dụ Nhật Bản khi làm kênh tiếng Nhật; tuyệt đối không đặt theo IP/vị trí người tạo như Việt Nam), Audience (not made for kids nếu nội dung người lớn), Upload defaults (Visibility Private, Category theo số đông đối thủ, ngôn ngữ video và tiêu đề/mô tả theo ngôn ngữ thị trường, Comments, Altered content theo luật YouTube, Embedding, Notify), Third-party training, W-8BEN khi vào YPP.

## 6. Kiểm trước khi báo xong
1. Đếm bằng máy: từ khoá kênh = 10, thẻ cố định = 10, thẻ tập = 18 và < 500 ký tự, giới thiệu ≤ 1000 ký tự, hashtag chữ thường cách bằng dấu cách và tên kênh ở cuối.
2. Quét chính sách và đối chiếu nhất quán: `python -I <THU_MUC_CONG_CU_BO_TRO>/tools/loc-chinh-sach-yt/quet.py <file.md> --vi-tri metadata` → 0 đỏ. Với kênh thị trường nước ngoài: quét chéo đảm bảo 0 CHẶN / 0 CẢNH BÁO, 0 đỏ / 0 vàng, 100% không sót chữ tiếng Việt có dấu trong nội dung công khai, không sót placeholder (`[LINK]`), và đồng nhất chính xác thuật ngữ/chữ viết bản địa giữa mô tả, phụ đề, thẻ sử liệu và mục nguồn.
3. Kỷ luật tuyệt đối theo số liệu thống kê (không làm theo cảm tính): mọi lựa chọn tiêu đề, ảnh bìa, mô tả và thẻ đều phải có dẫn chứng `[ĐO]` từ Model Link / Top 20 / vidIQ trong báo cáo `plans/<ngày>-seo-<tập>/bao-cao-chot.md` (hoặc báo cáo kiểm toán kênh cũ); có một model khác (Agy/Gemini) phản biện "có khớp số liệu không", nhận/bác từng ý có lý do bằng số và báo rõ mọi lỗi `P1` của bộ đóng gói cần sửa trước khi chuyển Công khai.
4. Cập nhật liên tục tệp Google Sheet theo dõi dự án ngay khi chốt bộ SEO/đóng gói hoặc đổi trạng thái tập/kênh.
5. Báo anh ngắn: đã làm gì, file ở đâu, số đếm, còn gì treo. Không đề xuất nhiều phương án: chốt một kết quả tốt nhất.

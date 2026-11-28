---
name: phan-bien-doc-lap
description: Phản biện độc lập bằng bầy đàn ngữ cảnh trắng (Swarm) và mô hình AI cờ đầu (ưu tiên Gemini 4 NEON Extra High phối hợp đa họ).
---

# Phản Biện Độc Lập (v2 — Swarm + Gemini 4 NEON Extra High)

Tổ chức phản biện độc lập cho các sản phẩm trung gian trong quy trình sản xuất bằng mô hình AI cao cấp nhất, kết hợp kiến trúc **Voi – Cá Vàng (Elephant–Goldfish Swarm)** trong skill `swarm-phan-bien-egm` và soi lệch chéo trong `kiem-lech-tai-lieu`. Kỹ năng này không tự ý sửa đổi mã nguồn khi chưa đối chiếu với số đo thực tế và kịch bản gốc.

## When to Use
- Khi kết thúc một bước sản xuất (B1 Đề tài & Kịch bản, B4 Storyboard, B5 Chuyển động, B6 Âm thanh, B7 Master −14 LUFS) cần kiểm tra chéo độc lập trước khi duyệt hoặc chuyển bước.
- Khi thực hiện cổng B8 (QC độc lập bản cuối + Thumbnail & Postpack) trước khi duyệt phát hành hoặc đăng video.
- Khi hoàn thiện kịch bản, Hook hoặc phân tích đối thủ cần phản biện độc lập để kiểm tra cấu trúc, chỉ số nhịp câu, số liệu chính thức và loại trừ văn phong AI trước khi thu âm.
- Khi chuẩn bị chốt phương án nghiên cứu hoặc trước khi mở bước sản xuất mới cần gọi mô hình suy luận sâu (`Gemini 4 NEON Extra High` phối hợp đa họ) để rà soát toàn diện điểm mù chiến lược, thỏa hiệp giả (TRIZ), rủi ro chắp vá cấu trúc và độ vênh tài liệu.
- Khi người dùng nói "phản biện độc lập", "chạy phản biện", "chạy swarm phản biện", "review độc lập", "đánh giá chất lượng".

## Procedure
1. Chuẩn bị bằng chứng trực quan và số liệu đo kiểm (gói `GoldfishContext` sạch, không chép lịch sử chat biện minh cũ):
   - Với kịch bản, lời dẫn và nghiên cứu đối thủ (`B1`): Tổng hợp bản thảo kịch bản kèm `02-bang-du-kien.md`, Cổng Soát Điểm Mù 4 câu, bảng số đo định lượng (biến thiên độ dài câu CV, tỷ lệ câu hỏi giữ nhịp, tỷ lệ câu ngắn, mật độ số liệu có nguồn NWS/NOAA/FEMA/USGS) đặt cạnh số liệu đối chứng của nhóm Top 20 & Model Link; lọc bỏ văn phong AI trước khi gửi phản biện.
   - Với LUT màu và phong cách hình ảnh theo bối cảnh: Không áp đặt công thức phim điện ảnh hiện đại; chuẩn bị bảng đối chứng toàn khung + crop 1:1 không nhãn + mô phỏng điện thoại giảm sáng kèm số đo màu sắc khách quan.
   - Với hình ảnh/chuyển động (`B4`, `B5`): Cắt khung hình theo mốc giây và xuất ảnh đại diện qua script (`stills.mjs`, `board.py`). Tách riêng bước trích xuất ảnh lưới/ảnh crop và bước gọi API phản biện thành hai tác vụ độc lập để tránh timeout. Khi soi chi tiết pixel nghi vấn, cung cấp ảnh crop gốc không đè chữ/nhãn lên vùng cần chấm. Kèm bảng số đo tự động (`kiem-do-hoa.py`, `do-nhip-phim.py`, tỷ lệ thẻ/bản đồ đoạn cú đánh ≤ 35%).
   - Với âm thanh và hậu kỳ master (`B6`, `B7`): Tổng hợp bảng số đo kỹ thuật gồm mức âm lượng LUFS tổng và từng luồng (`voice`, `sfx`, `music`), đỉnh thật (True Peak ≤ −1,0 dBTP), biên độ động LRA, độ hạ nền ducking (dB), bảng `mixcheck` tại các mốc cao trào, tỷ lệ khớp STT lời đọc (Whisper ≥ 98%), đo WAV tại phân đoạn nhạy cảm (0 khoảng hụt dead-air), phổ FFT kiểm tần số cấm (EAS/NOAA 853/960/1050 Hz), độ nén cực đại của bộ hạn biên sau bù trễ lookahead, mô phỏng chuyển mã YouTube Opus 128k (không vượt 0 dBFS) cùng biên bản giám khảo nghe thử độc lập.
   - Với cổng QC tổng thể bản cuối và Thumbnail/Postpack (`B8`): So sánh trực quan video bản cuối đặt cạnh Model Link ở cùng mốc % thời lượng; đo thông số kỹ thuật đầy đủ; chạy STT độc lập trên bản trộn cuối (`faster-whisper large-v3` với `condition_on_previous_text=False`, khớp ≥ 97%); kiểm Thumbnail ở 1280×720 và 320×180; đối chiếu Postpack & SEO quét `quet.py` đạt `0 đỏ`.
2. Chọn mô hình phản biện & triển khai Đàn Cá Vàng (Swarm):
   - **Lõi suy luận sâu ưu tiên:** luôn tận dụng **`Gemini 4 NEON` mức suy luận `Extra High`** cho khâu điều phối **Voi**, phản biện chiến lược `B1`, ống kính phá mâu thuẫn **TRIZ** và tổng hợp phân xử **`Resolve`**.
   - **Phản biện đa họ ngữ cảnh trắng (Cross-Model Goldfish Swarm):** với các cổng chiến lược (`B1`, `B4`, `B8`), chạy song song Đàn Cá Vàng (theo skill `swarm-phan-bien-egm`) kết hợp **`Gemini 4 NEON (Extra High)`** với các mô hình cờ đầu khác họ (**Claude Opus 5.5 / Codex**) ở ngữ cảnh sạch hoàn toàn; dùng **Gemini 4 Argon** làm giám khảo âm thanh chính và soi ảnh nhanh. Tuyệt đối không dùng mô hình đời cũ hay bản rút gọn cho cổng chiến lược.
   - Bắt buộc chạy kèm `kiem-lech-tai-lieu` để bắt sạch lỗi vênh giữa bảng dữ kiện, kịch bản, `episode.json` và tài liệu.
3. Gọi mô hình qua giao diện dòng lệnh hoặc script:
   - Truyền prompt phản biện (kèm luật cấm khen nịnh, cấm xin lỗi suông, nêu điểm yếu trước) cùng đường dẫn dữ liệu vào CLI/API của mô hình; gọi API an toàn qua **Goha Key Vault (`gk run -- ...`)** (hoặc `.env` dự phòng).
   - Cấu hình hạn mức sinh (`max_tokens`) đủ lớn (tối thiểu 8.000–16.000 tokens khi phản biện toàn diện hoặc gói `B8`); khi bật suy luận mở rộng (`Extra High` / extended thinking), dự trù hạn mức suy luận riêng để không cắt cụt phần kết luận.
   - Yêu cầu chấm theo 3 mức rõ ràng (`🔴 Blocker`, `🟡 Major`, `🟢 Nit`) kèm kết luận (`ĐẠT`, `ĐẠT CÓ ĐIỀU KIỆN`, `KHÔNG ĐẠT`) và mã cảnh/mốc giây vi phạm. Reviewer bị timeout/lỗi phải ghi **`not run`**, không bao giờ tính là 0 lỗi.
4. Phân xử có bằng chứng (`Resolve`) trước khi sửa:
   - Soát từng phát hiện với mã nguồn, kịch bản gốc và `02-bang-du-kien.md`, gán rõ 1 trong 4 nhãn: `PROPOSE FIX` (sửa ngay) · `CONTEST` (phản đối kèm bằng chứng kiểm chứng được) · `ESCALATE` (đẩy chủ kênh quyết) · `DECLINE` (chỉ cho `Nit`).
5. Áp bản vá, chống lặp vòng quanh (`Churn Guard`) & nghiệm thu kỹ thuật:
   - Nhóm lỗi kỹ thuật/lệch số liệu/vênh văn bản đã rõ ràng thì vá sạch đồng bộ ngay; nhóm quyết định rẽ nhánh chiến lược (`ESCALATE`) tóm tắt ngắn gọn kèm số đo để chủ kênh chốt nhanh.
   - Áp dụng điều kiện hội tụ từ `swarm-phan-bien-egm`: chốt đóng khi đạt vòng sạch (`0 Blocker/Major` mở, `0 not run`, khuyến nghị 2 vòng sạch liên tiếp cho cổng lớn), trần tối đa 5 vòng, và tự ngắt nếu phát hiện **Churn** (sửa lỗi mới lại phá ngược lỗi cũ).
   - Chạy lại toàn bộ kiểm tra kỹ thuật tự động xác nhận sạch lỗi (`npx tsc --noEmit`, `kiem-tap.py`, `reelcrew check --lufs -14`, `sfx.py --dry`, `mixcheck.py`, `STT ≥ 97%`, `quet.py` `0 đỏ`, và `kiem-lech-tai-lieu` báo không sai lệch).

## Pitfalls
- Để phiên vừa tạo sản phẩm tự chấm bài hoặc nhét lịch sử chat biện minh vào phiên phản biện: gây hiệu ứng tự ru ngủ; luôn tách ngữ cảnh trắng theo `swarm-phan-bien-egm`.
- Tính reviewer bị timeout/lỗi là "0 lỗi": dễ lọt lỗi chặn sang bước tốn credit; phải đánh dấu `not run` và chạy lại.
- Đặt hạn mức `max_tokens` quá thấp (< 16.000 tokens cho gói B8) hoặc để thinking chiếm hết ngân sách sinh: làm cắt cụt kết luận và bảng chấm điểm.
- Phản biện khâu chiến lược bằng 1 họ mô hình duy nhất hoặc mô hình rút gọn: dễ có điểm mù; luôn tận dụng `Gemini 4 NEON (Extra High)` kết hợp đa họ (Claude Opus 5.5 / Codex / Argon).
- Sửa qua sửa lại cùng một vùng lỗi (Churn) qua 4–5 vòng không hội tụ: phải chấm theo bảng đích đo sẵn từ `B4` và dừng báo chủ kênh ngay khi thấy Churn.
- Đo STT bản trộn cuối bằng Whisper mà để `condition_on_previous_text=True`: dễ lặp từ ranh giới đoạn gây tụt khớp ảo; luôn đặt `condition_on_previous_text=False`.
- Gộp bước cắt khung hình và bước gọi API phản biện trong cùng 1 lệnh dài: dễ timeout; luôn tách 2 bước độc lập.
- Đè nhãn chữ lên ảnh crop soi chi tiết hoặc phản biện âm thanh không kèm số đo kỹ thuật (LUFS, ducking, FFT tần số cấm EAS, lookahead `alimiter`, mô phỏng Opus 128k).

## Verification
- Đàn phản biện Swarm (với lõi `Gemini 4 NEON Extra High` và đa họ) hoàn thành trọn vẹn (`0` reviewer `not run`), toàn bộ mục `Blocker / Major` đã được phân xử và vá đồng bộ (0 lỗi Churn), `kiem-lech-tai-lieu` báo không sai lệch, và mọi lệnh kiểm kỹ thuật tự động của chặng tương ứng đều xanh 100%.

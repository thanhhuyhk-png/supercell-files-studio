---
name: kiem-toan-quy-trinh-san-xuat
description: Kiểm toán và nâng cấp dây chuyền đa phase bằng số đo thực.
---

# Kiểm Toán & Nâng Cấp Dây Chuyền Sản Xuất Đa Phase

Đánh giá toàn diện một dây chuyền sản xuất nhiều giai đoạn (từ tiền kỳ, kịch bản, âm thanh, hình ảnh đến hậu kỳ và đăng tải) bằng cách đối chiếu trực tiếp tài liệu quy trình, mã nguồn công cụ kiểm máy và hiện vật thực tế trên đĩa để lập báo cáo kiểm toán theo mức ưu tiên; sau khi người dùng duyệt mới triển khai nâng cấp theo từng đợt có phản biện đa model và commit cuốn chiếu. Kỹ năng này bổ trợ cho `ban-giao-kiem-toan-phien-moi`, `quy-trinh-day-chuyen-phase` và `phan-bien-doc-lap`; tuyệt đối không sửa mã nguồn, tài liệu quy trình hay chạy lô sản xuất trong Giai đoạn 1.

## When to Use
- Khi người dùng yêu cầu mở phiên kiểm toán sâu, phản biện toàn diện hoặc rà soát lỗ hổng toàn bộ dây chuyền sản xuất nhiều phase.
- Khi cần kiểm chứng độ tin cậy của báo cáo tiến độ, cổng QC tự động và tính khớp nối dữ liệu giữa các phase trước khi nhân bản sang nhiều tập hoặc dự án mới.
- Khi thực hiện Giai đoạn 1 (chỉ đo và lập báo cáo, dừng chờ duyệt) từ hồ sơ bàn giao kiểm toán trong lúc ứng dụng hoặc repo liên quan đang được phiên khác nâng cấp.
- Khi người dùng duyệt chuyển sang Giai đoạn 2 để nâng cấp dây chuyền, yêu cầu tranh luận đa model, phản biện loại bỏ điểm mù và commit từng phần đã đạt.

## Procedure
1. Khóa phạm vi cô lập và khảo sát cấu trúc dự án:
   - Xác định rõ thư mục dự án được phép đọc và danh sách repo/ứng dụng của phiên song song cần cô lập tuyệt đối (không sửa mã, không khởi chạy lô tác vụ nền).
   - Dùng công cụ đọc tệp và lệnh liệt kê thư mục để rà soát hồ sơ quy tắc gốc (`CLAUDE.md`), toàn bộ tài liệu từng phase, sổ tay chuẩn kỹ thuật, mã nguồn cổng kiểm trong `tools/` và sản phẩm thực chiến của tập mẫu.
2. Đối chiếu tiến độ báo cáo với hiện vật thực trên đĩa:
   - Chạy script Python chỉ đọc (`python -X utf8 -c ...`, kèm `sys.stdout.reconfigure(encoding="utf-8")` khi cần in tiếng Việt/Nhật) kiểm tra chéo báo cáo tiến độ/QC dạng JSON và Markdown với tệp đầu ra thật trên đĩa (`pathlib`, `json`).
   - Soi bắt buộc ba dạng đếm ảo: bản ghi cộng vào tổng hoàn thành nhưng thiếu tệp đầu ra trên đĩa (bản ghi ma), sản phẩm từ engine/công cụ tạm bị gộp chung với luồng chuẩn, và bản ghi `PASS` theo bộ tiêu chí cũ vẫn lọt bộ đếm sau khi đã nâng cấp số cổng kiểm.
3. Kiểm toán khớp nối hợp đồng dữ liệu xuyên phase:
   - Dùng script Python chỉ đọc đo trực tiếp thời lượng âm thanh gốc (module `wave`) và đối chiếu với tổng thời lượng, mốc đầu-cuối từng shot trong manifest storyboard để phát hiện khe trống timeline.
   - Đối chiếu trực tiếp định dạng đầu ra trong mã nguồn phase trước với ràng buộc đầu vào của phase sau (như số dòng, độ dài ký tự, dấu câu phụ đề SRT so với chuẩn hardsub hậu kỳ).
4. Truy vết lỗi chất lượng đầu ra ngược về nguyên nhân gốc ở phase trước:
   - Với từng mẫu trượt QC hoặc tụt điểm ở khâu cuối, lần ngược từ kết quả kiểm định về đúng dòng mã và manifest sinh dữ liệu đầu vào (độ phân giải keyframe, quy tắc chọn ảnh tham chiếu theo loại cảnh, điều kiện lọc cổng QC) để chỉ ra nguyên nhân gốc thay vì chỉ nhận xét triệu chứng.
5. Viết báo cáo tách bạch `[ĐO]` / `[SUY LUẬN]` và khóa cổng Giai đoạn 1:
   - Lưu báo cáo đầy đủ vào thư mục `plans/` của dự án, xếp hạng phát hiện theo mức độ (`P0`, `P1`, ...); mọi kết luận `[ĐO]` phải kèm đường dẫn tệp, số dòng mã hoặc giá trị đo trực tiếp, tách biệt hoàn toàn với `[SUY LUẬN]`.
   - Chạy `git status --short` trong thư mục dự án để xác nhận chỉ có tệp báo cáo mới được tạo, không có thay đổi ngoài ý muốn trên mã nguồn hay tài liệu hiện có.
   - Trả lời ngắn gọn kèm liên kết tới báo cáo, nêu thẳng danh sách lỗi `P0` nghiêm trọng nhất rồi dừng chờ người dùng duyệt trước khi sửa.

## Giai Đoạn 2: Nâng Cấp Sau Duyệt (Đa Model & Commit Theo Đợt)
Chỉ chạy phần này sau khi người dùng đã duyệt kết quả Giai đoạn 1:
1. Tranh luận thiết kế đa model để loại bỏ điểm mù trước khi sửa rộng:
   - Kiểm tra các CLI model có sẵn trên máy (`Get-Command claude, codex, gemini -ErrorAction SilentlyContinue`), gọi tối thiểu 2 model độc lập phản biện thiết kế và phương án sửa, lưu biên bản vào `plans/reviews/`.
   - Khi hứng output của CLI model trên Windows PowerShell để lưu báo cáo tiếng Việt/Nhật, khóa UTF-8 (`[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)` và `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)`) hoặc ghi tệp qua `python -X utf8` để tránh lỗi mojibake.
2. Triển khai cuốn chiếu theo đợt và commit ngay phần đã ổn:
   - Chia khối nâng cấp thành các đợt gọn theo cụm phase/mô-đun; xong đợt nào chạy kiểm chứng đợt đó rồi `git add` và `git commit` ngay đợt ấy thay vì giữ một diff lớn chưa commit tới cuối.
   - Chạy đủ kiểm chứng theo loại mã trước mỗi commit đợt: `python -m py_compile` cho script Python, `npx.cmd tsc --noEmit` nếu có mã TypeScript/Remotion, `--dry-run` / `--dry-report` cho các cổng kiểm, và dựng thử một đoạn preview (`--range ... --preview`) để đo thông số đầu ra thực.
3. Phản biện mã nguồn đối kháng độc lập trước khi chốt:
   - Sau khi viết xong mã nâng cấp, chạy tối thiểu 2 vòng rà soát mã nguồn độc lập bằng các model khác nhau (như `codex` và `claude`), lưu báo cáo riêng vào `plans/reviews/code-review-*.md`.
   - Vá sạch mọi lỗi `P0`/`P1` được bắt ra, kiểm đặc biệt các điểm mù hay lọt khi test thường:
     - **Fail-closed sổ trạng thái & chống gửi trùng đốt credit:** dừng cứng khi tệp journal/state JSON hỏng; giữ khóa trạng thái đang gửi hoặc chưa rõ phản hồi (`SUBMITTING`/`UNKNOWN_ACK`) và chỉ xóa `job_id` khỏi sổ sau khi tải + chuẩn hóa + QC + ghi báo cáo xong hẳn; dùng sổ đếm bền vững (như `attempts.json`) cùng khóa tệp trên Windows để giữ thật giới hạn `--max-attempts`.
     - **Khóa đường dẫn & toàn vẹn hiện vật:** chặn tham số thoát thư mục (như `--ep .`) chỉ cho phép thư mục con trực tiếp hợp lệ; bắt buộc có băm SHA-256 không rỗng khớp đĩa cho toàn bộ hiện vật ở mọi engine (cả video AI lẫn đồ họa/render phụ) và băm spec/manifest để tự chạy lại khi thay đổi.
     - **Chặn giá trị rỗng khi nạp bí mật:** đảm bảo hàm đọc biến môi trường/khóa bí mật không khớp nhầm chuỗi rỗng.
4. Dọn tệp tạm, kiểm chứng lại toàn tuyến và đẩy Git:
   - Xóa tệp log tạm (`plans/reviews/*.log`) nhưng giữ báo cáo `.md`, rà soát `.gitignore`, chạy lại kiểm thử toàn tuyến sau đợt vá cuối, xác nhận `git status --short` sạch rồi commit đợt chốt và `git push`.

## Pitfalls
- Tin vào số liệu tổng hợp trong báo cáo tiến độ hoặc hồ sơ bàn giao mà không đối chiếu tệp thật trên đĩa: dễ bỏ lọt bản ghi ma, lẫn engine hoặc bản `PASS` theo phiên bản QC cũ; luôn dùng script chỉ đọc kiểm chéo tệp tồn tại, trường `engine` và điểm/phiên bản tiêu chí QC hiện hành.
- Chỉ đọc tài liệu quy trình mà bỏ qua mã nguồn thực thi trong `tools/`: tài liệu thường phản ánh chuẩn thiết kế trong khi script chạy thực tế có thể lệch định dạng hoặc thiếu điều kiện kiểm; luôn đối chiếu chéo điều kiện cổng kiểm trong mã nguồn với tài liệu chuẩn.
- Tiện tay sửa lỗi ngay khi đang kiểm toán Giai đoạn 1: phá vỡ cổng duyệt hai giai đoạn và dễ xung đột với phiên song song; chỉ ghi tệp báo cáo trong `plans/` và xác minh bằng `git status --short` trước khi bàn giao.
- Trộn lẫn số đo thực tế với suy luận trong báo cáo: làm mờ căn cứ khi chọn thứ tự sửa lỗi; luôn gắn nhãn rõ `[ĐO]` (kèm đường dẫn tệp, dòng mã, con số thực) và `[SUY LUẬN]` cho từng mục.
- Chạy script Python in tiếng Việt/Nhật trên Windows mà không bật UTF-8: dễ gặp lỗi mã hóa làm gián đoạn quá trình đo đạc; luôn chạy `python -X utf8` và đặt `sys.stdout.reconfigure(encoding="utf-8")`.
- Dồn toàn bộ nâng cấp nhiều phase tới tận cuối mới commit: dễ mất tiến độ nếu phiên bị khởi động lại và khó cô lập lỗi hồi quy; luôn kiểm chứng và commit ngay theo từng đợt đã đạt.
- Bỏ qua vòng phản biện mã nguồn đối kháng đa model chỉ vì chạy thử bình thường đã qua: dễ lọt lỗi biên kín (journal hỏng tự reset, gửi trùng job đốt credit, thoát đường dẫn `--ep .`, thiếu kiểm băm SHA-256 ở engine phụ); luôn cho ít nhất 2 model độc lập (như Codex và Claude) soi code trước khi chốt.
- Chuyển hướng stdout của CLI model (`claude`, `codex`) ra tệp trên Windows PowerShell mà không khóa UTF-8: tạo mojibake (UTF-8 bị giải mã nhầm sang cp437/cp1252) làm hỏng báo cáo tiếng Việt/Nhật; luôn khóa `OutputEncoding` UTF-8 không BOM hoặc ghi tệp bằng Python UTF-8 và đọc kiểm lại.
- Quên dọn tệp `.log` tạm trong `plans/reviews/` hoặc chưa cập nhật `.gitignore` trước khi `git add -A`: đẩy tệp rác hoặc dữ liệu nặng lên kho mã nguồn; luôn xóa `plans/reviews/*.log` và soát `git status --short` trước khi commit.

## Verification
- Giai đoạn 1: Tệp báo cáo kiểm toán đã lưu trong `plans/` với mọi phát hiện `P0` đều có dẫn chứng `[ĐO]` kèm đường dẫn tệp và số đo trực tiếp trên đĩa, và `git status --short` xác nhận không sửa đổi bất kỳ tệp mã nguồn hay tài liệu quy trình hiện có nào.
- Giai đoạn 2 (sau khi duyệt nâng cấp): Các biên bản tranh luận và rà soát mã nguồn đa model đã lưu sạch mã hóa (không sót `.log` tạm) trong `plans/reviews/`, toàn bộ lỗi `P0`/`P1` đã vá và qua kiểm chứng thật (`py_compile`, `tsc --noEmit`, `--dry-run`, preview render), và từng đợt đạt chuẩn đã được commit sạch trên Git.

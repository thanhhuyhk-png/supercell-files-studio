---
name: swarm-phan-bien-egm
description: Phản biện bầy đàn độc lập theo mô hình Voi–Cá Vàng (Elephant–Goldfish Swarm) kết hợp tư duy phá mâu thuẫn TRIZ, phân xử có bằng chứng Resolve và tối ưu sức mạnh suy luận Gemini 4 NEON (Extra High).
---

# Phản Biện Bầy Đàn Độc Lập (Elephant–Goldfish Swarm + TRIZ)

Tổ chức thẩm định độc lập bằng **bầy đàn subagent ngữ cảnh trắng (Goldfish Swarm)** do mô hình chủ lực **Voi (Elephant)** điều phối, chưng cất tinh hoa từ kiến trúc mở `google/elephant-goldfish-model` (Apache 2.0) và điều chỉnh riêng cho dây chuyền sản xuất phim tài liệu hoạt họa YouTube (`B0 → B8`).

## Nguyên Lý Cốt Lõi
1. **Tách bạch Voi – Cá Vàng (`Elephant–Goldfish Isolation`)**:
   - **Voi (`Elephant`)**: Phiên làm việc chính đang nắm toàn bộ lịch sử, mục tiêu kênh, tài liệu nghiên cứu và mạch sáng tạo. Voi soạn bản thảo và tổng hợp sửa lỗi, **không tự chấm bài của mình**.
   - **Đàn Cá Vàng (`Goldfish Swarm`)**: Các subagent **chỉ đọc (strict read-only)**, khởi tạo ở **ngữ cảnh trắng tinh (zero conversation history)**. Cá Vàng chỉ nhận đúng **bản thảo cần chấm + tệp nguồn dữ kiện hợp lệ**, tuyệt đối không nhận đoạn chat giải thích hay biện minh trước đó.
2. **Tận dụng tối đa `Gemini 4 NEON` mức suy luận `Extra High`**:
   - **Lõi điều phối & phản biện chiến lược sâu (`B1`, TRIZ, `Resolve`)**: dùng **`Gemini 4 NEON` mức suy luận `Extra High`** làm động cơ chính để soi chuỗi nhân quả dài, phát hiện điểm mù chiến lược, tìm thỏa hiệp giả và tổng hợp biên bản phân xử.
   - **Đàn Cá Vàng đa họ (Cross-Model Swarm)**: phối hợp **`Gemini 4 NEON (Extra High)`** cùng các họ mô hình độc lập khác (**Claude Opus 5.5 / Codex**) để triệt tiêu thiên kiến cùng họ; riêng thẩm định âm thanh & soi khung hình nhanh kết hợp **Gemini 4 Argon**.
3. **Luật chống nịnh hót & chống vòng lặp tự ru ngủ**:
   - Cấm tuyệt đối tính từ khen suông (*"xuất sắc", "tuyệt vời", "chuẩn rồi", "hoàn hảo"*).
   - Cấm lời xin lỗi rỗng (*"tôi xin lỗi..."*) khi bị phản bác — chỉ trình bày thẳng bằng chứng kỹ thuật và phương án sửa.
   - **Phản biện trước (`Critique First`)**: kể cả bản thảo tốt vẫn phải nêu điểm yếu, giả định thiếu số đo và rủi ro lớn nhất trước.
   - **Bắt buộc sinh phản luận mạnh nhất (`Counter-Argument`)**: với mỗi quyết định chiến lược ở `B1`/`B4`/`B8`, phải chỉ ra ít nhất 1 góc nhìn đối lập có căn cứ.

## When to Use
- Tại **Cổng `B1 🛑`**: Phản biện đề tài, Cổng Soát Điểm Mù 4 câu, `01-khung-suon.md`, `02-bang-du-kien.md` và kịch bản hoàn chỉnh trước khi thu giọng.
- Tại **Cổng `B4 🛑`**: Phản biện Storyboard, bố cục cảnh, tỷ lệ thẻ/bản đồ đoạn cao trào (≤ 35%) và bài toán cân bằng hình ảnh vs tốc độ render.
- Tại **Cổng `B8 🛑`**: Tổng hợp QC độc lập trước khi đóng gói phát hành (chống lỗi sửa vòng quanh không hội tụ).
- Khi cần phá vỡ thế giằng co kỹ thuật hoặc nội dung (ví dụ: *độ chính xác khoa học vs nhịp kịch tính 15 phút*, *nhiều số liệu vs giới hạn chữ trên khung*).

## Bộ 5 Ống Kính Cá Vàng Chuyên Biệt (Chạy Song Song)

Khi kích hoạt Swarm, **Bộ Tổng Hợp (`Synthesizer`)** gọi song song các ống kính phù hợp với chặng đang chấm:

| Ống kính (Goldfish Lens) | Vai trò & Mục tiêu soi | Câu hỏi bắt buộc |
|---|---|---|
| **1. Kiến trúc Tối giản (`Zoom Out / YAGNI`)** | Chống bày vẽ rườm rà, ép tái sử dụng tài nguyên có sẵn | Có đang vẽ mới module Remotion / SFX / đạo cụ đã có sẵn trong `studio/` hoặc `docs/tai-su-dung.md` không? Có đoạn nào sa đà chi tiết thừa làm loãng mạch chính không? |
| **2. Phản biện Dữ liệu & Chính sách (`Hostile Critic`)** | Tấn công mọi giả định không có nhãn `[ĐO]`, soi rủi ro gậy YouTube | Con số, mốc giờ, địa danh nào chưa có nguồn chính thức (NWS/NOAA/FEMA/USGS)? Quyết định có đi ngược Top 20 / Model Link không? Có rủi ro chính sách hay giật tít không? |
| **3. Xúc tác Sáng tạo TRIZ (`Inventive Catalyst`)** | Phát hiện **thỏa hiệp giả** và đề xuất giải pháp phá mâu thuẫn | Tác giả đang chấp nhận đánh đổi nào như "bắt buộc" (ví dụ: *giảm độ nét để render nhanh*, *cắt dữ kiện để giữ nhịp*)? Có thể dùng nguyên lý tách lớp, đảo ngược, tự phục vụ hay tái sử dụng để đạt cả hai không? *(Bắt buộc nêu rõ tác dụng phụ; nếu không có thỏa hiệp giả thực sự thì ghi thẳng: `"Không phát hiện thỏa hiệp giả"` — tuyệt đối không bịa).* |
| **4. Khán giả Mỹ Xem Lần Đầu (`Fresh Reader + Style`)** | Đóng vai người xem Mỹ 25–54 không biết hậu trường, lọc văn phong AI/rỗng | Có chỗ nào nhảy cóc kiến thức, thuật ngữ khó hiểu hoặc lặp ý không? Lọc từ sáo rỗng và gắn nhãn cho mọi câu rào đón/phỏng đoán: `DROP` (bỏ) · `CALIBRATE` (thu hẹp đúng bằng chứng) · `RELOCATE` (dời đúng chỗ) · `KEEP` (giữ). |
| **5. Soi Lệch Chéo (`Drift Auditor`)** | Gọi kèm skill `kiem-lech-tai-lieu` đối chiếu chéo hồ sơ tập | `02-bang-du-kien.md`, kịch bản, `episode.json` và mã Remotion có khớp 100% số liệu, mốc giờ, tên địa danh và tỷ lệ khung hình không? |

## Quy Trình Thực Thi (Swarm → Synthesize → Resolve → Converge)

### Bước 1: Chuẩn bị Gói Ngữ Cảnh Sạch (`GoldfishContext`)
- Chỉ đóng gói: tệp mục tiêu (`TargetFile`) + các tệp bằng chứng gốc (bảng dữ kiện, số đo Top 20, bảng kiểm tự động, ảnh lưới không đè nhãn).
- Không chép đoạn chat tranh luận cũ vào prompt của Cá Vàng.

### Bước 2: Phát Đàn Song Song & Tổng Hợp (`Synthesizer`)
- Chạy song song 3–5 ống kính (dùng **`Gemini 4 NEON (Extra High)`** cho ống kính chiến lược/TRIZ, phối hợp thêm mô hình họ khác cho góc phản biện độc lập).
- **Quy tắc Reviewer lỗi (`Failed Reviewer Rule`)**: ống kính nào timeout, lỗi gọi API hoặc trả thiếu kết luận phải thử lại 1 lần; nếu vẫn hỏng thì ghi rõ trạng thái **`not run`** trong bảng trạng thái — **tuyệt đối không tính là 0 lỗi**.
- Gộp trùng lặp và phân loại mọi phát hiện vào đúng 3 mức trong biên bản `goldfish_review_report.md`:
  - `🔴 Blocker`: sai sự thật, vi phạm luật cứng/chính sách YouTube, lệch nguồn, lỗi gãy render/audio.
  - `🟡 Major`: yếu nhịp giữ chân, thiếu giá trị mới so với đối thủ, vi phạm tỷ lệ ≤ 35% thẻ chữ, thỏa hiệp giả rõ rệt.
  - `🟢 Nit`: chỉnh câu chữ nhỏ, tinh chỉnh thẩm mỹ nhẹ.

### Bước 3: Phân Xử Có Bằng Chứng (`Resolve`)
Quay về phiên chính **Voi (`Gemini 4 NEON Extra High`)** để gán đúng **1 trong 4 nhãn** cho từng lỗi trong biên bản:
- **`PROPOSE FIX`**: lỗi đúng → ghi rõ vị trí dòng/cảnh và bản sửa cụ thể.
- **`CONTEST`**: phản biện sai hoặc hiểu nhầm → **bắt buộc trích dẫn tệp, dòng hoặc số liệu kiểm chứng được** mà Cá Vàng có thể đọc lại (lý do *"cố ý viết vậy"* là không hợp lệ; không được phản đối lỗi khó hiểu của `Fresh Reader`).
- **`ESCALATE`**: quyết định phụ thuộc gu/chiến lược ngoài tệp nguồn → **không tự sửa**, đưa lên đầu tin nhắn để chủ kênh quyết định.
- **`DECLINE`**: chỉ dùng cho `🟢 Nit` không đáng đổi; vẫn ghi lưu vết.

### Bước 4: Điều Kiện Hội Tụ & Chống Vòng Lặp Vô Tận (`Churn Guard`)
- **Vòng sạch (`Clean Round`)**: 0 lỗi `🔴 Blocker` / `🟡 Major` mới chưa được giải quyết, và **0 reviewer bị `not run`**.
- **Hội tụ (`Converged`)**: đạt **2 vòng sạch liên tiếp** (hoặc 1 vòng sạch tuyệt đối kèm kiểm tự động 100% xanh với chặng nhỏ).
- **Trần vòng lặp (`Cap`)**: tối đa **5 vòng**; vượt trần phải dừng, liệt kê lỗi mở theo mức độ để chủ kênh quyết.
- **Phát hiện Churn (`Churn Detection`)**: nếu vòng sau phát sinh lỗi ngược lại đúng phạm vi vừa sửa ở vòng trước → dừng vòng lặp ngay, không sửa qua sửa lại, đưa 2 phương án kèm số đo để chốt dứt điểm.

## Pitfalls
- Bê toàn bộ lịch sử chat của phiên Voi đưa vào subagent Cá Vàng → làm mất tính độc lập, biến Swarm thành phòng vang tự khen mình.
- Coi subagent bị timeout/lỗi là "không tìm thấy lỗi" → lọt lỗi chặn sang khâu tốn credit hoặc render.
- Để `Inventive Catalyst (TRIZ)` tự bịa mâu thuẫn khi thiết kế đã cân bằng → gây phức tạp hóa vô ích; luôn chạy bước kiểm chứng tồn tại mâu thuẫn trước.
- Tự sửa các mục `ESCALATE` hoặc hạ cấp `Blocker` xuống `Nit` không có bằng chứng → phá kỷ luật cổng duyệt 🛑.

## Verification
- Biên bản `goldfish_review_report.md` có đủ bảng trạng thái từng ống kính (`completed` / `not run`), phân loại rõ `Blocker / Major / Nit`, mỗi lỗi có nhãn `Resolve` (`PROPOSE FIX / CONTEST / ESCALATE / DECLINE`) kèm bằng chứng, không còn `Blocker/Major` mở và vượt qua toàn bộ lệnh kiểm kỹ thuật của chặng tương ứng.

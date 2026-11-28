# B1 EP002 — Phản biện độc lập & phân xử

## Vòng 1 (2026-11-28)
- Giám khảo: **Gemini 4 Neon XHigh qua agy CLI** (`agy -p … --model gemini-4-neon-xhigh --mode plan --sandbox`), ngữ cảnh trắng, chỉ đọc gói `_tam/b1-ep002/prompt-b1.md` (luật kênh + 00/01/02/03 bản 2). Gemini API trực tiếp trước đó: Neon 429 (hạn mức 0), Hydrogen/3.8 Flash 503 → `not run`, chuyển sang agy theo yêu cầu chủ kênh.
- Kết luận: **FAIL** (5 🔴, 21 🟡, 11 🟢). Biên bản đầy đủ: `b1-phan-bien-vong1-neon-xhigh.md`.

### Phân xử các lỗi chặn (kiểm lại nguồn gốc)
| # | Phát hiện | Nhãn | Bằng chứng / đã làm |
|---|---|---|---|
| B1 | "warned three times" mâu thuẫn 16 cảnh báo (#38) và lốc 2010 (#51) | **PROPOSE FIX — đã sửa** | Bỏ mọi "warned three times"/"third warning"; chỉ nói "three Tornado Emergencies"; loại tiêu đề B |
| B2 | "Norman mới dùng Tornado Emergency 2 lần" chưa kiểm | **CONTEST một phần** | NIST SP 1164 E.4 nguyên văn: "had only been used twice previously by the Norman WFO, for the 1999 F5 and the 2003 F4 tornadoes, both of which struck Moore" → đã chép nguyên văn vào #7; lời đọc ghi nguồn "According to the federal investigation"; bỏ câu tự mở rộng "The third in that office's history" |
| B3 | Giờ 1999 lệch 1 tiếng; 295 bị thương | **PROPOSE FIX — đúng, đã sửa** | Trang NWS 1999 có 2 bảng: bảng Storm A ghi **CDT** 1823–1948 (→ 6:23–7:48 PM), bảng CST 1726–1848; FAQ: bị thương **ước 583**. Bản trước cộng nhầm +1 giờ vào bảng đã là CDT |
| B4 | Luận điểm "nhà có hầm đã ổn, khoảng trống là trường" sai toán (17/24 mất ngoài trường) | **PROPOSE FIX — đã sửa** | Kết luận mới: "Where a real shelter existed, it held. The gap was everywhere one did not: in the schools, in the hospital, and in every home without one." |
| B5 | 60 % sau lặp lăng kính kết cấu EP001 | **PROPOSE FIX — đã sửa** | Bỏ đoạn mái bay → tường đổ, quy chuẩn EF1, mặt cắt tường; Đoạn 5 chỉ còn lăng kính **chỗ trú** (NIST phần chỗ trú + FEMA phòng an toàn) + bài học 31/5 lái xe chạy (mới). Hình: bản đồ phủ chỗ trú thay mặt cắt |

### Phân xử lỗi 🟡 chính
| Phát hiện | Nhãn | Đã làm |
|---|---|---|
| Địa danh/đường lốc không có trong bảng (I-35, đông nam OKC, nam OKC) | PROPOSE FIX | Thêm #52 (NWS-OUN-13), #24 mở rộng (NWS-OUN-03 Fast Facts), #21 tuyến 1999 |
| "only hospital" | CONTEST | NIST E: "the only hospital in this city of 57,810 people" → #53 |
| "people" vào kho lạnh | PROPOSE FIX | "Doctors were moved into walk-in freezers" (#53) |
| 318 mph thiếu "above ground" | CONTEST một phần | Nguồn không ghi độ cao → không thêm; thêm "near Bridge Creek" và "ratings are based on damage, not wind speed" (#22); bỏ câu "even F4 damage is devastating" |
| "design rules" cho trường | PROPOSE FIX | Cắt câu; không ngụ ý trường vi phạm |
| 16 phút vs 21 phút gây rối; trung bình "2010" | PROPOSE FIX | "16 minutes after the warning… the 2010 national average… still more than half an hour from Moore" |
| Còi 6 lần đặt trước 3:15 | PROPOSE FIX | "Between 2:40 and about 3:20…" |
| Bề rộng tối đa, đổi F→EF không giải thích | PROPOSE FIX | "At its widest…"; giải thích EF là bản cập nhật của F |
| Cảnh trường sụp ngay trước câu 7 trẻ em; ngầm so sánh hai trường | PROPOSE FIX | Hình mặt bằng trung tính; câu mới "path ran directly over two elementary schools… Neither had a room built to be a storm shelter" (#54) trước khi nói kết quả |
| "costliest" không "at the time" | PROPOSE FIX | thêm "at the time" |
| "Their first finding", "one exception", "done what they were supposed to do" | PROPOSE FIX | viết lại theo đúng #16–#18 |
| Hầm gara "in-ground" | PROPOSE FIX | "Shelters dug into garage floors…" |
| 40 % thời lượng trước 2013 | PROPOSE FIX | Gộp 1999+2003 thành một đoạn (~18 %), bỏ chi tiết hoàn tiền |
| "Why Moore" (cầu khán giả #1) bị bỏ qua | PROPOSE FIX | Thêm 2 câu: "Some people call Moore a magnet… The records describe something plainer: three violent tornadoes crossing almost the same ground" (#46) — không khẳng định lời nguyền |
| Tiêu đề nên neo vào chỗ trú/trường | **ESCALATE** | Chủ kênh quyết ở B8 |
| Ẩn danh trường/bệnh viện chặt hơn luật kênh | **ESCALATE** | Đề xuất giữ (tôn trọng, tránh gắn trường với cái chết của trẻ); chủ kênh duyệt |
| Chấm tưởng niệm 24 vs đọc 24 + 36 | PROPOSE FIX | Hình: 36 chấm mờ + 24 chấm |
| Lỗi đếm bình luận "8 · 31 like" có bình luận 291 like | CONTEST | Bình luận 291 like không khớp mẫu từ khóa "why/again/curse/magnet" nên không nằm trong nhóm; không phải lỗi cộng |
| Độ dài 10–11 phút | Ghi nhận | Giữ ~10 phút (1.443 chữ), không độn |

### Thêm sau vòng 1 (giá trị mới)
- Bài học 31/5/2013 (NWS-SA): sợ hãi sau Moore → nhiều người lái xe chạy, kẹt đường; khảo sát dẫn trong NWS-SA: tỉ lệ "drive away" tăng từ 7 % lên 14,5–18,3 % khi lời cảnh báo mạnh hơn (#55–#57). 3/3 video đối thủ không nhắc.
- Chi tiết sức gió 2013: bồn ~10 tấn bay ~½ dặm; thiệt hại EF5 ở trường thứ nhất (#58).

## Vòng 2 (bản 3) — Gemini 4 Neon XHigh qua agy, ngữ cảnh trắng
Kết luận **FAIL** (6 🔴, 13 🟡). Biên bản: `b1-phan-bien-vong2-neon-xhigh.md`. Lỗi mới, không phải sửa đi sửa lại cùng chỗ → chưa có Churn.

| Phát hiện | Nhãn | Đã làm (bản 4) |
|---|---|---|
| 🔴 "still more than half an hour from Moore" (2:56 → 3:15 = 19 phút) | PROPOSE FIX | "It would reach Moore about 19 minutes later." |
| 🔴 #44 mâu thuẫn ("lắp sau 1999 đã qua cả 1999") | PROPOSE FIX | Kiểm FEMA: dùng câu 1.3 (xây sau khi lốc 1999 phá nhà → sống sót 2013 trong đó); câu ch.2 mơ hồ → không dùng |
| 🔴 Gộp 14,5 % và 18,3 % thành "nearly one in five"; đoạn 31/5 lạc đề, ngụ ý đổ lỗi lời cảnh báo | PROPOSE FIX | **Bỏ hẳn đoạn 31/5** (#55–#57 giữ trong bảng, không đọc) |
| 🔴 36 người 1999 ghim lên bản đồ Moore | PROPOSE FIX | Lời: "the 36 lost to the F5 of May 3, 1999"; hình: nền trời trơn, không ghim Moore |
| 🔴 EF5 gán nhầm trường (nghi) | CONTEST | NWS-OUN-13 nguyên văn: "destroyed much of Briarwood… rated damage as EF-5… no fatalities" = trường thứ nhất → đúng; đã ghi tên nội bộ vào #11/#12/#58 cho khỏi lẫn |
| 🔴 Tiêu đề B + so sánh nhất trong 00/01 | PROPOSE FIX | Tiêu đề B đã loại (bản cập nhật 01 chưa kịp vào gói vòng 2); bỏ "nhiều hơn bất kỳ thành phố nào"/"tốt nhất" |
| 🟡 "Between the storms" + mốc 10.000 | PROPOSE FIX | "In the years after 1999 and 2003"; nguyên văn FEMA vào #27 |
| 🟡 "Where a real shelter existed, it held" tuyệt đối | PROPOSE FIX | "where a shelter had been built to federal guidance, it held" |
| 🟡 "magnet" + "three violent tornadoes… same ground" | PROPOSE FIX | Bỏ "magnet"; dùng câu FEMA: 3 lốc ≥ EF4 trong 15 năm, đường đi gần, chồng một phần |
| 🟡 Ngầm so sánh hai trường | PROPOSE FIX | "school's designated tornado shelter areas" + câu quy chuẩn không tính lốc (#39) trước kết quả |
| 🟡 Hình bản đồ 1999/2003 sai tuyến | PROPOSE FIX | Ghi tuyến đúng theo NWS vào HÌNH |
| 🟡 "The night before" | PROPOSE FIX | "The day before" |
| 🟡 Bồn "each 10 tons", "west of the city" | PROPOSE FIX | "At a farm in its path… estimated at about ten tons" |
| 🟡 Không giải thích Tornado Emergency khác cảnh báo thường | PROPOSE FIX | Thêm 2 câu ở mở lạnh (#7) |
| 🟡 Bệnh viện: không nói kết cục | PROPOSE FIX | NIST: không ai thiệt mạng → thêm "No one there lost their life" (#20) |
| 🟡 Lặp ý "không có phòng an toàn" ở Đoạn 4 và 5 | PROPOSE FIX | Đoạn 5: "They confirmed…" + thêm phần phòng nhỏ chọn phút chót (#49) |
| 🟡 Khung sườn chưa đồng bộ | PROPOSE FIX | 01 đã cập nhật mục 4 bản 3, bỏ mặt cắt tường |
| 🟢 F5 "ever", 583 "estimated", thứ tự Tornado Emergency 1999, chi tiết 10 máy phát | PROPOSE FIX | "first recorded", "An estimated 583", TE trước số thương vong, bỏ chi tiết máy phát |
| 🟢 Địa danh không neo | DECLINE | Bản đồ nhỏ ở góc đã có; thêm lời giải thích vị trí cần nguồn |

## Vòng 3 (bản 4) — FAIL (4 🔴, 13 🟡) · `b1-phan-bien-vong3-neon-xhigh.md`
Sửa thành bản 5: bỏ định nghĩa "cảnh báo thường" không nguồn; viết lại câu kết dễ hiểu ngược; giữ nguồn NIST ở các chỗ nhắc "3 Tornado Emergency"; bỏ chi tiết kho lạnh; bỏ đồ họa "ô hầm trú công cộng trống" (tránh ngụ ý đổ lỗi thành phố); "designated areas, which included hallways" (NIST Hình 4-6, 4-19); "This time" → bỏ. CONTEST: "west side of Newcastle" (NWS-OUN-13 nguyên văn).

## Vòng 4 (bản 5) — giám khảo **được đọc 6 tệp nguồn** — FAIL (3 🔴, 11 🟡) · `b1-phan-bien-vong4-neon-xhigh-co-nguon.md`
Đều kiểm lại trong nguồn và **đúng**:
- 13/24 người mất ở trong nhà (NWS-OUN-13) → luận điểm mới: phần lớn người mất ở nhà không có hầm; còn lại ở trường, cửa hàng, cơ sở kinh doanh (#60).
- Trường thứ nhất và trang trại nằm trong Oklahoma City, trước khi lốc vào Moore (NIST Hình 4-1) → sửa thứ tự (#63).
- Phụ huynh đón con sớm (2/3 ở trường thứ nhất), học khu quyết định 1:30 giữ học sinh lại thay vì cho xe buýt chạy lúc 3:00 (#61).
- Cảnh báo tới lúc lốc vào Moore: 36 phút; trung bình toàn quốc 2010 có hai số 13/14 trong NIST → không nêu số (#62).
- Lốc EF4 năm 2010 qua phía nam Moore (#59) → nhắc trong lời đọc.
- 318 mph: NWS ghi còn nghi vấn, có thể dưới 318 nhưng trên 300 → "above 300".
- 2003 bị thương: NWS 45 / NIST 89 → "dozens".
- "Perhaps highest per capita" là NIST dẫn báo Tulsa World → bỏ.
- Văn bản Tornado Emergency thật không ghi riêng "MOORE" → hình mở đầu chỉ ghi ngày.
- FEMA: "properly built and installed"; một phòng ICF lỗi thi công (#65). Bệnh viện 1–2 tầng (#64).
→ Kịch bản **bản 6** (~1.440 chữ).

**ESCALATE cho chủ kênh:** (1) tiêu đề/móc: "Third Tornado Emergency" (cảnh báo) hay xoay sang khoảng trống chỗ trú (bình luận khán giả quan tâm trường + hầm nhiều hơn cảnh báo); (2) giữ ẩn danh trường/bệnh viện; (3) con số "Norman mới dùng 2 lần" chỉ có một nguồn (NIST) — không có văn bản NWS đối chiếu; (4) phần lời khuyên trú ẩn cuối phim giống EP001 (luật kênh yêu cầu bài học an toàn) — đề xuất giữ.
Còn 1 vòng phản biện (trần 5) sau khi chủ kênh quyết.

## Vòng 5 (bản 7, sau khi chủ kênh chọn trục "khoảng trống chỗ trú") — đọc nguồn — FAIL (2 🔴, 10 🟡) · `b1-phan-bien-vong5-neon-xhigh-co-nguon.md`
| Phát hiện | Nhãn | Đã làm (bản 8) |
|---|---|---|
| 🔴 Câu lặp "path crossed the western end of the 1999 track" | PROPOSE FIX | Xóa câu lặp (lỗi do lần sửa vòng 4) |
| 🔴 "homes without a shelter" không có nguồn | PROPOSE FIX — đúng | Nguồn chỉ nói 13/24 mất trong nhà → "More than half of them were at home"; luận điểm chuyển sang câu NIST: hầm trú ở nhà và mọi công trình là **hoàn toàn tự nguyện** (#66) |
| 🟡 "The rest sheltered as planned" sai NIST 4.3 | PROPOSE FIX | "Teachers moved the rest into small interior rooms, some at the last minute" (#69) |
| 🟡 Học khu giữ học sinh: thiếu bối cảnh → dễ đổ lỗi | PROPOSE FIX | Thêm email cảnh báo 8:00 sáng của NWS về giờ tan học (#67) + "rather than send buses out into the storm" |
| 🟡 Hai trường cùng 3:15 | PROPOSE FIX | "hit the first… A few minutes later, it struck the second" |
| 🟡 Quy chuẩn 2009 gán cho trường cũ/OKC | PROPOSE FIX | Thay bằng câu NIST "storm shelters… strictly voluntary" (#66) |
| 🟡 "The warnings keep getting better" không nguồn | PROPOSE FIX | "In 2013, the warning reached the city more than half an hour ahead" (#62) |
| 🟡 Phòng ICF mô tả mơ hồ, thiếu thẻ | PROPOSE FIX | Chi tiết FEMA Quan sát 5 (#68) |
| 🟡 EF chưa giải thích lần đầu | PROPOSE FIX | Giải thích ở lần nhắc EF đầu tiên (2010) |
| 🟡 Tiêu đề "3,000 Shelters Weren't Enough" dễ hiểu nhầm hầm hỏng | PROPOSE FIX | Đề xuất `Moore Tornado 2013: The Shelter Gap` |
| 🟡 Kế hoạch lệch kịch bản | PROPOSE FIX | 00/01 cập nhật trục mới |
| 🟡 Đoạn 5 khô, lặp; nhắc lại cấu trúc theo phút | DECLINE một phần | Đã bỏ câu lặp; giữ dòng thời gian theo phút (đặc trưng thể loại, Model Link dùng) |
| 🟡 Địa danh OKC/Moore gây rối | DECLINE | Bản đồ góc khung ở B4 xử lý |

**Trạng thái phản biện:** đã chạm **trần 5 vòng** (`swarm-phan-bien-egm`) mà **chưa có vòng sạch**. Không có Churn (mỗi vòng lỗi mới, càng về sau càng nhỏ; vòng 4–5 do giám khảo được đọc nguồn). Bản 8 đã sửa cả 2 lỗi chặn vòng 5 nhưng **chưa được phản biện lại** → báo chủ kênh quyết: chốt B1 hay mở thêm 1 vòng ngoài trần.

## Vòng 6 — ngoài trần, chủ kênh cho chạy (2026-11-28) · Gemini 4 Neon XHigh qua agy, được đọc `nguon/*.txt`
Biên bản: `b1-phan-bien-vong6-neon-xhigh-co-nguon.md`. Kết luận giám khảo: **ĐẠT CÓ ĐIỀU KIỆN** (1 🔴, 8 🟡, 10 🟢). Mọi mục đã đối chiếu lại với nguồn trước khi sửa → **bản 9**.

| Mục | Phân xử | Sửa |
|---|---|---|
| 🔴 Trường thứ nhất "Teachers moved the rest…" — sai NIST 4.3 (phần lớn trú theo kế hoạch ở hành lang, chỉ khu 400 chuyển phút chót) và ngụ ý trường 1 làm tốt hơn trường 2 (NIST 4.2: trường 2 cũng đón sớm, cũng chuyển vào nhà vệ sinh phút chót) | PROPOSE FIX — đúng | "At both schools…" kể chung cho cả hai; #69 sửa thành "cả hai trường" |
| 🟡 Email "hundreds of local leaders" ngay sau dân số Moore; thứ tự đón sớm/quyết định; "buses out into the storm" khi 1:00–1:30 chưa có dông | PROPOSE FIX | "about four hundred… across the region"; "Between one and one-thirty… not to run the buses"; "some kept coming" |
| 🟡 "was a choice" + "there was none" → ngụ ý đổ lỗi | PROPOSE FIX | "left entirely voluntary"; bỏ vế nhắc lại trường/bệnh viện (đã nói ở câu NIST) |
| 🟡 Newcastle "two pieces" — FEMA chỉ thấy 1, số 2 do hàng xóm kể | PROPOSE FIX | "flying metal punched through" |
| 🟡 Câu kết "The question that remains" ngụ ý Moore nay chưa đổi (#36 TREO) | PROPOSE FIX | "For any town in a tornado's path, the question is still…" |
| 🟡 "its second Tornado Emergency" không gắn NIST | PROPOSE FIX | "another Tornado Emergency"; 1999 "a Tornado Emergency" |
| 🟡 Mở phim nhắc 13 người mất ở nhà + cửa hàng/cơ sở kinh doanh nhưng Đoạn 5 không khép | PROPOSE FIX | Thêm: quy chuẩn nhà chỉ cỡ EF1 (#39); nhiều người mất ở nhà đã trú trong tủ/bồn tắm (#70, NWS-SA Phụ lục C — không nêu số vì bản trích PDF lẫn dòng); 4 người ở cửa hàng tiện lợi và cơ sở kinh doanh |
| 🟡 Bỏ mất câu hỏi số 1 của khán giả "Why Moore?" | PROPOSE FIX (giới hạn) | Một câu: các báo cáo chính thức không trả lời, chỉ ghi số lần bị đánh (#71). Không đọc giả thuyết địa hình/"nam châm" (#35 vẫn TREO), không theo khung đối thủ |
| 🟡 Tài liệu kế hoạch 00/01 còn 318 mph, 3:15, "không có hầm", đoạn 31/5 | PROPOSE FIX | Đồng bộ với bản 9 |
| 🟢 1999 "largest the state had recorded"; thiếu Del City/Midwest City; "western end"; "shelter areas"; "engineers"; "right next to"; ngữ pháp "which"; "had had"; "Early that afternoon" lặp | PROPOSE FIX | Sửa hết |
| 🟢 Bảng dữ kiện #33 (47 gồm cả lũ), #41 (chú thích 17), #58 (bồn 10 tấn rỗng), #59 (EF 2007), #37 (dông 2:00 PM) | PROPOSE FIX | Sửa bảng |
| 🟢 Dời câu 2010 xuống sau đoạn phòng an toàn | DECLINE | Giữ thứ tự thời gian 1999 → 2003 → 2010 rồi mới tới chương trình phòng an toàn |

**Churn:** có **một chỗ lặp vùng** — đoạn trường thứ nhất sửa ở vòng 5 (thêm #69) bị vòng 6 bắt lại vì kể lệch giữa hai trường. Bản 9 kể chung cho cả hai trường đúng NIST 4.2 + 4.3, nên vùng này đóng. Các mục khác là lỗi mới, nhỏ dần.

**Bản 9:** ~1.548 chữ (~10,4 phút); quét chính sách 0 CHẶN / 0 CẢNH BÁO; 0 câu lặp; câu "Why Moore" gắn #71 (không dùng dòng TREO).

**Chủ kênh duyệt cổng B1: 2026-11-28, kịch bản bản 9.**

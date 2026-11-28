# Học từ cinecode và EditAtlas: những luật nghề mình chưa có

Viết 15/11/2026. Nguồn: repo `sarpstar/cinecode` (giấy phép MIT, bản đẩy ngày 12/11/2026), đọc các file
`references/camera-moves.md`, `motion.md`, `sound.md`, `craft.md`, `writing.md`, `motion-design.md`, `jury.md`,
`finish.md`, `reference-video.md`, `steering.md`. Bản tải về để đọc nằm ở `_tam/261115-cinecode/` (xoá lúc nào cũng được).

Trang này **chỉ ghi phần mình chưa có** trong `docs/tinh-hoa-what-if.md` và `docs/dien-anh-co-hon.md`. Phần trùng thì
không chép lại: lấy đà, vượt rồi lắng, so le, căn tiếng theo điểm tấn công, nguồn cho mọi con số, móc 2 giây đầu.
Mọi số dưới đây là **số khởi điểm của cinecode**, chưa đo trên kênh mẫu. Chỗ nào lệch với luật mình đang dùng thì ghi
**[LỆCH]**, và phải đo trên Dark Horizon trước khi đổi luật (luật dự án: quyết theo số đo).
Phim mình chạy 30 khung/giây; số khung dưới đây đã đổi sang 30 fps.

Không học: máy dựng HTML/three.js, phần tự sinh ý tưởng bằng cách bốc ngẫu nhiên, giọng Gemini và giọng Thổ, phần quảng cáo sản phẩm.

---

## 1. Máy quay (B5)

**Mỗi cảnh viết một dòng máy:** tên động tác, số giây, tốc độ và kiểu êm, đích nhắm.
Ví dụ `dolly in, 4 s, slow inertia, toward the farmhouse`. Ghi vào `camera-b5.json` hoặc cạnh hàm cảnh.

**Từ tốc độ đổi ra số:**

| Chữ | Đẩy, lùi, zoom (cỡ chủ thể đổi mỗi giây) | Lia, trượt ngang (thời gian một vật đi hết khung) |
|---|---|---|
| slow | ≤ 10 % | ≥ 6 s |
| medium | 10–25 % | 3–6 s |
| fast | > 25 % | 1,5–3 s (nhanh hơn nữa thì thành whip pan) |

**Kiểu êm:** `inertia` = 35 % tuyến tính + 65 % smoothstep. Máy đã chạy từ khung 0 và vẫn còn chạy lúc cắt, nên đây là
mặc định cho cảnh nằm giữa chuỗi. Riêng cảnh mở đầu phim không bao giờ bắt đầu bằng ease-in, vì móc phải có chuyển động ngay khung đầu.

**Động tác nào cho cảm xúc nào:** đẩy vào = căng, "chỗ này quan trọng"; lùi ra = buông, cô lập, mở bối cảnh;
lia hoặc trượt = theo dõi, nối hai vật; nâng cần = tầm vóc; xoay quanh = soi xét; rung tay = có mặt tại chỗ, khẩn;
khoá máy = để chủ thể hoặc ánh sáng tự chuyển động. Mỗi cảnh chỉ có **một động tác chính**, cộng tối đa một động tác phụ nhỏ.

**Rung tay** là trôi tần số thấp có seed, **không bao giờ giật từng khung**. Biên độ 0,5–1 là tinh tế, từ 3 trở lên chỉ dùng cho cú va.

**Động tác lớn chỉ dùng một lần mỗi phim:** dolly zoom (cảm giác chợt nhận ra, rợn), đứng hình (freeze),
smash cut (cắt cứng từ ồn sang lặng), tua chậm hoặc đổi tốc trong cảnh. Chúng có sức nặng vì hiếm.

**Mối cắt trong chuyển động (cut seam):** muốn cắt mà người xem không thấy thì cắt ở lúc nhanh nhất của động tác,
không cắt lúc đang lắng. Hai bên mối cắt giữ cùng chiều, cùng tốc độ (lia phải 400 px/s nối với lia phải khoảng 400 px/s).
Zoom giữ dấu (đang đẩy vào thì cảnh sau vẫn đẩy vào). Chủ thể và điểm mắt đang nhìn lệch nhau không quá 1/10 khung.

**Chuyển cảnh:**
- Mặc định là cắt thẳng. Hoà tan nghĩa là thời gian trôi; whip là năng lượng; match cut là nối ý.
  Chuyển cảnh trang trí làm phim yếu đi.
- Không dùng cùng một kiểu chuyển cảnh thiết kế hai lần liền nhau (cắt thẳng thì được). Chuyển cảnh đồ hoạ dài 0,45–0,6 s.
- J-cut: tiếng của cảnh sau vào trước hình 0,3–1,5 s. L-cut: tiếng cảnh trước kéo qua hình cảnh sau 0,5–2 s.
- Để hình tự chọn: zoom **xuyên qua** thứ mắt đang nhìn (một ô cửa, một ô radar) sang cảnh sau; cho cảnh sau **mọc ra từ** thứ vừa sáng lên (một chấm, một ngọn đèn).

**⚠ Máy quay không thay được hành động.** cinecode có lệnh `qc.py action` để cờ cảnh có các khung gần như giống hệt nhau
**sau khi trừ chuyển động máy**: "chuyển động máy một mình không làm nên một cảnh". B5 El Reno đang gắn máy trôi cho 126 cảnh
dưới ngưỡng. Thước `do-chuyen-dong.py` hiện đo cả chuyển động máy, nên con số 0,21–1,0 sau khi gắn máy chưa chứng minh trong
khung có gì sống. Nên đo thêm một lần với máy tắt để biết cảnh nào thật sự đứng yên bên trong. [SUY LUẬN, cần đo]

## 2. Chuyển động trong khung (B5)

**Thứ tự:**
- Mỗi khoảnh khắc có **một vai chính**, chuyển động to nhất hoặc sớm nhất; mọi thứ khác đi ngắn hơn, chậm hơn.
- Chọn một trong hai: **dẫn** (vai chính đi trước, bối cảnh đáp lại) hoặc **lộ** (bối cảnh yên trước, vai chính tới sau 0,1–0,2 s, tức 3–6 khung).
- Nguyên nhân đi trước kết quả 2–4 khung (gió trước rồi lá bay, sét trước rồi mặt người sáng). Phản ứng không bao giờ cùng khung với nguyên nhân.
- Nhiều vật phản ứng với một sự kiện thì cùng bắt đầu trong vòng 1 khung và đi ra xa điểm xảy ra sự kiện.
- Một nhóm vào khung từ một phía. Hướng lộn xộn đọc ra như nhiễu.

**Thời lượng (30 fps):**

| Thứ chuyển động | Thời lượng |
|---|---|
| điểm nhấn nhỏ (tích, chớp, huy hiệu) | 0,12–0,2 s (4–6 khung) |
| nhãn, thẻ, chữ đi vào | 0,25–0,4 s (8–12 khung) |
| vật đi qua một phần khung | 0,5–1 s (15–30 khung) |
| vật lớn, nặng, trang nghiêm | 0,8–1,5 s (24–45 khung) |
| sự sống nền (trôi, thở, chập chờn) | vòng lặp 2–20 s |

- Đi xa gấp đôi thì mất khoảng 1,3 lần thời gian; đi hết khung thì 1,8–2 lần. Quãng khác nhau mà thời lượng bằng nhau trông như máy.
- **Đi ra ngắn hơn đi vào:** bằng 65–75 % thời gian vào.
- **Giữ sau khi đáp:** 5–8 khung chỉ còn sự sống nền, rồi mới tới động tác kế tiếp.
- **Khối lượng là thời gian:** kim loại 1,2× và không vượt; giấy, thẻ 1,0× vượt 3–5 %; nước 1,5× vượt khoảng 5 %; khói 2× không vượt; kính 0,9× không vượt.
- Chỉ máy móc mới đi tuyến tính (kim đồng hồ, thanh tiến trình, trôi chậm). Vật sống, vật bị ném, vật rơi không bao giờ đi tuyến tính.
- Vật sống đi theo cung: uốn đường thẳng 5–20 % chiều dài ở giữa.
- Phần treo theo thân (tóc, vải, dây, bóng) bắt đầu trễ 1–5 khung và dừng trễ 2–6 khung. Thân và phần treo không dừng cùng một khung.
- Hành động phụ (bụi sau cú đáp, gợn sóng) to bằng 30–50 % hành động chính, bắt đầu sau 1–2 khung.
- Thị sai: lớp trước 1×, lớp giữa 0,5×, lớp sau 0,2×.

**Vượt mốc theo giọng phim** **[LỆCH]**: luật mình đang ghi "ease-out vượt ~6 %" cho mọi phần tử. cinecode chia theo giọng:
thực tế hoặc cao cấp 0 %, điềm tĩnh 2–5 %, điểm nhấn 5–10 %, vui nhộn 15–25 %. Cú đáp đàn hồi nhất chỉ một lần mỗi phim.
Phim tài liệu thảm hoạ nghiêng về điềm tĩnh, tức 2–5 % cho thẻ số và nhãn. Cần đo trên Dark Horizon trước khi đổi.

**Lò xo bằng lời** (`zeta` là độ tắt dần): chắc 1,0 (không vượt) · mềm 0,8 (≈ 1,5 %) · sống 0,7 (≈ 5 %, mặc định cho nhãn
và thẻ) · nảy 0,5 (≈ 16 %). Tần số 1–1,5 Hz cho vật nặng, 2–3 Hz chuẩn, ≥ 4 Hz cho vật nhỏ, gọn. Thời gian lắng khoảng `0,64 / (zeta × f)` giây.

**So le:** 1 khung cho dòng chảy dày (chữ cái, hạt), 2–4 khung chuẩn (hàng danh sách, biểu tượng), 4–6 khung cho đoạn dồn
dập. Một nhóm nhỏ trải xong trong khoảng 0,5 s.

**Soát chuyển động bằng dải khung, không bằng ảnh tĩnh** (12 khung mỗi giây của động tác, rồi thêm một ảnh ở mốc + 0,3 s).
Chín câu kiểm: (1) mỗi lúc chỉ một vai chính, mắt tìm ra trong nửa giây; (2) nguyên nhân đi trước; (3) không vật sống nào đi
tuyến tính, tức các khoảng giữa khung không đều nhau; (4) không bật cụt khi bắt đầu hay dừng; (5) phần treo chồng nhịp với
thân; (6) độ vượt nằm trong ngân sách; (7) không quá 1/3 phần tử cùng chuyển động; (8) có nhịp giữ sau mỗi cú đáp; (9) cú đáp
rơi đúng mốc. Bổ sung cho `motiongrid.py`.

## 3. Nhịp cắt và đồ hoạ thông tin (B3–B4)

- **Mỗi cú cắt có một lý do nói ra được:** bước tiếp của một quá trình; chủ thể đứng yên còn thế giới đổi; cái này hoá cái kia;
  vào trong hoặc ra ngoài chủ thể; chủ thể nhìn thấy gì; cái này gây ra cái kia; thời gian sau; quay lại hình cũ đã đổi nghĩa.
  Cú cắt nào không có lý do là cú phải bỏ.
- **Độ dài cảnh không được đều:** cờ khi độ phân tán (hệ số biến thiên) dưới 0,30, khi có từ 5 cảnh liền nhau dài xấp xỉ bằng
  nhau, hoặc khi mọi chương giữ cùng một nhịp. `dem-cat-canh.py` có thể thêm phép đo này.
- **Bản đồ nhịp:** mỗi đoạn gắn một nhãn **nhanh** (cắt 2–4 s) / **thở** (đủ chỗ cho một câu ngấm) / **giữ** (nhìn lâu,
  đứng). Không bao giờ ba nhãn giống nhau liền nhau.
- **Giọng và hình thay phiên:** khi giọng nghỉ thì hình gánh (một sự kiện, một cú lộ); khi hình đứng thì một câu hoặc một
  tiếng gánh. Cả hai cùng nghỉ là đoạn chết, trừ khi đó là đoạn giữ có chủ ý.
- **Đồ hoạ thông tin phải có việc:** mỗi thứ phải trả lời được "nó nói gì mà hình một mình không nói được?". Không trả lời được
  thì bỏ, không phải đánh bóng thêm.
  - Đúng việc: đường đi vẽ trên bản đồ khi khoảng cách là câu chuyện; lưới chấm mỗi chấm một người khi con số là cú ngoặt;
    đồng hồ đếm ngược khi hạn giờ đẩy phim đi; dòng then chốt tô sáng trên văn bản thật khi văn bản là bằng chứng.
  - Đồ rác: quả địa cầu xoay làm mở đầu, bảng số không ai đọc, hiệu ứng gõ máy chữ trên mọi chú thích, chuyển cảnh trên mọi
    cú cắt, hạt bay và ánh loé chỉ để trang trí.
- **Chữ trên hình:** tối đa 6 chữ một thẻ; thời gian trên hình ≥ 0,6 s + 0,25 s mỗi chữ.

## 4. Âm thanh (B6–B7)

**Giọng dẫn đầu:**
- Trong lúc có câu đọc, giọng cao hơn mọi thứ khác 8–10 dB (đo, không đoán); trong dải lời nói (1–4 kHz) thì khoảng 15 dB trên nền.
- **Hạ nền theo mật độ lời:** câu ngắn lẻ thì hạ sâu; đoạn đọc liền nhiều phút thì chỉ hạ khoảng 6 dB, hoặc chỉ khoét dải 1–4 kHz,
  để nhạc không bị chôn mấy phút liền.
- Câu đọc bắt đầu trong vòng 0,6 s sau cú cắt thì bắt đầu hạ nền từ trước cú cắt.

**Mức tiếng nhấn** **[LỆCH]**: luật mình đang ghi "đỉnh nhấn hơn nền 15–20 dB" (nguồn A, D trong `tinh-hoa`), còn cinecode
ghi "hơn nền to nhất của đoạn 6–8 dB, không phải 15". Hai số đo theo hai cách khác nhau, cần đo cú nhấn của Dark Horizon trước B6.

**Tiếng sự kiện trên hình:** mọi sự kiện vật lý thấy được đều có tiếng riêng (cửa, bước chân, kính, mưa đập mái).
Trước bản nháp, làm **bảng soát sự kiện** `tap/<slug>/ke-hoach/soat-tieng.md`: giây · sự kiện · tiếng · các lớp.
Bản nháp báo độ phủ, ví dụ "sự kiện 42 · có tiếng 41 · lặng có chủ ý 1".

**Cú va xếp lớp** (mỗi lớp một file, đỉnh căn vào khung chạm): tiếng chát (0–20 ms) · thân (tiếng của chính vật, ghi âm thật)
· phòng (không gian nơi nó xảy ra) · đuôi (0,5–3 s, ngoài trời dài hơn) · trầm 40–80 Hz (chỉ cho cú nặng nhất).

**Ngân sách tiếng thiết kế** (không áp cho tiếng sự kiện ở trên):
- Tối đa 2 tiếng vút (whoosh) mỗi 30 s. Vút là một khối trầm phồng lên dưới 150 Hz, lớp gió nhỏ hơn 20–30 dB, dài 0,5–1 s,
  đỉnh đúng cú cắt và tắt hẳn 0,25 s sau. Vút làm bằng nhiễu lọc nghe rẻ tiền.
- Riser dẫn vào một khoảng tắt hết 0,1–0,5 s rồi tới cú va: chỉ 1–2 lần mỗi phim, tối đa 1 riser mỗi 30 s.
- Tiếng thiết kế nằm trên tối đa 70 % số cú cắt; khoảng một nửa số cú cắt không có gì, để nhịp nhạc và tiếng của cảnh sau tự gánh.
- Không dùng cùng một tiếng chuyển cảnh hai lần liền nhau. Cú va đầy đủ chỉ cho khoảng 5 mốc cấu trúc của cả phim; các chỗ còn lại dùng cú nhẹ hơn.

**Tôn trọng nạn nhân bằng tiếng** (bổ sung cho luật cứng, vốn mới nói về hình): **không đặt tiếng nổ, riser, tiếng vút lên hình
dân thường, nạn nhân hay cảnh tang thương.** Những hình đó do tiếng phòng hoặc im lặng gánh.
Áp cho các cảnh "chấm sáng tắt dần" và cảnh đổ nát sau bão.

**Im lặng là một sự kiện:** phải có gì đó kết thúc nó (nhịp gõ nhanh dần, một cú cuối, một đuôi), rồi để tiếng phòng thật nhỏ.
Không bao giờ để số 0 tuyệt đối, vì im bặt cứng nghe như lỗi.

**Mối nối nền:**
- Nền vắt qua cú cắt với crossfade 0,8 s; tiếng khô thì cắt theo hình (10–20 ms).
- Không gian mới vào sớm 0,3–1,5 s (J-cut).
- Nền nhảy mức tại cú cắt ≤ 4 LU, trừ khi kịch bản muốn thế.
- Lớp dài không bắt đầu trong vòng 0,3 s quanh cú cắt.

**Nhạc:**
- Mỗi đoạn một bản chạy liền, không bao giờ dừng cụt. Mô-típ 3–5 nốt, mỗi lần quay lại thì đổi (thưa hơn, xuống, lên).
- Đoạn nói nhiều kéo dài thì dùng một hình lặp lớn dần.
- Ở 30 fps, chọn tempo để một phách bằng số khung tròn: 90, 100, 112,5 hoặc 120 BPM (20, 18, 16, 15 khung), khi đó mọi mốc trên lưới phách rơi đúng khung.
- Trước khi làm nhạc, lập bảng phối: đoạn × nhạc cụ, ai chơi ở đâu, rồi soát xem có chồng vai hay lặp lớp không.

**Đo theo cảnh, không chỉ cả bài:** −14 LUFS cả bài vẫn có thể giấu một cảnh to hơn hẳn. Cờ cảnh lệch quá 3 LU so với trung vị
các cảnh, và cảnh có tỉ phần 2–5 kHz cao hơn trung vị quá 3 dB (tiếng chói). Sửa, hoặc ghi rõ là có chủ ý.

**Nhờ anh nghe:** bot đo được nhưng không nghe được. Mỗi lần giao bản trộn, ghi rõ các giây cần nghe (từng chuyển cảnh, cảnh to
nhất, các câu then chốt, cảnh bị cờ) và xin anh nghe một lần bằng tai nghe, một lần bằng loa điện thoại.

## 5. Kịch bản tiếng Anh (B1)

**Bản đồ tò mò** (phim từ 5 phút), làm thành bảng trong khung sườn: mỗi câu hỏi ghi giây mở và giây trả.
Không quá 2 câu hỏi lớn mở cùng lúc; cứ 60–90 s có một cú lộ hoặc cú ngoặt; không trả lời điều gì trước khi người xem muốn biết.

**2–4 khoảnh khắc then chốt mỗi phim** (câu luận đề, con số nặng nhất, cú ngoặt, hình cuối). Mỗi khoảnh khắc được giữ trên hình
bằng thời gian đọc + 1,5 s, có khoảnh khắc tiếng riêng (nền rút đi, một cú trầm hoặc một nốt ngân, rồi đuôi), và mọi thứ xung
quanh lùi lại. Đưa danh sách này ra ở cổng B1 như một mục riêng.

**Đoạn kết giữ giây của nó:** sau câu cuối, phim dài trên 3 phút có 6–10 s cho hình đứng, thẻ, im lặng hoặc đuôi tiếng.
Không bóp đoạn kết cho vừa thời lượng.

**Phép thử chú thích:** câu đọc nào chỉ gọi tên cái đang có trên hình thì bỏ, hoặc lật thành điều hình không nói được
(con số, nguyên nhân, quá khứ, điều tương phản).

**Mật độ lời** cho phim tài liệu có người dẫn: 110–140 chữ/phút, đã tính cả đoạn giữ. Số đo của kênh mẫu cùng ngách thắng số này.

**Chữ nghe như máy viết** (soát trên kịch bản tiếng Anh trước khi thu giọng):
- **Câu sáo cấm:** *in a world where · little did they know · nothing would ever be the same · and then everything changed ·
  against all odds · every moment counts · a story of hope/courage · a testament to · the rest is history · one thing is certain ·
  it's not about X, it's about Y*. Phim thảm hoạ đặc biệt hay mắc *little did they know* và *nothing would ever be the same*.
- **Từ thổi phồng:** *pivotal, seamless, tapestry, vibrant, breathtaking, whispers, dance(s)*.
- Mẫu "not X but Y" phủ nhận điều không ai nói: chỉ nói vế sau.
- Mở đầu dàn dựng: *imagine…, let's…, here's the thing*. Câu hỏi tu từ hướng vào người xem.
- **Gạch ngang dài (—) trong lời đọc và chữ trên hình:** thay bằng dấu phẩy, chấm, hai chấm hoặc xuống dòng.
- Danh sách ba danh từ trừu tượng; kết bằng khẩu hiệu.
- Ngoại lệ: lời trích nguyên văn của người thật hoặc tên riêng thì giữ.

**Hai lượt trước khi đưa anh:** đọc to và bấm giờ theo tốc độ giọng Max (giọng kể chuyện 1,5–2,0 chữ/s, điềm tĩnh 2,0–2,5),
rồi cắt 30 % chữ. Giữ bản đã cắt trừ khi mất nghĩa, và ghi số chữ trước → sau.

## 6. "Bồi thẩm" chấm nhanh (thêm vào B8)

Đi kèm QC độc lập, không thay nó. Người chấm trả lời sáu câu, mỗi câu kèm mốc giây và một câu giải thích:
1. **Móc:** 2 giây đầu có chủ thể đang hành động không? Nếu không, hình gì sẽ làm được?
2. **Khoảnh khắc đỉnh:** ở đâu, có đánh mạnh hơn mọi thứ quanh nó không?
3. **Chung chung:** khung nào có thể thuộc về bất kỳ phim nào (hàng mẫu, trông như đồ làm sẵn)?
4. **5 giây yếu nhất:** ở đâu, vì sao (đứng, lặp, khó hiểu, quá dài)?
5. **Tiếng trên hình:** ba cú cắt hoặc cú va lớn nhất có tiếng nhấn không?
6. **Chữ:** câu hay thẻ nào đọc như máy viết?

Sau đó chọn **tối đa 3 chỗ sửa**, chỗ lớn nhất trước. Mỗi chỗ ghi mốc giây, đổi gì, đổi bao nhiêu (bằng số). Ít nhất một chỗ sửa
phải nâng độ "wow", không chỉ đánh bóng. Chấm một điểm cho cả bản, có mốc neo: 5 = sinh viên, 6 = hàng mẫu, 7 = chuyên nghiệp
chắc tay, 8 = agency cao cấp, 9 = vào vòng giải. Bản nháp đầu thường được 5–7.

## 7. Học thêm từ EditAtlas `sound-design` (đã cài sẵn trên máy, bản 0.4.2)

Nguồn: `~/.claude/skills/sound-design/references/taste.md`. Theo ghi chú của skill, các số này đo trên 9 reel SFX đã hoàn thiện
cùng thử nghe mù (số của skill real-sfx của Clipwing). Đó là phim ngắn, nên với phim dài mình chỉ lấy hàng "có giọng gánh".
- **Mật độ tiếng khi giọng gánh phim:** 1,5–8 cử chỉ tiếng mỗi 10 s, khoảng trống tới 8 s vẫn được. Các tiếng cách nhau dưới
  80 ms tính là một cử chỉ. Thước này dùng được để đo B6.
- **Cú lớn tối đa ba lớp** (va + đuôi vút + mảnh vụn), không dùng một file thật to. Tiếng nặng chỉ trên khoảng 1/3 số cử chỉ.
- **Một file không dùng quá hai lần** trong phim, vì lặp sẽ lộ thư viện. Dùng các bản đánh số khác nhau của cùng họ tiếng.
- **Mức đỉnh theo vai** (trước khi chỉnh mức chung): va, nổ −6 dBFS · vút −12 · foley −14 · riser −14 (neo ở điểm kết)
  · chuông −15 · tự nhiên −24 · không khí (khi là một tiếng, không phải nền) −28. Khi có giọng gánh, cả lớp SFX đặt khoảng 8 LU
  dưới độ to của phim.
- **Mono:** tiếng có hai kênh trái phải triệt nhau mất ≥ 6 dB khi nghe bằng loa điện thoại. Kiểm bản trộn sau khi gập về mono.
- `beat_grid.py` đo tempo và từng phách của bản nhạc (sai lệch đo được dưới 16 ms), dùng cho đặt cắt theo nhạc ở B6.
- `check.py` đo vị trí thật của từng tiếng trong bản render và cờ tiếng lệch quá 1 khung.

**⛔ Thư viện tiếng EditAtlas (2.362 file) chưa được dùng cho kênh.** Kiểm 15/11/2026: repo `EditAtlas/sfx` không có file giấy
phép, README không nói gì về giấy phép, mã tiếng mang tiền tố `mi`, `fs` (có vẻ gom từ nhiều nguồn khác nhau). Kênh có kiếm tiền
và luật cứng cấm âm thanh có bản quyền, nên chỉ dùng **công cụ** của skill (đo, đặt, kiểm), còn tiếng thì lấy từ kho CC0 và
ElevenLabs đã có trong `docs/tai-su-dung.md`. Chỉ đổi khi EditAtlas công bố giấy phép từng file.

**EditAtlas còn 4 skill chưa cài:** `video-breakdown` (mổ video mẫu: chuyển cảnh, chuyển động máy, chữ và thời gian chữ trên
hình, nhịp, cú nhấn tiếng), `video-check` (soát lỗi file trước khi giao: khung đen, đứng hình, giật, tiếng tắt cụt; người chấm
không biết plan), `transcribe`, `editable-export`. Hai skill đầu hợp với việc đo Dark Horizon và cổng B8. Muốn cài thì quét an toàn trước.

**`ffmpeg-skill`** (kajisho5, MIT, đã cài): 42 lệnh FFmpeg có hợp đồng JSON (cắt, ghép, phụ đề, đo độ to, xuất theo nền tảng,
`check.py --platform`). Mình đã có `reelcrew check` và chuỗi master riêng, nên chỉ dùng khi cần một thao tác lẻ. Không có luật nghề mới.

## 8. Việc tiếp theo đề xuất (chưa làm)

Đều 0 credit:
1. B5 El Reno: đo lại các cảnh có máy trôi với máy tắt (mục 1, ⚠).
2. Trước B6: đo hai chỗ **[LỆCH]** (mức cú nhấn, độ vượt) trên 3 video Dark Horizon.
3. Thêm vào `tools/kiem/`: soát chữ máy viết cho kịch bản tiếng Anh (câu sáo, gạch ngang dài); phân tán độ dài cảnh trong
   `dem-cat-canh.py`; đo độ to theo cảnh cho bản trộn.
4. Mẫu `soat-tieng.md` (bảng soát sự kiện) cho B6, kèm thước mật độ 1,5–8 cử chỉ / 10 s của mục 7.

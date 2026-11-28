# Điện ảnh có hồn — cẩm nang cho phim 3D người khối

Viết ngày 05/11/2026 từ bộ tư liệu khoá CineSchool của Trần Đức Viễn, đọc trên bản giải nén ở `studio/out/tu-lieu-tdv/`.
Cẩm nang này **bổ sung** `docs/tinh-hoa-what-if.md` (luật nghề đã có: cắt bằng đổi cỡ cảnh, nhân vật diễn ít, đổi biểu cảm
qua cái chớp, lấy đà, giữ, vượt rồi lắng). Ở đây mỗi nguyên lý thành một luật đo được bằng tham số của rig
(`studio/src/engine3d/person.tsx`), của máy (`Stage cam`) và của điểm cắt. Phim chạy 30 khung/giây; mọi số khung tính theo đó.
Báo cáo áp vào tập LieShrink: `plans/reports/co-hon-261105-lie-shrink.md`.

**Bậc diễn của rig (thêm 05/11/2026, đã kiểm bằng ảnh `Cast3DPoses`).** Cẩm nang này dùng các tên sau:
- `Pose3.gaze: [yaw°, pitch°]`: ánh mắt độc lập với đầu, trượt trên mặt, kẹp ±22° / ±14°. Đây là cách viết "ánh mắt" trong
  mọi luật dưới đây. `face.look` cũ chỉ dịch mắt 0,012 mỗi đơn vị, quá nhỏ để đọc; mọi chỗ ghi `look [x, y]` (thang −1..1)
  dịch thành `gaze ≈ [x·22, y·14]`.
- `Pose3.shrug` 0..1 (vai nhô 6 cm), `rollL/rollR` độ (xoay cánh tay trên quanh trục: khoanh tay = `arm [38,14,112]` +
  `roll 62`; tay đặt lên ngực = `arm [30,6,120]` + `roll 55`), `breath` −1..1.
- Ánh nhìn có đích: `aim(p, base, target, t, at)` (mắt tới trước 3 khung, đầu theo sau 4 khung, thân xoay khi lệch > 40°;
  gọi lồng để nhìn đi rồi nhìn về), `eyePoint(p, base)` cho máy POV đặt đúng tầm mắt. Hướng: yaw của `gaze`, `headYaw`,
  `rotY` cùng chiều, + là bên phải của chính nhân vật (phải khung khi nhân vật quay mặt về máy).
- `weight` −1..1 (dồn trọng tâm một chân), `handL/handR` 'fist' | 'flat' | 'point'; mặt: `lid` 0..1 (mí liên tục),
  `browL/browR` −1..1, `smileSide` −1..1, miệng `'press'` (mím). Miệng nói theo từ: `talkWords(t, shot, từ đầu, từ cuối)`.
- Máy: `camPath(t, [{ f, pos, at, fov }, …])` (đứng ở mỗi key, chỉ chạy giữa hai key có động cơ), `handheld(cam, t, seed)`.
- Màu cả tập: `defineEpisode(..., { tones: { tên: { black, mid, white, sat, amount } }, tone: 'tên' })` (grade tách tông ở
  `studio/src/engine/tone.tsx`, áp lên cả khung 3D); thử tông khác lúc render bằng `--props '{"tone":"tên"}'`. Chọn tông bằng số
  đo trên video đối thủ trước (mẫu: `plans/reports/mau-261105-xu-huong-palette.md`), không theo cảm giác.
- `Actor`: tự thở mặc định (`breathe` = 1; 1.6 hồi hộp; 0 nín thở), `blinks=[khung…]` đặt từng cái chớp có chủ ý (mỗi cái
  4 khung) cộng thêm nhịp nền `blinkAt`. Cận mặt có bản đồ chớp riêng thì tắt nhịp nền bằng `rhythm={false}`.
  Chớp chậm có chủ đích (luật 3.1) vẫn làm bằng `face.eyes` `half` → `closed` → `half` trong key.

## 0. Nguồn và mã viết tắt

| Mã | Tư liệu (gói `.skill`, file) |
|---|---|
| AD | `acting-direction-prompt` bản TDV, `SKILL.md` |
| AD-body / AD-inner / AD-scene / AD-slap / AD-reg | `references/body_instrument.md`, `inner_life_to_prompt.md`, `scene_architecture.md`, `slapstick_timing.md`, `style_registers.md` |
| KB | `kich-ban-pro` bản TDV, `SKILL.md`; KB-ck `checklist_xem_lai_canh.md`; KB-pp `plant_and_payoff.md`; KB-3h `cau_truc_3_hoi.md`; KB-mt `mo_ta_canh_quay.md`; KB-dl `viet_dialogue.md` |
| KB-TH | `kich-ban-pro` bản tổng hợp: "Checklist tự-sửa" A–D; KB-gag `gag-slapstick-g1-g9.md`; KB-hook `hooks.md` |
| SD | `short-drama-vertical` bản TDV (mục "Công thức 4 lớp" diễn xuất, "Diễn xuất slapstick") |
| SB | `storyboard-prompt-vi`: bảng cảm xúc → góc, sáng, tiêu cự, bố cục; mục raccord đạo cụ |
| SE | `seedance2-video-prompt-vi`: bảng chuyển động máy, "board vẽ khoảnh khắc nào", tốc độ trong shot |
| PV | `sketch-board-vi Dung Chung 3d Previz`: "sketch là luật" |
| CC | `cartoon-character-design` + `references/pixar-characters.md` |
| RC | `tham-khao-raccord/README.md`, `transcript.txt`, khung `frames-sheet.jpg`: Set Bible, trục 180°, bookmark máy |

**Hai bản cùng tên khác nhau ở đâu.**
- `acting-direction-prompt`: bản tổng hợp chỉ có `SKILL.md` (không kèm `references/`), nâng Seedance 2 → 2.5 (≤30 s mỗi prompt,
  cảnh dài cắt ở điểm chuyển shot, khung cuối = khung đầu prompt sau) và thêm 5 quy tắc viết: đừng giải thích hiển nhiên, đừng
  nhắc shot trước, ngoài khung thì nói hướng ("looks right") thay vì tên, không văn xuôi, lý lẽ nội tâm để trong ngoặc vuông
  chứ không đưa vào lệnh. Quy tắc thứ ba chính là kỷ luật hướng nhìn của mục 5 dưới đây.
- `kich-ban-pro`: bản TDV có 9 file tham chiếu + ví dụ; bản tổng hợp chỉ giữ 2 file (`hooks.md`, `gag-slapstick-g1-g9.md`) nhưng
  thêm "Checklist tự-sửa" 13 câu (A1–A6, B1–B3, C1, C3, D1–D2) đúc từ các vòng sửa phim Pipo–Buro.
- `short-drama-vertical`: bản tổng hợp bỏ mục "Công thức 4 lớp" (muốn / cản / nội tâm / chuyển trạng thái) và khối style
  Shadow Wolf. Mục 4 lớp là xương sống của mục 1 dưới đây, nên lấy từ bản TDV.
- `seedance`: bản tổng hợp thêm "viết gọn, prompt là lệnh", trần 30 s, `@tên file` chỉ ghi một lần, shot không có board phải tự
  tả tiền cảnh và hậu cảnh.

Tư liệu viết cho AI tạo video (Seedance, Kling). Ở pipeline này ta là "AI": ta tự đặt từng khung. Vì thế mọi chỉ dẫn "đừng để
AI tự quyết" dịch thành "đừng để hàm mặc định quyết" (`blinkAt` đều nhịp, `easeInOut` cho mọi thứ, máy trôi tuyến tính).

## 1. "Hồn" là gì, nói cho đo được

Người xem tin nhân vật **đang nghĩ**. Niềm tin đó đến từ ba thứ: (a) mỗi cử động có nguyên nhân thấy hoặc nghe được, xảy ra
**trước** nó; (b) máy nhìn như một người có quan tâm, chỉ dịch chuyển khi có lý do; (c) cắt theo ý nghĩ của nhân vật
(ánh nhìn, hành động), không theo đồng hồ lời đọc. Triết lý gốc của AD: AI cần biết nhân vật đang nghĩ gì, không cần biết
nó sẽ làm gì. "Vô hồn" có dấu hiệu đo được: chớp mắt theo máy đếm, phản ứng trước kích thích, mọi khớp cùng bắt đầu một
khung, máy trôi đều từ khung 0, mắt nhìn thẳng ống kính khi lẽ ra nhìn người kia.

## 2. Đời sống bên trong → tham số rig

**Luật 2.1 — Bảng 4 dòng trước khi đặt key** (SD "Công thức 4 lớp"; AD Bước 1; KB-ck câu 21, 23, 31). Mỗi nhân vật có mặt
trong cảnh ghi một dòng chú thích ngay trên hàm shot:
`MUỐN: <động từ> · CẢN: <gì> · TRONG: <1–2 từ> · A→B: <trạng thái đầu> → <trạng thái cuối> · VỠ: <chi tiết nhỏ, nếu có>`.
Muốn là động từ ("giấu cơn đói", "giữ bạn khỏi bị làm phiền"), không phải tính từ ("buồn"). Nếu A = B thì cảnh phẳng (KB
nguyên tắc 9: cảm xúc đầu cảnh phải khác cuối cảnh) — hoặc cắt, hoặc gán cho cảnh một thay đổi.

**Luật 2.2 — Đặt nguyên nhân, không đặt kết quả** (AD nguyên tắc 1; AD-inner "Magic If"). Mỗi key đổi trạng thái phải trỏ về
một kích thích trong cảnh (tiếng tick, chữ trong lời kể, vật, ánh nhìn người kia) xảy ra **4–12 khung trước** key đó.
Ghi `// vì <kích thích>@<khung>` cạnh key. Kiểm: không có key phản ứng nào nằm trước kích thích của nó.

**Luật 2.3 — Cơ thể trước, mặt sau** (AD nguyên tắc 4; AD-body thứ tự vai → tay → hơi thở → đầu → mắt → mặt). Vai dùng
`shrug`; hơi thở dùng `breathe`/`breath`. Một thay đổi cảm xúc đi theo tầng, so le **2–4 khung** mỗi tầng:
`lean/tilt/y/shrug` → `armL/armR/roll` → `headPitch/Yaw/Roll` → `gaze` → `eyes/brow/mouth`.
Không để `face` đổi trước thân. Không quá 3 tầng đổi cùng một khung.

**Luật 2.4 — Bảng dịch thân thể cho rig** (AD-body bảng vai, tay, hơi thở, đầu; AD-inner bảng objective). Limb = `[vung trước, dạng ra, gập khuỷu]`.

| Trạng thái | Tham số gợi ý (cộng thêm vào pose nền) |
|---|---|
| Căng, phòng thủ, nén | `lean −2..−4`, hai tay `dạng 2–4`, `khuỷu 25–40` (khép sát người), `y +0.005`, thở biên độ 0 (nín) |
| Buông, thua, nhẹ nhõm | `lean +6..+10`, `dạng 8–12`, `khuỷu 5–10`, `headPitch +12..+20`, một hơi thở ra `y −0.008` trong 20–30 khung |
| Thu mình, xấu hổ | `lean +8`, hai tay `vung 20–30, khuỷu 60–90` (tay chập trước bụng), `headPitch +15`, `gaze [0, −11]` |
| Kiêu, che đau | `lean −4..−6`, `headPitch −8..−14` (cằm nâng), khoanh tay |
| Hướng về ai (quan tâm, thuyết phục) | `rotY` xoay về phía họ 5–10°, `lean +4..+6`, `headYaw` đi trước thân 3–4 khung |
| Muốn thoát | thân xoay ra 10–20° trong khi đầu vẫn ở lại; dồn trọng tâm `x ±0.02` về phía lối ra |
| Hơi thở | nhịp nền là `Actor breathe` (tự chạy); nín thở = biên độ 0 trong 15–30 khung; hít vào trước câu khó: `y +0.006`, `lean −1` trong 6–8 khung |

**Luật 2.5 — Thay lời bằng hành động** (AD nguyên tắc 5; AD-body "action substitution"; KB-ck câu 17). Nhân vật ở đây diễn
câm, nên mỗi câu cảm xúc trong lời kể cần một hành động tay hoặc vật cụ thể. Mẫu mạnh nhất cho tình thương bị kìm: tay
đưa về phía người kia rồi **dừng cách 4–6 cm, không chạm**, rút về (AD-body).

**Luật 2.6 — Subtext: nói A, thân muốn B** (AD-inner bảng subtext). Một nụ cười che điều khác: miệng `smile`, mắt vẫn `open`
(không `happy`), giữ **lâu hơn bình thường 8–12 khung** và quá yên; cái rò rỉ (`brow: 'sad'` 4–6 khung) chỉ lộ ở mép
một động tác quay đi.

**Luật 2.7 — Điểm vỡ là một chi tiết nhỏ** (AD-inner "Crack point"; AD-scene beat D). Không vỡ vì cú lớn; vỡ vì một vật,
một vạch, một thói quen. Thân lộ trước mặt: hơi thở vấp hoặc tay khựng, rồi mới đến mắt.

**Luật 2.8 — Phản ứng nghịch lý nhưng nhất quán** (AD nguyên tắc 3; AD-inner "Contradiction matrix"). Trước mỗi phản ứng lớn,
hỏi: nhân vật này có lý do gì để **không** phản ứng như dự đoán? Phản ứng tốt nhất thường phẳng hơn kỳ vọng.
Cảnh then chốt dựng sẵn bản A (chuẩn) và bản B (nghịch lý) bằng một cờ trong code; chọn sau khi xem cả hai (AD Option A/B).

## 3. Mắt và chớp mắt

**Luật 3.1 — Bản đồ chớp bắt buộc cho mọi cận mặt** (AD Bước 3B; AD-body 5E). `blinkAt` (cứ 97 khung chớp 3 khung) chỉ là nền
cho nhân vật ở hậu cảnh. Mọi `close`, `medium` có cảm xúc phải ghi danh sách chớp theo beat:

| Trạng thái não | Chớp | Dạng trên rig |
|---|---|---|
| Đang phát (nói, ra lệnh, nói dối) | không chớp | giữ `open` |
| Đang nhận (nghe) | nhịp thường | nền 90–120 khung/lần |
| Đang cảm (cảm xúc chiếm, mắt xuống) | không chớp | `gaze [±4, −8]` |
| Chuyển ý, quyết xong | 1 chớp chậm có chủ đích | `half` 2 khung → `closed` 5–8 khung → `half` 2 khung |
| Phản xạ (vấp, đau, giật mình) | chớp nhanh | `closed` 2 khung |
| Vừa xử lý xong tin nặng, ngay sau nói dối | loạt chớp | 2–3 lần `closed` 2 khung, cách nhau 4–6 khung |
| Mặt nạ vỡ | chớp bất kiểm soát đầu tiên sau quãng dài không chớp | `closed` 3 khung sau ≥ 60 khung mở |

Luôn ghi kèm **chất mắt**: không chớp + mắt mềm (`brow: 'sad'`, ánh long lanh) ≠ không chớp + mắt cứng (`brow: 'down'`).

**Luật 3.2 — Đổi biểu cảm giấu trong cái chớp** (bổ sung luật cũ của tinh-hoa). Ánh mắt rời đi (`gaze` lệch 7–13°) **6–10 khung
trước**, chớp, đổi `face` trong lúc mắt nhắm, mở ra ở trạng thái mới, rồi ánh mắt quay lại 4–8 khung sau. Mẫu cho câu nội tâm:
6–10 khung lấy đà (hít vào) → mắt rời → chớp ngay trước khung đổi biểu cảm → giữ.

**Luật 3.3 — Mẫu "nói dối"** (hai biến thể, chọn theo người nói) (AD-body 5D: khi nói dối chớp giảm, ngay sau đó chớp dồn). Người nói dối: không chớp
suốt câu (`noBlink`), ánh mắt trượt khỏi người nghe một lần (`gaze` lệch 9–13° lên chéo), tiếng tick rơi, đóng băng 6–10 khung, rồi
loạt 2–3 chớp. Hài thì phóng to loạt chớp và cú khựng; lời nói dối thương yêu thì chỉ còn một chớp chậm và một động tác quay
về việc đang làm. Hai biến thể phải cùng lõi để người xem nối được chúng: "bịa" (liếc lên chéo, không chớp, đóng băng, loạt
chớp; người nói dối không biết mình lộ) và "thương" (không liếc, không loạt chớp; sau câu ánh mắt rời xuống 8–12 khung rồi
về việc tay đang làm). Ai làm biến thể "thương" trước là gieo cho người làm sau.

**Luật 3.4 — Hướng mắt là quy ước diễn, không phải khoa học.** AD-body dùng bảng "eye accessing cues" (lên trái nhớ, xuống phải
cảm). Bảng đó gốc NLP, chưa được kiểm chứng; chỉ giữ ba quy ước dễ đọc: nhìn xuống = cảm, xấu hổ; mất tiêu điểm (`gaze [0,0]`
khi đầu hơi lệch người kia) = đang ở trong ký ức; nhìn đi rồi quay lại = đang quyết.

**Luật 3.5 — Ống kính không phải người kia.** Nhìn thẳng ống kính chỉ dùng khi máy đứng đúng vị trí mắt người được nói tới
(POV). Còn lại ánh nhìn đi sát mép ống kính, phía người kia đứng (mục 5).

## 4. Nhịp diễn

**Luật 4.1 — Khuôn 6 nhịp cho gag** (AD-slap; AD Bước 4): bình thường → gieo → **lấy đà 0,5–1 s** (thân thấy trước khi đầu
biết) → sự kiện → **đóng băng 0,5–1 s** → phản ứng theo hướng khó đoán → nút chốt. Ở nhịp cắt nhanh của phim này rút còn:
lấy đà 6–10 khung, đóng băng 8–15 khung. Cái đóng băng mới là chỗ bật cười (AD-slap: khoảng trống tạo tiếng cười).

**Luật 4.2 — Khuôn 5 nhịp cho drama** (AD Bước 4; AD-scene 5-beat): trước cảnh → cố nén (thân thấy nỗ lực) → điểm vỡ (chi tiết
nhỏ) → rò rỉ không chủ ý → dư âm. Dư âm giữ **≥ 12 khung** trước khi cắt.

**Luật 4.3 — Bảng thời lượng (30 khung/s).**

| Việc | Khung |
|---|---|
| Lấy đà động tác nhỏ / vừa / lớn | 3–5 / 6–10 / 10–15, ngược chiều động tác chính 20–40% biên độ |
| Giữ lúc nhận ra | hài 8–15; drama 12–24 (luật cũ "giữ 2 khung" là mức tối thiểu cho cú giật, không đủ để đọc ý nghĩ) |
| Vượt rồi lắng | vượt 4–8%, lắng trong 6–10 khung |
| So le giữa các tầng cơ thể | 2–4 |
| Gợn sóng đám đông | 3–5 khung mỗi người, từ gần ra xa (SD "cascade reaction") |
| Câu khó nhất | tách riêng; 1 hơi hít 6–8 khung trước; chữ cuối "khó ra" (AD xử lý thoại) |

**Luật 4.4 — Đăng ký diễn theo đoạn phim** (AD-reg; SD "mức amplify theo vai"). Phần hài: người kể và "bạn" là người thẳng
(100%, tự nhiên); người nói dối có lời phóng 120–130%; đám đông 140–150% và gợn sóng, không đồng loạt. Phần cái giá: chuyển
dần sang tiết chế. Phần bếp đêm: Method — nén nhiều hơn bung, tĩnh là sức mạnh, vi biểu cảm. Mẹ không bao giờ được phóng đại.
Một nhân vật chỉ đổi đăng ký khi câu chuyện đổi (AD-reg "mixing registers").

**Luật 4.5 — Leo thang, không lặp ngang** (KB-TH B1; AD-scene running gag). Gag lặp ba lần: lần 1 lập mẫu, lần 2 xác nhận và
mạnh hơn, lần 3 bẻ mẫu. Mỗi lần tăng một tham số đo được (biên độ khựng, số chớp, độ lệch mắt).

**Luật 4.6 — Thân leo thang, mặt đứng yên** (KB-gag G8 "luật Droopy"). Nhân vật chịu trận giữ mặt phẳng; cái tăng là thân, đạo cụ,
thẻ số. Cho đúng một lần vỡ mặt trong tập, dành cho beat đắt nhất.

**Luật 4.7 — Không lắc lư nền.** Một dao động sin chồng lên đầu, thân, tay cho "có sống" là bệnh vô hồn số một: nhân vật như
nổi trên nước và vẫn trôi đúng lúc phải đóng băng. Hơi thở đã có sẵn (`Actor breathe`). Nếu cảnh rộng cần thêm sống: biên độ
đầu ≤ 0,8°, thân ≤ 0,6°, chu kỳ ≥ 90 khung, và bằng 0 trong mọi cửa sổ đóng băng hay giữ. Cái làm cảnh sống là ý nghĩ: ánh mắt
đổi đích, tay đổi việc, trọng tâm dồn, mỗi thứ có nguyên nhân (luật 2.2). Cổng M6 (`kiem-dien-xuat.py`) đo diễn trên tư thế,
nhưng không phân biệt được lắc nền với diễn: người soát phải grep thêm (QC tiêu chí 15).

## 5. Ngôn ngữ máy

**Luật 5.1 — Chọn máy từ cảm xúc một từ** (SB "Bảng tra suy luận", 4 câu: khoảnh khắc gì, cảm xúc một từ, ai trên cơ ai, tông gì).
Ghi một dòng `// MÁY: <cảm xúc> → <góc>, <tiêu cự>, <chuyển động>, vì …` trên mỗi shot.

| Cảm xúc | Góc | Tiêu cự (fov dọc trong Three.js) | Bố cục |
|---|---|---|---|
| Áp đảo, tự mãn | thấp, máy ngang gối | 35 mm (fov 38) | chủ thể 1/3, chiếm 2/3 khung khi đối diện người yếu |
| Nhỏ bé, cô đơn, bị bỏ lại | cao 30–45° | 28–35 mm (fov 46–38) | lệch mép, khoảng trống lớn đè xuống |
| Còn phẩm giá dù yếu | hơi thấp | 40–50 mm (fov 33–27) | AD: góc thấp cho người đang yếu vẫn còn sức |
| Sốc, thời gian dừng | ngang mắt, khoá cứng | 50 mm (fov 27) | chính giữa (phá 1/3 có chủ đích) |
| Thân mật, đối thoại | ngang mắt, qua vai | 50–85 mm (fov 27–16) | hai cận đối xứng qua trục |
| Cô lập nội tâm | ngang mắt, xa | 85–135 mm (fov 16–10), lùi máy 1,7–2,5 lần | nền tối, một vũng sáng |
| Hài hình thể | ngang | 35–50 mm (fov 38–27) | mọi thứ nét, gag phải thấy hết (SB bảng C) |
| Bất ổn | nghiêng 3–8° | tuỳ | chỉ khi thế giới nhân vật đang lệch |

Quy đổi cảm biến 35 mm: `fov = 2·atan(12/f)` → 24 mm 53°, 28 mm 46°, 35 mm 38°, 50 mm 27°, 85 mm 16°, 135 mm 10°.
Pipeline không có độ sâu trường (EffectComposer không chạy dưới Remotion, ghi trong `stage.tsx`), nên "cô lập" phải làm bằng
ống dài + nền tối + `Shade` tiền cảnh, không trông vào nhoè hậu.

**Luật 5.2 — Chuyển động máy phải có động cơ** (AD "camera phục vụ inner life, không trang trí"; SE "1 shot = 1 chuyển động chính").
Máy đứng yên cho tới khi có lý do: nhân vật bắt đầu làm, quay đầu, hoặc một câu chạm. Bắt đầu chuyển động **2–6 khung sau**
động cơ, ease-in 8–12 khung. Đẩy vào cảm xúc phải gần như không thấy: tổng quãng ≤ 8–10% khoảng cách máy–chủ thể trên cả
shot (AD: "push-in cực nhẹ", nói to thì làm quá). Không trôi tuyến tính từ khung 0, kể cả ở cảnh hài. Khi máy trôi thật sự
cần (cảnh lập bối cảnh), trần ≤ 3% quãng mỗi giây; cú nhấn hài (đẩy nhanh vào mặt) gói trong 4–6 khung rồi đứng. Viết bằng
`camPath` và ghi `// vì <động cơ>@<khung>` ở key bắt đầu chuyển động.

**Luật 5.3 — Máy theo vòng cảm xúc** (AD-scene). Cảm xúc đang dâng → các cảnh liên tiếp gần dần; đổ vỡ → cắt ra rộng (cô đơn trong
không gian); khép lại → về toàn lập cảnh hoặc cận cực lớn một chi tiết.

**Luật 5.4 — Độ cao máy là độ cao của người đang nhìn.** POV của ai thì máy đặt ở mắt người đó: lấy bằng `eyePoint(p, base)`
của rig, không tính theo chiều cao người thật (thang của rig khác: ở LieShrink "bạn" 156 cm có mắt ở 1,51; mẹ 160 ở 1,55;
mẹ 150 ở 1,45). Cặp cận nghịch giữa người cao và người thấp: cận người thấp nhìn hơi xuống
3–6°, cận người cao nhìn hơi lên 3–6°. Ở phim đo chiều cao, chính độ cao máy kể chuyện.

**Luật 5.5 — Tốc độ thay đổi trong shot, không gắn nhãn cho cả shot** (SE "tốc độ"). Vào nhanh để có năng lượng, chậm đúng beat
đỉnh bằng co giãn đồng hồ cảnh; ghi mốc khung chuyển tốc.

## 6. Raccord và dựng

**Luật 6.1 — Set Bible cho mỗi bối cảnh dùng ≥ 3 shot** (RC mục 2 và 4: đơn vị mét, một nhân vật làm thước, vùng hành động có tên,
bookmark máy theo timecode, mục "gag phụ thuộc"). Với Three.js, đó là một khối chú thích ở đầu file set: toạ độ từng vùng,
đường trục, phía đặt máy, danh sách đạo cụ cố định và trạng thái theo thời gian. Ý gốc của RC: mọi góc nhìn cùng một cảnh
3D thì không thể sai raccord — pipeline này đã có lợi thế đó, chỉ cần không phá nó bằng cách dời đồ, dời người giữa shot.

**Luật 6.2 — Trục 180°** (RC "giữ A luôn trái khung, B phải"). Vẽ đường nối hai người; máy chỉ ở một phía. A trái, B phải trong
mọi shot hai người, OTS, cận nghịch. Vượt trục chỉ khi (a) thấy máy đi qua trục trong một shot, hoặc (b) chèn một cảnh trung
lập (đúng trục, cận vật) và ghi `// vượt trục có chủ đích`.

**Luật 6.3 — Khớp ánh nhìn.** Trong cặp cận nghịch, A nhìn sang phải khung, B nhìn sang trái khung; lệch dọc theo chênh chiều cao.
Ánh nhìn đi sát mép ống kính phía người kia (`gaze` yaw ±3–7°, hoặc `aim` vào `eyePoint` của người kia), không vào thẳng ống kính (luật 3.5). Kiểm bằng ảnh: hai
khung đặt cạnh nhau, hai ánh nhìn phải "gặp" nhau ở khe giữa.

**Luật 6.4 — Hướng chuyển động trên màn hình giữ nguyên qua cắt** (đi trái → phải thì cảnh sau vẫn trái → phải), trừ khi có
cảnh trung lập. Vật được đẩy cũng tính (cái đĩa).

**Luật 6.5 — Cắt theo hành động.** Bắt đầu động tác 3–6 khung trước điểm cắt, cảnh sau tiếp đúng pha (cùng tư thế, cùng vận tốc),
không lặp lại khung đầu động tác. Đổi cỡ cảnh ≥ 2 bậc hoặc đổi góc ≥ 30° để cắt không giật.

**Luật 6.6 — Cắt theo ánh nhìn.** Nhân vật nhìn → ánh mắt dừng 4–8 khung → cắt sang thứ họ thấy (insert, POV). Thứ tự này là
cách duy nhất để người xem "nghĩ cùng" nhân vật. Đảo thứ tự (vật trước, mắt sau) dùng cho bất ngờ.

**Luật 6.7 — Cắt trên âm thanh** khi là cú lật (KB-gag G5: mạnh hơn và rẻ hơn cắt trên hình). Ở phim này: tiếng tick.

**Luật 6.8 — Trạng thái liên tục** (KB-ck câu 18; RC lỗi "mũ cối"; SB raccord đạo cụ). Mỗi cảnh ghi trạng thái đầu và cuối của
người (ngồi, đứng, cầm gì, nhìn đâu) và đồ (vị trí đĩa, nắp, điện thoại úp hay ngửa, thẻ số). Trạng thái đầu shot sau = cuối
shot trước, trừ khi có cắt thời gian.

**Luật 6.9 — Khung key vẽ khoảnh khắc nào** (SE "board vẽ đầu, giữa hay cuối"). Ghi rõ khung key của storyboard là đầu, đỉnh hay
cuối hành động; soát diễn xuất trên lưới khung, không chỉ trên khung key.

**Luật 6.10 — Ngừng và im** (KB nguyên tắc 5: drama chậm, nhiều lặng; luân phiên thoại – lặng). Sau câu chạm, giữ hình 12–24 khung
không đổi gì lớn; trong lặng phải có một vi chuyển động có nguyên nhân (hơi thở, ánh đèn, hơi cơm), không đứng hình chết.

**Luật 6.11 — Lặp lại có biến** (KB-pp callback; KB-TH "vòng tròn và callback"). Cùng một hành động trở lại ở cuối thì khoá **cùng
máy, cùng bố cục**; chỉ đổi một thứ. Người xem đọc ý nghĩa ở chỗ khác nhau.

## 7. Kịch bản cảm xúc dịch ra hình

- **Gieo xa, gặt muộn** (KB nguyên tắc 6; KB-pp: cách nhau ≥ 30% thời lượng, có đánh lạc hướng ở giữa). Vật gieo phải có mặt
  trong khung ở lần gieo, cùng vị trí, cùng màu, để lần gặt nhận ra ngay.
- **Cảm xúc phải được trả trước** (KB nguyên tắc 10: muốn 1 giây payoff cần ≥ 10 giây setup). Mỗi giây im lặng ở cao trào cần
  các khoảnh khắc nhỏ đã đặt trước đó.
- **Mỗi cảnh là một chuyện nhỏ** (KB nguyên tắc 9; KB-ck câu 9, 14): đầu cảnh nối cảnh trước, cuối cảnh khác đầu, dẫn sang cảnh sau.
- **Tương phản là sức mạnh** (KB nguyên tắc 8): cú chuyển hài → nghiêm đặt ở một cắt, không trượt dần.
- **Hình cuối là bằng chứng của thay đổi** (KB-3h "Final image"): không cần lời, hình phải khác hình mở cùng loại.
- **Luật thế giới chạy hai lần mới thành luận đề** (KB-gag G7); **hook phải đứng được khi tắt tiếng** (KB-TH A6).
- **Chi tiết lạ để xa, mờ, ít** (KB-TH D1); trung tâm khung sạch cho cảm xúc chính.
- **Người nghe quan trọng hơn người nói** (AD-scene "listening performance"): cắt sang người nhận lời nói dối, không chỉ người nói.

## 8. Thiết kế phục vụ diễn

- Hình khối kể tính cách trước khi cử động (CC bước 2–3: tròn hiền, vuông cứng, tam giác sắc); với rig chung, phân biệt bằng
  tư thế nền (`lean`, `headPitch`, độ dạng tay) và một đạo cụ riêng.
- **Prop arc** (CC bước 7; pixar-characters "Carl và huy hiệu"): đạo cụ đi qua tay nhiều người kể quan hệ (áo khoác, đĩa cơm,
  điện thoại). Theo dõi ai cầm vật ở mỗi cảnh trong bảng trạng thái (luật 6.8).
- **Bất đối xứng có lịch sử** (CC bước 6): một dấu vết nhỏ thay cho một câu thoại (chỏm tóc dựng của "bạn", vạch bút chì trên tường).

## 9. Tóm: bảy điều làm nên hồn

1. Mỗi cử động có nguyên nhân đặt trước nó. 2. Thân đi trước mặt. 3. Chớp mắt có nghĩa, không theo đồng hồ. 4. Có lấy đà, có
đóng băng, có dư âm. 5. Máy là một người quan tâm: cao bằng mắt ai, động khi có lý do. 6. Cắt theo ánh nhìn và hành động,
giữ trục. 7. Lặp lại có biến để người xem tự đọc ý.

## 10. Tiêu chí QC có hồn

Người soát độc lập chấm từng tiêu chí: Đạt / Chưa. Tập đạt khi ≥ 13/15 Đạt và không trượt tiêu chí có dấu ★.
"Lưới" = lưới khung chuyển động (`kiem-chuyen-dong`) hoặc xuất khung mỗi 2–3 khung quanh beat.

| # | Tiêu chí | Soát trên | Cách chấm |
|---|---|---|---|
| 1 ★ | Mỗi cảnh có nhân vật ghi bảng 4 dòng và A ≠ B | mã nguồn | Đếm cảnh thiếu dòng hoặc A = B: 0 |
| 2 ★ | Không phản ứng nào đến trước kích thích | lưới | Với mỗi tick hoặc chữ chạm: key phản ứng đầu tiên rơi 4–12 khung sau |
| 3 | Thân đổi trước mặt, các tầng so le 2–4 khung | lưới | Ở 5 beat lớn nhất, `face` đổi sau thân |
| 4 ★ | Mọi cận mặt có bản đồ chớp; không cận nào chớp theo nhịp 97 khung | mã + lưới | Không thấy `blinkAt` mặc định ở cảnh close có cảm xúc |
| 5 | Đổi biểu cảm giấu trong một cái chớp, có ánh mắt rời trước | lưới | Không khung nào nhảy biểu cảm khi mắt đang mở |
| 6 | Có lấy đà trước động tác lớn và giữ 8–24 khung lúc nhận ra | lưới | Đo trên 5 động tác lớn nhất |
| 7 | Mẫu nói dối nhất quán: không chớp trong câu, đóng băng, chớp sau tick | video | Mọi tick đều có; mẹ dùng bản tiết chế |
| 8 ★ | Trục 180° giữ ở mọi cảnh hai người | ảnh key | Bảng "ai bên nào": không ô nào đổi phía không ghi chú |
| 9 ★ | Ánh nhìn khớp trong cặp cận nghịch, lệch dọc đúng chênh chiều cao | ảnh cạnh nhau | Hai ánh nhìn gặp nhau ở khe giữa |
| 10 | Cắt theo hành động / ánh nhìn ở mọi điểm cắt có người | video | Đếm cắt "lạnh" (không hành động, không ánh nhìn, không âm) trong đoạn drama: ≤ 2 |
| 11 | Máy chỉ chuyển khi có động cơ; đẩy vào ≤ 10% quãng | mã + video | Không cảnh drama nào máy trôi từ khung 0 không lý do |
| 12 | Độ cao máy và tiêu cự khớp cảm xúc ghi trong dòng `MÁY` | mã + ảnh | Cận cảm xúc dùng fov ≤ 20, hoặc fov 24–28 khi máy đã chạm tường sau (bù bằng `Shade` tiền cảnh), hoặc lý do ghi rõ |
| 15 ★ | Không lắc lư nền; người diễn chứ không phải máy | mã + M6 | grep `Math.sin(t` trên tư thế người chính: chỉ còn hơi thở hoặc biên độ trong trần luật 4.7; cổng M6 `kiem-dien-xuat.py` mã 0 |
| 13 ★ | Trạng thái liên tục: ngồi/đứng, vị trí đồ, số đĩa, thẻ số | ảnh key + lưới | Không lỗi nào giữa hai cảnh liền nhau |
| 14 | Lặp lại có biến: các cặp callback cùng máy, khác một thứ | ảnh cạnh nhau | Khác biệt duy nhất đọc được trong 2 s |

Mẫu bảng "ai bên nào" (dán vào báo cáo QC): `cảnh | người trái khung | người phải khung | máy ở phía | ánh nhìn trái→? phải→?`.

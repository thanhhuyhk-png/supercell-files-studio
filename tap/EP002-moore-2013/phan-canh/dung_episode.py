"""B3 EP002: dựng studio/src/episodes/EP002-moore-2013/episode.json + words.json từ kịch bản bản 9 và mốc chữ của bản thu.

python tap/EP002-moore-2013/phan-canh/dung_episode.py      (từ gốc dự án)

- Danh sách cảnh gốc viết tay bên dưới (CANH), mỗi cảnh có loại: canh (bối cảnh), ban_do (bản đồ), the (thẻ chữ/số).
- Nhát cắt gốc neo vào chữ đầu câu (hoặc chữ chỉ định) bằng chỉ số câu; chữ neo được đổi sang cue "chữ#n" của plan.py.
- Nhát dài hơn TRAN giây được chẻ: chèn cảnh chi tiết "<id>i" ở chữ gần giữa nhất (ưu tiên sau dấu phẩy), rồi quay lại cảnh gốc.
"""
import json, re, sys, pathlib

sys.stdout.reconfigure(encoding='utf-8')
R = pathlib.Path(__file__).resolve().parents[3]
SLUG = 'EP002-moore-2013'
TAP = R / 'tap' / SLUG
EP = R / 'studio' / 'src' / 'episodes' / SLUG
EP.mkdir(parents=True, exist_ok=True)
FPS, LEAD = 30, 2
DAY_A, DAY_B = 294.0, 330.0   # giây: phễu vào nam OKC → tới gần Moore (cắt dồn)

GIU = 'hình 2.5D chuyển động liên tục (camera đẩy/trượt, lớp parallax, chi tiết đổi trong cảnh), không phải ảnh đứng'
GIU_LANG = 'giữ có chủ đích: khoảng lặng tưởng niệm, chấm sáng mờ dần chậm, không cắt'
AS = {
    'bao': 'ánh sáng bão: nền xanh than #0D1F26, viền teal #3FD1C7 từ phía tây (bảng `bao_toi`)',
    'chieu': 'nắng chiều thứ Hai ấm, bóng dài (bảng `chieu_yen`)',
    'danh': 'chớp ngược sáng sau phễu, mưa hạt, rung máy (bảng `cu_danh`)',
    'hud': 'tự phát sáng (đồ họa HUD teal/amber trên nền tối)',
    'cuu': 'trời sau bão sáng dần, đèn cứu hộ xanh–đỏ nhẹ (bảng `cuu_ho`)',
    'niem': 'bình minh hồng nhạt, mềm, không nguồn gắt (bảng `tuong_niem`)',
    'dem': 'chấm sáng ấm trên nền trời tối trơn',
}

# id: (size, angle, set, ý đồ, ánh sáng, loại)
CANH = {
    # Đoạn 1 — mở lạnh
    'M1': ('cận', 'chính diện', 'màn đen, đồng hồ số', 'mốc ngày giờ ở giây 0: MONDAY · MAY 20, 2013 · 3:01 PM', 'hud', 'the'),
    'M2': ('trung cảnh', 'ngang mắt', 'văn phòng NWS Norman trên đồng cỏ, màn hình phát cảnh báo', 'chữ TORNADO EMERGENCY gõ từng chữ trên màn hình trong phòng, không cắt sang thẻ trống', 'bao', 'canh'),
    'M3': ('toàn cảnh', 'hơi thấp', 'bầu trời bão trên đồng bằng', 'hai ngày mờ "MAY 3, 1999" · "MAY 8, 2003" hiện trong tầng mây (không gắn nhãn MOORE)', 'bao', 'canh'),
    'M4': ('toàn cảnh', 'chéo cao 45°', 'phố Moore 2D (khuôn CanhPho), mây hạ thấp', 'thành phố đã hai lần bị đánh: một Moore bình thường, sẵn sàng', 'bao', 'canh'),
    'M5': ('trung cảnh', 'hơi thấp', 'sân sau nhà, nắp hầm trú viền teal', 'hơn 3.000 hầm trú gia đình: nắp hầm nhân lên khắp các sân', 'chieu', 'canh'),
    'M6': ('cận', 'ngang mắt', 'cột còi báo động trên phố, radar phản chiếu', 'cảnh báo tới sớm', 'bao', 'canh'),
    'M7': ('toàn cảnh', 'chính diện', 'trời tối trơn', '24 chấm sáng trang trọng (không ghim bản đồ)', 'dem', 'canh'),
    'M8': ('trung cảnh', 'chéo thấp', 'ba bóng công trình trong mưa: nhà, trường, cửa hàng', 'nơi người mất: nhà ở là phần lớn; trường, cửa hàng, cơ sở kinh doanh', 'bao', 'canh'),
    'M9': ('toàn cảnh', 'ngang mắt', 'phố trong mưa, một khoảng trống giữa hai nắp hầm teal', 'tên phim THE SHELTER GAP đặt trên cảnh: khoảng trống giữa cảnh báo và chỗ trú', 'bao', 'canh'),
    # Đoạn 2 — 1999, 2003, 2010
    'H1': ('toàn cảnh', 'từ trên xuống', 'bản đồ trung + tây nam Oklahoma', 'gần 60 lốc mọc dần trong một buổi chiều', 'hud', 'ban_do'),
    'H2': ('trung cảnh', 'từ trên xuống nghiêng', 'bản đồ đường lốc 1999 (theo NWS)', 'đường 38 dặm kẻ dần: Bridge Creek → TN OKC → bắc Moore → Del City → Midwest City', 'hud', 'ban_do'),
    'H3': ('cận', 'chính diện', 'màn hình CRT cũ trong văn phòng NWS 1999', 'Tornado Emergency 1999 trên màn hình đời cũ', 'hud', 'canh'),
    'H4': ('trung cảnh', 'chéo thấp', 'xe radar Doppler di động trên đường quê, phễu ở chân trời', 'đo gió trên 300 mph trong phễu', 'bao', 'canh'),
    'H5': ('toàn cảnh', 'ngang mắt', 'thang F0–F5 đặt trên nền mây', 'F5 là bậc cao nhất; thang theo thiệt hại, vùng F5 dưới 1%', 'bao', 'the'),
    'H6': ('toàn cảnh', 'chéo cao 45°', 'khu nhà di động Bridge Creek', 'khu nhà di động bị xóa sạch (hư hại liền mạch, không người)', 'danh', 'canh'),
    'H7': ('trung cảnh', 'ngang mắt', 'nền nhà trống, ô tô bị cuốn trên đồng', 'nhà trượt khỏi móng, khoảng chục ô tô bị cuốn 1/4 dặm', 'danh', 'canh'),
    'H8': ('toàn cảnh', 'từ trên xuống', 'bản đồ vùng đô thị Oklahoma City', 'lốc F5 đầu tiên ghi nhận vào vùng đô thị OKC', 'hud', 'ban_do'),
    'H9': ('toàn cảnh', 'chính diện', 'trời tối trơn', '36 chấm sáng trang trọng; số người bị thương bằng chữ nhỏ', 'dem', 'canh'),
    'T1': ('toàn cảnh', 'ngang mắt', 'mây bão chiều 8/5/2003 trên Moore', 'bốn năm sau: lốc mạnh trở lại; dự báo trước nhiều ngày', 'bao', 'canh'),
    'T2': ('cận', 'chéo thấp', 'đồng hồ trên tường một cửa hàng ở Moore', '5:10 PM, đếm 21 phút cảnh báo ngay trên cảnh', 'bao', 'canh'),
    'T3': ('cận', 'chính diện', 'màn hình văn phòng NWS 2003', 'thêm một Tornado Emergency', 'hud', 'canh'),
    'T4': ('trung cảnh', 'từ trên xuống', 'bản đồ đường lốc 2003 (theo NWS)', 'Moore → nam OKC → Midwest City', 'hud', 'ban_do'),
    'T5': ('trung cảnh', 'chéo thấp', 'phố Moore sau lốc 2003, trời quang', 'nhiều người bị thương, không ai thiệt mạng', 'cuu', 'canh'),
    'T6': ('toàn cảnh', 'từ trên xuống', 'bản đồ nam Moore, đường lốc 2010', 'EF4 năm 2010; nhãn thang EF thay F từ 2007', 'hud', 'ban_do'),
    'K1': ('toàn cảnh', 'chéo cao 45°', 'bản đồ Oklahoma', 'chấm teal phòng an toàn mọc khắp bang tới ≈ 10,000', 'hud', 'ban_do'),
    'K2': ('trung cảnh', 'từ trên xuống', 'phố Moore nhìn từ trên, sân nhà có nắp hầm', 'phóng vào Moore: 3,000+ hầm trú gia đình đăng ký', 'chieu', 'canh'),
    # Đoạn 3 — 20/5 trước cú đánh
    'D1': ('toàn cảnh', 'từ trên xuống', 'bản đồ dự báo trung Oklahoma, chấm Shawnee', 'lốc EF4 hôm trước; dự báo đã cảnh giác nhiều ngày', 'hud', 'ban_do'),
    'D2': ('toàn cảnh', 'ngang mắt', 'phố Moore chiều thứ Hai (CanhPho)', 'một ngày thường của thành phố 58.000 dân', 'chieu', 'canh'),
    'D3': ('cận', 'chéo thấp', 'bàn làm việc, màn hình thư điện tử trong văn phòng quản lý khẩn cấp', 'email 8 giờ sáng: lốc có thể trùng giờ tan học', 'chieu', 'canh'),
    'D4': ('trung cảnh', 'hơi thấp', 'bãi xe buýt vàng đứng yên trước trường (không tên)', 'học khu quyết định không chạy xe buýt, giữ học sinh trú tại trường', 'chieu', 'canh'),
    'D5': ('trung cảnh', 'ngang mắt', 'lối đón học sinh, xe ra vào', 'nhiều phụ huynh đã đón con, vẫn còn người tới', 'chieu', 'canh'),
    'D6': ('toàn cảnh', 'từ trên xuống nghiêng', 'đồng bằng, hai khối khí khô–ẩm gặp nhau', 'dryline: mây tháp mọc dọc đường ranh; một cơn gần Chickasha mạnh lên', 'bao', 'canh'),
    'D7': ('cận', 'chính diện', 'radio thời tiết trên bếp một ngôi nhà', 'cảnh báo lốc 2:40 bao gồm Moore', 'bao', 'canh'),
    'D8': ('trung cảnh', 'chéo cao 45°', 'phố, bốn cột còi xếp hàng', 'báo nhầm ở Moore 1/4, toàn quốc 3/4: con số đặt trên cảnh', 'bao', 'the'),
    'D9': ('toàn cảnh', 'chéo thấp', 'đồng cỏ phía tây Newcastle', 'phễu chạm đất 2:56', 'danh', 'canh'),
    'D10': ('trung cảnh', 'ngang mắt', 'phễu trên đồng, đồng hồ đếm trên cảnh', '16 phút sau cảnh báo; tới Moore là 36 phút', 'danh', 'canh'),
    'D11': ('cận', 'chéo thấp', 'phễu dày lên, màn hình NWS phản chiếu chớp', 'mạnh lên trong vài phút; Tornado Emergency 3:01', 'danh', 'canh'),
    'D12': ('trung cảnh', 'hơi thấp', 'cột còi báo động, sóng âm vòng tròn', 'còi kêu 6 lần từ 2:40 tới 3:20', 'bao', 'canh'),
    'D13': ('toàn cảnh', 'chéo cao 45°', 'phố Moore yên tĩnh, đồng hồ chạy (không đồ họa nhấn mạnh)', 'thành phố không có hầm trú công cộng; khuyên trú tại chỗ (trung tính, không đổ lỗi)', 'bao', 'canh'),
    # Đoạn 4 — cú đánh
    'C1': ('toàn cảnh', 'ngang mắt', 'nam Oklahoma City, phễu băng qua', 'phễu tiến về phía tây Moore', 'danh', 'canh'),
    'C2': ('toàn cảnh', 'chéo cao 45°', 'phễu rộng trên khu dân cư, thước 1 dặm đặt trên cảnh', 'rộng hơn 1 dặm, đi trên 20 dặm/giờ', 'danh', 'canh'),
    'C3': ('cận', 'chéo thấp', 'chân phễu, mảnh vỡ xoáy', 'EF5, gió ước trên 200 mph: con số trên cảnh', 'danh', 'canh'),
    'C4': ('trung cảnh', 'hơi thấp', 'trang trại, hai bồn chứa lớn', 'bồn khoảng 10 tấn bị nhấc, rơi cách nửa dặm', 'danh', 'canh'),
    'C5': ('toàn cảnh', 'từ trên xuống', 'bản đồ Moore, ba đường lốc', 'đường 2013 cắt một phần đường 1999; 1999 và 2003 nằm phía bắc', 'hud', 'ban_do'),
    'C6': ('trung cảnh', 'ngang mắt', 'ba vệt lốc mờ trên trời', '"vì sao lại là Moore": nguồn không trả lời — chỉ ghi số lần', 'bao', 'canh'),
    'S1': ('toàn cảnh', 'từ trên xuống', 'mặt bằng trung tính, hai ô "SCHOOL" (không tên) trong dải lốc', 'hai trường tiểu học: một ngoài ranh giới, một trong Moore', 'hud', 'ban_do'),
    'S2': ('trung cảnh', 'ngang mắt', 'hành lang trường trống, đèn khẩn cấp', 'không trường nào có phòng xây làm hầm trú', 'bao', 'canh'),
    'S3': ('cận', 'chéo thấp', 'lớp học, ghế trống', 'nhiều học sinh đã được đón', 'bao', 'canh'),
    'S4': ('trung cảnh', 'chéo cao 45°', 'hành lang, bóng học sinh cúi tư thế an toàn (không mặt)', 'trú theo kế hoạch, phần lớn ở hành lang bên trong', 'bao', 'canh'),
    'S5': ('cận', 'ngang mắt', 'cửa nhà vệ sinh, bóng giáo viên dẫn trẻ', 'phút chót chuyển vào nhà vệ sinh ở cả hai trường', 'bao', 'canh'),
    'S6': ('toàn cảnh', 'chéo thấp', 'trường thứ nhất sau bão, trời sáng dần', 'thiệt hại EF5, trường hư gần hết; mọi người bên trong sống sót', 'cuu', 'canh'),
    'S7': ('toàn cảnh', 'ngang mắt', 'mái trường xa mờ trong mưa (không dựng cảnh sụp)', 'một phần khu trú định sẵn ở trường thứ hai sập: hình trung tính', 'bao', 'canh'),
    'S8': ('đặc tả', 'hơi thấp', 'trời tối trơn', '7 chấm sáng nhỏ đứng yên, mờ dần thật chậm; nhạc rút', 'dem', 'canh'),
    'S9': ('trung cảnh', 'từ trên xuống', 'dãy nhà quanh trường trong mưa nhẹ', '9 chấm sáng trong các mái nhà gần trường', 'dem', 'canh'),
    'B1': ('toàn cảnh', 'chéo thấp', 'bệnh viện 2D, khu nhà một–hai tầng nối nhau', 'phễu tới bệnh viện duy nhất của thành phố lúc 3:20', 'danh', 'canh'),
    'B2': ('cận', 'ngang mắt', 'vỏ kính vỡ, nước tràn hành lang', 'khung giữ, vỏ ngoài vỡ, bệnh viện ngừng hoạt động', 'danh', 'canh'),
    'B3': ('trung cảnh', 'chéo cao 45°', 'bệnh viện sau bão, khung còn đứng', 'không ai ở đó thiệt mạng', 'cuu', 'canh'),
    'C7': ('toàn cảnh', 'từ trên xuống nghiêng', 'xa lộ I-35, nhà phía đông', 'qua I-35, hẹp lại, vẫn phá nhà', 'danh', 'canh'),
    'C8': ('toàn cảnh', 'ngang mắt', 'đông nam OKC, phễu nhấc lên, vệt 14 dặm phía sau', 'lốc tan lúc 3:35 sau khoảng 40 phút', 'cuu', 'canh'),
    'C9': ('trung cảnh', 'chéo cao 45°', 'đống đổ nát khu dân cư, số liệu đặt trên cảnh', 'hơn 1.100 tòa nhà; 24 người; khoảng 2 tỷ USD', 'cuu', 'canh'),
    # Đoạn 5 — chỗ trú nói gì
    'F1': ('trung cảnh', 'ngang mắt', 'đội khảo sát (bóng người, mũ bảo hộ) trên đổ nát', 'hai đội liên bang khảo sát nơi trú và cái gì đứng vững', 'cuu', 'canh'),
    'F2': ('toàn cảnh', 'từ trên xuống', 'sơ đồ ba công trình: hai trường, bệnh viện', 'NIST: cả ba không có phòng an toàn, không có tầng hầm', 'hud', 'the'),
    'F3': ('trung cảnh', 'chéo thấp', 'hành lang trường đổ nát', 'khu hành lang định sẵn hư hại nặng', 'cuu', 'canh'),
    'F4': ('cận', 'hơi thấp', 'phòng nhỏ tường gạch bê tông cốt thép còn đứng giữa đổ nát', 'phòng nhỏ bên trong đứng vững hơn hành lang', 'cuu', 'canh'),
    'F5': ('toàn cảnh', 'chéo cao 45°', 'phố sau bão, vài sân có phòng an toàn viền teal', 'FEMA: hơn 100 phòng an toàn trong hoặc gần đường lốc', 'cuu', 'canh'),
    'F6': ('cận', 'ngang mắt', 'phòng an toàn trên mặt đất trong nhà đã sập, cửa đóng', 'phòng xây đúng chuẩn giữ người, kể cả trên mặt đất', 'cuu', 'canh'),
    'F7': ('trung cảnh', 'chéo thấp', 'gia đình (bóng người) bước ra từ phòng an toàn', 'xây sau lốc 1999, sống sót 2013 ngay trong đó', 'cuu', 'canh'),
    'F8': ('cận', 'chéo thấp', 'mặt ngoài phòng an toàn ở Newcastle, mảnh kim loại cắm vào tường', 'cách xây quan trọng: tường có lỗ rỗng, kim loại xuyên qua; gia đình vẫn sống (không mặt cắt tường kiểu EP001)', 'cuu', 'canh'),
    'F9': ('đặc tả', 'hơi thấp', 'cửa và khóa hầm cũ', 'điểm yếu cụ thể: cửa, khóa không đủ chắc', 'cuu', 'canh'),
    'F10': ('trung cảnh', 'từ trên xuống', 'nắp hầm sàn gara, ô tô đậu đè lên, nước đọng', 'hầm sàn gara có thể ngập hoặc bị xe chắn', 'cuu', 'canh'),
    'F11': ('trung cảnh', 'ngang mắt', 'đội cứu hộ cầm bảng danh sách hầm đăng ký', 'đăng ký hầm giúp cứu hộ biết chỗ kiểm trước', 'cuu', 'canh'),
    'F12': ('cận', 'chéo cao 45°', 'nắp hầm teal mở ra, ánh sáng', 'nơi có hầm xây đúng, hầm giữ người', 'cuu', 'canh'),
    'F13': ('trung cảnh', 'ngang mắt', 'ngôi nhà thường trong gió (không mặt cắt)', 'nhà thường thiết kế chỉ cỡ gió EF1', 'bao', 'canh'),
    'F14': ('cận', 'chéo thấp', 'cửa tủ quần áo khép trong nhà tối, không người; cửa hàng tiện lợi xa trong mưa', 'nhiều người mất ở nhà đã trú trong tủ hoặc bồn tắm; 4 người ở cửa hàng và cơ sở kinh doanh (trung tính)', 'dem', 'canh'),
    'F15': ('toàn cảnh', 'ngang mắt', 'ba bóng công trình: trường, cửa hàng, nhà; ô phòng an toàn để trống', 'không quy chuẩn nào bắt buộc: hầm trú là tự nguyện', 'bao', 'canh'),
    # Đoạn 6 — bài học + tưởng niệm
    'A1': ('trung cảnh', 'chéo cao 45°', 'nhà của "Bạn", lối xuống hầm', 'khi có cảnh báo: tầng hầm, hầm trú, phòng an toàn', 'niem', 'canh'),
    'A2': ('cận', 'ngang mắt', 'phòng nhỏ giữa nhà, tầng thấp nhất, không cửa sổ', 'không có hầm: phòng nhỏ bên trong, xa cửa sổ', 'niem', 'canh'),
    'A3': ('trung cảnh', 'chéo thấp', 'ô tô trên đường dưới mây bão', 'xe hơi không phải nơi an toàn', 'bao', 'canh'),
    'A4': ('cận', 'từ trên xuống', 'nắp hầm sạch, lối ra thông thoáng, phiếu đăng ký', 'đăng ký hầm, giữ lối ra thông', 'niem', 'canh'),
    'A5': ('toàn cảnh', 'ngang mắt', 'bóng người "Bạn" nhìn lên tòa trường học, rồi văn phòng', 'hỏi chỗ an toàn ở nơi mình học, làm', 'niem', 'canh'),
    'N1': ('toàn cảnh', 'chéo thấp', 'phố Moore lúc bình minh', 'bị cảnh báo và bị đánh nhiều lần; 2013 cảnh báo tới sớm hơn nửa giờ; câu hỏi còn lại', 'niem', 'canh'),
    'N2': ('toàn cảnh', 'chính diện', 'trời bình minh trơn (không ghim lên bản đồ Moore)', '36 chấm mờ và 24 chấm giữ sáng nhẹ rồi mờ dần trang trọng', 'niem', 'canh'),
}
GIU_RIENG = {'S8': GIU_LANG, 'N2': GIU_LANG, 'M7': GIU_LANG, 'H9': GIU_LANG}

# Nhát cắt gốc: (cảnh, câu, chữ trong câu)
CAT = [
    ('M1', 0, 0), ('M2', 2, 0), ('M3', 3, 0), ('M4', 4, 0), ('M5', 6, 0), ('M6', 7, 0), ('M7', 8, 0), ('M8', 9, 0), ('M9', 11, 0),
    ('H1', 12, 0), ('H2', 13, 0), ('H3', 14, 0), ('H4', 15, 0), ('H5', 16, 0), ('H6', 18, 0), ('H7', 19, 0), ('H8', 20, 0), ('H9', 21, 0),
    ('T1', 23, 0), ('T2', 25, 0), ('T3', 27, 0), ('T4', 28, 0), ('T5', 29, 0), ('T6', 31, 0), ('K1', 33, 0), ('K2', 34, 0),
    ('D1', 35, 0), ('D2', 37, 0), ('D3', 38, 0), ('D4', 39, 0), ('D5', 40, 0), ('D6', 41, 0), ('D7', 43, 0), ('D8', 44, 0),
    ('D9', 47, 0), ('D10', 48, 0), ('D11', 50, 0), ('D12', 52, 0), ('D13', 53, 0),
    ('C1', 56, 0), ('C2', 57, 0), ('C3', 58, 0), ('C4', 59, 0), ('C5', 60, 0), ('C6', 62, 0),
    ('S1', 65, 0), ('S2', 67, 0), ('S3', 68, 0), ('S4', 69, 0), ('S5', 70, 0), ('S6', 71, 0), ('S7', 73, 0), ('S8', 74, 0), ('S9', 75, 0),
    ('B1', 76, 0), ('B2', 77, 0), ('B3', 78, 0), ('C7', 79, 0), ('C8', 80, 0), ('C9', 81, 0),
    ('F1', 84, 0), ('F2', 85, 0), ('F3', 87, 0), ('F4', 88, 0), ('F5', 90, 0), ('F6', 92, 0), ('F7', 93, 0), ('F8', 94, 0),
    ('F9', 97, 0), ('F10', 99, 0), ('F11', 100, 0), ('F12', 101, 0), ('F13', 103, 0), ('F14', 105, 0), ('F15', 107, 0),
    ('A1', 110, 0), ('A2', 111, 0), ('A3', 112, 0), ('A4', 113, 0), ('A5', 114, 0), ('N1', 118, 0), ('N2', 121, 0),
]
KHONG_CHE = {'S8', 'N2'}   # giữ trọn: khoảng lặng tưởng niệm

# ---------------------------------------------------------------- chữ, câu
raw = json.loads((TAP / 'giong' / 'words_raw.json').read_text(encoding='utf-8'))
words = [{'w': x['w'], 's': x['s'], 'e': x['e']} for x in raw]
cau, cur = [], []
for i, x in enumerate(words):
    cur.append(i)
    if re.search(r'[.?!]["”]?$', x['w']):
        cau.append(cur); cur = []
if cur:
    cau.append(cur)
assert len(cau) == 122, len(cau)
END = words[-1]['e'] + 3.0


def norm(w):
    return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def bat_dau(i):
    return words[i]['s'] - LEAD / FPS


# ---------------------------------------------------------------- chẻ nhát dài
goc = [(c, cau[k][j]) for c, k, j in CAT]
cuts = []   # (shot id, word index)
for n, (c, i) in enumerate(goc):
    j_end = goc[n + 1][1] if n + 1 < len(goc) else None
    t_end = bat_dau(j_end) if j_end is not None else END
    seg = [(c, i)]
    dai = t_end - bat_dau(i)
    t0 = bat_dau(i)
    # nhịp theo số đo Model Link (trung vị ~5 s/cảnh; 60 s đầu ~18 nhát): dày ở mở phim và lúc lốc vào thành phố
    manh = 3.0 if (t0 < 60 or DAY_A <= t0 < DAY_B) else 4.6
    if c not in KHONG_CHE and dai > manh * 1.25:
        import math
        so = math.ceil(dai / manh)
        hi = j_end if j_end is not None else len(words)
        alt = [c + 'i', c]
        last = i
        for m in range(1, so):
            muc = bat_dau(i) + dai * m / so
            cand = [x for x in range(last + 1, hi) if bat_dau(x) - bat_dau(last) >= 1.5 and t_end - bat_dau(x) >= 1.5]
            if not cand:
                break
            # ưu tiên chữ ngay sau dấu phẩy/chấm
            best = min(cand, key=lambda x: abs(bat_dau(x) - muc) - (0.6 if re.search(r'[,.:;]$', words[x - 1]['w']) else 0))
            seg.append((alt[(m - 1) % 2], best)); last = best
    cuts.extend(seg)

# ---------------------------------------------------------------- cảnh (kèm cảnh chèn)
shots = []
dung = {c for c, _ in cuts}
for cid, (size, angle, set_, y, a, loai) in CANH.items():
    shots.append({'id': cid, 'size': size, 'angle': angle, 'set': set_, 'y_do': y, 'anh_sang': AS[a],
                  'giu': GIU_RIENG.get(cid, GIU), 'loai': loai})
    if cid + 'i' in dung:
        shots.append({'id': cid + 'i', 'size': 'đặc tả', 'angle': 'chính diện', 'set': set_ + ' — chi tiết chèn',
                      'y_do': 'chèn chi tiết: con số / vật đang được đọc hiện ngay trên bối cảnh của ' + cid,
                      'anh_sang': AS[a], 'giu': GIU, 'loai': loai})
chua_dung = [c for c in CANH if c not in dung]
assert not chua_dung, chua_dung

# ---------------------------------------------------------------- cue "chữ#n"
edit, prev = [], -1
for k, (c, i) in enumerate(cuts):
    if k == 0:
        edit.append({'shot': c, 'at': 'f:0'}); prev = i; continue
    t = norm(words[i]['w'])
    n = sum(1 for x in range(prev + 1, i + 1) if norm(words[x]['w']) == t)
    edit.append({'shot': c, 'at': t if n == 1 else f'{t}#{n}'})
    prev = i

# ---------------------------------------------------------------- kịch bản + khoa học
md = (TAP / 'ke-hoach' / '03-kich-ban.md').read_text(encoding='utf-8')
script = []
for m in re.finditer(r'^## Đoạn (\d+) — ([^\n]*)\n(.*?)(?=^## Đoạn |\Z)', md, flags=re.M | re.S):
    loi = [re.sub(r'\s*\[#[^\]]*\]', '', l).strip() for l in m.group(3).splitlines()
           if l.strip() and not l.startswith(('HÌNH', '(lặng)', '#'))]
    script.append({'beat': f'{m.group(1)} {m.group(2).strip()}', 'text': ' '.join(loi)})

bang = (TAP / 'ke-hoach' / '02-bang-du-kien.md').read_text(encoding='utf-8')
science = []
for l in bang.splitlines():
    m = re.match(r'^\|\s*(\d+)\s*\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|', l)
    if m:
        n, ten, noi, nguon, tt = (x.strip() for x in m.groups())
        science.append({'id': f'#{n}', 'claim': f'{ten}: {noi}', 'working': tt, 'source': nguon, 'checked': '2026-11-28'})

ep = {
    'id': 'MooreEP002', 'slug': SLUG, 'fps': FPS, 'lead': LEAD, 'tail': 3.0,
    'topic': 'Moore Tornado 2013 — the shelter gap',
    'title': ['MOORE TORNADO 2013', 'THE SHELTER GAP'],
    'voice': {'id': 'Aa6nEBJJMKJwJkCx8VU2', 'model': 'eleven_v4', 'lang': 'en',
              'settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.3, 'use_speaker_boost': True},
              'take': f'tap/{SLUG}/giong (tools/giong/thu-ca-bai.py, 11 khối, (lặng) = 3,0 s)'},
    'script': script, 'shots': shots, 'edit': edit, 'science': science, 'fx': [],
    'sound': {'clips': {}, 'events': [], 'music': {}, 'levels': {}},
}
(EP / 'episode.json').write_text(json.dumps(ep, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
(EP / 'words.json').write_text(json.dumps(words, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'cảnh gốc {len(CANH)}, cảnh tổng {len(shots)}, nhát cắt {len(edit)}, dữ kiện {len(science)}, chữ {len(words)}')

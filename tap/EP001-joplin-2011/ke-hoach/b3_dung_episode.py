"""B3 — dựng studio/src/episodes/EP001-joplin-2011/episode.json từ kịch bản đã thu giọng.

python -I tap/EP001-joplin-2011/ke-hoach/b3_dung_episode.py     (từ gốc dự án)
Đọc: giong/khoi-*.json (văn bản đã đọc), giong/words_raw.json (mốc chữ), ke-hoach/02-bang-du-kien.md (dữ kiện).
Ghi: studio/src/episodes/EP001-joplin-2011/{episode.json, words.json}.
Mỗi nhát cắt = (câu Cnnn hoặc (câu, chữ mở mệnh đề), cảnh). Câu đánh số theo dấu . ? ! : như _tam/cau.txt.
"""
import glob, json, pathlib, re, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[3]
TAP = ROOT / 'tap' / 'EP001-joplin-2011'
SLUG = 'EP001-joplin-2011'
OUT = ROOT / 'studio' / 'src' / 'episodes' / SLUG
OUT.mkdir(parents=True, exist_ok=True)

words = json.loads((TAP / 'giong' / 'words_raw.json').read_text(encoding='utf-8'))
khoi = [json.loads(open(p, encoding='utf-8').read()) for p in sorted(glob.glob(str(TAP / 'giong' / 'khoi-*.json')))]

# ---- câu
cau, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    if re.search(r'[.?!:]$', w['w']) or i == len(words) - 1:
        cau.append(cur); cur = []

# ---- cảnh: id -> (cỡ, góc, bối cảnh, ý đồ, ánh sáng, giữ lâu vì)
CHUYEN = 'hình 2.5D chuyển động liên tục (camera đẩy/trượt, lớp parallax, chi tiết đổi trong cảnh), không phải ảnh đứng'
S = {}
def shot(i, size, angle, set_, y_do, sang, giu=CHUYEN):
    S[i] = {'id': i, 'size': size, 'angle': angle, 'set': set_, 'y_do': y_do, 'anh_sang': sang, 'giu': giu}

BAO = 'ánh sáng bão: nền xanh than #0D1F26, viền teal #3FD1C7 từ phía tây'
CHIEU = 'ánh chiều muộn dịu từ phía tây, trời âm u'
HUD = 'tự phát sáng (đồ họa HUD teal/amber trên nền tối)'
MATCAT = 'ánh sáng bản vẽ kỹ thuật: nền tối, nét trắng, điểm nhấn amber'

shot('O1', 'toàn cảnh chia đôi', 'ngang mắt', 'cửa hàng hộp | nhà gỗ có tầng hầm', 'đặt câu hỏi trung tâm: hai bức tường, hai số phận; đồng hồ 5:34 PM', BAO)
shot('O2', 'toàn cảnh', 'từ trên xuống', 'bản đồ Joplin 2.5D', 'cho thấy đường đi 6 dặm qua thành phố, đơn vị song song', HUD)
shot('O3', 'trung cảnh', 'hơi thấp', 'cửa hàng hộp (không tên, màu trung tính)', 'mái nhấc lên, tường đổ — vế 1 của nghịch lý', BAO)
shot('O4', 'cận', 'mặt cắt ngang', 'nhà gỗ mặt cắt, tầng hầm', 'bóng người "Bạn" an toàn dưới tầng hầm — vế 2', MATCAT)
shot('O5', 'đặc tả', 'chéo thấp', 'lớp soi xuyên tường', 'lời hứa của phim: nhìn xuyên tường', HUD)
shot('Q1', 'toàn cảnh', 'chéo cao 45°', 'bản đồ Joplin đêm', '158 chấm sáng trang trọng, quy mô ở phút 1', 'chấm sáng ấm trên nền đêm')
shot('Q2', 'trung cảnh', 'chính diện', 'dòng thời gian 1953 → 2011', 'lần đầu từ 1953; thiệt hại công trình lớn nhất', HUD)
shot('Q3', 'toàn cảnh', 'chéo cao 30°', 'Joplin trước lốc, ban ngày', 'thành phố 50.000 dân bình thường', 'nắng chiều trong trẻo')
shot('Q7', 'trung cảnh', 'từ trên xuống', 'bản đồ vùng sẽ bị đánh', '4 trên 10 người sống trong vùng', HUD)
shot('Q4', 'trung cảnh', 'chéo thấp', 'địa hình quanh Joplin', 'niềm tin địa hình che chắn (mũi tên giả định mờ)', CHIEU)
shot('Q8', 'cận', 'chính diện', 'thẻ chữ trên nền địa hình', '"no scientific basis" — điều tra bác niềm tin', HUD)
shot('Q5', 'trung cảnh', 'từ trên xuống', 'bản đồ thành phố 1950–2011', '1 lần lốc EF2+ trong thành phố (1971)', HUD)
shot('Q6', 'trung cảnh', 'chính diện', 'thang EF0–EF5', 'giải thích thang EF cho khán giả quốc tế', HUD)
shot('Q9', 'toàn cảnh', 'từ trên xuống', 'bán kính 80 dặm quanh Joplin', '182 lốc EF2+ quanh thành phố', HUD)
shot('W1', 'cận', 'mặt cắt ngang', 'cánh máy bay ↔ mái nhà', 'gieo nguyên lý lực nâng', MATCAT)
shot('W2', 'đặc tả', 'chéo thấp', 'mép mái, mũi tên áp lực', 'lực kéo mái lên — gốc của mọi hư hỏng', MATCAT)
shot('E1', 'toàn cảnh', 'ngang mắt', 'trời Joplin buổi chiều', 'buổi chiều yên ả trước bão', 'nắng chiều, mây cao xa')
shot('E2', 'toàn cảnh', 'từ trên xuống', 'bản đồ tây nam Missouri', 'bậc 1 thang báo động: watch 1:30 PM', HUD)
shot('E3', 'trung cảnh', 'từ trên xuống', 'radar một ô bão', 'bậc 2: lốc lặp lại, 3:48', HUD)
shot('E4', 'cận', 'từ trên xuống', 'đa giác cảnh báo trên Jasper County', 'bậc 3: warning 5:09 rồi 5:17 phủ toàn thành phố', HUD)
shot('E5', 'trung cảnh', 'hơi thấp', 'cột còi ngoài trời', 'còi 5:11; còi chỉ báo "chú ý"', CHIEU)
shot('E6', 'đặc tả', 'chính diện', 'đồng hồ đếm 17 phút', '17 phút báo trước', HUD)
shot('E7', 'trung cảnh', 'chính diện', 'cột so sánh 17 vs 14 phút', 'nhiều hơn trung bình Mỹ 2008', HUD)
shot('E8', 'trung cảnh', 'ngang mắt', 'nhà dân, còi vọng xa', 'câu hỏi: vì sao 17 phút chưa đủ', CHIEU)
shot('E13', 'cận', 'chính diện', 'lịch năm với 1 lần còi', 'cảm nhận báo động giả vs thực tế 1 lần/năm', HUD)
shot('E9', 'cận', 'chéo cao 30°', 'các nguồn tin chồng chéo', 'còi không nói lốc ở đâu; tin trái chiều', HUD)
shot('E10', 'toàn cảnh', 'chéo cao 45°', 'khu dân cư tô "không tầng hầm"', '82% nhà không có tầng hầm', HUD)
shot('E14', 'đặc tả', 'nghiêng nhẹ 10°', 'thẻ chữ', '"No public storm shelters"', HUD)
shot('E12', 'toàn cảnh', 'hơi thấp', 'bóng người nhìn lên trời', 'điều thật sự khiến người ta trú: thấy, nghe lốc', 'trời tối dần, chớp xa')
shot('E11', 'trung cảnh', 'ngang mắt', 'phòng khách của "Bạn"', 'câu hỏi dự đoán: bạn trú ở đâu', 'đèn trong nhà vàng nhạt, cửa sổ xám bão')
shot('S1', 'toàn cảnh', 'chéo cao 45°', 'bản đồ 2.5D, lốc chạm đất', 'đồng hồ chạy từ 5:34, không dừng', BAO)
shot('S2', 'toàn cảnh', 'hơi thấp', 'màn mưa bọc phễu, từ mặt đất', 'không nhìn thấy hình lốc', 'chớp lóe sau màn mưa')
shot('S3', 'trung cảnh', 'chéo cao 45°', 'ranh giới thành phố trên bản đồ', '5:36 → 5:38, vòng còi lần 2', BAO)
shot('S4', 'toàn cảnh', 'chéo cao 30°', 'dãy nhà gỗ, soi xuyên mái', 'đi vào khu nhà gỗ', BAO)
shot('S5', 'trung cảnh', 'mặt cắt ngang', 'bản vẽ đường truyền lực nhà gỗ', 'ĐIỂM CHẬM ①: hỏng ở mối nối', MATCAT, 'điểm quay chậm 0,2x đã chốt ở kế hoạch (30–35 giây), mối nối bung lần lượt')
shot('S6', 'đặc tả', 'chéo thấp', 'mối nối mái–tường, tường–móng', 'chi tiết mối nối tuột', MATCAT, 'thuộc điểm chậm ①, chuyển động chậm liên tục')
shot('S7', 'trung cảnh', 'chéo thấp', 'chung cư gỗ, đai kim loại sáng', 'đai chống bão giữ mối nối', BAO)
shot('S8', 'cận', 'từ trên xuống', 'phòng nhỏ giữa nhà, tầng trệt', '"Bạn" trong phòng trong cùng, mái đã mất', BAO)
shot('S9', 'toàn cảnh', 'từ trên xuống', 'bản đồ: biểu tượng trường, nhà thờ, trạm cứu hỏa', 'lốc quét qua thành phố', HUD)
shot('S10', 'toàn cảnh', 'ngang mắt', 'bệnh viện khu vực (không tên)', 'bệnh viện đứng nhưng tối dần', BAO)
shot('S11', 'trung cảnh', 'chéo thấp', 'mặt đứng vỏ kính bệnh viện', 'ĐIỂM CHẬM ②: khung đứng, vỏ vỡ', BAO, 'điểm quay chậm 0,2x đã chốt ở kế hoạch (30–35 giây), ô kính vỡ dần')
shot('S12', 'cận', 'mặt cắt ngang', 'hệ thống bên trong bệnh viện', 'điện, nước, gas, thông gió, thang máy hỏng', MATCAT, 'thuộc điểm chậm ②, gió lùa dần qua từng hệ thống')
shot('S13', 'đặc tả', 'ngang mắt', 'tầng có kính chống va đập', 'kính chống va đập giữ, kính thường vỡ', BAO)
shot('S14', 'trung cảnh', 'hơi thấp', 'sỏi mái bay', 'sỏi thành mảnh vỡ bay', BAO)
shot('S22', 'cận', 'chính diện', 'thẻ chữ trên mặt đứng bệnh viện', 'câu rào: quy chuẩn chưa yêu cầu vỏ chịu mảnh vỡ', HUD)
shot('S15', 'toàn cảnh', 'chéo thấp', 'cửa hàng hộp (như mở phim)', 'quay lại cửa hàng hộp', BAO)
shot('S16', 'trung cảnh', 'mặt cắt ngang', 'mặt cắt cửa hàng hộp', 'ĐIỂM CHẬM ③: mất mái → tường mất giằng → đổ', MATCAT, 'điểm quay chậm 0,2x đã chốt ở kế hoạch (30–35 giây), chuỗi đổ theo thứ tự')
shot('S17', 'cận', 'chính diện', 'thẻ ngưỡng 115–120 mph | 185–193 km/h', 'câu rào: kết nối đạt quy chuẩn thời đó', HUD)
shot('S18', 'trung cảnh', 'từ trên xuống', 'mặt bằng cửa hàng, khu trú định sẵn', 'khu trú không chọn theo kết cấu', HUD)
shot('S19', 'trung cảnh', 'chéo cao 30°', 'nhà khung thép tiền chế', 'vỏ rách, khung thép đứng', BAO)
shot('S20', 'toàn cảnh', 'từ trên xuống', 'bản đồ, lốc rời thành phố', 'đồng hồ khoảng 5:50', BAO)
shot('S21', 'toàn cảnh', 'chéo cao 45°', 'toàn tuyến 22 dặm', 'quy mô toàn tuyến, rộng tới 1 dặm', HUD)
shot('A1', 'toàn cảnh', 'từ trên xuống', 'thành phố tối, mất điện nước', 'hạ tầng tê liệt', 'đêm, chỉ còn vài đèn khẩn cấp')
shot('A2', 'trung cảnh', 'chéo cao 30°', 'cơ sở trọng yếu sáng đèn lại', 'khôi phục trong 24 giờ', 'đèn khẩn cấp ấm')
shot('A3', 'cận', 'chính diện', 'đồ họa 8/10 trên nền đổ nát mờ', 'hơn 8/10 ca liên quan công trình', HUD)
shot('A4', 'toàn cảnh', 'chéo cao 45°', 'bản đồ biểu tượng nhà hư hại', '7.400+ nhà, trường, nhà thờ, trạm cứu hỏa', HUD)
shot('A5', 'trung cảnh', 'chính diện', 'cột tỷ lệ theo tuổi', 'người 60+ rủi ro gấp khoảng 4 lần', HUD)
shot('A6', 'toàn cảnh', 'mặt cắt ngang', 'chùm radar quét cao 5.000 ft | 1.500 m', 'radar không thấy gió sát đất', MATCAT)
shot('A12', 'đặc tả', 'chính diện', 'phiếu khảo sát thiệt hại, nhãn EF', 'ước gió từ thiệt hại', HUD)
shot('A7', 'trung cảnh', 'chính diện', 'hai cột ước tính gió', 'NWS >200 mph vs điều tra 175 mph ±25%', HUD)
shot('A8', 'toàn cảnh', 'từ trên xuống', 'trường gió tô màu theo cấp EF', 'lõi gió rộng gấp đôi; 90% diện tích ≤ EF3', HUD)
shot('A9', 'cận', 'chéo thấp', 'thẻ chữ trên nền trường gió', 'quy chuẩn khi đó không tính gió lốc', HUD)
shot('A10', 'trung cảnh', 'ngang mắt', 'đường phố, xe, người đang tìm chỗ trú (bóng mờ, không thương tích)', 'rủi ro ngoài trời và trong xe', 'chớp xa, mưa')
shot('A11', 'cận', 'mặt cắt ngang', 'tầng hầm và hầm trú trong nhà', 'nơi đã bảo vệ được người', MATCAT)
shot('L1', 'trung cảnh', 'chính diện', 'chồng 16 khuyến nghị', 'cuộc điều tra kết thúc', HUD)
shot('L2', 'toàn cảnh', 'chính diện', 'ba trụ biểu tượng', 'gió lốc / công trình / cảnh báo', HUD)
shot('L3', 'trung cảnh', 'chéo thấp', 'công trình công cộng trước/sau, nhãn ASCE 7-22 / IBC 2024', 'quy chuẩn mẫu thêm tải trọng lốc', MATCAT)
shot('L4', 'cận', 'chéo cao 30°', 'phòng an toàn bê tông, nhãn ICC 500-2023', 'tiêu chuẩn hầm trú cập nhật', MATCAT)
shot('K1', 'trung cảnh', 'mặt cắt ngang', '"Bạn" xuống tầng hầm / phòng an toàn', 'hướng dẫn trú chính thức', MATCAT)
shot('K2', 'cận', 'từ trên xuống', 'phòng trong cùng tầng thấp nhất', 'nếu không có tầng hầm', MATCAT)
shot('K3', 'trung cảnh', 'ngang mắt', 'chiếc xe, dấu gạch chéo', 'xe không phải chỗ an toàn', CHIEU)
shot('K4', 'toàn cảnh', 'ngang mắt', 'ngôi nhà của "Bạn" chiều tối', 'câu hỏi cho người xem', 'đèn nhà ấm, trời chạng vạng')
shot('K6', 'cận', 'chính diện', 'đồng hồ 17 phút', 'quay về câu hỏi trung tâm', HUD)
shot('K5', 'toàn cảnh', 'từ trên xuống', 'bản đồ Joplin, 158 chấm sáng', 'tưởng niệm, chấm sáng mờ dần trang trọng', 'chấm sáng ấm trên nền đêm',
     'cảnh tưởng niệm cuối, 158 chấm sáng mờ dần chậm theo kế hoạch')

# ---- nhát cắt: (câu số, chữ mở mệnh đề hoặc None, cảnh)
E = [
 (1,None,'O1'),(2,None,'O2'),(3,None,'O1'),(4,None,'O3'),(4,'and','O4'),(5,None,'O3'),(6,None,'O4'),(7,None,'O5'),
 (9,None,'Q1'),(10,None,'Q2'),(13,None,'Q3'),(14,None,'Q7'),(15,None,'Q4'),(17,None,'Q8'),(18,None,'Q5'),(19,None,'Q6'),
 (21,None,'Q5'),(22,None,'Q9'),(23,None,'W1'),(24,None,'W2'),(25,None,'W1'),(26,None,'W2'),
 (27,None,'E1'),(28,None,'E2'),(29,None,'E3'),(30,None,'E4'),(32,None,'E3'),(33,None,'E5'),(34,None,'E4'),(35,None,'E6'),
 (36,None,'E7'),(38,None,'E8'),(39,None,'E5'),(40,None,'E13'),(41,None,'E5'),(42,None,'E9'),(44,None,'E10'),(46,None,'E14'),
 (47,None,'E12'),(49,None,'E11'),
 (50,None,'S1'),(51,None,'S2'),(53,None,'S1'),(54,None,'S3'),(56,None,'S4'),(57,None,'S5'),(60,None,'S6'),(61,None,'S5'),
 (62,None,'S7'),(65,None,'S8'),(68,None,'S9'),(69,None,'S10'),(70,None,'S11'),(74,None,'S12'),(75,None,'S11'),(76,None,'S13'),
 (78,None,'S14'),(79,None,'S22'),(80,None,'S10'),(82,None,'S15'),(83,None,'S16'),(89,None,'S17'),(90,None,'S15'),(91,None,'S18'),
 (93,None,'S19'),(95,None,'S20'),(96,None,'S21'),
 (97,None,'A1'),(98,None,'A2'),(99,None,'A3'),(100,None,'A4'),(102,None,'A5'),(104,None,'A6'),(106,None,'A12'),(107,None,'A7'),
 (109,None,'A8'),(112,None,'A9'),(113,None,'A10'),(114,None,'A11'),
 (117,None,'L1'),(118,None,'L2'),(120,None,'L3'),(123,None,'L4'),
 (124,None,'K1'),(125,None,'K2'),(126,None,'K3'),(127,None,'K4'),(129,None,'K6'),(130,None,'A11'),(131,None,'K5'),
]

def norm(w):
    return re.sub(r"[^\w']", '', w.lower())

cuts = []  # (word index, shot)
for c, tu, sid in E:
    idx = cau[c - 1]
    cuts.append((idx[0] if tu is None else next(j for j in idx[1:] if norm(words[j]['w']) == tu), sid))

# ---- lượt tách nhịp: cảnh > TACH giây (trừ điểm chậm/tưởng niệm) cắt ở chữ sau dấu phẩy, xen cảnh chèn cùng bối cảnh
TACH, MIN_TRUOC, MIN_SAU = 5.0, 2.2, 1.8
# Đợt cắt dồn [ĐO Model Link 2026-11-27: Plainfield/Greensburg 18 nhát ở 60 s đầu, cụm 15–35 nhát/10 s ở cao trào]
DON = [(0, 60), (250, 266)]
def nguong(t):
    return (2.8, 1.2, 1.0) if any(a <= t < b for a, b in DON) else (TACH, MIN_TRUOC, MIN_SAU)
KHONG_TACH = {'S5', 'S6', 'S11', 'S12', 'S16', 'K5'}
def chen(sid):
    if sid + 'i' not in S:
        p = S[sid]
        size, angle = ('cận', 'chéo thấp') if p['size'] == 'đặc tả' else ('đặc tả', 'chính diện')
        if (size, angle) == (p['size'], p['angle']):
            size, angle = 'cận', 'chéo cao 30°'
        S[sid + 'i'] = {'id': sid + 'i', 'size': size, 'angle': angle, 'set': p['set'] + ' — chi tiết chèn',
                        'y_do': 'chèn chi tiết: con số / vật đang được đọc hiện ngay trên bối cảnh của ' + sid,
                        'anh_sang': p['anh_sang'], 'giu': CHUYEN}
    return sid + 'i'

end_t = words[-1]['e']
moi = []
for k, (i, sid) in enumerate(cuts):
    j_end = cuts[k + 1][0] if k + 1 < len(cuts) else len(words)
    moi.append((i, sid))
    t_end = words[j_end]['s'] if j_end < len(words) else end_t
    tach, _, _ = nguong(words[i]['s'])
    if sid in KHONG_TACH or t_end - words[i]['s'] <= tach:
        continue
    last_t, cur = words[i]['s'], sid
    for j in range(i + 1, j_end):
        _, mt, ms = nguong(words[j]['s'])
        if words[j - 1]['w'].endswith((',', ';', ':', '.', '?')) and words[j]['s'] - last_t >= mt and t_end - words[j]['s'] >= ms:
            cur = chen(sid) if cur == sid else sid
            moi.append((j, cur)); last_t = words[j]['s']
cuts = moi

edit, prev = [], -1
for i, sid in cuts:
    n = sum(1 for j in range(prev + 1, i + 1) if norm(words[j]['w']) == norm(words[i]['w']))
    cue = norm(words[i]['w']) + (f'#{n}' if n > 1 else '')
    edit.append({'shot': sid, 'at': 'f:0' if not edit else cue})
    prev = i
used = {e['shot'] for e in edit}
assert used == set(S), (used ^ set(S))

# ---- science từ bảng dữ kiện (chỉ mã đã dùng trong kịch bản)
md = (TAP / 'ke-hoach' / '02-bang-du-kien.md').read_text(encoding='utf-8')
kb = (TAP / 'ke-hoach' / '03-kich-ban.md').read_text(encoding='utf-8')
dung = sorted({int(x) for blk in re.findall(r'\[#[^\]]*\]', kb) for x in re.findall(r'\d+', blk)})
sci = []
for ln in md.splitlines():
    m = re.match(r'^\| ?(\d+) ?\|(.*)\|\s*$', ln)
    if not m or int(m.group(1)) not in dung:
        continue
    o = [x.strip() for x in m.group(2).split('|')]
    sci.append({'id': f'#{m.group(1)}', 'claim': f'{o[0]}: {o[1]}', 'working': o[3] if len(o) > 3 and o[3] else 'trích nguyên văn nguồn',
                'source': o[2], 'checked': '2026-11-27'})

beats = ['1 mở lạnh', '2 quy mô', '2 nguyên lý lực nâng', '3 thang báo động', '3 vì sao chưa trú', '4 chạm đất → 5:38',
         '4 điểm chậm ① nhà gỗ', '4 bệnh viện, điểm chậm ②', '4 cửa hàng hộp, điểm chậm ③', '4 rời thành phố', '5 hậu quả',
         '5 đo gió', '5 nghịch lý trường gió', '5 nơi bảo vệ được người', '6 di sản', '7 hướng dẫn an toàn', '7 tưởng niệm']
ep = {
    'id': 'JoplinEP001', 'slug': SLUG, 'fps': 30, 'lead': 2, 'tail': 3.0,
    'topic': 'Joplin Tornado 2011 — what the buildings told investigators',
    'title': ['JOPLIN TORNADO 2011', '17 MINUTES OF WARNING'],
    'voice': {'id': 'Aa6nEBJJMKJwJkCx8VU2', 'model': 'eleven_v4', 'lang': 'en',
              'settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.3, 'use_speaker_boost': True},
              'take': 'tap/EP001-joplin-2011/giong (tools/giong/thu-ca-bai.py, 17 khối, (lặng) = 3,0 s)'},
    'script': [{'beat': beats[k], 'text': b['text']} for k, b in enumerate(khoi)],
    'shots': list(S.values()), 'edit': edit, 'science': sci, 'fx': [],
    'sound': {'big': [], 'events': []},
}
(OUT / 'episode.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding='utf-8')
(OUT / 'words.json').write_text(json.dumps([{'w': w['w'], 's': w['s'], 'e': w['e']} for w in words], ensure_ascii=False, indent=1), encoding='utf-8')
print(f'{len(S)} cảnh, {len(edit)} nhát cắt, {len(sci)} dòng science, {len(words)} chữ -> {OUT}')

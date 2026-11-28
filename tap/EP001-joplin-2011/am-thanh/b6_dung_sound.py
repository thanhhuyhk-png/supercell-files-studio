"""B6 EP001 — dựng mục "sound" của episode.json: clip (15 ElevenLabs trong kho + âm tự tổng hợp/Earshot qua "file:"),
sự kiện theo mốc chữ/cảnh, nhạc 5 phần nối chéo, mức stem. Sau đó chạy sfx.py (không gọi API vì mọi clip đã có).

python -I tap/EP001-joplin-2011/am-thanh/b6_dung_sound.py     (từ gốc dự án)

Luật đặt:
  - mỗi nhát cắt có 1 tiếng nhỏ (cổng kiem-do-hoa: >= 60 % nhát cắt có âm trong 2 khung): thẻ số → cú trầm, bản đồ → tiếng
    trượt giấy, đoạn cú đánh S → cú va trầm, còn lại → tiếng vút gió khẽ (đỉnh đặt đúng khung cắt).
  - nền theo phần: gió trước bão (O, E), phố yên ban ngày (Q3–Q7), mưa + lốc gầm (S), gió nhẹ (A–L), dế đêm (K, tưởng niệm).
  - kể chuyện: bíp đài thời tiết lúc NWS phát cảnh báo (E4), còi ở lần đọc "sirens" thứ 1 (157,5 s, 5:11) và thứ 4
    (260,0 s, 5:38), kính vỡ S7, mất điện ở chữ "power" đầu (352,3 s).
  - clip yếu khi quét Earshot không dùng: debris_wood (nghe như tiếng lép nhép), power_out (như máy khoan), wind_memorial
    (gần im lặng −59 LUFS); amb_town giữ ở mức thấp, chờ tai người xác nhận không có tiếng trẻ con.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
GOC = Path(__file__).resolve().parents[3]
EPD = GOC / 'studio' / 'src' / 'episodes' / 'EP001-joplin-2011'
ep = json.loads((EPD / 'episode.json').read_text(encoding='utf-8'))
tl = json.loads((EPD / 'timeline.json').read_text(encoding='utf-8'))
src = (EPD / 'shots.tsx').read_text(encoding='utf-8')

# cảnh có thẻ số: dùng <The …> trực tiếp, hoặc cảnh chèn có thẻ trong THE_CHEN
the = set(re.findall(r'^\s{2}([A-Z]+\d+i?): .*<The ', src, re.M))
for k, v in re.findall(r"(\w+i): \['([^']*)'", src):
    if v:
        the.add(k)
the.add('O1i')
bando = set(re.findall(r'^\s{2}([A-Z]+\d+i?): .*<BanDo', src, re.M))
bando |= {s + 'i' for s in bando}  # cảnh chèn của cảnh bản đồ vẫn là bản đồ (phóng gần)
segs = tl['segments']
first = {}
for s in segs:
    first.setdefault(re.match(r'[A-Z]+', s['shot']).group(0), s['shot'])
print('phần → cảnh đầu:', first)

F = lambda p: f'file:library/sfx/tong-hop/{p}'
clips = dict(ep['sound']['clips'])
for k in ('debris_wood', 'power_out', 'wind_memorial'):
    clips.pop(k, None)  # yếu, không dùng (file vẫn trong kho)
clips.update({
    'bed_open': [F('bed_open.wav'), 0], 'bed_tension': [F('bed_tension.wav'), 0], 'bed_hit': [F('bed_hit.wav'), 0],
    'bed_human': [F('bed_human.wav'), 0], 'bed_memorial': [F('bed_memorial.wav'), 0],
    'siren': [F('siren.wav'), 0], 'wx_beep': [F('wx_beep.wav'), 0], 'power_out_tong': [F('power_out_tong.wav'), 0],
    'es_whoosh': [F('es_whoosh_gust.wav'), 0], 'es_sub': [F('es_sub_drop.wav'), 0], 'es_hit': [F('es_rumble_hit.wav'), 0],
    'es_swipe': [F('es_swipe.wav'), 0],
})

ev = []
# ---- tiếng ở mỗi nhát cắt (bỏ nhát đầu khung 0)
seen = set()
for s in segs[1:]:
    sh = s['shot']
    key = f'{sh}#{sum(1 for x in segs if x["shot"] == sh and x["a"] <= s["a"])}'
    cue = sh if key.endswith('#1') else key
    if s['a'] in seen:
        continue
    seen.add(s['a'])
    if sh in the:
        ev.append([cue, 'es_sub', 0.32])
    elif sh in bando:
        ev.append([cue, 'es_swipe', 0.28])
    elif sh.startswith('S'):
        ev.append([cue, 'es_hit', 0.3])
    else:
        ev.append([cue, 'es_whoosh', 0.16, 'peak'])
n_cat = len(ev)

# ---- nền theo phần
ev += [
    ['s:0', 'wind_soft', 0.45, 'onset', first['Q'], 1.2],
    ['O1+10', 'thunder_far', 0.55],
    ['O1i', 'tornado_roar', 0.32, 'onset', 'O2', 1.0],
    ['O3', 'metal_scrape', 0.3],
    ['Q3', 'amb_town', 0.5, 'onset', 'Q7', 1.2],
    [first['E'], 'wind_soft', 0.32, 'onset', first['S'], 1.5],
    ['E2+20', 'thunder_far', 0.45],
    ['E4', 'wx_beep', 0.3],
    ['sirens', 'siren', 0.26],
    [first['S'], 'wind_rise', 0.5],
    [first['S'], 'rain_heavy', 0.2, 'onset', first['A'], 2.5],
    [first['S'] + '+75', 'thunder_close', 0.45],
    ['S3', 'tornado_roar', 0.5, 'onset', 'S21', 2.5],
    ['sirens#4', 'siren', 0.24],
    ['S7+20', 'glass_break', 0.3],
    ['S14+15', 'hail_tick', 0.22],
    ['s:352.3', 'power_out_tong', 0.35],
    [first['A'], 'wind_soft', 0.22, 'onset', first['K'], 1.5],
    [first['K'], 'night_crickets', 0.3, 'onset', None, 0],
]
ev = [e[:5] + ([e[5]] if len(e) > 5 and e[5] else []) if len(e) > 4 and e[4] else e[:4] if len(e) > 3 else e for e in ev]

music = {'parts': [
    {'clip': 'bed_open', 'until': first['W'] + '+45', 'fade_in': 2.0, 'fade_out': 1.5},
    {'clip': 'bed_tension', 'from': first['W'], 'until': first['S'] + '+30', 'fade_in': 1.5, 'fade_out': 1.0},
    {'clip': 'bed_hit', 'from': first['S'], 'until': first['A'] + '+60', 'fade_in': 1.0, 'fade_out': 2.0},
    {'clip': 'bed_human', 'from': first['A'], 'until': first['L'] + '+60', 'fade_in': 2.0, 'fade_out': 2.0},
    {'clip': 'bed_memorial', 'from': first['L'], 'fade_in': 2.0, 'fade_out': 4.0},
]}
ep['sound'] = {'clips': clips, 'events': ev, 'music': music, 'levels': {'sfx_lu': -5.0, 'music_lu': -10.0}}
(EPD / 'episode.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'{len(clips)} clip, {len(ev)} sự kiện ({n_cat} ở nhát cắt, {len(ev) - n_cat} nền/kể chuyện), {len(music["parts"])} phần nhạc')

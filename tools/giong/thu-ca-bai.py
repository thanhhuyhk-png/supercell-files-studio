"""Thu cả bài lời đọc từ kịch bản Markdown (mỗi khối lời giữa hai (lặng) = 1 lần gọi ElevenLabs), rồi ghép.

python -I tools/giong/thu-ca-bai.py <tap-dir> <voice_id> [--dry] [--chi 1,3] [--lam-lai 2]
  (chạy qua: gk run -- python -I ...  để có ELEVENLABS_API_KEY; --dry không cần khóa)

Đọc  <tap-dir>/ke-hoach/03-kich-ban.md: chỉ lấy văn xuôi tiếng Anh; bỏ dòng HÌNH:, mã [#n], quy ước, tiêu đề.
     (lặng) được thay bằng LANG giây im lặng thật khi ghép (không gửi cho ElevenLabs).
Ghi  <tap-dir>/giong/khoi-NN.mp3 + khoi-NN.json (mỗi khối = phần lời giữa hai (lặng)) (văn bản, chữ ký, mốc ký tự) cho từng đoạn;
     <tap-dir>/giong/voice.wav (48 kHz mono, ghép), words_raw.json (từng chữ, mốc đã cộng dồn),
     <tap-dir>/giong/chi-phi.tsv (ký tự gửi và credit thật theo header character-cost).
Một đoạn chỉ gửi lại khi văn bản/cài đặt đổi hoặc --lam-lai gọi tên nó.
"""
import base64, hashlib, json, os, pathlib, re, subprocess, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8')
MODEL = 'eleven_v4'
SETTINGS = {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.3, 'use_speaker_boost': True}
LANG = 3.0     # giây cho mỗi (lặng)
NOI = 0.6      # giây giữa hai đoạn
SR = 48000


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def so(s):
    return {int(x) for x in s.split(',')} if s else set()


tap = pathlib.Path(sys.argv[1]); vid = sys.argv[2]
dry, chi, lam_lai = '--dry' in sys.argv, so(arg('--chi')), so(arg('--lam-lai'))
md = (tap / 'ke-hoach' / '03-kich-ban.md').read_text(encoding='utf-8')
G = tap / 'giong'; G.mkdir(exist_ok=True)

# Đoạn -> danh sách khối: ('noi', text) hoặc ('lang', None)
doan = []
for m in re.finditer(r'^## Đoạn (\d+)[^\n]*\n(.*?)(?=^## Đoạn |\Z)', md, flags=re.M | re.S):
    khoi = []
    for ln in m.group(2).splitlines():
        s = ln.strip()
        if not s or s.startswith(('HÌNH', '---', '#', '**', '-', '|', '>')):
            continue
        if s.startswith('(lặng)'):
            khoi.append(('lang', None)); continue
        s = re.sub(r'\s*\[#[^\]]*\]', '', s).strip()
        if s:
            khoi.append(('noi', s))
    doan.append((int(m.group(1)), khoi))


def tts(text):
    body = {'text': text, 'model_id': MODEL, 'language_code': 'en', 'voice_settings': SETTINGS}
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128',
                                 data=json.dumps(body).encode(),
                                 headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        r = urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'ElevenLabs HTTP {e.code}: {e.read()[:300]}')
    cost = r.headers.get('character-cost')
    d = json.load(r)
    return base64.b64decode(d['audio_base64']), d['alignment'], cost


def words_from_align(al):
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur, s0, e0 = [], '', None, None
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if cur:
                out.append({'w': cur, 's': s0, 'e': e0}); cur = ''
            continue
        if not cur:
            s0 = s
        cur += c; e0 = e
    if cur:
        out.append({'w': cur, 's': s0, 'e': e0})
    return out


def decode(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True)
    return r.stdout


# Đơn vị gửi = 1 khối liền giữa hai (lặng) hoặc ranh giới đoạn (mỗi khối < 2.500 ký tự, đọc lại rẻ)
units = []
for so_doan, khoi in doan:
    cur = []
    for k, t in khoi:
        if k == 'noi':
            cur.append(t)
        elif cur:
            units.append((so_doan, ' '.join(cur), LANG)); cur = []
    if cur:
        units.append((so_doan, ' '.join(cur), NOI))
    elif units and units[-1][0] == so_doan:
        units[-1] = (units[-1][0], units[-1][1], max(units[-1][2], NOI))

tong_ky_tu, tong_credit = 0, 0
for i, (so_doan, text, sau) in enumerate(units, 1):
    sig = hashlib.sha1(json.dumps([text, vid, MODEL, SETTINGS], sort_keys=True).encode()).hexdigest()[:12]
    jp, mp = G / f'khoi-{i:02d}.json', G / f'khoi-{i:02d}.mp3'
    old = json.loads(jp.read_text(encoding='utf-8')) if jp.exists() else {}
    cu = old.get('sig') == sig and mp.exists() and i not in lam_lai
    print(f'khối {i:2d} (đoạn {so_doan}): {len(text)} ký tự, sau đó im {sau} s' + (' (đã có, dùng lại)' if cu else ''))
    if len(text) > 2500:
        raise SystemExit(f'khối {i} quá dài ({len(text)} ký tự)')
    if dry or cu or (chi and i not in chi):
        continue
    audio, al, cost = tts(text)
    mp.write_bytes(audio)
    jp.write_text(json.dumps({'sig': sig, 'doan': so_doan, 'text': text, 'alignment': al, 'cost': cost}, ensure_ascii=False), encoding='utf-8')
    tong_ky_tu += len(text); tong_credit += int(cost or 0)
    with open(G / 'chi-phi.tsv', 'a', encoding='utf-8') as f:
        f.write(f'{time.strftime("%Y-%m-%d %H:%M")}\tkhoi-{i:02d}\t{len(text)} ky tu\t{cost} credit\n')
    print(f'   xong: {cost} credit', flush=True)

if dry:
    print('Tổng:', len(units), 'khối,', sum(len(u[1]) for u in units), 'ký tự'); sys.exit(0)
if tong_ky_tu:
    print(f'Lần chạy này: {tong_ky_tu} ký tự, {tong_credit} credit (header character-cost)')
if chi:
    sys.exit(0)

import numpy as np
pcm, words, t0 = [], [], 0.0
for i, (so_doan, text, sau) in enumerate(units, 1):
    d = json.loads((G / f'khoi-{i:02d}.json').read_text(encoding='utf-8'))
    x = np.frombuffer(decode(G / f'khoi-{i:02d}.mp3'), dtype=np.int16).astype(np.float32) / 32768
    for w in words_from_align(d['alignment']):
        words.append({'w': w['w'], 's': round(t0 + w['s'], 3), 'e': round(t0 + w['e'], 3), 'doan': so_doan, 'khoi': i})
    seg = np.concatenate([x, np.zeros(int(sau * SR), np.float32)])
    pcm.append(seg); t0 += len(seg) / SR

y = np.concatenate(pcm)
out = G / 'voice.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', str(out)], input=y.astype(np.float32).tobytes())
(G / 'words_raw.json').write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
print(f'voice.wav: {len(y)/SR:.1f} giây, {len(words)} chữ')

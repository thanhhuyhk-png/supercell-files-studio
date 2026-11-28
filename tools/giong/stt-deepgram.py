"""Chép bản thu thành chữ bằng Deepgram rồi so với kịch bản (cổng STT >= 97%).

python -I tools/giong/stt-deepgram.py <tap-dir> [<audio>]     (chạy qua: gk run -- ... để có DEEPGRAM_API_KEY)
Mặc định audio = <tap-dir>/giong/voice.wav. Ghi <tap-dir>/giong/stt-deepgram.json (bản Deepgram) và stt-doi-chieu.md.
Lời kịch bản lấy từ <tap-dir>/giong/khoi-*.json (đúng văn bản đã gửi ElevenLabs).
"""
import difflib, glob, json, os, pathlib, re, sys, urllib.request

sys.stdout.reconfigure(encoding='utf-8')
tap = pathlib.Path(sys.argv[1]); G = tap / 'giong'
audio = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else G / 'voice.wav'

ref = ' '.join(json.loads(open(p, encoding='utf-8').read())['text'] for p in sorted(glob.glob(str(G / 'khoi-*.json'))))
if not ref:
    raise SystemExit('Chưa có khoi-*.json')

out = G / f'stt-deepgram-{audio.stem}.json'
if not out.exists():
    req = urllib.request.Request('https://api.deepgram.com/v1/listen?model=nova-3&language=en&smart_format=true&punctuate=true',
                                 data=audio.read_bytes(),
                                 headers={'Authorization': 'Token ' + os.environ['DEEPGRAM_API_KEY'], 'Content-Type': 'audio/mpeg' if audio.suffix == '.mp3' else 'audio/wav'})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        raise SystemExit(f'Deepgram HTTP {e.code}: {e.read()[:300]}')
    out.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
d = json.loads(out.read_text(encoding='utf-8'))
hyp = d['results']['channels'][0]['alternatives'][0]['transcript']
dur = d.get('metadata', {}).get('duration')


ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def chu(n):
    """Số nguyên -> chữ tiếng Anh (bỏ 'and'), đủ cho lời đọc phim."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + chu(n % 100))
    return chu(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + chu(n % 1000))


def so_thanh_chu(m):
    t = m.group(0)
    if ':' in t:
        h, mi = t.split(':')
        mi = int(mi)
        return f' {chu(int(h))} ' + ('' if mi == 0 else ('oh ' + ONES[mi] if mi < 10 else chu(mi))) + ' '
    n = int(t)
    if 1900 <= n <= 2099:  # năm: 2011 -> twenty eleven, 1953 -> nineteen fifty three
        return f' {chu(n // 100)} {chu(n % 100)} '
    return ' ' + chu(n) + ' '


def norm(s):
    s = s.lower().replace('p.m.', 'pm').replace('p m', 'pm').replace('u.s.', 'us').replace('u s', 'us').replace('%', ' percent')
    s = re.sub(r'\b(may|june) 0?5\b', r'\1', s)
    s = re.sub(r'\b0(\d)', r'\1', s)
    s = re.sub(r'(\d),(\d)', r'\1\2', s)
    s = re.sub(r'\d+:\d+|\d+', so_thanh_chu, s)
    s = re.sub(r'[^a-z ]+', ' ', s.replace('-', ' ').replace(' and ', ' '))
    return s.split()


a, b = norm(ref), norm(hyp)
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
khop = sum(m.size for m in sm.get_matching_blocks())
ty_le = khop / len(a) * 100
lech = [(op, ' '.join(a[i1:i2]), ' '.join(b[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
lines = [f'# Đối chiếu STT (Deepgram nova-3) — {audio.name}', '',
         f'- Thời lượng Deepgram đo: {dur} giây', f'- Chữ kịch bản: {len(a)}; chữ nghe được: {len(b)}',
         f'- **Khớp: {ty_le:.2f}%** (cổng ≥ 97%)', '', '| Loại | Kịch bản | Nghe được |', '|---|---|---|']
lines += [f'| {op} | {x} | {y} |' for op, x, y in lech]
(G / 'stt-doi-chieu.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f'Khớp {ty_le:.2f}% ({khop}/{len(a)} chữ), {len(lech)} chỗ lệch; thời lượng {dur}s -> giong/stt-doi-chieu.md')

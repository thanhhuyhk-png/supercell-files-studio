"""Voice a long episode in parts: the script table's lines, grouped into parts of whole scenes, one ElevenLabs request per
part (through `reelcrew tts say`, which holds the key), then joined into one take with each scene's start and end. For an episode too long to send in one request (a
10-minute script), and so a bad read costs only its part when redone.

python ../tools/giong/giong-theo-doan.py <slug> <kich-ban.md> [--dry] [--chi 1,3] [--lam-lai 2]   (from studio/)

Reads the table in <kich-ban.md> whose header has "#" and "lời đọc" ([KHÔNG LỜI] rows have no line).
Writes out/<slug>/giong/doan-NN.wav + doan-NN.rc.json (reelcrew's word times) + doan-NN.json (text, signature) per part, then
out/<slug>/giong/giong-tho.wav (the parts joined, NOI s of air between parts), words_raw.json (every word, joined times)
and giong-canh.json (each scene: its line, part, start and end in the joined take).
A part is only sent again when its text or the voice settings change (or --lam-lai names it), so re-running is free.
--dry prints the parts and their characters, sends nothing. --chi sends only the parts named (a test read).
Voice: the house voice (Tung Dang, eleven_v4, vi) with "[fast-paced]", as on the KOL episode.
Another language: --giong <voice id> --lang en [--thu-muc giong-en] (same model and prefix; the parts, take and scene
times go to out/<slug>/<thu-muc>/ so the Vietnamese take is never touched).
"""
import difflib, hashlib, json, os, pathlib, re, subprocess, sys, unicodedata

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'kelano'))
from wi import SR, decode, load_json, log_cost, out_dir, save_json, voice_config, write_wav  # noqa: E402

TOI_DA = 1600  # characters per part: whole scenes, under the per-request limit with room to spare
NOI = 0.40     # seconds of air put between two parts (each part ends on a full sentence)


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def so_list(s):
    return {int(x) for x in s.split(',')} if s else set()


def doc_bang(md):
    """[(scene, line or '')] from the script table: the column named 'lời đọc', the row number in '#'."""
    rows, cot = [], None
    for ln in md.splitlines():
        if not ln.startswith('|'):
            cot = None if not ln.strip() else cot
            continue
        o = [c.strip() for c in ln.strip().strip('|').split('|')]
        if '#' in o and 'lời đọc' in o:
            cot = (o.index('#'), o.index('lời đọc'))
            continue
        if cot and o[cot[0]].isdigit():
            loi = unicodedata.normalize('NFC', o[cot[1]])
            rows.append((int(o[cot[0]]), '' if 'KHÔNG LỜI' in loi else loi))
    return rows


def chia_doan(rows):
    """Consecutive scenes grouped into parts of at most TOI_DA characters of line."""
    doan, cur, n = [], [], 0
    for canh, loi in rows:
        if loi and cur and n + len(loi) + 1 > TOI_DA:
            doan.append(cur)
            cur, n = [], 0
        cur.append((canh, loi))
        n += len(loi) + 1 if loi else 0
    if cur:
        doan.append(cur)
    return doan


slug, md_path = sys.argv[1], sys.argv[2]
dry, chi, lam_lai = '--dry' in sys.argv, so_list(arg('--chi')), so_list(arg('--lam-lai'))
rows = doc_bang(open(md_path, encoding='utf-8').read())
if not rows:
    raise SystemExit(f'Không thấy bảng có cột "#" và "lời đọc" trong {md_path}')
ev = {'prefix': '[fast-paced]'}
if arg('--giong'):
    ev.update(id=arg('--giong'), model=arg('--model', 'eleven_v4'), lang=arg('--lang', 'en'))
V, _, _ = voice_config({'voice': ev, 'script': [{'text': ''}]})
D = out_dir(slug) / arg('--thu-muc', 'giong')
D.mkdir(exist_ok=True)
parts = chia_doan(rows)
print(f'{len(rows)} cảnh, {sum(1 for _, l in rows if l)} cảnh có lời, {sum(len(l) for _, l in rows)} ký tự lời; {len(parts)} đoạn')

sent, goi = 0, 0
for i, p in enumerate(parts, 1):
    body_text = ' '.join(l for _, l in p if l)
    text = V['prefix'] + ' ' + body_text
    sig = hashlib.sha1(json.dumps([text, {k: v for k, v in V.items() if k != 'prefix'}], sort_keys=True).encode()).hexdigest()[:12]
    jp, wp, rp = D / f'doan-{i:02d}.json', D / f'doan-{i:02d}.wav', D / f'doan-{i:02d}.rc.json'
    old = load_json(jp, {})
    cu = old.get('sig') == sig and wp.exists() and rp.exists() and i not in lam_lai
    print(f'  đoạn {i:2d}: cảnh {p[0][0]}–{p[-1][0]}, {len(body_text)} ký tự' + (' (đã có, dùng lại)' if cu else ''))
    if dry or cu or (chi and i not in chi):
        continue
    tp = D / f'doan-{i:02d}.txt'
    tp.write_text(text, encoding='utf-8')
    r = subprocess.run(['reelcrew', 'tts', 'say', '--text-file', str(tp), '--adapter', 'elevenlabs', '--voice', V['id'],
                        '--model', V['model'], '--lang', V['lang'], '--out', str(wp), '--json'],
                       capture_output=True, text=True, encoding='utf-8', shell=os.name == 'nt')
    if r.returncode:
        raise SystemExit(f'reelcrew tts lỗi ở đoạn {i} (mã {r.returncode}): {r.stderr.strip()[-500:]}')
    rp.write_text(r.stdout, encoding='utf-8')
    save_json(jp, {'sig': sig, 'text': text, 'canh': [[c, l] for c, l in p]})
    sent += len(text)
    goi += 1
    print(f'           đã đọc xong, {len(text)} ký tự gửi đi', flush=True)

if goi:
    # reelcrew holds the key, so the account history is not read here: eleven_v4 bills about 1 credit per character
    log_cost(slug, 'voice-doan', sent, f'{goi} đoạn, ƯỚC theo ký tự gửi; đối chiếu trang usage')
if dry or chi:
    sys.exit(0)


def key(w):
    """Matching key by sound, as tools/giong/nhap-giong.py: no marks, đ = d, d/gi/r, s/x, ch/tr merged."""
    w = unicodedata.normalize('NFD', w.lower().replace('đ', 'd'))
    w = re.sub(r'[^a-z]', '', ''.join(c for c in w if not unicodedata.category(c).startswith('M')))
    w = re.sub(r'^(gi(?=[^i])|r)', 'd', w)
    w = re.sub(r'^s', 'x', w)
    return re.sub(r'^tr', 'ch', w)


def tu(text):
    return re.findall(r"[\w'’]+(?:-[\w'’]+)*", unicodedata.normalize('NFC', text))


# ---------------------------------------------------------------- join the parts, place every scene
missing = [i for i in range(1, len(parts) + 1) if not (D / f'doan-{i:02d}.rc.json').exists()]
if missing:
    raise SystemExit(f'Thiếu đoạn {missing}: chạy lại không có --chi để đọc nốt.')
audio, words, canh_out, off = [], [], [], 0.0
for i, p in enumerate(parts, 1):
    rw = [w for w in json.loads((D / f'doan-{i:02d}.rc.json').read_text(encoding='utf-8'))['results'][0]['words']
          if not w['text'].startswith('[')]
    want = [(c, w) for c, l in p for w in tu(l)]
    times = [None] * len(want)
    sm = difflib.SequenceMatcher(None, [key(w) for _, w in want], [key(w['text']) for w in rw], autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                times[a0 + k] = (rw[b0 + k]['start_ms'] / 1000, rw[b0 + k]['end_ms'] / 1000)
    lost = [want[k][1] for k, t in enumerate(times) if t is None]
    if lost:
        print(f'  CẢNH BÁO đoạn {i}: {len(lost)} từ kịch bản không có mốc ({" ".join(lost[:8])}), nghe lại')
    for c, l in p:
        ks = [k for k, (cc, _) in enumerate(want) if cc == c and times[k]]
        if not l or not ks:
            canh_out.append({'canh': c, 'loi': l, 'doan': i, 'bat_dau': None, 'ket_thuc': None})
            continue
        canh_out.append({'canh': c, 'loi': l, 'doan': i, 'bat_dau': round(off + times[ks[0]][0], 3), 'ket_thuc': round(off + times[ks[-1]][1], 3)})
    for k, (c, w) in enumerate(want):
        if times[k]:
            words.append({'w': w, 'canh': c, 's': round(off + times[k][0], 3), 'e': round(off + times[k][1], 3)})
    x = decode(D / f'doan-{i:02d}.wav')
    audio += [x, np.zeros(int(NOI * SR))]
    off += len(x) / SR + NOI
write_wav(D / 'giong-tho.wav', np.concatenate(audio[:-1]))
save_json(D / 'words_raw.json', words)
save_json(D / 'giong-canh.json', canh_out)
co_moc = [r for r in canh_out if r['bat_dau'] is not None]
print(f'Ghép {len(parts)} đoạn: {off - NOI:.1f} s, {len(words)} từ, {len(co_moc)} cảnh có mốc -> {D}')

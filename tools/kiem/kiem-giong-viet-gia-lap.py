"""Offline test of the Vietnamese voice path (no credits): fakes the ElevenLabs reply, then runs the real voice.py and
plan.py on it and checks what an episode depends on.

Run from the studio folder:  python ../tools/kiem/kiem-giong-viet-gia-lap.py [--dot-bien]
Exits 1 if any check fails. Uses a throwaway episode `zz-kiem-giong` and removes it afterwards. --dot-bien (mutation)
sets "tail" to 0.10 s, so the cut eats the last 0.05 s of each 0.15 s ring: the ring check must then fail, which
proves it sees a lightly clipped final consonant, not just a missing one.

What the fake reply contains, and why:
- a "[fast-paced] " direction tag at the start with zero times (eleven_v4 does not speak it): must not become words;
- the text in NFD (marks split off the letters): words must come out NFC and still match cues typed in NFC;
- "tắt..." then a long breath: the ellipsis pause keeps 0.5 s, not the 0.3 s of a full stop;
- a quiet 0.15 s ring after each word's last timestamp (a final m/n/ng): no cut may land inside it;
- then the same episode with an English voice named: no language code may be sent.
"""
import base64, json, pathlib, runpy, shutil, subprocess, sys, unicodedata

import numpy as np

KELANO = pathlib.Path(__file__).resolve().parent.parent / 'kelano'
sys.path.insert(0, str(KELANO))
import wi  # noqa: E402  (needs the studio as cwd)

SLUG, SR, FPS = 'zz-kiem-giong', wi.SR, 30
TEXT = 'Mặt Trời tắt... Bạn gọi cho ai? Mẹ, mẹ ơi.'
# word, start, end (seconds) of the fake take; the gaps between them are what voice.py tightens
# "Bạn" -> "gọi" is a plain 0.4 s word gap (limit 0.12): a cut centred in the gap keeps only 0.06 s after "Bạn" and
# clips its ring. That pair is what the tail check is really about.
WORDS = [('Mặt', 0.20, 0.45), ('Trời', 0.50, 0.80), ('tắt', 0.85, 1.20), ('Bạn', 2.20, 2.45), ('gọi', 2.85, 3.10),
         ('cho', 3.15, 3.35), ('ai', 3.40, 3.75), ('Mẹ', 4.85, 5.15), ('mẹ', 5.65, 5.95), ('ơi', 6.00, 6.35)]
RING = 0.15
MUTATE = '--dot-bien' in sys.argv
fails = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        fails.append(what)


def fake_take():
    """Tone bursts per word plus a quiet ring after each, as mp3 bytes; and the matching character alignment."""
    n = int((WORDS[-1][2] + 0.8) * SR)
    x = np.zeros(n)
    for _, s, e in WORDS:
        t = np.arange(int(s * SR), int(e * SR))
        x[t] += 0.5 * np.sin(2 * np.pi * 220 * t / SR)
        r = np.arange(int(e * SR), int((e + RING) * SR))
        x[r] += 0.03 * np.sin(2 * np.pi * 220 * r / SR)  # about -30 dBFS: well above silence
    wav = pathlib.Path('out') / SLUG / 'fake.wav'
    wav.parent.mkdir(parents=True, exist_ok=True)
    wi.write_wav(wav, x)
    mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(wav), '-f', 'mp3', '-'], capture_output=True, check=True).stdout
    chars, starts, ends = list('[fast-paced] '), [0.0] * 13, [0.0] * 13
    text, pos = unicodedata.normalize('NFD', TEXT), 0
    for w, s, e in WORDS:
        wd = unicodedata.normalize('NFD', w)
        k = text.index(wd, pos)
        for ch in text[pos:k]:  # spaces and punctuation before this word sit at the previous word's end
            chars.append(ch); starts.append(s); ends.append(s)
        step = (e - s) / len(wd)
        for i, ch in enumerate(wd):
            chars.append(ch); starts.append(s + i * step); ends.append(s + (i + 1) * step)
        pos = k + len(wd)
    for ch in text[pos:]:
        chars.append(ch); starts.append(WORDS[-1][2]); ends.append(WORDS[-1][2])
    al = {'characters': chars, 'character_start_times_seconds': starts, 'character_end_times_seconds': ends}
    return json.dumps({'audio_base64': base64.b64encode(mp3).decode(), 'alignment': al}).encode()


ep_path, pub, out = wi.ep_dir(SLUG), pathlib.Path('public') / SLUG, pathlib.Path('out') / SLUG
try:
    ep_path.mkdir(parents=True, exist_ok=True)
    episode = {
        'id': 'ZzKiemGiong', 'slug': SLUG, 'title': ['ĐIỀU GÌ XẢY RA NẾU', 'MẶT TRỜI TẮT?'],
        'script': [{'beat': 'test', 'text': TEXT}], 'voice': {'prefix': '[fast-paced]'},
        **({'gaps': {'tail': 0.10}} if MUTATE else {}),
        'shots': [{'id': 'S1'}, {'id': 'S2'}, {'id': 'S3'}],
        # cue for S2 typed in NFD on purpose: it must still find the 2nd "mẹ" after the S1 cut
        'edit': [{'shot': 'S1', 'at': 'Mặt'}, {'shot': 'S2', 'at': unicodedata.normalize('NFD', 'mẹ#2')}, {'shot': 'S3', 'at': 'ơi'}],
    }
    (ep_path / 'episode.json').write_text(json.dumps(episode, ensure_ascii=False), encoding='utf-8')
    reply, sent = fake_take(), {}

    def fake_api(path, body=None, timeout=180):
        sent['path'], sent['body'] = path, body
        return reply

    wi.api = fake_api
    wi.spent_since = lambda t0, expect=1, tries=6: (0, 1)
    sys.argv = ['voice.py', SLUG, '--force']
    runpy.run_path(str(KELANO / 'voice.py'), run_name='__main__')

    body = sent['body']
    check(body['model_id'] == 'eleven_v4' and body.get('language_code') == 'vi', 'request: eleven_v4, language_code vi')
    check(body['text'].startswith('[fast-paced] Mặt'), 'request: direction tag sent before the text')
    raw = wi.load_json(out / 'words_raw.json')
    words = wi.load_json(ep_path / 'words.json')
    names = [w['w'] for w in words]
    check(names == [w for w, _, _ in WORDS], f'words are the spoken words only, no tag: {names}')
    check(all(unicodedata.is_normalized('NFC', w) for w in names), 'words are NFC')
    tat = names.index('tắt')
    check('...' in words[tat]['p'], f'"tắt" carries its "..." ({words[tat]["p"]!r})')
    gap_tat = words[tat + 1]['s'] - words[tat]['e']
    check(abs(gap_tat - 0.5) < 0.02, f'pause after "tắt..." kept at 0.5 s (got {gap_tat:.3f})')
    gap_ai = words[names.index('ai') + 1]['s'] - words[names.index('ai')]['e']
    check(abs(gap_ai - 0.45) < 0.02, f'pause after "ai?" kept at 0.45 s (got {gap_ai:.3f})')
    y = wi.decode(pub / 'voice.wav')
    rings = []
    for w in words:  # every 10 ms of the ring must still sound, up to 0.145 s after the word (the mp3 encode delays the
        # audio by ~26 ms, so the window starts at +40 ms); the quietest 10 ms frame decides, not the window's average
        seg = y[int((w['e'] + 0.04) * SR):int((w['e'] + 0.145) * SR)]
        frames = seg[:len(seg) // 441 * 441].reshape(-1, 441)
        rings.append(20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)).min() + 1e-12))
    q = min(range(len(rings)), key=rings.__getitem__)
    check(rings[q] > -45, f'every final ring survives the cuts (quietest 10 ms after "{names[q]}": {rings[q]:.1f} dBFS, ring is about -33)')
    shift = sum(r['e'] - r['s'] for r in raw) - sum(w['e'] - w['s'] for w in words)
    check(abs(shift) < 0.005, 'word lengths unchanged by tightening')

    sys.argv = ['plan.py', SLUG]
    runpy.run_path(str(KELANO / 'plan.py'), run_name='__main__')
    tl = wi.load_json(ep_path / 'timeline.json')
    a = {s['shot']: s['a'] for s in tl['segments']}
    want = round(words[names.index('mẹ')]['s'] * FPS) - 2
    check(a['S2'] == want, f'S2 cut on the 2nd "mẹ", cue typed in NFD (frame {a["S2"]}, want {want})')
    check(a['S3'] == round(words[names.index('ơi')]['s'] * FPS) - 2, 'S3 cut on "ơi"')

    episode['voice'] = {'id': 'TX3LPaxmHKxFdv7VOQHJ', 'model': 'eleven_multilingual_v2'}  # an English episode's own voice
    (ep_path / 'episode.json').write_text(json.dumps(episode, ensure_ascii=False), encoding='utf-8')
    sys.argv = ['voice.py', SLUG, '--force']
    runpy.run_path(str(KELANO / 'voice.py'), run_name='__main__')
    check('language_code' not in sent['body'], 'an episode naming its own voice sends no language code')
finally:
    for d in (ep_path, pub, out):
        shutil.rmtree(d, ignore_errors=True)

print(f'\n{len(fails)} failed' if fails else '\nall checks passed')
if MUTATE:
    seen = any('ring' in f for f in fails)
    print('mutation: the ring check ' + ('caught the clipped tail' if seen else 'MISSED the clipped tail: it is blind'))
sys.exit(1 if fails else 0)

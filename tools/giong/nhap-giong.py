"""Import a voice take made outside voice.py (reelcrew tts say, a human read) with its Deepgram word timings, so the rest
of the pipeline (voice.py's pause tightening, plan.py, the checks) runs on it unchanged and voice.py never re-buys it.

python ../tools/giong/nhap-giong.py <slug> --audio <take.wav> --stt <take.dg.json> [--allow-missing N]   (from studio/)

Why: the ElevenLabs key is not in this environment (it lives in reelcrew's key store, which is not read), so the take
comes from `reelcrew tts say` and its word times from Deepgram on the voice-only track.

Writes public/<slug>/voice_raw.mp3, out/<slug>/words_raw.json (the script's own words, with the take's times) and
out/<slug>/voice_meta.json (voice.py's signature for the current script and voice settings). Then run voice.py <slug>.

The script's words are matched to what Deepgram heard. Northern Vietnamese says d / gi / r the same, so those spellings
match each other. A script word the take does not contain fails the import (exit 1): it is a word the voice swallowed,
or Deepgram missed. Listen to that spot; --allow-missing N accepts up to N such words, timed from their neighbours.
"""
import difflib, json, pathlib, re, subprocess, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'kelano'))
from wi import ep_dir, load_episode, out_dir, pub_dir, save_json, voice_config  # noqa: E402  (needs the studio as cwd)

sys.stdout.reconfigure(encoding='utf-8')


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def key(w):
    """Matching key, by sound as a northern speaker says it: no tone or vowel marks (so "huỷ" = "hủy"), đ = d, and the
    spellings northerners pronounce alike merged: d / gi / r, s / x, ch / tr. Deepgram writes "xi-rô" as "siro" and
    hears "chưa" as "trưa"; matching runs over the whole sequence, so a loose key does not pair the wrong words."""
    w = unicodedata.normalize('NFD', w.lower().replace('đ', 'd'))
    w = re.sub(r'[^a-z]', '', ''.join(c for c in w if not unicodedata.category(c).startswith('M')))
    w = re.sub(r'^(gi(?=[^i])|r)', 'd', w)
    w = re.sub(r'^s', 'x', w)
    return re.sub(r'^tr', 'ch', w)


def script_words(text):
    """The script's words with the punctuation after each (voice.py decides pause lengths from it). [tags] are dropped.
    A hyphenated word ("xi-rô") stays one word."""
    text = re.sub(r'\[[^\]]*\]', ' ', unicodedata.normalize('NFC', text))
    out = []
    for m in re.finditer(r"([\w'’]+(?:-[\w'’]+)*)([^\w'’]*)", text):
        out.append({'w': m.group(1), 'p': m.group(2).strip()})
    return out


slug = sys.argv[1]
audio, stt = pathlib.Path(arg('--audio')), pathlib.Path(arg('--stt'))
allow = int(arg('--allow-missing', 0))
ep = load_episode(slug)
V, text, sig = voice_config(ep)

heard = json.loads(stt.read_text(encoding='utf-8'))['results']['channels'][0]['alternatives'][0]['words']
want = script_words(text)
sm = difflib.SequenceMatcher(a=[key(w['w']) for w in want], b=[key(h['word']) for h in heard], autojunk=False)
times = [None] * len(want)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        times[a + k] = (heard[b + k]['start'], heard[b + k]['end'])
for op, a0, a1, b0, b1 in sm.get_opcodes():  # same-length stretches heard differently (a misheard word): take its times
    if op == 'replace' and a1 - a0 == b1 - b0:
        for k in range(a1 - a0):
            times[a0 + k] = (heard[b0 + k]['start'], heard[b0 + k]['end'])
missing = [i for i, t in enumerate(times) if t is None]
for i in missing:  # time a missing word from its neighbours so the timeline stays ordered
    prev_e = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
    next_s = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev_e + 0.3)
    times[i] = (prev_e, max(prev_e, next_s))
words = [{'w': w['w'], 's': round(t[0], 3), 'e': round(t[1], 3), 'p': w['p']} for w, t in zip(want, times)]

replaced = [(want[a0 + k]['w'], heard[b0 + k]['word']) for op, a0, a1, b0, b1 in sm.get_opcodes() if op == 'replace' and a1 - a0 == b1 - b0 for k in range(a1 - a0)]
print(f'{len(want)} script words, {len(heard)} heard; {len(want) - len(missing)} matched, {len(missing)} missing')
for w, h in replaced:
    print(f'  heard differently: "{w}" as "{h}" (timed from it)')
for i in missing:
    ctx = ' '.join(x['w'] for x in want[max(0, i - 3):i + 4])
    print(f'  MISSING "{want[i]["w"]}" in: ... {ctx} ...')
if len(missing) > allow:
    sys.exit(f'{len(missing)} script word(s) not in the take: listen there, re-read, or pass --allow-missing {len(missing)}')

subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(audio), '-ac', '1', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '320k', str(pub_dir(slug) / 'voice_raw.mp3')], check=True)
save_json(out_dir(slug) / 'words_raw.json', words)
save_json(out_dir(slug) / 'voice_meta.json', {'sig': sig, 'chars': len(text), 'source': f'imported: {audio.name} + {stt.name}'})
print(f'imported {audio.name}: next, python ../tools/kelano/voice.py {slug}')

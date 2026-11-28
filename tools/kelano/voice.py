"""Step 2: the voice. ElevenLabs text-to-speech with character timestamps, then the pauses tightened to the genre's pace.

python <skill>/scripts/voice.py <slug> [--force]
Reads  src/episodes/<slug>/episode.json  (script, voice, gaps)
Writes public/<slug>/voice_raw.mp3, public/<slug>/voice.wav (tightened), src/episodes/<slug>/words.json (word timings
       after tightening, used by plan.py) and out/<slug>/words_raw.json. Prints the credits it used.
The API is only called when the text or the voice settings change (cached by a hash), so re-running to retune the
gaps is free.

episode.json "voice" (all optional): {"id": "3VnrjnYrskPMDsapTr8X", "model": "eleven_v4", "lang": "vi",
  "prefix": "[fast-paced]", "settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": true}}
  Default is Tung Dang, the voice locked on Goha Lich Su, with "lang": "vi". An episode that sets its own "id" or
  "model" gets no language code unless it sets "lang" too (the English examples name Kelano's voice for this reason).
  "prefix" is a direction tag sent before the text (eleven_v4 does not speak it, and ignores settings.speed: pace
  comes from tags only). Anything in [brackets] is never a word.
episode.json "gaps" (seconds, all optional): {"word": 0.12, "comma": 0.2, "sentence": 0.3, "ellipsis": 0.5,
  "question": 0.45, "tail": 0.15, "pairs": {"anything|One": 0.6}}  -> every pause longer than its limit is cut to the
  limit. "ellipsis" keeps the held breath before a key word ("..."); "tail" is how much silence after a word's last
  timestamp is never cut (Vietnamese final m/n/ng ring on past the timestamp; a tight cut clips them), so no gap
  ends up shorter than tail + 0.01 s. Pair keys may be typed with composed or split marks.
"""
import base64, json, re, subprocess, sys, time, unicodedata

import numpy as np

from wi import SR, api, spent_since, decode, ep_dir, find_word, load_episode, load_json, log_cost, out_dir, pub_dir, save_json, voice_config, write_wav

slug = sys.argv[1]
force = '--force' in sys.argv
ep = load_episode(slug)
V, text, sig = voice_config(ep)
raw_mp3 = pub_dir(slug) / 'voice_raw.mp3'
raw_words = out_dir(slug) / 'words_raw.json'
meta = load_json(out_dir(slug) / 'voice_meta.json', {})

if force or meta.get('sig') != sig or not raw_mp3.exists() or not raw_words.exists():
    print(f'{len(text)} characters to ElevenLabs (voice {V["id"]})')
    t0 = time.time()
    body = {'text': text, 'model_id': V['model'], 'voice_settings': V['settings']}
    if V['lang']:
        body['language_code'] = V['lang']
    res = json.loads(api(f'/v1/text-to-speech/{V["id"]}/with-timestamps?output_format=mp3_44100_128', body))
    raw_mp3.write_bytes(base64.b64decode(res['audio_base64']))
    al = res['alignment']
    words, cur, tag = [], None, False
    for ch, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if ch == '[' or tag:  # a direction tag such as [fast-paced]: never a word, never punctuation
            tag = ch != ']'
            continue
        if re.match(r"[\w'’]", ch) or unicodedata.category(ch).startswith('M'):  # letters, plus split-off diacritics
            if cur is None:
                cur = {'w': '', 's': s, 'e': e, 'p': ''}
            cur['w'] += ch
            cur['e'] = e
        else:
            if cur is not None:
                words.append(cur)
                cur = None
            if words and ch.strip():
                words[-1]['p'] += ch  # punctuation after the word decides how long its pause may be
    if cur:
        words.append(cur)
    for w in words:
        w['w'] = unicodedata.normalize('NFC', w['w'])
        w['s'], w['e'] = round(w['s'], 3), round(w['e'], 3)
    save_json(raw_words, words)
    save_json(out_dir(slug) / 'voice_meta.json', {'sig': sig, 'chars': len(text)})
    used, n = spent_since(t0, expect=1)
    log_cost(slug, 'voice', used, f'{len(text)} characters' + ('' if n else '; not in the history yet, check the usage page'))
else:
    print('Voice unchanged since the last call: reusing it (no credits).')

# ---------------------------------------------------------------- tighten the pauses
words = load_json(raw_words)
G = {'word': 0.12, 'comma': 0.2, 'sentence': 0.3, 'ellipsis': 0.5, 'question': 0.45, 'tail': 0.15, 'pairs': {}}
G.update(ep.get('gaps', {}))
x = decode(raw_mp3)
cuts = []


def bare(w):
    return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w))


G['pairs'] = {'|'.join(bare(p) for p in k.split('|')): v for k, v in G['pairs'].items()}  # keys typed in any form


for a, b in zip(words, words[1:]):
    gap = b['s'] - a['e']
    key = bare(a['w']) + '|' + bare(b['w'])
    if key in G['pairs']:
        keep = G['pairs'][key]
    elif '?' in a['p'] or '!' in a['p']:
        keep = G['question']
    elif '...' in a['p'] or '…' in a['p']:
        keep = G['ellipsis']
    elif '.' in a['p'] or ':' in a['p'] or ';' in a['p']:
        keep = G['sentence']
    elif ',' in a['p'] or '—' in a['p'] or '-' in a['p']:
        keep = G['comma']
    else:
        keep = G['word']
    # Cut only inside [end of word + tail, next word - 0.01 s], so a ringing final consonant is never clipped. A plain
    # word gap therefore never drops below tail + 0.01 (0.16 s), even where "word" asks for less: a clipped "Nam" was
    # heard on Goha Lich Su, a few ms of extra air is not.
    lo, hi = a['e'] + G['tail'], b['s'] - 0.01
    rm = min(gap - keep, hi - lo)
    if rm > 0.01:
        mid = (lo + hi) / 2
        cuts.append((mid - rm / 2, mid + rm / 2))
parts, last = [], 0.0
for s, e in cuts:
    parts.append(x[int(last * SR):int(s * SR)])
    last = e
parts.append(x[int(last * SR):])
fade = int(0.004 * SR)  # a 4 ms fade either side of each join, so no click
for i, part in enumerate(parts):
    part = part.copy()
    if i > 0 and len(part) > fade:
        part[:fade] *= np.linspace(0, 1, fade)
    if i < len(parts) - 1 and len(part) > fade:
        part[-fade:] *= np.linspace(1, 0, fade)
    parts[i] = part
y = np.concatenate(parts)


def shift(t):
    return t - sum(min(e, t) - s for s, e in cuts if t > s)


out = [{'w': w['w'], 's': round(shift(w['s']), 3), 'e': round(shift(w['e']), 3), 'p': w.get('p', '')} for w in words]
print(f'Tightened {len(cuts)} pauses, removed {sum(e - s for s, e in cuts):.2f} s: {len(x) / SR:.2f} s -> {len(y) / SR:.2f} s')

# ---------------------------------------------------------------- holds: written silences and inserted lines
# episode.json "holds": [{"after": "word#n", "secs": 4.0}                  the pause after that word lasts at least 4 s
#                        {"after": "word#n", "clip": "path.wav", "pad": 0.35, "phone": true, "gain_db": 0}]
# A clip (another character's line) goes into the pause after the word, with `pad` seconds of silence either side
# (`pad_before` / `pad_after` to set them apart, e.g. a held beat before the line),
# levelled to the narrator's speaking loudness (+ gain_db); "phone" gives it a telephone band (300-3400 Hz). Words after
# a hold move later by what was added, so cues on them still land. The tightening above never lengthens a pause; a
# held breath, a wordless beat or a second voice is written here.
ACTIVE = 10 ** (-40 / 20)


def active_rms(a):
    fr = a[:len(a) // 441 * 441].reshape(-1, 441)
    r = np.sqrt((fr ** 2).mean(axis=1))
    return float(np.sqrt((r[r > ACTIVE] ** 2).mean())) if (r > ACTIVE).any() else 0.0


holds = []
for h in ep.get('holds', []):
    w, _, n = h['after'].partition('#')
    holds.append((find_word(out, w, 0, int(n or 1)), h))
ref = active_rms(y)
for i, h in sorted(holds, key=lambda p: p[0], reverse=True):  # last first, so earlier positions stay valid
    nxt = out[i + 1]['s'] if i + 1 < len(out) else len(y) / SR
    at = min(out[i]['e'] + G['tail'], nxt - 0.01)
    if nxt - out[i]['e'] < 2 * G['tail']:  # words run together ("họ... là"): STT bounds are loose, so split at the quietest
        lo = max(0, int((at - 0.12) * SR))   # 10 ms within 120 ms of the boundary, as cat-cau.py cuts sentences
        seg = y[lo:lo + int(0.24 * SR)]  # shorter at the very end of the take
        fr = seg[:len(seg) // 441 * 441].reshape(-1, 441)
        at = (lo + int(np.argmin((fr ** 2).mean(axis=1))) * 441 + 220) / SR
    if 'clip' in h:
        af = ['-af', 'highpass=f=300,lowpass=f=3400'] if h.get('phone') else []
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', h['clip'], *af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        c = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
        c *= ref / max(active_rms(c), 1e-9) * 10 ** (h.get('gain_db', 0) / 20)
        pad = h.get('pad', 0.35)
        ins = np.concatenate([np.zeros(int(h.get('pad_before', pad) * SR)), c, np.zeros(int(h.get('pad_after', pad) * SR))])
        what = f'line {h["clip"]} ({len(c) / SR:.1f} s)'
    else:
        need = h['secs'] - (nxt - out[i]['e'])
        if need <= 0.01:
            print(f'hold after "{out[i]["w"]}": already {nxt - out[i]["e"]:.2f} s')
            continue
        ins = np.zeros(int(need * SR))
        what = f'{need:.2f} s of silence (pause now {h["secs"]:.2f} s)'
    k = int(at * SR)
    y = np.concatenate([y[:k], ins, y[k:]])
    add = len(ins) / SR
    for wd in out[i + 1:]:
        wd['s'], wd['e'] = round(wd['s'] + add, 3), round(wd['e'] + add, 3)
    print(f'hold after "{out[i]["w"]}" at {at:.2f} s: {what}')

write_wav(pub_dir(slug) / 'voice.wav', y, peak=0.9 if np.abs(y).max() > 0.9 else None)
save_json(ep_dir(slug) / 'words.json', out)
print(f'voice.wav {len(y) / SR:.2f} s')
print(' '.join(f"{w['w']}@{w['s']}" for w in out))

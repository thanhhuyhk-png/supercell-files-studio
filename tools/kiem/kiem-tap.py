"""Check an episode against the house rules before the storyboard and before the master. Exits 1 if any rule fails.

python ../tools/kiem/kiem-tap.py <slug>          (from the studio folder)

Reads src/episodes/<slug>/episode.json, and words.json / timeline.json when they exist (the rules that need them are
skipped, and say so, until voice.py and plan.py have run). The rules, and where each comes from:

R1  Every shot in the edit has a size, an intent (`y_do`) and a light source (`anh_sang`). [Goha Lich Su: the shot list
    is data; Shu: every shot names its light]
R2  Two neighbouring cuts never share size and angle (`size` + optional `angle`). [Kelano look.md, Goha Lich Su]
R3  No cut holds longer than 3 s unless its shot says why in `giu` (an intended still: the wordless peak, a hold on a
    face). [Kelano look.md]
R4  The voice says exactly the script: words.json, read back, equals the script's words. [Goha Lich Su: the read must
    match the locked text; WhatIf-Studio: eleven_v3 once swallowed a whole line]
R5  A script with numbers has `science` entries, each with claim, working and source. A number is a digit, a
    magnitude word (trăm, nghìn, triệu, tỷ, phần trăm), or a number word right before a unit ("tám phút", "hai độ").
    Bare "ba", "năm", "độ" are not numbers ("ba mẹ", "năm nay", "thái độ"), and "một" alone never counts.
    [Kelano formula.md, Goha Lich Su]
R6  A big sound (a clip named in `sound.big`) starts in a pause, never on a spoken word, unless its cue is listed in
    `sound.on_word_ok` (a title boom over the premise, say). Checked at the cue only: a clip aligned on its "peak"
    rises before the cue, so for those, check the rise by ear and with mixcheck.py. [Kelano sound.md, Goha Lich Su]
"""
import json, pathlib, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'kelano'))
from wi import ep_dir, load_json, resolve  # noqa: E402  (needs the studio as cwd)

HOLD_MAX = 3.0
_N = r'(hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín|mười|mươi)'
_UNIT = r'(giây|phút|giờ|ngày|tuần|tháng|năm|thế kỷ|độ|lần|mét|km|ki-lô-mét|cân|ký|lít|phần)'
NUMBER = re.compile(rf'\d|\b(trăm|nghìn|ngàn|vạn|triệu|tỷ|tỉ|phần trăm)\b|\b{_N}\s+{_UNIT}\b', re.I)


def tokens(text):
    text = re.sub(r'\[[^\]]*\]', ' ', unicodedata.normalize('NFC', text)).lower()
    return re.findall(r"[\w']+", text)


def kiem(ep, words=None, tl=None):
    """Returns (errors, skipped): lists of strings."""
    err, skip = [], []
    shots = {s['id']: s for s in ep.get('shots', [])}
    used = list(dict.fromkeys(e['shot'] for e in ep.get('edit', [])))

    for sid in used:  # R1
        d = shots.get(sid, {})
        miss = [k for k in ('size', 'y_do', 'anh_sang') if not str(d.get(k, '')).strip()]
        if miss:
            err.append(f'R1 {sid}: missing {", ".join(miss)}')

    if tl:
        fps, segs = tl['fps'], tl['segments']
        for a, b in zip(segs, segs[1:]):  # R2
            if a['shot'] == b['shot']:
                continue
            da, db = shots.get(a['shot'], {}), shots.get(b['shot'], {})  # an unknown shot is already an R1 failure
            ka = (da.get('size', '').strip().lower(), da.get('angle', '').strip().lower())
            kb = (db.get('size', '').strip().lower(), db.get('angle', '').strip().lower())
            if ka == kb and ka[0]:
                err.append(f'R2 {a["shot"]} -> {b["shot"]} at {b["a"] / fps:.2f} s: same size and angle ({ka[0]}, {ka[1] or "no angle"})')
        for s in segs:  # R3
            secs = (s['b'] - s['a']) / fps
            if secs > HOLD_MAX and not str(shots.get(s['shot'], {}).get('giu', '')).strip():
                err.append(f'R3 {s["shot"]} holds {secs:.1f} s from {s["a"] / fps:.2f} s with no reason in "giu"')
    else:
        skip.append('R2, R3, R6: no timeline.json yet (run plan.py)')

    script = unicodedata.normalize('NFC', ' '.join(b['text'] for b in ep.get('script', [])))
    if words:  # R4
        said, want = tokens(' '.join(w['w'] for w in words)), tokens(script)
        if said != want:
            i = next((k for k, (x, y) in enumerate(zip(said, want)) if x != y), min(len(said), len(want)))
            err.append(f'R4 the voice differs from the script at word {i + 1}: says "{" ".join(said[i:i + 5])}", script has "{" ".join(want[i:i + 5])}"')
    else:
        skip.append('R4, R6: no words.json yet (run voice.py)')

    if NUMBER.search(script):  # R5
        sci = ep.get('science', [])
        if not sci:
            err.append('R5 the script has numbers but no "science" entries')
        for k, s in enumerate(sci):
            miss = [f for f in ('claim', 'working', 'source') if not str(s.get(f, '')).strip()]
            if miss:
                err.append(f'R5 science #{k + 1}: missing {", ".join(miss)}')

    snd = ep.get('sound', {})
    big, ok_cues = set(snd.get('big', [])), set(snd.get('on_word_ok', []))
    if words and tl and big:  # R6
        fps, ids = tl['fps'], [s['shot'] for s in tl['segments']]
        for ev in snd.get('events', []):
            cue, clip = str(ev[0]), ev[1]
            if clip not in big or cue in ok_cues:
                continue
            t = resolve(cue, words, fps, tl['segments'], ids) / fps
            hit = next((w for w in words if w['s'] - 0.02 <= t <= w['e'] + 0.05), None)
            if hit:
                err.append(f'R6 big sound "{clip}" at {cue} ({t:.2f} s) lands on the word "{hit["w"]}": move it into the pause after')
    return err, skip


if __name__ == '__main__':
    slug = sys.argv[1]
    d = ep_dir(slug)
    ep = json.loads((d / 'episode.json').read_text(encoding='utf-8'))
    err, skip = kiem(ep, load_json(d / 'words.json'), load_json(d / 'timeline.json'))
    for s in skip:
        print('skip  ' + s)
    for e in err:
        print('FAIL  ' + e)
    print(f'{slug}: ' + (f'{len(err)} rule(s) failed' if err else 'all rules pass'))
    sys.exit(1 if err else 0)

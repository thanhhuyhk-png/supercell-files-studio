"""Mutation test for kiem-tap.py: a clean episode must pass; each planted fault must be caught by its own rule.

python ../tools/kiem/kiem-tap-dot-bien.py        (from the studio folder; no files written, no credits)
"""
import copy, importlib.util, pathlib, sys, unicodedata

spec = importlib.util.spec_from_file_location('kiem_tap', pathlib.Path(__file__).with_name('kiem-tap.py'))
kt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kt)

FPS = 30
EP = {
    'script': [{'text': 'Mặt Trời tắt. Tám phút sau, bạn mới biết.'}],
    'science': [{'claim': 'Ánh sáng Mặt Trời tới Trái Đất mất khoảng 8 phút 20 giây.', 'working': '1 AU / c = 1.496e11 / 2.998e8 = 499 s',
                 'source': 'NASA'}],
    'shots': [
        {'id': 'S1', 'size': 'wide', 'y_do': 'một ngày thường', 'anh_sang': 'nắng chiều qua cửa sổ'},
        {'id': 'S2', 'size': 'close-up', 'y_do': 'bạn ngẩng lên', 'anh_sang': 'đèn bàn'},
        {'id': 'S3', 'size': 'insert', 'angle': 'high', 'y_do': 'đồng hồ đếm', 'anh_sang': 'màn hình điện thoại'},
    ],
    'edit': [{'shot': 'S1', 'at': 'Mặt'}, {'shot': 'S2', 'at': 'Tám'}, {'shot': 'S3', 'at': 'bạn'}],
    'sound': {'big': ['drone_hit'], 'on_word_ok': [], 'events': [['S2-3', 'drone_hit', 0.8]]},
}
WORDS = [{'w': w, 's': s, 'e': e, 'p': p} for w, s, e, p in [
    ('Mặt', 0.2, 0.45, ''), ('Trời', 0.5, 0.8, ''), ('tắt', 0.85, 1.2, '.'), ('Tám', 1.6, 1.85, ''), ('phút', 1.9, 2.2, ''),
    ('sau', 2.25, 2.5, ','), ('bạn', 2.75, 2.95, ''), ('mới', 3.0, 3.2, ''), ('biết', 3.25, 3.6, '.')]]
TL = {'fps': FPS, 'segments': [{'shot': 'S1', 'a': 0, 'b': 46}, {'shot': 'S2', 'a': 46, 'b': 80}, {'shot': 'S3', 'a': 80, 'b': 135}]}


def mut(name, rule, change):
    ep, words, tl = copy.deepcopy(EP), copy.deepcopy(WORDS), copy.deepcopy(TL)
    change(ep, words, tl)
    err, _ = kt.kiem(ep, words, tl)
    caught = [e for e in err if e.startswith(rule + ' ')]
    print(('ok    ' if caught else 'MISS  ') + f'{name}: ' + (caught[0] if caught else f'{rule} said nothing (all errors: {err})'))
    return bool(caught)


err, skip = kt.kiem(EP, WORDS, TL)
print(('ok    ' if not err else 'FAIL  ') + 'clean episode passes' + (f': {err}' if err else ''))
results = [not err]
results.append(mut('shot without a light source', 'R1', lambda ep, w, tl: ep['shots'][1].pop('anh_sang')))
results.append(mut('two neighbours both wide, no angle', 'R2', lambda ep, w, tl: ep['shots'][1].update(size='wide')))
results.append(mut('S3 held 4 s with no reason', 'R3', lambda ep, w, tl: tl['segments'][2].update(b=80 + 4 * FPS)))
results.append(mut('the voice dropped a word', 'R4', lambda ep, w, tl: w.pop(4)))
results.append(mut('a number with no source', 'R5', lambda ep, w, tl: ep['science'][0].update(source='')))
results.append(mut('the drone hit moved onto "Tám"', 'R6', lambda ep, w, tl: ep['sound']['events'][0].__setitem__(0, 'S2+3')))
results.append(mut('the voice said a different word', 'R4', lambda ep, w, tl: w[6].update(w='ban')))
results.append(mut('numbers typed with split-off marks, no science', 'R5',
                   lambda ep, w, tl: (ep.update(script=[{'text': unicodedata.normalize('NFD', 'Tám phút sau, bạn mới biết.')}]), ep.pop('science'))))
ep = copy.deepcopy(EP)  # R5 must not fire on everyday words that only look like numbers
ep['script'] = [{'text': 'Ba mẹ năm nay vẫn giữ thái độ ấy. Một ngày, bạn hiểu.'}]
ep.pop('science')
err, _ = kt.kiem(ep, None, None)
print(('ok    ' if not err else 'FAIL  ') + '"ba mẹ", "năm nay", "thái độ", "một ngày" are not numbers' + (f': {err}' if err else ''))
results.append(not err)

ep, tl = copy.deepcopy(EP), copy.deepcopy(TL)  # the escape hatch: a long hold that says why is allowed
tl['segments'][2]['b'] = 80 + 4 * FPS
ep['shots'][2]['giu'] = 'đỉnh lặng không lời'
err, _ = kt.kiem(ep, WORDS, tl)
print(('ok    ' if not err else 'FAIL  ') + 'a 4 s hold with a reason in "giu" passes' + (f': {err}' if err else ''))
results.append(not err)
print(f'\n{sum(results)}/{len(results)} as expected')
sys.exit(0 if all(results) else 1)

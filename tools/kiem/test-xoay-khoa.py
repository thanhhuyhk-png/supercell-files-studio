"""Free self-test of the ElevenLabs key rotation in tools/kelano/wi.py (fake HTTP, fake keys, no credits).

Run from the studio folder:  python ../tools/kiem/test-xoay-khoa.py   (or: python -m pytest ../tools/kiem/test-xoay-khoa.py)
The error bodies follow the official reference (elevenlabs.io/docs/eleven-api/resources/errors): 402 insufficient_credits,
and 401 quota_exceeded ("This request exceeds your quota limit of ...").
"""
import contextlib
import io
import json
import os
import pathlib
import sys
import urllib.error

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'kelano'))
import wi  # noqa: E402  (needs the studio as cwd)

K1, K2 = 'fake-key-one-842c', 'fake-key-two-93ef'


def setup(env: dict) -> None:
    """Fresh key state with exactly these keys in the environment (any real ones are hidden for the test)."""
    for n in wi.KEY_NAMES:
        os.environ.pop(n, None)
    os.environ.update(env)
    wi._keys, wi._key_at = None, 0
    wi._dotenv = lambda name: None  # never read a real .env


def err(status: int, detail) -> urllib.error.HTTPError:
    return urllib.error.HTTPError('https://api.elevenlabs.io/x', status, 'err', {}, io.BytesIO(json.dumps({'detail': detail}).encode()))


class Reply:
    def __init__(self, data: bytes):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self) -> bytes:
        return self.data


def fake_server(answers: dict) -> list:
    """answers: key -> HTTPError to raise, or bytes to return. Returns the log of (key, path, body) sent."""
    sent = []

    def _open(req, timeout=None):
        k = req.get_header('Xi-api-key')
        sent.append((k, req.full_url, req.data))
        a = answers[k]
        if isinstance(a, Exception):
            raise a
        return Reply(a)

    wi._open = _open
    return sent


def run(path='/v1/sound-generation', body=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            return wi.api(path, body or {'text': 'boom', 'duration_seconds': 1}), out.getvalue(), None
        except (SystemExit, urllib.error.URLError) as e:  # URLError also covers HTTPError
            return None, out.getvalue(), e


def test_key1_out_of_credit_switches_to_key2_and_resends_same_request() -> None:
    setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2, 'ELEVENLABS_API_KEY': K1})
    sent = fake_server({K1: err(401, {'status': 'quota_exceeded', 'message': 'This request exceeds your quota limit of 100.'}), K2: b'audio'})
    got, out, e = run(body={'text': 'same', 'duration_seconds': 2})
    assert e is None and got == b'audio', (e, got)
    assert [k for k, _, _ in sent] == [K1, K2], sent
    assert sent[0][1:] == sent[1][1:], 'the retry must be the very same request'
    assert 'đã chuyển sang khoá 2 (…93ef)' in out, out
    assert K1 not in out and K2 not in out, 'a full key was printed'
    # the run keeps the working key: the next request goes straight to key 2
    sent.clear()
    run()
    assert [k for k, _, _ in sent] == [K2], sent


def test_402_insufficient_credits_also_switches() -> None:
    setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2})
    fake_server({K1: err(402, {'type': 'payment_required', 'code': 'insufficient_credits', 'message': 'Your account does not have enough credits'}), K2: b'ok'})
    got, out, e = run()
    assert got == b'ok' and 'khoá 2' in out, (got, out, e)


def test_other_errors_never_switch() -> None:
    cases = [
        (404, {'type': 'not_found', 'code': 'voice_not_found', 'status': 'voice_not_found', 'message': 'voice missing'}),
        (400, {'type': 'validation_error', 'code': 'invalid_parameters', 'message': 'bad'}),
        (422, [{'loc': ['body', 'text'], 'msg': 'field required'}]),
        (401, {'status': 'invalid_api_key', 'message': 'Invalid API key'}),
        (429, {'type': 'rate_limit_error', 'code': 'rate_limit_exceeded', 'message': 'slow down'}),
        (500, {'type': 'internal_error', 'code': 'internal_error', 'message': 'oops'}),
    ]
    for status, detail in cases:
        setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2})
        sent = fake_server({K1: err(status, detail), K2: b'should not be reached'})
        got, out, e = run()
        assert isinstance(e, urllib.error.HTTPError) and e.code == status, (status, e)
        assert json.loads(e.read())['detail'] == detail, 'the caller must still be able to read the error body'
        assert [k for k, _, _ in sent] == [K1], (status, sent)
        assert 'chuyển' not in out and wi.key_index() == 0, (status, out)


def test_network_error_never_switches() -> None:
    setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2})
    sent = fake_server({K1: urllib.error.URLError('no route'), K2: b'x'})
    got, out, e = run()
    assert isinstance(e, urllib.error.URLError) and [k for k, _, _ in sent] == [K1], (e, sent)


def test_both_keys_out_of_credit_stops_clearly() -> None:
    setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2})
    q = {'status': 'quota_exceeded', 'message': 'This request exceeds your quota limit of 100.'}
    sent = fake_server({K1: err(401, q), K2: err(401, q)})
    got, out, e = run()
    assert isinstance(e, SystemExit), e
    msg = str(e.code)
    assert 'hết credit ở mọi khoá' in msg and '…842c' in msg and '…93ef' in msg, msg
    assert K1 not in msg and K2 not in msg, 'a full key was printed'
    assert [k for k, _, _ in sent] == [K1, K2], 'each key is tried once, no loop'


def test_old_single_key_still_works_and_alias_is_not_tried_twice() -> None:
    setup({'ELEVENLABS_API_KEY': K1})
    fake_server({K1: b'ok'})
    assert run()[0] == b'ok'
    assert [n for n, _ in wi.api_keys()] == ['ELEVENLABS_API_KEY']
    setup({'ELEVENLABS_API_KEY_1': K1, 'ELEVENLABS_API_KEY_2': K2, 'ELEVENLABS_API_KEY': K1})
    assert [n for n, _ in wi.api_keys()] == ['ELEVENLABS_API_KEY_1', 'ELEVENLABS_API_KEY_2']


def test_no_key_at_all_stops() -> None:
    setup({})
    got, out, e = run()
    assert isinstance(e, SystemExit) and 'No ElevenLabs key' in str(e.code), e


if __name__ == '__main__':
    saved = {n: os.environ.get(n) for n in wi.KEY_NAMES}
    tests = [v for k, v in dict(globals()).items() if k.startswith('test_')]
    try:
        for t in tests:
            t()
            print('ok', t.__name__)
    finally:
        for n, v in saved.items():
            os.environ.pop(n, None) if v is None else os.environ.__setitem__(n, v)
    print(f'{len(tests)}/{len(tests)} passed')

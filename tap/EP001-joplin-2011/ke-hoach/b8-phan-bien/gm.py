"""Gọi Gemini API cho QC B8 (khóa lấy từ biến môi trường GEMINI_API_KEY qua `gk run`, không in khóa).
gk run -- python -I _tam/b8/gemini/gm.py models
gk run -- python -I _tam/b8/gemini/gm.py review <model> <prompt.md> <ra.md> <tệp1> [tệp2 ...]"""
import json, mimetypes, os, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
K = os.environ['GEMINI_API_KEY']
B = 'https://generativelanguage.googleapis.com'

def req(url, data=None, headers=None, method=None):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    r.add_header('x-goog-api-key', K)
    try:
        with urllib.request.urlopen(r, timeout=900) as f:
            return f.read(), dict(f.headers)
    except urllib.error.HTTPError as e:
        print('HTTP', e.code, e.read().decode('utf-8', 'replace')[:1500], flush=True)
        raise SystemExit(1)

def upload(p):
    mt = mimetypes.guess_type(p)[0] or 'application/octet-stream'
    data = open(p, 'rb').read()
    _, h = req(f'{B}/upload/v1beta/files', json.dumps({'file': {'display_name': os.path.basename(p)}}).encode(),
               {'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start',
                'X-Goog-Upload-Header-Content-Length': str(len(data)), 'X-Goog-Upload-Header-Content-Type': mt,
                'Content-Type': 'application/json'})
    url = h.get('X-Goog-Upload-URL') or h.get('x-goog-upload-url')
    body, _ = req(url, data, {'X-Goog-Upload-Command': 'upload, finalize', 'X-Goog-Upload-Offset': '0'})
    f = json.loads(body)['file']
    while f.get('state') == 'PROCESSING':
        time.sleep(5)
        f = json.loads(req(f"{B}/v1beta/{f['name']}")[0])
    print('tai len', os.path.basename(p), f.get('state'), flush=True)
    return {'file_data': {'mime_type': f['mimeType'], 'file_uri': f['uri']}}

if sys.argv[1] == 'models':
    ms = json.loads(req(f'{B}/v1beta/models?pageSize=200')[0])['models']
    for m in ms:
        if 'generateContent' in m.get('supportedGenerationMethods', []):
            print(m['name'], '|', m.get('displayName'), '|', m.get('outputTokenLimit'))
else:
    model, pr, ra, files = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
    parts = [upload(p) for p in files] + [{'text': open(pr, encoding='utf-8').read()}]
    body = {'contents': [{'role': 'user', 'parts': parts}],
            'generationConfig': {'maxOutputTokens': 32000, 'temperature': 0.4}}
    if os.environ.get('THINK'):
        body['generationConfig']['thinkingConfig'] = {'thinkingLevel': os.environ['THINK']}
    t = time.time()
    out = json.loads(req(f'{B}/v1beta/models/{model}:generateContent', json.dumps(body).encode(),
                         {'Content-Type': 'application/json'})[0])
    txt = ''.join(p.get('text', '') for p in out['candidates'][0]['content']['parts'])
    open(ra, 'w', encoding='utf-8').write(txt)
    print(json.dumps({'model': model, 'giay': round(time.time() - t), 'usage': out.get('usageMetadata'),
                      'finish': out['candidates'][0].get('finishReason'), 'ky_tu': len(txt)}, ensure_ascii=False))

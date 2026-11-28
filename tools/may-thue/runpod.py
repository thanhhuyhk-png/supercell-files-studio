"""Điều khiển máy GPU thuê trên RunPod từ máy nhà, không cần mở web (API chính thức, chỉ dùng thư viện chuẩn).

  python -X utf8 -I tools/may-thue/runpod.py gia [4090|5090|...]     giá và tình trạng còn máy (không tốn tiền)
  python -X utf8 -I tools/may-thue/runpod.py ds                      danh sách máy đang có, giá mỗi giờ, cổng SSH
  python -X utf8 -I tools/may-thue/runpod.py thue 4090               chỉ báo giá, KHÔNG thuê
  python -X utf8 -I tools/may-thue/runpod.py thue 4090 --dong-y      thuê thật (tốn tiền): chỉ chạy sau khi anh đồng ý
  python -X utf8 -I tools/may-thue/runpod.py cho <id>                chờ máy lên, in lệnh SSH
  python -X utf8 -I tools/may-thue/runpod.py xoa <id>                xoá hẳn máy (ngừng mọi khoản tiền)

Khoá đọc từ biến môi trường RUNPOD_API_KEY (hoặc biến người dùng Windows cùng tên); không bao giờ in ra.
Máy thuê: Secure Cloud, On-Demand, mẫu PyTorch Ubuntu 24.04, ổ 50 GB, chỉ mở cổng SSH, NVIDIA_DRIVER_CAPABILITIES=all
(bắt buộc cho Eevee). Khoá SSH: ~/.ssh/goha_runpod (khoá công khai đã lưu trong tài khoản RunPod).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

REST = 'https://rest.runpod.io/v1'
GQL = 'https://api.runpod.io/graphql'
ANH = 'runpod/pytorch:1.5.0-cu1281-torch280-ubuntu2404'
CARD = {'4090': 'NVIDIA GeForce RTX 4090', '5090': 'NVIDIA GeForce RTX 5090', '5080': 'NVIDIA GeForce RTX 5080',
        'l40s': 'NVIDIA L40S', 'a6000': 'NVIDIA RTX A6000', 'pro6000': 'NVIDIA RTX PRO 6000 Blackwell Server Edition'}
KHOA_SSH = os.path.expanduser('~/.ssh/goha_runpod')


def khoa() -> str:
    k = os.environ.get('RUNPOD_API_KEY')
    if not k and sys.platform == 'win32':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as h:
                k = winreg.QueryValueEx(h, 'RUNPOD_API_KEY')[0]
        except OSError:
            k = None
    if not k:
        raise SystemExit('chưa có RUNPOD_API_KEY (xem docs/thue-gpu-runpod.md)')
    return k


def goi(method: str, url: str, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {khoa()}', 'Content-Type': 'application/json',
                                          # Cloudflare của rest.runpod.io chặn User-Agent mặc định «Python-urllib» (lỗi 1010)
                                          'User-Agent': 'goha-runpod/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode()
            return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f'RunPod trả lỗi {e.code}: {e.read().decode()[:400]}')


def gia(loc: str = '') -> list[dict]:
    """Giá Secure Cloud và tình trạng còn máy cho 1 card (GraphQL, không tốn tiền)."""
    q = '{ gpuTypes { id displayName memoryInGb securePrice lowestPrice(input: {gpuCount: 1, secureCloud: true}) { stockStatus uninterruptablePrice } } }'
    d = goi('POST', GQL, {'query': q}).get('data', {}).get('gpuTypes', [])
    ra = []
    for g in d:
        if loc and loc.lower() not in (g['id'] + g['displayName']).lower():
            continue
        lp = g.get('lowestPrice') or {}
        ra.append({'card': g['displayName'], 'id': g['id'], 'vram': g['memoryInGb'], 'usd_gio': g.get('securePrice'),
                   'con_may': lp.get('stockStatus')})
    return ra


def ds() -> list[dict]:
    out = []
    for p in goi('GET', f'{REST}/pods'):
        pm = p.get('portMappings') or {}
        out.append({'id': p['id'], 'ten': p.get('name'), 'trang_thai': p.get('desiredStatus'), 'usd_gio': p.get('costPerHr'),
                    'ssh': f"ssh -i {KHOA_SSH} -p {pm['22']} root@{p['publicIp']}" if p.get('publicIp') and pm.get('22') else None})
    return out


def thue(loai: str, dong_y: bool) -> None:
    gpu = CARD.get(loai.lower(), loai)
    g = [x for x in gia() if x['id'] == gpu]
    bao = {'card': gpu, 'usd_gio_secure': g[0]['usd_gio'] if g else None, 'con_may': g[0]['con_may'] if g else None,
           'ghi_chu': 'cộng khoảng 0,01 USD/giờ ổ đĩa; tính theo mili giây; nhớ xoá máy khi xong'}
    if not dong_y:
        print('BAO-GIA ' + json.dumps(bao, ensure_ascii=False))
        print('chưa thuê. Thuê thật: thêm --dong-y (chỉ sau khi anh đồng ý trong chat)')
        return
    body = {'name': f'goha-render-{time.strftime("%m%d-%H%M")}', 'imageName': ANH, 'gpuTypeIds': [gpu], 'gpuCount': 1,
            'cloudType': 'SECURE', 'computeType': 'GPU', 'interruptible': False, 'containerDiskInGb': 50, 'volumeInGb': 0,
            'ports': ['22/tcp'], 'env': {'NVIDIA_DRIVER_CAPABILITIES': 'all'}}
    p = goi('POST', f'{REST}/pods', body)
    print('DA-THUE ' + json.dumps({'id': p.get('id'), 'usd_gio': p.get('costPerHr'), 'trang_thai': p.get('desiredStatus')}, ensure_ascii=False))


def cho(pid: str, giay: int = 600) -> None:
    het = time.time() + giay
    while time.time() < het:
        p = goi('GET', f'{REST}/pods/{pid}')
        pm = p.get('portMappings') or {}
        if p.get('publicIp') and pm.get('22'):
            print('SSH ' + json.dumps({'host': p['publicIp'], 'port': pm['22'],
                                       'lenh': f"ssh -i {KHOA_SSH} -p {pm['22']} root@{p['publicIp']}"}))
            return
        time.sleep(10)
    raise SystemExit(f'máy {pid} chưa lên sau {giay} s: kiểm trên web hoặc xoá máy')


def main() -> None:
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    lenh = a[0]
    if lenh == 'gia':
        for x in sorted(gia(a[1] if len(a) > 1 else ''), key=lambda x: x['usd_gio'] or 99):
            print(json.dumps(x, ensure_ascii=False))
    elif lenh == 'ds':
        for x in ds():
            print(json.dumps(x, ensure_ascii=False))
    elif lenh == 'thue' and len(a) > 1:
        thue(a[1], '--dong-y' in a)
    elif lenh == 'cho' and len(a) > 1:
        cho(a[1])
    elif lenh == 'xoa' and len(a) > 1:
        goi('DELETE', f'{REST}/pods/{a[1]}')
        print(f'DA-XOA {a[1]}')
    else:
        raise SystemExit(__doc__)


main()

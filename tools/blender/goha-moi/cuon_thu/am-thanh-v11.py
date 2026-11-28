"""Âm thanh demo cuộn v11 (từ am-thanh-v10.py, sửa theo QC vòng 14: nền bến xe lấy đoạn đều và hạ 6 dB (#131), bỏ tiếng bíp đồng hồ
không có nguồn trên hình (#132), thêm lớp nhạc nền tổng hợp bằng mã từ s5 tới hết (#133, giấy phép sạch: không Suno, không thư viện),
số master ghi theo ebur128 của file đã xuất (#137)). Ghi chú bản v10: (từ v10, sửa theo QC vòng 13: tiếng bấm khớp nhịp ngón cái mới ở s1, s2; "ting" trước cú ngẩng;
nâng nền 2 giây đầu và cuối, hạ tiếng rung; đo độ to theo đoạn). Bản v10: chỉ dùng file có sẵn trong studio/library (không giọng, không dịch vụ trả phí).
Dựng bằng ffmpeg: nền không khí theo cảnh + hiệu ứng theo khung cắt, rồi chuẩn hoá master -14 LUFS, đỉnh <= -1 dBTP (loudnorm 2 lượt, tuyến tính).
    python -I am-thanh-v11.py        # ra cuon-thu/demo-v11.mp4, cuon-thu/am-thanh-v11.json, tmp/nhac-v11.wav
"""
import json
import re
import subprocess
from pathlib import Path

GOC = Path(__file__).resolve().parents[4]
LIB = GOC / 'studio' / 'library'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu'
VIDEO = RA / 'cuon-12s-v11.mp4'
OUT = RA / 'demo-v11.mp4'
FPS = 30.0
DAI = 12.0  # giây
# mốc cắt (khung): s1 0, s1b 54, s2 72, s3a 102, s3b 140, s4 162, s5 228, s6 264, s7 318


def t(k):
    return k / FPS


# (tên cue, file, bắt đầu giây của cue trên cuộn, cắt file từ giây, dài giây, dB, fade vào, fade ra, ghi chú)
NEN = [
    ('phong-do-ten', 'sfx/room_tone-e711a45f.mp3', 0.0, 0.0, DAI, 7.0, 0.0, 0.5, 'nền phòng đêm suốt cuộn'),
    ('quat-tran-1', 'cc0/quat_tran_cc0.mp3', 0.0, 20.0, t(102) + 0.3, -1.0, 0.0, 0.5, 'quạt trần phòng ngủ, s1-s2'),
    ('quat-tran-2', 'cc0/quat_tran_cc0.mp3', t(264) - 0.2, 40.0, DAI - t(264) + 0.2, 3.0, 0.3, 0.0, 'quạt trần khi về phòng ngủ, s6-s7'),
    ('dien-vo', 'sfx/power_hum-ae629acb.mp3', t(102), 0.0, 3.0, -14.0, 0.3, 0.5, 'tiếng điện ù dâng trong tổng đài, s3a'),
    ('ben-xe', 'cc0/xe_khach_cc0.mp3', t(162) - 0.25, 129.3, t(264) - t(162) + 0.5, -16.0, 0.3, 0.4, 'bến xe, s4-s5: đoạn 129,3 s của file đều (đỉnh hơn trung vị 1,2 dB; đoạn 120 s cũ có sự kiện to rồi tụt 10 dB)'),
    ('gio-pho', 'sfx/roof_wind-cedc7edc.mp3', t(162) - 0.25, 0.0, 7.0, -15.0, 0.3, 0.4, 'gió và xe cộ xa, s4-s5'),
]
SFX = [
    # nhịp ngón cái (nhip_bam, seed 3): s1 khung cảnh 4, 13, 22, 28, 35, 44 -> khung cuộn 3, 12, 21, 27, 34, 43; s2 -> 75, 84, 93
    ('tap-1', 'earshot/c_pro_tap_glass.wav', t(3), 0.0, None, -24.0, 'ngón cái bấm màn hình, s1'),
    ('tap-2', 'earshot/c_pro_tap_glass.wav', t(12), 0.0, None, -24.0, 'bấm, s1'),
    ('tap-3', 'earshot/c_pro_tap_glass.wav', t(43), 0.0, None, -25.0, 'bấm lại sau khi cúi về máy, s1'),
    ('ting', 'sfx/ting_ck-0b2e77b1.mp3', t(17), 0.0, None, -2.0, 'thông báo tin nhắn, ngay trước cú ngẩng đầu (k20), s1'),
    ('tap-s2-1', 'earshot/c_pro_tap_glass.wav', t(75), 0.0, None, -24.0, 'ngón cái bấm thấy rõ ở góc nhìn thứ nhất, s2'),
    ('tap-s2-2', 'earshot/c_pro_tap_glass.wav', t(84), 0.0, None, -24.0, 'bấm, s2'),
    ('tap-s2-3', 'earshot/c_pro_tap_glass.wav', t(93), 0.0, None, -25.0, 'bấm, s2'),
    ('u-nhe-dong-ho', 'sfx/power_hum-ae629acb.mp3', t(54), 0.0, 0.8, -27.0, 'tiếng ù điện rất nhẹ của đồng hồ số, s1b'),
    ('dt-rung', 'sfx/dt_rung-af213500.mp3', t(70), 0.0, 0.7, -32.0, 'điện thoại rung khi cắt sang màn hình, s2'),
    ('chuyen-vao-dau', 'earshot/c_whoosh_fast_crisp.wav', t(98), 0.0, None, -16.0, 'xuyên qua màn hình vào tổng đài (khung 98-108)'),
    ('cau-dao', 'sfx/switch_off-9588c15a.mp3', t(147), 0.0, None, -8.0, 'gạt cầu dao lớn, s3b'),
    ('mat-dien', 'sfx/power_down-46ef6bed.mp3', t(151), 0.0, t(162) - t(151) + 0.1, -10.0, 'cả phòng sập tối sau cú gạt (k152-156); QC 15 #131: cắt ở mốc cắt s4, không tràn sang bến xe'),
    ('bang-lat-1', 'sfx/counter_tick-37ca9370.mp3', t(179), 0.0, 0.9, -16.0, 'bảng lật chữ bến xe, s4'),
    ('dem-cuu', 'sfx/counter_tick-37ca9370.mp3', t(209), 0.0, 1.5, -13.0, 'chip đếm cừu chạy số k209-253, nhanh dần theo số'),
    ('dem-cuu-xong', 'sfx/ding-a322cf81.mp3', t(250), 0.0, 0.6, -17.0, 'số dừng ở 1,000'),
    ('nhip-tim', 'sfx/drone_hit-75f05067.mp3', t(262), 0.0, 1.6, -22.0, 'nặng nề trước khi về phòng ngủ, s5 sang s6'),
    ('tho-dai', 'sfx/a_tho_ra-9c569257.mp3', t(344), 0.0, None, 8.0, 'thở dài ở cuối, s7'),
]


NHAC = RA / 'tmp' / 'nhac-v11.wav'
NHAC_TU = t(228) - 0.6  # vào từ cuối s4, rõ ở s6-s7
NHAC_DB = float(__import__('os').environ.get('NHAC_DB', '-6'))


def tao_nhac():
    """Nhạc nền tổng hợp bằng numpy (pad ba hợp âm + vài nốt kiểu đàn phím), không dùng mẫu thu nào: giấy phép là của mình.
    Am(add9) -> Fmaj7 -> C/E -> giữ; giai điệu E5 D5 C5 A4 rơi chậm ở đoạn khóc. Hồi âm bằng aecho của ffmpeg."""
    import numpy as np
    import wave
    sr = 48000
    dai = DAI - NHAC_TU
    n = int(dai * sr)
    tt = np.arange(n) / sr
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)  # noqa: E731
    out = np.zeros(n)
    hop = [(0.0, (45, 57, 60, 64, 71)), (1.6, (41, 57, 60, 64, 65)), (3.0, (40, 55, 60, 64, 67))]
    for i, (a, nots) in enumerate(hop):
        b = hop[i + 1][0] + 0.8 if i + 1 < len(hop) else dai
        env = np.clip((tt - a) / 0.9, 0, 1) * np.clip((b - tt) / 0.9, 0, 1)
        for m in nots:
            for det in (-0.12, 0.12):
                f = hz(m + det / 12)
                out += env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * (0.5 if m < 50 else 0.22)
    for a, m in ((2.2, 76), (2.9, 74), (3.6, 72), (4.6, 69)):
        f = hz(m)
        u = np.clip(tt - a, 0, None)
        env = (tt >= a) * np.exp(-u * 2.4) * (1 - np.exp(-u * 300))
        out += env * (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u) + 0.12 * np.sin(6 * np.pi * f * u)) * 0.45
    out *= np.clip(tt / 1.2, 0, 1) * np.clip((dai - tt) / 0.4, 0, 1)
    out /= np.abs(out).max() + 1e-9
    kho = RA / 'tmp' / 'nhac-v11-kho.wav'
    with wave.open(str(kho), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((out * 0.7 * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(kho), '-af',
                    'lowpass=f=3200,aecho=0.8:0.6:120|260:0.35|0.22,aformat=sample_rates=48000:channel_layouts=stereo', str(NHAC)], check=True)


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def loc_filter(i, kind, cue):
    """Bộ lọc một cue: cắt, vào/ra, độ lớn, dời về đúng giây."""
    if kind == 'nen':
        ten, f, start, off, d, db, fi, fo, _ = cue
        d = min(d, max(0.1, dur(LIB / f) - off))
        chain = f'[{i}:a]atrim=start={off:.3f}:duration={d:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo'
        if fi:
            chain += f',afade=t=in:d={fi}'
        if fo:
            chain += f',afade=t=out:st={max(0.0, d - fo):.3f}:d={fo}'
    else:
        ten, f, start, off, d, db, _ = cue
        chain = f'[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo'
        if d:
            chain += f',atrim=start=0:duration={d},asetpts=PTS-STARTPTS,afade=t=out:st={max(0.0, d - 0.25):.3f}:d=0.25'
    chain += f',volume={db}dB,adelay={int(start * 1000)}|{int(start * 1000)}[a{i}]'
    return chain


def main():
    tao_nhac()
    NEN.append(('nhac-tong-hop', str(NHAC), NHAC_TU, 0.0, DAI - NHAC_TU, NHAC_DB, 0.0, 0.0, 'nhạc nền tổng hợp bằng mã (tmp/nhac-v11.wav)'))
    cues = [('nen', c) for c in NEN] + [('sfx', c) for c in SFX]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for kind, c in cues:
        f = c[1]
        cmd += ['-i', str(LIB / f)]
    filt = [loc_filter(i, kind, c) for i, (kind, c) in enumerate(cues)]
    n = len(cues)
    mix = ''.join(f'[a{i}]' for i in range(n))
    filt.append(f'{mix}amix=inputs={n}:normalize=0:duration=longest,atrim=duration={DAI},apad=whole_dur={DAI}[mix]')
    base = ';'.join(filt)
    raw = RA / 'tmp' / 'am-thanh-v11-tho.wav'
    raw.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd + ['-filter_complex', base, '-map', '[mix]', '-ar', '48000', str(raw)], check=True)
    # chuẩn hoá master: lượt 1 đo, lượt 2 tuyến tính
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True)
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    master = RA / 'tmp' / 'am-thanh-v11-master.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', ln + ',aformat=sample_rates=48000', str(master)], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(VIDEO), '-i', str(master), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                    '-shortest', '-movflags', '+faststart', str(OUT)], check=True)
    # đo lại: master và riêng nền (không SFX)
    def luf(p, extra=''):
        rr = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json' + extra, '-f', 'null', '-'], capture_output=True, text=True, check=True)
        j = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', rr.stderr, re.S).group(0))
        return dict(lufs=float(j['input_i']), dinh_dbtp=float(j['input_tp']), lra=float(j['input_lra']))
    nen_only = RA / 'tmp' / 'am-thanh-v11-nen.wav'
    nb = [('nen', c) for c in NEN]
    cmd2 = ['ffmpeg', '-y', '-loglevel', 'error']
    for _, c in nb:
        cmd2 += ['-i', str(LIB / c[1])]
    f2 = ';'.join(loc_filter(i, k, c) for i, (k, c) in enumerate(nb)) + ';' + ''.join(f'[a{i}]' for i in range(len(nb))) + f'amix=inputs={len(nb)}:normalize=0:duration=longest,atrim=duration={DAI}[o]'
    subprocess.run(cmd2 + ['-filter_complex', f2, '-map', '[o]', '-ar', '48000', str(nen_only)], check=True)
    mst, nen = luf(OUT), luf(nen_only)
    rr_ = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(OUT), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, check=True)
    mst['lufs_ebur128'] = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', rr_.stderr)[-1])
    mst['dinh_that_dbfs_ebur128'] = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', rr_.stderr)[-1])
    gain = mst['lufs'] - float(m['input_i'])  # độ lợi thật của lượt chuẩn hoá
    so = dict(master=mst, nen_truoc_chuan_hoa=nen, nen_sau_chuan_hoa_lufs=round(nen['lufs'] + gain, 1),
              do_lan_1=m, cue_nen=[dict(ten=c[0], file=c[1], bat_dau_s=round(c[2], 2), db=c[5]) for c in NEN],
              cue_sfx=[dict(ten=c[0], file=c[1], bat_dau_s=round(c[2], 2), khung=round(c[2] * FPS), db=c[5], ghi_chu=c[6]) for c in SFX])
    json.dump(so, open(RA / 'am-thanh-v11.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # độ to theo đoạn (QC 13 #118: số tích hợp che mất đoạn câm đầu cuộn)
    doan = []
    for a, b in ((0, 1.8), (1.8, 2.4), (2.4, 3.4), (3.4, 5.4), (5.4, 8.8), (8.8, 10.6), (10.6, 12.0)):
        rr = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', str(a), '-t', str(b - a), '-i', str(OUT), '-af', 'ebur128', '-f', 'null', '-'],
                            capture_output=True, text=True, check=True)
        mi = re.findall(r'I:\s+(-?[\d.]+) LUFS', rr.stderr)
        doan.append(dict(tu_s=a, den_s=b, lufs=float(mi[-1]) if mi else None))
    so['theo_doan'] = doan
    json.dump(so, open(RA / 'am-thanh-v11.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: so[k] for k in ('master', 'nen_sau_chuan_hoa_lufs', 'theo_doan')}))


main()

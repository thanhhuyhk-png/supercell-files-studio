"""Âm thanh demo cuộn v10 (từ v10, sửa theo QC vòng 13: tiếng bấm khớp nhịp ngón cái mới ở s1, s2; "ting" trước cú ngẩng;
nâng nền 2 giây đầu và cuối, hạ tiếng rung; đo độ to theo đoạn). Bản v10: chỉ dùng file có sẵn trong studio/library (không giọng, không dịch vụ trả phí).
Dựng bằng ffmpeg: nền không khí theo cảnh + hiệu ứng theo khung cắt, rồi chuẩn hoá master -14 LUFS, đỉnh <= -1 dBTP (loudnorm 2 lượt, tuyến tính).
    python -I am-thanh-v10.py        # ra cuon-thu/demo-v10.mp4, cuon-thu/am-thanh-v10.json (bảng cue + số đo)
"""
import json
import re
import subprocess
from pathlib import Path

GOC = Path(__file__).resolve().parents[4]
LIB = GOC / 'studio' / 'library'
RA = GOC / 'studio' / 'out' / 'goha-moi' / 'cuon-thu'
VIDEO = RA / 'cuon-12s-v10.mp4'
OUT = RA / 'demo-v10.mp4'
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
    ('ben-xe', 'cc0/xe_khach_cc0.mp3', t(162) - 0.25, 120.0, t(264) - t(162) + 0.5, -10.0, 0.3, 0.4, 'bên trong xe khách/bến xe, s4-s5'),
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
    ('bip-so', 'earshot/a_ding_nho.wav', t(54) + 0.08, 0.0, None, -16.0, 'đồng hồ số nhấp dấu hai chấm: một tiếng bíp nhỏ, s1b'),
    ('u-nhe-dong-ho', 'sfx/power_hum-ae629acb.mp3', t(54), 0.0, 0.8, -27.0, 'tiếng ù điện rất nhẹ của đồng hồ số, s1b'),
    ('dt-rung', 'sfx/dt_rung-af213500.mp3', t(70), 0.0, 0.7, -32.0, 'điện thoại rung khi cắt sang màn hình, s2'),
    ('chuyen-vao-dau', 'earshot/c_whoosh_fast_crisp.wav', t(98), 0.0, None, -16.0, 'xuyên qua màn hình vào tổng đài (khung 98-108)'),
    ('cau-dao', 'sfx/switch_off-9588c15a.mp3', t(147), 0.0, None, -8.0, 'gạt cầu dao lớn, s3b'),
    ('mat-dien', 'sfx/power_down-46ef6bed.mp3', t(151), 0.0, 1.9, -10.0, 'cả phòng sập tối sau cú gạt (k152-156), chỉ còn núm đỏ'),
    ('bang-lat-1', 'sfx/counter_tick-37ca9370.mp3', t(172), 0.0, 0.9, -19.0, 'bảng lật chữ bến xe, s4'),
    ('dem-cuu', 'sfx/counter_tick-37ca9370.mp3', t(209), 0.0, 1.5, -13.0, 'chip đếm cừu chạy số k209-253, nhanh dần theo số'),
    ('dem-cuu-xong', 'sfx/ding-a322cf81.mp3', t(253), 0.0, 0.6, -17.0, 'số dừng ở 1,000'),
    ('nhip-tim', 'sfx/drone_hit-75f05067.mp3', t(262), 0.0, 1.6, -22.0, 'nặng nề trước khi về phòng ngủ, s5 sang s6'),
    ('tho-dai', 'sfx/a_tho_ra-9c569257.mp3', t(344), 0.0, None, 8.0, 'thở dài ở cuối, s7'),
]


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
    raw = RA / 'tmp' / 'am-thanh-v10-tho.wav'
    raw.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd + ['-filter_complex', base, '-map', '[mix]', '-ar', '48000', str(raw)], check=True)
    # chuẩn hoá master: lượt 1 đo, lượt 2 tuyến tính
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True)
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    master = RA / 'tmp' / 'am-thanh-v10-master.wav'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', ln + ',aformat=sample_rates=48000', str(master)], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(VIDEO), '-i', str(master), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                    '-shortest', '-movflags', '+faststart', str(OUT)], check=True)
    # đo lại: master và riêng nền (không SFX)
    def luf(p, extra=''):
        rr = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json' + extra, '-f', 'null', '-'], capture_output=True, text=True, check=True)
        j = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', rr.stderr, re.S).group(0))
        return dict(lufs=float(j['input_i']), dinh_dbtp=float(j['input_tp']), lra=float(j['input_lra']))
    nen_only = RA / 'tmp' / 'am-thanh-v10-nen.wav'
    nb = [('nen', c) for c in NEN]
    cmd2 = ['ffmpeg', '-y', '-loglevel', 'error']
    for _, c in nb:
        cmd2 += ['-i', str(LIB / c[1])]
    f2 = ';'.join(loc_filter(i, k, c) for i, (k, c) in enumerate(nb)) + ';' + ''.join(f'[a{i}]' for i in range(len(nb))) + f'amix=inputs={len(nb)}:normalize=0:duration=longest,atrim=duration={DAI}[o]'
    subprocess.run(cmd2 + ['-filter_complex', f2, '-map', '[o]', '-ar', '48000', str(nen_only)], check=True)
    mst, nen = luf(OUT), luf(nen_only)
    gain = mst['lufs'] - float(m['input_i'])  # độ lợi thật của lượt chuẩn hoá
    so = dict(master=mst, nen_truoc_chuan_hoa=nen, nen_sau_chuan_hoa_lufs=round(nen['lufs'] + gain, 1),
              do_lan_1=m, cue_nen=[dict(ten=c[0], file=c[1], bat_dau_s=round(c[2], 2), db=c[5]) for c in NEN],
              cue_sfx=[dict(ten=c[0], file=c[1], bat_dau_s=round(c[2], 2), khung=round(c[2] * FPS), db=c[5], ghi_chu=c[6]) for c in SFX])
    json.dump(so, open(RA / 'am-thanh-v10.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # độ to theo đoạn (QC 13 #118: số tích hợp che mất đoạn câm đầu cuộn)
    doan = []
    for a, b in ((0, 1.8), (1.8, 2.4), (2.4, 3.4), (3.4, 5.4), (5.4, 8.8), (8.8, 10.6), (10.6, 12.0)):
        rr = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', str(a), '-t', str(b - a), '-i', str(OUT), '-af', 'ebur128', '-f', 'null', '-'],
                            capture_output=True, text=True, check=True)
        mi = re.findall(r'I:\s+(-?[\d.]+) LUFS', rr.stderr)
        doan.append(dict(tu_s=a, den_s=b, lufs=float(mi[-1]) if mi else None))
    so['theo_doan'] = doan
    json.dump(so, open(RA / 'am-thanh-v10.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: so[k] for k in ('master', 'nen_sau_chuan_hoa_lufs', 'theo_doan')}))


main()

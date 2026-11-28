"""Step 8: the master. Renders the episode, then brings the mix to -14 LUFS with true peaks under -1 dBTP (fixed gain
plus a limiter, video copied untouched), measures the result and writes the report.

python <skill>/scripts/master.py <slug> [--skip-render] [--concurrency 6]
Writes out/<slug>/<slug>-raw.mp4, out/<slug>/<slug>-final.mp4 and out/<slug>/report.json
"""
import json, re, subprocess, sys, time

from wi import STUDIO, ep_dir, load_episode, load_json, loudness, out_dir, save_json

slug = sys.argv[1]
args = sys.argv[2:]
conc = args[args.index('--concurrency') + 1] if '--concurrency' in args else None
ep = load_episode(slug)
od = out_dir(slug)
raw = od / f'{slug}-raw.mp4'
final = od / f'{slug}-final.mp4'
npx = 'npx.cmd' if sys.platform == 'win32' else 'npx'

if '--skip-render' not in args:
    t0 = time.time()
    cmd = [npx, 'remotion', 'render', 'src/index.ts', ep['id'], str(raw), '--log', 'error']
    if conc:
        cmd += ['--concurrency', conc]
    print(' '.join(cmd))
    subprocess.run(cmd, cwd=STUDIO, check=True)
    print(f'rendered in {time.time() - t0:.0f} s')

I, TP, LRA = -14.0, -1.5, 11
# Fixed gain to the target, then a limiter (not loudnorm). Two-pass loudnorm falls back to dynamic mode when the mix
# needs several dB of lift: it pulls the bed up and flattens the hits (measured on Goha Lich Su: a blast 9.9 dB over
# the bed came out 8.3 dB over). alimiter caps sample peaks only, and the AAC encode adds inter-sample overshoot, so
# each pass measures the true peak of the final file and pulls the ceiling down by the overshoot, then re-aims the gain.
# The copy-paste example needed +11 dB: ceiling 0.8 gave -0.6 dBTP, 0.75 gave -1.1.


def render_master(gain, ceiling):
    af = f'volume={gain:.2f}dB,alimiter=limit={ceiling:.3f}:attack=3:release=60:level=false'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-c:v', 'copy', '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', str(final)], check=True)
    return loudness(final)  # integrated LUFS, true peak dBTP (ebur128 peak=true)


def miss(got, tpk):
    """How far a pass is from the target: 0 when both loudness and true peak are inside tolerance."""
    return max(0.0, abs(got - I) - 0.3) + max(0.0, tpk - (TP + 0.3))


raw_lufs = loudness(raw)[0]
gain, ceiling = I + 0.5 - raw_lufs, 0.8
passes = []  # (miss, gain, ceiling, lufs, true peak) of every pass rendered
for _ in range(4):
    got, tpk = render_master(gain, ceiling)
    passes.append((miss(got, tpk), gain, ceiling, got, tpk))
    if passes[-1][0] == 0:
        break
    if tpk > TP + 0.3:
        ceiling *= 10 ** ((TP - 0.2 - tpk) / 20)
    gain = min(gain + I - got, passes[-1][1] + 6)  # a saturated limiter turns gain into little loudness: step at most 6 dB
best = min(passes, key=lambda p: p[0])
if best is not passes[-1]:
    render_master(best[1], best[2])  # the last file on disk is not the best pass: render that one again
print(f'master: raw {raw_lufs:.1f} LUFS, fixed gain {best[1]:+.2f} dB, limiter ceiling {best[2]:.3f}, pass {passes.index(best) + 1} of {len(passes)}')
if best[0] > 0:
    print(f'! master did not converge in {len(passes)} passes: best was {best[3]:.1f} LUFS, {best[4]:.1f} dBTP. Lower the mix peaks (sfx_lu, a loud hit) and run again')
lufs, peak = loudness(final)
tp = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(final), '-af', f'loudnorm=I={I}:TP={TP}:print_format=json', '-f', 'null', '-'],
                    capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr
true_peak = float(json.loads(tp[tp.rfind('{'):tp.rfind('}') + 1])['input_tp'])
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(final)], capture_output=True, text=True).stdout.strip())
tl = load_json(ep_dir(slug) / 'timeline.json')
costs = load_json(od / 'costs.json', [])
report = {
    'episode': ep['id'], 'file': str(final), 'seconds': round(dur, 2), 'lufs': lufs, 'true_peak_dbtp': true_peak,
    'segments': len(tl['segments']), 'cuts_per_min': round((len(tl['segments']) - 1) / (tl['total'] / tl['fps']) * 60, 1),
    'elevenlabs_credits': sum(c['credits'] for c in costs), 'cost_lines': costs,
}
save_json(od / 'report.json', report)
print(json.dumps({k: v for k, v in report.items() if k != 'cost_lines'}, indent=1))
ok = abs(lufs + 14) <= 0.5 and true_peak <= -1.0
print('loudness OK' if ok else '! loudness off target: check the report')

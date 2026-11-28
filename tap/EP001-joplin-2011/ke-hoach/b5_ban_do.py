"""B5 — dựng dữ liệu bản đồ thật cho EP001 từ nguồn chính thức.

python -I tap/EP001-joplin-2011/ke-hoach/b5_ban_do.py     (từ gốc dự án)
Nguồn:
  - Ranh giới Joplin: Census 2010 TIGERweb (tigerWMS_Census2010 lớp 34, GEOID 2937592) -> nguon/joplin-ranh-gioi-2010.geojson
  - Đường đi lốc: SPC tornado database 1950–2023 (om 296616): bắt đầu 37.0524,-94.5932; kết thúc 36.9838,-94.2213;
    21.62 dặm; rộng tối đa 1600 yard -> nguon/spc-tornadoes.csv
Ghi: studio/src/episodes/EP001-joplin-2011/bando-data.ts (đường ranh giới đã chiếu sang tọa độ SVG, điểm đầu/cuối, px/dặm)
và in kiểm: độ dài đoạn đường đi nằm trong ranh giới thành phố, điểm chạm đất có ở ngoài ranh giới phía tây không.
"""
import csv, json, math, pathlib, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[3]
NG = ROOT / 'tap' / 'EP001-joplin-2011' / 'nguon'
OUT = ROOT / 'studio' / 'src' / 'episodes' / 'EP001-joplin-2011' / 'bando-data.ts'

g = json.loads((NG / 'joplin-ranh-gioi-2010.geojson').read_text(encoding='utf-8'))['features'][0]['geometry']
polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
row = next(r for r in csv.DictReader(open(NG / 'spc-tornadoes.csv', encoding='utf-8')) if r['om'] == '296616' and r['yr'] == '2011')
A = (float(row['slon']), float(row['slat']))
B = (float(row['elon']), float(row['elat']))
LEN_MI, WID_YD = float(row['len']), float(row['wid'])

LAT0 = 37.05
MI_LON = 69.172 * math.cos(math.radians(LAT0))  # dặm mỗi độ kinh
MI_LAT = 69.0


def mi(p):  # (lon, lat) -> dặm (x đông, y bắc) quanh gốc A
    return ((p[0] - A[0]) * MI_LON, (p[1] - A[1]) * MI_LAT)


def inside(pt, ring):
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def in_city(p):
    return any(inside(p, poly[0]) and not any(inside(p, h) for h in poly[1:]) for poly in polys)


# Đường gấp khúc theo mô tả NIST NCSTAR 3 chương 1 (tr. 8–15), tọa độ đường phố từ Census TIGER (nguon/tiger-duong-*.geojson):
#  chạm đất (SPC) -> hướng đông-đông bắc tới Schifferdecker Ave (-94.5494) -> due east dọc 26th St (37.0627 W / 37.0617 E)
#  qua 26th & Maiden Ln (-94.5318) tới Main St (-94.5135) -> rẽ đông bắc lên 20th St (37.0697) -> due east tới Range Line Rd
#  (-94.4787, tâm lốc ngay phía bắc 20th) -> đông nam qua Duquesne, cắt I-44 gần giao Hwy 249 (-94.4271, 37.0616) -> điểm cuối (SPC).
# Vị trí cắt Schifferdecker và chỗ rẽ lên 20th là [SUY LUẬN] nội suy giữa các mốc NIST nêu tên.
WP = [A, (-94.5494, 37.0590), (-94.5400, 37.0627), (-94.5318, 37.0627), (-94.5135, 37.0622), (-94.4990, 37.0697),
      (-94.4787, 37.0700), (-94.4271, 37.0616), B]
seg = [math.dist(mi(a), mi(b)) for a, b in zip(WP, WP[1:])]
tot = sum(seg)
pts = []
for (a, b), s in zip(zip(WP, WP[1:]), seg):
    n = max(2, int(s * 400))
    pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
pts.append(B)
N = len(pts) - 1
trong = [in_city(p) for p in pts]
dai_tp = sum(trong) / N * tot
vao = next(k for k, v in enumerate(trong) if v) / N
ra = (N - next(k for k, v in enumerate(reversed(trong)) if v)) / N
print(f'Đường gấp khúc: {tot:.2f} dặm (SPC {LEN_MI}, NIST 22.1); trong ranh giới 2010: {dai_tp:.2f} dặm (NIST: 6)')
print(f'Chạm đất trong thành phố? {in_city(A)}; vào thành phố ở {vao*tot:.2f} dặm, rời ở {ra*tot:.2f} dặm sau điểm chạm đất')

# ---- chiếu sang SVG: khung thành phố + đầu tuyến, x đông, y nam
allpts = [mi(p) for poly in polys for ring in poly for p in ring] + [mi(A)]
x0, x1 = min(p[0] for p in allpts) - 0.6, max(p[0] for p in allpts) + 0.6
y0, y1 = min(p[1] for p in allpts) - 0.4, max(p[1] for p in allpts) + 0.4
VX0, VX1, VY0, VY1 = 200, 1720, 140, 940
k = min((VX1 - VX0) / (x1 - x0), (VY1 - VY0) / (y1 - y0))
cx, cy = (VX0 + VX1) / 2, (VY0 + VY1) / 2
mx, my = (x0 + x1) / 2, (y0 + y1) / 2


def svg(p):
    x, y = mi(p)
    return (round(cx + (x - mx) * k, 1), round(cy - (y - my) * k, 1))


def simp(ring, tol=1.2):
    out = [svg(ring[0])]
    for p in ring[1:]:
        q = svg(p)
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) >= tol:
            out.append(q)
    return out


d = ''
for poly in polys:
    for ring in poly:
        s = simp(ring)
        if len(s) > 2:
            d += 'M ' + ' L '.join(f'{x} {y}' for x, y in s) + ' Z '
sa, sb = svg(A), svg(B)
# đường phố chính (TIGER) để làm nền bản đồ có tên thật
import glob
duong = {}
for f in glob.glob(str(NG / 'tiger-duong-*.geojson')):
    for e in json.loads(open(f, encoding='utf-8').read()).get('features', []):
        gg = e['geometry']
        for l in (gg['coordinates'] if gg['type'] == 'MultiLineString' else [gg['coordinates']]):
            s = simp([tuple(p) for p in l], 3)
            if len(s) > 1:
                duong.setdefault(e['properties']['NAME'], []).append('M ' + ' L '.join(f'{x} {y}' for x, y in s))
data = {
    'duongDi': [svg(p) for p in WP], 'duongPho': {k: ' '.join(v) for k, v in duong.items()},
    'ranhGioi': d.strip(), 'dau': sa, 'cuoi': sb, 'pxMoiDam': round(k, 2),
    'rongPx': round(WID_YD / 1760 * k, 1), 'vao': round(vao, 4), 'ra': round(ra, 4), 'daiTP': round(dai_tp, 2),
    'nguon': 'Census 2010 TIGER (GEOID 2937592); SPC tornado database om 296616',
}
OUT.write_text('// Sinh tự động bởi tap/EP001-joplin-2011/ke-hoach/b5_ban_do.py — không sửa tay.\n'
               f'export const BANDO = {json.dumps(data, ensure_ascii=False)} as const;\n', encoding='utf-8')
print(f'Ghi {OUT.name}: {len(d)} ký tự đường ranh giới, {k:.1f} px/dặm, dải rộng {data["rongPx"]} px; đầu {sa}, cuối {sb}')

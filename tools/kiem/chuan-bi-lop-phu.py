"""Prepare the Remotion overlay layer for an animatic: copy the background stills into studio/public and merge the
per-scene screen coordinates (c###.json written by tools/blender/goha3d/animatic.py) into one file the studio imports.
Optionally do the same for the moving-camera shots (animatic.py --chay): copy each c###/ frame folder and merge the
per-frame coordinates into a second file, and the per-frame particle-effect points (c###-hieu.json) into hieu-ung.json
beside it.

  python -X utf8 -I tools/kiem/chuan-bi-lop-phu.py <animatic dir> <public subdir> <toa-do.json out>
         [<may-chay dir> <public chay subdir> <toa-do-chay.json out>]
  e.g. studio/out/sinh-ton-365/animatic-nen  studio/public/sinh-ton-365/nen  studio/src/lop-phu/du-lieu/toa-do.json
       studio/out/sinh-ton-365/may-chay  studio/public/sinh-ton-365/chay  studio/src/lop-phu/du-lieu/toa-do-chay.json
"""
import json
import shutil
import sys
from pathlib import Path


def chep_moi(src: Path, dst: Path) -> None:
    """Copy src to dst unless dst is already as new."""
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        shutil.copy2(src, dst)


def gom_tinh(src: Path, pub: Path, out: Path) -> int:
    pub.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    gom, anh = {}, 0
    for p in sorted(src.glob('c[0-9][0-9][0-9].json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        gom[str(d['canh'])] = {k: v for k, v in d.items() if k not in ('canh', 'khung')}
        png = p.with_suffix('.png')
        if png.exists():
            chep_moi(png, pub / png.name)
            anh += 1
    out.write_text(json.dumps(gom, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    if not gom or anh != len(gom):
        raise SystemExit(f'thiếu ảnh nền: {anh} ảnh cho {len(gom)} cảnh')
    return len(gom)


def gom_chay(src: Path, pub: Path, out: Path) -> int:
    """Moving shots: only scenes whose frame folder holds exactly as many frames as the json has entries. The
    particle-effect points (c###-hieu.json, same frame count) go to hieu-ung.json beside <out>."""
    gom, hieu = {}, {}
    for p in sorted(src.glob('c[0-9][0-9][0-9].json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        khung = d.get('khung') or []
        thu_muc = src / p.stem
        anh = sorted(thu_muc.glob('[0-9][0-9][0-9][0-9].png')) if thu_muc.is_dir() else []
        if not khung or len(anh) != len(khung):
            print(f'bỏ qua {p.stem}: {len(anh)} ảnh, {len(khung)} khung toạ độ')
            continue
        (pub / p.stem).mkdir(parents=True, exist_ok=True)
        for a in anh:
            chep_moi(a, pub / p.stem / a.name)
        gom[str(d['canh'])] = khung
        ph = src / f'{p.stem}-hieu.json'
        if ph.exists():
            h = json.loads(ph.read_text(encoding='utf-8'))['khung']
            if len(h) == len(khung):
                hieu[str(d['canh'])] = h
            else:
                print(f'bỏ qua hiệu ứng {p.stem}: {len(h)} khung hiệu ứng, {len(khung)} khung toạ độ')
    out.write_text(json.dumps(gom, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    out.with_name('hieu-ung.json').write_text(json.dumps(hieu, separators=(',', ':')), encoding='utf-8')
    return len(gom)


def main() -> None:
    if len(sys.argv) not in (4, 7):
        raise SystemExit(__doc__)
    a = [Path(x) for x in sys.argv[1:]]
    ra = {'toa_do': gom_tinh(a[0], a[1], a[2])}
    if len(a) == 6:
        ra['canh_chay'] = gom_chay(a[3], a[4], a[5])
    print(json.dumps(ra, ensure_ascii=False))


main()

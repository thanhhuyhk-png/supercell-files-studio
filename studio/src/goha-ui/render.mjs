// Renders the Goha UI kit from one bundle (fast: the bundle is built once). Run from studio/:
//   node src/goha-ui/render.mjs stills   one PNG per component into out/goha-moi/ui/
//   node src/goha-ui/render.mjs reel     the moving reel, out/goha-moi/ui/goha-ui-dong.mp4
//   node src/goha-ui/render.mjs tex      Blender screen textures, out/goha-moi/ui/tex/<kind>-<pair>/*.png
// Concurrency stays at 2: Blender jobs share the machine.
import { bundle } from '@remotion/bundler';
import { renderFrames, renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const OUT = path.resolve('out/goha-moi/ui');
const STILLS = [
  ['BangDiem', '01-bang-diem-nho', 32],
  ['BangDiem', '02-bang-diem-to', 80],
  ['The', '03-the-chuong', 56],
  ['Chip', '04-chip-so-lieu', 58],
  ['Nghi', '05-chip-nghi', 104],
  ['Ten', '06-bang-ten', 44],
  ['Dau', '07-dau-dong', 42],
  ['Kim', '08-dong-ho-kim', 62],
  ['Lat', '09-bang-lat-dang-lat', 40],
  ['Lat', '10-bang-lat-xong', 146],
  ['ChiaDoi', '11-chia-doi', 40],
];
const KINDS = ['cot', 'radar', 'song', 'danh-sach', 'dong-ho'];
const PAIRS = ['ham', 'tim'];
// shape suffixes: '' = 16:9, -doc 9:19.5, -vuong 1:1, -dai 8:1. `tex` renders all; `tex -doc -vuong -dai` only the named ones ('' = 16:9 via `tex _`).
const ARGS = process.argv.slice(3).map((a) => (a === '_' ? '' : a));
const SUFFIXES = ARGS.length ? ARGS : ['', '-doc', '-vuong', '-dai'];
const concurrency = 2;

const mode = process.argv[2] ?? 'stills';
fs.mkdirSync(path.join(OUT, 'tex'), { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const comp = (id) => selectComposition({ serveUrl, id });

if (mode === 'stills') {
  for (const [id, name, frame] of STILLS) {
    const composition = await comp(`GohaUi-${id}`);
    await renderStill({ composition, serveUrl, frame, output: path.join(OUT, `${name}.png`), imageFormat: 'png' });
    console.log('still', name);
  }
} else if (mode === 'reel') {
  const composition = await comp('GohaUi-Dong');
  await renderMedia({ composition, serveUrl, codec: 'h264', outputLocation: path.join(OUT, 'goha-ui-dong.mp4'), concurrency });
  console.log('reel done');
} else if (mode === 'tex') {
  for (const kind of KINDS) {
    for (const sf of SUFFIXES) for (const pair of PAIRS) {
      const composition = await comp(`GohaUiTex-${kind}-${pair}${sf}`);
      const dir = path.join(OUT, 'tex', `${kind}-${pair}${sf}`);
      fs.rmSync(dir, { recursive: true, force: true });
      fs.mkdirSync(dir, { recursive: true });
      await renderFrames({ composition, serveUrl, outputDir: dir, imageFormat: 'png', concurrency, onFrameUpdate: () => {}, onStart: () => {} });
      for (const f of fs.readdirSync(dir)) {
        const m = /^element-(\d+)\.png$/.exec(f);
        if (m) fs.renameSync(path.join(dir, f), path.join(dir, `${kind}-${pair}${sf}_${String(Number(m[1])).padStart(4, '0')}.png`));
      }
      console.log('tex', kind, pair + sf, composition.durationInFrames, 'frames');
    }
  }
}

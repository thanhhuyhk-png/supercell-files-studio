// Renders the v8 reel pieces from one bundle. Run from studio/:
//   node src/goha-cuon-thu/render-v8.mjs tex      English screen textures -> out/goha-moi/cuon-thu/tex-en/<kind>-ham/<kind>-ham_NNNN.png
//   node src/goha-cuon-thu/render-v8.mjs ui       English UI layer (transparent PNGs) -> out/goha-moi/cuon-thu/ui-v8-en/element-NNN.png
//   node src/goha-cuon-thu/render-v8.mjs ui-vi    Vietnamese UI layer -> ui-v8/
import { bundle } from '@remotion/bundler';
import { renderFrames, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const OUT = path.resolve('out/goha-moi/cuon-thu');
const KINDS = ['cot', 'radar', 'song', 'danh-sach', 'dong-ho'];
const mode = process.argv[2] ?? 'ui';
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const comp = (id) => selectComposition({ serveUrl, id });
const concurrency = 2;

async function frames(id, dir, rename) {
  const composition = await comp(id);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  await renderFrames({ composition, serveUrl, outputDir: dir, imageFormat: 'png', concurrency, onFrameUpdate: () => {}, onStart: () => {} });
  if (rename) {
    for (const f of fs.readdirSync(dir)) {
      const m = /^element-(\d+)\.png$/.exec(f);
      if (m) fs.renameSync(path.join(dir, f), path.join(dir, rename(Number(m[1]))));
    }
  }
  console.log(id, composition.durationInFrames, 'frames ->', dir);
}

if (mode === 'tex') {
  for (const k of KINDS) await frames(`CuonThuTexEn-${k}`, path.join(OUT, 'tex-en', `${k}-ham`), (n) => `${k}-ham_${String(n).padStart(4, '0')}.png`);
} else if (mode === 'ui') {
  await frames('CuonThuUi8En', path.join(OUT, 'ui-v8-en'), null);
} else if (mode === 'ui-vi') {
  await frames('CuonThuUi8', path.join(OUT, 'ui-v8'), null);
}

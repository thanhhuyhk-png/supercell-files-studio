// Closed-eye faces for blinking in the Blender animatic: renders the MatDecal composition with blink = 1 for every cast
// face and expression, bundling once. Run from the studio folder:
//   node ../tools/blender/sinh-mat-chop.mjs
// Writes out/doi-chung/mat/<who>-<face>-chop.png next to the open-eye faces (nhan_vat.py and dien.py look them up).
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(path.resolve('package.json'));
const { bundle } = require('@remotion/bundler');
const { renderStill, selectComposition } = require('@remotion/renderer');

const dir = path.resolve('out/doi-chung/mat');
const open = fs.readdirSync(dir).filter((f) => /^[a-z]+-[a-z]+\.png$/.test(f));
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
let n = 0;
for (const f of open) {
  const [who, face] = f.replace('.png', '').split('-');
  const inputProps = { who, face, blink: 1 };
  const composition = await selectComposition({ serveUrl, id: 'MatDecal', inputProps });
  await renderStill({ composition, serveUrl, output: path.join(dir, `${who}-${face}-chop.png`), inputProps, imageFormat: 'png' });
  n += 1;
}
console.log(`RESULT ${n} closed-eye faces in ${dir}`);

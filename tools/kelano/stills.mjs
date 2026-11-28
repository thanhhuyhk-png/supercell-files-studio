// Step 4: the storyboard stills. Renders one still per shot at its key frame from the <Id>Board composition,
// bundling once. Run from the studio folder:
//   node <skill>/scripts/stills.mjs <slug> [S1 S4 ...] [--scale 0.5] [--gl angle]
// Writes out/<slug>/board/<shot>.png. With shot ids, renders only those (after a fix).
//   node <skill>/scripts/stills.mjs <slug> --stale [--dry]   renders only the stills older than their code (--dry: list them)
// Also: node <skill>/scripts/stills.mjs <slug> --frames 120 300   renders frames of the main composition
// (out/<slug>/frames/f0120.png), for checking a moment inside a shot.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

// Nothing temporary goes to the system Temp (drive C): the bundle, Chrome's profile and every other temp file of this
// run live in <repo>/_tam/remotion/<pid>/ and are removed when the run ends. Set before Remotion is loaded.
const tamDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '_tam', 'remotion', String(process.pid));
fs.mkdirSync(tamDir, { recursive: true });
process.env.TEMP = process.env.TMP = process.env.TMPDIR = tamDir;
process.on('exit', () => { try { fs.rmSync(tamDir, { recursive: true, force: true }); } catch { /* left for a manual clean of _tam/ */ } });

// Remotion is installed in the studio, not next to this script: resolve it from the folder we run in.
const require = createRequire(path.resolve('package.json'));
const { bundle } = require('@remotion/bundler');
const { renderStill, selectComposition } = require('@remotion/renderer');

const args = process.argv.slice(2);
const slug = args[0];
const scaleAt = args.indexOf('--scale');
const scale = scaleAt >= 0 ? Number(args[scaleAt + 1]) : 0.5;
const framesAt = args.indexOf('--frames');
// --gl angle: 3D shots (Three.js) need a real GL backend in headless Chrome
const glAt = args.indexOf('--gl');
const chromiumOptions = glAt >= 0 ? { gl: args[glAt + 1] } : {};
// --id <Comp>: another composition of the same episode (e.g. LieShrink2D); --out <dir>: the board folder under out/<slug>/
const idAt = args.indexOf('--id');
const outAt = args.indexOf('--out');
const valued = ['--scale', '--gl', '--id', '--out'];
const rest = args.slice(1).filter((a, i, all) => !a.startsWith('--') && !valued.includes(all[i - 1]));
const ep = JSON.parse(fs.readFileSync(path.resolve('src/episodes', slug, 'episode.json'), 'utf8'));
const tl = JSON.parse(fs.readFileSync(path.resolve('src/episodes', slug, 'timeline.json'), 'utf8'));
const compId = idAt >= 0 ? args[idAt + 1] : ep.id;
const boardDir = outAt >= 0 ? args[outAt + 1] : 'board';

// --stale: only the shots whose still is missing or older than the code that draws it; --dry: list them and stop.
// A shot's code = the episode files that name its id (its set module) + the files that name no shot id (shared: core,
// geo data, timeline). Not tracked: code outside the episode folder, and a set module importing another set module.
// A PNG cut off mid-write (a run killed with its session) still has a fresh mtime: a whole file ends with the IEND chunk.
const IEND = Buffer.from([0, 0, 0, 0, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82]);
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const pngOk = (file) => {
  if (!fs.existsSync(file)) return false;
  const size = fs.statSync(file).size;
  if (size < 64) return false;
  const fd = fs.openSync(file, 'r');
  const head = Buffer.alloc(8), tail = Buffer.alloc(12);
  fs.readSync(fd, head, 0, 8, 0);
  fs.readSync(fd, tail, 0, 12, size - 12);
  fs.closeSync(fd);
  return head.equals(PNG_SIG) && tail.equals(IEND);
};
const staleShots = (ids) => {
  const dir = path.resolve('src/episodes', slug);
  const files = fs.readdirSync(dir).filter((f) => /\.(tsx?|json)$/.test(f) && f !== 'episode.json' && f !== 'words.json').map((f) => {
    const text = f.endsWith('.json') ? '' : fs.readFileSync(path.join(dir, f), 'utf8');
    return { mtime: fs.statSync(path.join(dir, f)).mtimeMs, names: new Set(ids.filter((id) => new RegExp(`\\b${id}\\b`).test(text))) };
  });
  const shared = Math.max(0, ...files.filter((f) => f.names.size === 0).map((f) => f.mtime));
  return ids.filter((id) => {
    const png = path.resolve('out', slug, boardDir, `${id}.png`);
    const code = Math.max(shared, ...files.filter((f) => f.names.has(id)).map((f) => f.mtime));
    return !pngOk(png) || fs.statSync(png).mtimeMs < code;
  });
};
let onlyShots = rest;
if (args.includes('--stale') && framesAt < 0) {
  const pool = rest.length ? rest : tl.shots.map((s) => s.id);
  onlyShots = staleShots(pool);
  console.log(`${onlyShots.length} of ${pool.length} stills are older than their code, missing or broken${onlyShots.length ? ':\n' + onlyShots.join(' ') : ''}`);
  if (args.includes('--dry') || !onlyShots.length) process.exit(0);
}

const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public') });
if (framesAt >= 0) {
  const outDir = path.resolve('out', slug, outAt >= 0 ? boardDir : 'frames');
  fs.mkdirSync(outDir, { recursive: true });
  const composition = await selectComposition({ serveUrl, id: compId, chromiumOptions });
  for (const fr of rest.map(Number)) {
    const output = path.join(outDir, `f${String(fr).padStart(4, '0')}.png`);
    await renderStill({ serveUrl, composition, frame: fr, output, overwrite: true, scale, chromiumOptions });
    process.stdout.write(`${fr} `);
  }
} else {
  const outDir = path.resolve('out', slug, boardDir);
  fs.mkdirSync(outDir, { recursive: true });
  const composition = await selectComposition({ serveUrl, id: `${compId}Board`, chromiumOptions });
  const want = onlyShots.length ? onlyShots : tl.shots.map((s) => s.id);
  for (const id of want) {
    const i = tl.shots.findIndex((s) => s.id === id);
    if (i < 0) throw new Error(`No shot ${id} in the timeline`);
    await renderStill({ serveUrl, composition, frame: i, output: path.join(outDir, `${id}.png`), overwrite: true, scale, chromiumOptions });
    process.stdout.write(`${id} `);
  }
  const broken = want.filter((id) => !pngOk(path.join(outDir, `${id}.png`)));
  if (broken.length) {
    console.log(`\n! ${broken.length} broken PNG: ${broken.join(' ')}`);
    process.exitCode = 1;
  }
}
console.log('\ndone');

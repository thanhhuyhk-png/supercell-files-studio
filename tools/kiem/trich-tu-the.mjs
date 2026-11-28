// Pose dump for the acting gate: evaluates every shot of an episode frame by frame (no WebGL, no render) and records
// each character's pose as numbers, so kiem-dien-xuat.py can tell acting apart from a moving camera or drifting dust.
//
//   node ../tools/kiem/trich-tu-the.mjs <slug>          (from studio/)  -> out/<slug>/tu-the.json
//
// How: the shot component is called with its clock t, and the returned React element tree is walked. Function
// components are called directly under a minimal hook stand-in (useMemo runs its factory, contexts give their default);
// a component that still throws (the 3D canvas, Remotion hooks) is skipped and only its children are walked. Every
// <Person> met on the way is one sample: its pose and blink; so is a shot's own <Hand…> component (inserts), sampled as
// every number in its props. Samples are matched across frames by kind and order in the tree.
// Limits: a parent <group> that moves a person is not seen (only the person's own pose is), and breathing is left out
// on purpose (it runs by itself; the gate is about acting).
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';

const slug = process.argv[2];
if (!slug) {
  console.error('usage: node ../tools/kiem/trich-tu-the.mjs <slug>   (from studio/)');
  process.exit(2);
}
const studio = process.cwd();
// esbuild lives in the studio's node_modules, not next to this script
const { build } = createRequire(path.join(studio, 'package.json'))('esbuild');
const epDir = path.join(studio, 'src', 'episodes', slug);
if (!fs.existsSync(path.join(epDir, 'shots.tsx'))) {
  console.error(`no shots.tsx in ${epDir} (run from studio/)`);
  process.exit(2);
}
const work = path.join(studio, 'out', slug, '_tu-the');
fs.mkdirSync(work, { recursive: true });
const rel = (p) => path.relative(work, p).split(path.sep).join('/');

const entry = `
import * as React from 'react';
import * as SHOTS from '${rel(path.join(epDir, 'shots'))}';
import timeline from '${rel(path.join(epDir, 'timeline.json'))}';
import { Person } from '${rel(path.join(studio, 'src', 'engine3d', 'person'))}';
import * as fs from 'node:fs';

const internals = React.__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE;
internals.H = {
  useMemo: (f) => f(), useCallback: (f) => f, useRef: (v) => ({ current: v }),
  useState: (v) => [typeof v === 'function' ? v() : v, () => {}], useReducer: (r, v) => [v, () => {}],
  useContext: (c) => c._currentValue, use: (c) => c._currentValue,
  useEffect: () => {}, useLayoutEffect: () => {}, useInsertionEffect: () => {}, useId: () => 'id',
  useSyncExternalStore: (s, g) => g(), useImperativeHandle: () => {}, useDebugValue: () => {}, useTransition: () => [false, (f) => f()],
  useDeferredValue: (v) => v,
};

const FACE = ['eyes', 'mouth', 'brow'];
const num = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
// degrees count as they are; metres become centimetres; 0..1 channels are scaled so a full swing ~ 20 degrees
const vec = (p) => [
  num(p.x) * 100, num(p.y) * 100, num(p.z) * 100, num(p.rotY), num(p.lean), num(p.tilt),
  num(p.headYaw), num(p.headPitch), num(p.headRoll),
  ...[p.armL, p.armR, p.legL, p.legR].flatMap((l) => (Array.isArray(l) ? l.map((v) => num(v)) : [0, 0, 0])),
  num(p.sit) * 90, num(p.talk) * 20, num(p.shrug) * 20, num(p.rollL), num(p.rollR),
  num(p.gaze?.[0]), num(p.gaze?.[1]), num(p.weight) * 10, num(p.height, 1) * 100,
  num(p.face?.lid) * 20,
];

const skipped = new Set();
function walk(node, out) {
  if (node == null || typeof node === 'boolean' || typeof node === 'string' || typeof node === 'number') return;
  if (Array.isArray(node)) { for (const n of node) walk(n, out); return; }
  if (typeof node !== 'object' || !('type' in node)) return;
  const { type, props } = node;
  if (type === Person) {
    const p = props.pose ?? {};
    out.push({ kind: 'person', v: vec(p), face: FACE.map((k) => p.face?.[k] ?? '').join('/'), blink: props.blink ? 1 : 0 });
    return;
  }
  // a shot's own hand (an insert's actor): every number in its props, metres to cm and radians to degrees by size
  if (typeof type === 'function' && /^Hand/.test(type.name || '')) {
    const v = [];
    for (const [k, val] of Object.entries(props ?? {})) {
      if (k === 'children') continue;
      const xs = Array.isArray(val) ? val : [val];
      for (const x of xs) if (typeof x === 'number' && Number.isFinite(x)) v.push(Math.abs(x) <= 3.2 && /rot|curl|thumb|ang/.test(k) ? x * 57.3 : x * 100);
    }
    out.push({ kind: 'hand', v, face: '', blink: 0 });
    return;
  }
  if (typeof type === 'function' && !(type.prototype && type.prototype.isReactComponent)) {
    let res;
    try { res = type(props); } catch (e) { skipped.add(type.displayName || type.name || '?'); walk(props?.children, out); return; }
    walk(res, out);
    return;
  }
  if (type && typeof type === 'object') {
    if (typeof type.render === 'function') { try { walk(type.render(props, null), out); } catch { walk(props?.children, out); } return; }
    if (typeof type.type === 'function') { walk({ type: type.type, props }, out); return; }
  }
  walk(props?.children, out);
}

const res = { slug: ${JSON.stringify(slug)}, fps: timeline.fps ?? 30, shots: {} };
for (const seg of timeline.segments) {
  const Shot = SHOTS[seg.shot];
  const info = (timeline.shots ?? []).find((s) => s.id === seg.shot);
  const len = info?.len ?? seg.b - seg.a;
  const frames = [];
  const errors = new Set();
  skipped.clear();
  for (let f = seg.a; f < seg.b; f++) {
    const t = seg.t1 - seg.t0 === seg.b - seg.a ? seg.t0 + (f - seg.a) : seg.t0 + ((seg.t1 - seg.t0) * (f - seg.a)) / (seg.b - seg.a);
    const out = [];
    if (Shot) { try { walk(Shot({ t, len, f }), out); } catch (e) { errors.add(String(e?.message ?? e).slice(0, 160)); } }
    frames.push(out);
  }
  res.shots[seg.shot] = { a: seg.a, b: seg.b, frames, errors: [...errors], skipped: [...skipped] };
}
fs.writeFileSync(process.argv[2], JSON.stringify(res));
`;
fs.writeFileSync(path.join(work, 'entry.tsx'), entry);
const outJs = path.join(work, 'entry.cjs');
await build({
  entryPoints: [path.join(work, 'entry.tsx')],
  bundle: true,
  platform: 'node',
  format: 'cjs',
  outfile: outJs,
  loader: { '.json': 'json', '.glb': 'empty', '.png': 'empty', '.jpg': 'empty', '.mp3': 'empty', '.wav': 'empty' },
  logLevel: 'error',
  define: { 'process.env.NODE_ENV': '"production"' },
});
const dest = path.join(studio, 'out', slug, 'tu-the.json');
execFileSync(process.execPath, [outJs, dest], { stdio: 'inherit' });
fs.rmSync(work, { recursive: true, force: true });
console.log(`pose dump: ${path.relative(studio, dest)}`);

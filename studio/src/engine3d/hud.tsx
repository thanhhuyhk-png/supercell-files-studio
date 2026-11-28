import React, { useMemo } from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { interpolate, Easing } from 'remotion';
import type { V3 } from './stage';

// The on-screen layer. HeightTag lives in the 3D world (it rides above a head and moves with the camera);
// the cards are HTML laid over the frame, in the clean web style of the genre. Text uses the studio's faces.

const UI = 'Be Vietnam Pro, sans-serif';
const MONO = 'IBM Plex Mono, monospace';

// Goha's ticket (engine/goha-gfx.tsx), drawn on a canvas so it can ride in the 3D world: paper, ink number, accent bar,
// a cut top-right corner, ruler ticks along the foot and a notch pointing down at the head. On a drop it turns coral and
// the number rolls: the old value slides up and out while the new one comes up from below (`roll` 0..1).
const PAPER = '#efe2c4';
const INK = '#14101c';
const AMBER = '#FFB347';
const CORAL = '#ff6a55';

const tagTexture = (text: string, prevText: string, hot: number, roll: number) => {
  const W = 512;
  const H = 210;
  const B = 168; // the ticket's foot; below it the notch
  const c = document.createElement('canvas');
  c.width = W;
  c.height = H;
  const g = c.getContext('2d') as CanvasRenderingContext2D;
  const cut = 34;
  const hotOn = hot > 0.05;
  const shape = () => {
    g.beginPath();
    g.moveTo(10, 10);
    g.lineTo(W - 10 - cut, 10);
    g.lineTo(W - 10, 10 + cut);
    g.lineTo(W - 10, B);
    g.lineTo(W / 2 + 22, B);
    g.lineTo(W / 2, B + 30);
    g.lineTo(W / 2 - 22, B);
    g.lineTo(10, B);
    g.closePath();
  };
  shape();
  g.fillStyle = hotOn ? CORAL : PAPER;
  g.fill();
  g.save();
  shape();
  g.clip();
  g.fillStyle = hotOn ? INK : AMBER;
  g.fillRect(10, 10, 22, B);
  // ruler ticks along the foot: every 5th long
  g.fillStyle = hotOn ? 'rgba(20,16,28,0.55)' : 'rgba(20,16,28,0.4)';
  for (let i = 0; i < 26; i++) {
    const x = 48 + i * 17;
    if (x > W - 24) break;
    const long = i % 5 === 0;
    g.fillRect(x, B - (long ? 26 : 14), 4, long ? 26 : 14);
  }
  // the number, rolling on a drop
  g.fillStyle = hotOn ? PAPER : INK;
  g.font = `800 92px Be Vietnam Pro, sans-serif`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  const mid = 76;
  if (roll < 1 && prevText !== text) {
    g.fillText(prevText, W / 2 + 10, mid - roll * 120);
    g.fillText(text, W / 2 + 10, mid + (1 - roll) * 120);
  } else {
    g.fillText(text, W / 2 + 10, mid);
  }
  g.restore();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
};

/**
 * A live height readout above a head: always faces the camera. `cm` is the shown value; `hot` (0..1, 1 on the drop
 * frame) turns it coral and rolls the number down from cm + step over the first frames of the drop.
 */
export const HeightTag: React.FC<{ at: V3; cm: number; hot?: number; scale?: number; decimals?: number; step?: number }> = ({ at, cm, hot = 0, scale = 1, decimals = 0, step = 1 }) => {
  const { camera } = useThree();
  const text = `${cm.toFixed(decimals)} cm`;
  const prevText = `${(cm + step).toFixed(decimals)} cm`;
  const hotQ = Math.round(hot * 12) / 12;
  // hot falls 1 -> 0 over the tag's hold (12 frames by default): the roll takes the first quarter of it (3 frames)
  const roll = Math.min(1, Math.max(0, (1 - hotQ) * 4));
  const tex = useMemo(() => tagTexture(text, prevText, hotQ, roll), [text, prevText, hotQ, roll]);
  const q = camera.quaternion.clone();
  const w = 0.46 * scale;
  return (
    <mesh position={[at[0], at[1] + 0.17 * scale, at[2]]} quaternion={q} renderOrder={10}>
      <planeGeometry args={[w, (w * 210) / 512]} />
      <meshBasicMaterial map={tex} transparent depthTest={false} toneMapped={false} />
    </mesh>
  );
};

/** The value a tag shows: starts at `start` cm and drops 1 cm at each lie frame; `hot` decays over 12 frames. */
/** The tag after some lies: cm, and `hot` 1 → 0 over `hold` frames after the latest tick (the red that fades). */
export const heightAt = (f: number, start: number, lies: number[], step = 1, hold = 12) => {
  let cm = start;
  let hot = 0;
  for (const l of lies) {
    if (f >= l) {
      cm -= step;
      hot = Math.max(hot, 1 - (f - l) / Math.max(1, hold));
    }
  }
  return { cm, hot: Math.max(0, hot), scale: cm / start };
};

const pop = (f: number, at: number, len = 10) =>
  interpolate(f, [at, at + len], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.5)) });

/**
 * The title card in Goha's look: "WHAT IF" on a ticket, then the question in paper capitals. The `shrink` word steps
 * down letter by letter after it lands (the premise acted out by the type); the `accent` word turns coral.
 */
export const TitleCard: React.FC<{ f: number; lines: [string, string]; accent?: string; at?: number; shrink?: string }> = ({ f, lines, accent, at = 0, shrink = 'SHRANK' }) => {
  const chip = pop(f, at, 8);
  const a = pop(f, at + 5, 10);
  const b = pop(f, at + 12, 10);
  const shr = interpolate(f, [at + 18, at + 34], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });
  const word = (w: string, i: number) => {
    if (w === shrink) {
      return (
        <span key={i} style={{ display: 'inline-flex', alignItems: 'flex-end', color: AMBER }}>
          {w.split('').map((ch, k, all) => (
            <span key={k} style={{ display: 'inline-block', transformOrigin: '50% 88%', transform: `scale(${1 - 0.04 * k * shr})`, marginRight: k < all.length - 1 ? -0.035 * k * shr * 92 : 0 }}>
              {ch}
            </span>
          ))}
        </span>
      );
    }
    return (
      <span key={i} style={{ color: accent && w.replace(/[^A-Z]/g, '') === accent ? CORAL : PAPER }}>
        {w}
      </span>
    );
  };
  const line = (l: string) => l.split(' ').flatMap((w, i) => (i ? [' ', word(w, i)] : [word(w, i)]));
  const [first, ...rest] = lines[0].split(' ');
  const l0 = first === 'WHAT' && rest[0] === 'IF' ? rest.slice(1).join(' ') : lines[0];
  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: UI, fontWeight: 800, textAlign: 'center', filter: 'drop-shadow(0 8px 22px rgba(8,6,14,0.7))' }}>
      {l0 !== lines[0] ? (
        <div style={{ position: 'relative', background: PAPER, color: INK, padding: '8px 34px 8px 40px', fontSize: 54, letterSpacing: 6, marginBottom: 18, opacity: chip, transform: `translateX(${(1 - chip) * -40}px)`, clipPath: 'polygon(0 0, calc(100% - 18px) 0, 100% 18px, 100% 100%, 0 100%)' }}>
          <span style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 12, background: AMBER }} />
          WHAT IF
        </div>
      ) : null}
      <div style={{ fontSize: 92, lineHeight: 1.08, whiteSpace: 'nowrap', opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>{line(l0)}</div>
      <div style={{ fontSize: 92, lineHeight: 1.08, whiteSpace: 'nowrap', opacity: b, transform: `translateY(${(1 - b) * 24}px)` }}>{line(lines[1])}</div>
    </div>
  );
};

/** The rules card: numbered lines that land one at a time. */
export const RulesCard: React.FC<{ f: number; title?: string; rules: string[]; at: number[]; x?: number; y?: number }> = ({ f, title = 'THE RULES', rules, at, x = 120, y = 150 }) => {
  const box = pop(f, (at[0] ?? 0) - 8, 10);
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: 720, padding: '34px 40px', borderRadius: 28, background: 'rgba(16,18,26,0.86)', border: '2px solid rgba(255,255,255,0.12)', boxShadow: '0 24px 60px rgba(0,0,0,0.45)', fontFamily: UI, color: '#fff', opacity: box, transform: `translateY(${(1 - box) * 24}px)` }}>
      <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: 6, color: '#FFB347', marginBottom: 18 }}>{title}</div>
      {rules.map((r, i) => {
        const p = pop(f, at[i] ?? 0, 9);
        return (
          <div key={i} style={{ display: 'flex', gap: 22, alignItems: 'baseline', fontSize: 40, fontWeight: 700, lineHeight: 1.25, marginTop: i ? 16 : 0, opacity: p, transform: `translateX(${(1 - p) * -30}px)` }}>
            <span style={{ fontFamily: MONO, color: '#FFB347', fontSize: 34 }}>{i + 1}</span>
            <span>{r}</span>
          </div>
        );
      })}
    </div>
  );
};

/** A small label in a corner: a name, a time, a place. */
export const Chip: React.FC<{ f: number; at: number; title: string; sub?: string; x?: number; y?: number; accent?: string }> = ({ f, at, title, sub, x = 110, y = 96, accent = '#FFB347' }) => {
  const p = pop(f, at, 10);
  return (
    <div style={{ position: 'absolute', left: x, top: y, padding: '16px 26px 16px 22px', borderRadius: 16, background: 'rgba(16,18,26,0.82)', borderLeft: `6px solid ${accent}`, fontFamily: UI, color: '#fff', opacity: p, transform: `scale(${0.85 + 0.15 * p})`, transformOrigin: 'left top', boxShadow: '0 12px 30px rgba(0,0,0,0.35)' }}>
      <div style={{ fontSize: 38, fontWeight: 800, letterSpacing: 1 }}>{title}</div>
      {sub ? <div style={{ fontFamily: MONO, fontSize: 22, opacity: 0.75, marginTop: 4 }}>{sub}</div> : null}
    </div>
  );
};

/** A big number readout for the science beat: "1.65 lies a day". */
export const Stat: React.FC<{ f: number; at: number; value: string; label: string; x?: number; y?: number; source?: string }> = ({ f, at, value, label, x = 960, y = 470, source }) => {
  const p = pop(f, at, 12);
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) scale(${0.8 + 0.2 * p})`, opacity: p, textAlign: 'center', fontFamily: UI, color: '#fff', textShadow: '0 8px 30px rgba(0,0,0,0.5)' }}>
      <div style={{ fontSize: 170, fontWeight: 800, lineHeight: 1, color: '#FFB347' }}>{value}</div>
      <div style={{ fontSize: 46, fontWeight: 700, marginTop: 10 }}>{label}</div>
      {source ? <div style={{ fontFamily: MONO, fontSize: 20, opacity: 0.6, marginTop: 14 }}>{source}</div> : null}
    </div>
  );
};

// ------------------------------------------------------------------ G8: a callout anchored to a thing in the scene

const CW = 1024;
const CH = 512;
const calloutTexture = (text: string, k: number, side: 'right' | 'left', ringPx: number, accent: string) => {
  const c = document.createElement('canvas');
  c.width = CW;
  c.height = CH;
  const g = c.getContext('2d') as CanvasRenderingContext2D;
  const m = (x: number) => (side === 'right' ? x : CW - x);
  const ease = (p: number) => 1 - (1 - Math.min(1, Math.max(0, p))) ** 3;
  const pr = ease(k / 6);
  const pl = ease((k - 4) / 6);
  const pt = ease((k - 8) / 6);
  const cx = 150;
  const cy = 380;
  g.lineCap = 'round';
  // the ring: drawn round from the top, paper over an ink halo so it reads on light and dark sets
  if (pr > 0) {
    for (const [col, wd] of [[INK, 16], [PAPER, 8]] as [string, number][]) {
      g.strokeStyle = col;
      g.lineWidth = wd;
      g.beginPath();
      g.arc(m(cx), cy, ringPx, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * pr, side === 'left');
      g.stroke();
    }
  }
  // the leader, from the ring's edge up to the label
  const x0 = cx + ringPx * 0.72;
  const y0 = cy - ringPx * 0.72;
  const x1 = 330;
  const y1 = 150;
  if (pl > 0) {
    for (const [col, wd] of [[INK, 14], [PAPER, 6]] as [string, number][]) {
      g.strokeStyle = col;
      g.lineWidth = wd;
      g.beginPath();
      g.moveTo(m(x0), y0);
      g.lineTo(m(x0 + (x1 - x0) * pl), y0 + (y1 - y0) * pl);
      g.stroke();
    }
  }
  // the label: the ticket slides out of the leader's end
  if (pt > 0) {
    g.font = '800 72px Be Vietnam Pro, sans-serif';
    const tw = g.measureText(text).width;
    const w = (tw + 80) * pt;
    const h = 108;
    const L = side === 'right' ? x1 : CW - x1 - w;
    const cut = 22;
    g.save();
    g.beginPath();
    g.moveTo(L, y1 - h / 2);
    g.lineTo(L + w - cut, y1 - h / 2);
    g.lineTo(L + w, y1 - h / 2 + cut);
    g.lineTo(L + w, y1 + h / 2);
    g.lineTo(L, y1 + h / 2);
    g.closePath();
    g.fillStyle = PAPER;
    g.fill();
    g.clip();
    g.fillStyle = accent;
    g.fillRect(L, y1 - h / 2, 14, h);
    g.fillStyle = INK;
    g.textBaseline = 'middle';
    g.textAlign = 'left';
    g.fillText(text, L + 42, y1 + 4);
    g.restore();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
};

/**
 * A ring around a point in the world, a leader drawn out of it and a ticket label at its end: built over 14 frames
 * from `at`, gone at `until`. It faces the camera and stays on its point while the camera moves. `w` is the width of
 * the whole callout in world units; the ring is `ringPx` of 1024 across it.
 */
export const Callout3D: React.FC<{ f: number; at: number; until?: number; target: V3; text: string; w?: number; side?: 'right' | 'left'; ringPx?: number; hot?: boolean }> = ({
  f,
  at,
  until = 1e9,
  target,
  text,
  w = 0.8,
  side = 'right',
  ringPx = 64,
  hot = false,
}) => {
  const { camera } = useThree();
  const k = Math.min(16, Math.max(0, Math.floor(f - at)));
  const tex = useMemo(() => calloutTexture(text, k, side, ringPx, hot ? CORAL : AMBER), [text, k, side, ringPx, hot]);
  if (f < at || f >= until) return null;
  const q = camera.quaternion.clone();
  const h = w / 2;
  const right = new THREE.Vector3(1, 0, 0).applyQuaternion(q);
  const up = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
  const rx = ((side === 'right' ? 150 : CW - 150) - CW / 2) / CW * w;
  const ry = (CH / 2 - 380) / CH * h;
  const pos = new THREE.Vector3(...target).addScaledVector(right, -rx).addScaledVector(up, -ry);
  return (
    <mesh position={pos} quaternion={q} renderOrder={11}>
      <planeGeometry args={[w, h]} />
      <meshBasicMaterial map={tex} transparent depthTest={false} toneMapped={false} />
    </mesh>
  );
};

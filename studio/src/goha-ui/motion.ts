// Motion rules of the kit (docs/tinh-hoa-what-if.md section 3): things come in with an ease-out that overshoots ~6 %,
// leave with a short ease-in, and appear staggered 40-120 ms apart (2-4 frames at 30 fps). Every value is a pure
// function of the frame, so any frame can be rendered alone.

export const clamp01 = (v: number): number => Math.min(1, Math.max(0, v));
export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
export const easeOut3 = (t: number): number => 1 - Math.pow(1 - clamp01(t), 3);
export const easeIn3 = (t: number): number => Math.pow(clamp01(t), 3);
export const easeInOut3 = (t: number): number => {
  const c = clamp01(t);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};

/** ease-out that overshoots by about 6 % (c1 = 1.28) before settling on 1 */
export const easeOutBack6 = (t: number): number => {
  const c1 = 1.28;
  const c3 = c1 + 1;
  const c = clamp01(t);
  return 1 + c3 * Math.pow(c - 1, 3) + c1 * Math.pow(c - 1, 2);
};

/** Entrance progress 0 → ~1.06 → 1 over `len` frames from `at`. */
export const enter = (f: number, at: number, len = 9): number => easeOutBack6((f - at) / len);

/** Presence 1 → 0 through a short ease-in over the last `len` frames before `until`; 1 when no `until`. */
export const leave = (f: number, until: number | undefined, len = 5): number =>
  until === undefined ? 1 : 1 - easeIn3((f - (until - len)) / len);

/** Fade-in alpha that finishes quickly (5 frames), so fast overshoots never show as a flash. */
export const fadeIn = (f: number, at: number, len = 5): number => clamp01((f - at) / len);

/** Frame offset of the i-th item of a staggered group; 3 frames = 100 ms. */
export const stag = (i: number, step = 3): number => i * step;

/** A repeatable number 0..1 for (seed, i); same input, same output. */
export const rnd = (seed: number, i: number): number => Math.abs(Math.sin(seed * 31.7 + i * 12.9898) * 43758.5453) % 1;

/** Smooth seeded wobble in -1..1: a few sines with seeded phases (no Math.random). */
export const wob = (seed: number, t: number): number =>
  (Math.sin(t * 0.9 + seed * 6.1) + Math.sin(t * 1.7 + seed * 2.3) * 0.5 + Math.sin(t * 0.37 + seed * 9.7) * 0.7) / 2.2;

/** A value that counts from `from` to `to` over `run` frames starting at `at`, easing out. */
export const countUp = (f: number, at: number, run: number, from: number, to: number): number =>
  lerp(from, to, easeOut3((f - at) / Math.max(1, run)));

/** Damped swing around 1 → 0: a needle or a stamp that lands and settles. t in frames since the hit. */
export const swing = (t: number, amp = 1, w = 0.55, k = 0.16): number => (t <= 0 ? 0 : amp * Math.exp(-k * t) * Math.cos(w * t));

/** Vietnamese number format: dot for thousands, comma for decimals (52000 → "52.000", 4.5 → "4,5"). */
export const fmtVi = (n: number, decimals = 0): string => {
  const [i, d] = Math.abs(n).toFixed(decimals).split('.');
  const grouped = i.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return (n < 0 ? '-' : '') + (d ? `${grouped},${d}` : grouped);
};

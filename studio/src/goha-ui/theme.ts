// Goha UI kit: one visual language for every on-screen graphic of the new look. Sans-serif heavy letters with a soft
// halo, rounded corners, dark glass panels, and a colour PAIR passed in by the caller (a side, an idea, a character).
// Nothing here keeps state; every component is a pure function of the frame number.

/** One colour of a pair: `main` is the glowing accent, `deep` the dark tint of its panels, `soft` the light tint of text on it. */
export type Pair = { id: string; main: string; deep: string; soft: string };

export const PAIRS = {
  /** hổ phách: ấm, màu của nhân vật chính / "bạn" */
  ham: { id: 'ham', main: '#FFB347', deep: '#2A1708', soft: '#FFE2B8' },
  /** tím đêm: màu của thế giới / cơ thể / đối trọng */
  tim: { id: 'tim', main: '#B993FF', deep: '#1D1236', soft: '#E6D8FF' },
  /** ngọc lam: dữ kiện, khoa học */
  ngoc: { id: 'ngoc', main: '#35E0C6', deep: '#06252A', soft: '#C9FFF5' },
  /** san hô: cảnh báo nhẹ, nhấn mạnh */
  san: { id: 'san', main: '#FF6A55', deep: '#2E0F0C', soft: '#FFD0C8' },
  /** lam khói: trung tính, lạnh */
  khoi: { id: 'khoi', main: '#7F9CC9', deep: '#0E1A2E', soft: '#DCE8FF' },
} as const satisfies Record<string, Pair>;

export type PairId = keyof typeof PAIRS;

export const UI = {
  /** warm white for text on dark glass */
  ink: '#F6EFE6',
  /** the one red of the kit: stamps, alarm chips */
  red: '#E8323C',
  /** page background behind full-frame cards */
  night: '#0A0714',
  font: 'Be Vietnam Pro, sans-serif',
  mono: 'IBM Plex Mono, monospace',
  radius: 22,
} as const;

/** '#RRGGBB' + alpha → 'rgba(...)' */
export const rgba = (hex: string, a: number): string => {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
};

/** box-shadow glow of a colour */
export const glow = (hex: string, a = 0.45, r = 28): string => `0 0 ${r}px ${rgba(hex, a)}`;

/** Letter halo: a soft coloured bloom and a hard dark base so the text reads on any background. */
export const halo = (hex: string, a = 0.55, r = 16): string => `0 0 ${r}px ${rgba(hex, a)}, 0 2px 0 rgba(0,0,0,0.35)`;

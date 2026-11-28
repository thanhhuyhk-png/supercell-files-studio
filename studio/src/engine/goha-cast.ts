// The 2D cast of Goha (lie-shrink and later episodes): one costume per person, drawn by engine/goha-nv.tsx.
// Heights in cm and top colours follow engine3d/cast.ts, so the 2D film keeps the story's numbers. Every person has a
// hair (or hat) silhouette of their own, so a black cut-out still says who it is.
//
// Units: a look is drawn in centimetres of its own design height `cm`; the head is about 60 cm tall for everyone
// (a big, readable face), the body below it carries the difference between a 156 cm teenager and a 183 cm coach.

export type HairStyle =
  | 'sprout' // "you": soft spiky fringe and one curled sprout on the crown
  | 'bunPin' // Mom: wavy fringe, low bun at the back with a wooden pin
  | 'cloud' // the best friend: a big curly cloud
  | 'cap' // the coach: baseball cap, short sides
  | 'long' // straight long hair, centre part
  | 'sidePart' // neat short hair with a hard side parting
  | 'bob' // chin bob
  | 'buzz' // close crop
  | 'ponytail' // high ponytail
  | 'spiky' // gelled spikes up
  | 'twinBuns' // two small buns on top
  | 'balding' // a horseshoe of hair and a shiny crown
  | 'headband' // short hair and a sweat band
  | 'tuft'; // close crop with one forelock flicked up

export type TopStyle = 'hoodie' | 'cardigan' | 'jacket' | 'track' | 'tee' | 'suit' | 'coat' | 'sweater' | 'stripeTee' | 'checked' | 'jersey';

/** Body measurements in cm: head [width, height], then the rest from the neck down. leg = cm - head - neck - torso. */
export type Build = {
  head: [number, number];
  neck: number;
  torso: number;
  shoulder: number; // shoulder width
  hip: number; // hip width
  arm: number; // shoulder to wrist
  limb: number; // noodle thickness
};

export type NvLook = {
  key: string;
  /** Vietnamese name for boards and notes */
  label: string;
  cm: number;
  skin: string;
  cheek: string;
  hair: string;
  hairStyle: HairStyle;
  iris: string;
  top: string;
  topStyle: TopStyle;
  /** second colour of the top: drawstrings, inner shirt, stripes, tie */
  trim: string;
  bottom: string;
  shoe: string;
  build: Build;
  /** eye size multiplier (teen 1, adults a little smaller) */
  eye?: number;
  freckles?: boolean;
  /** a small mole, in head units (u -1..1 across, v -1..1 down) */
  mole?: [number, number];
  mustache?: boolean;
  specs?: boolean;
  /** an apron over the top (Mom at home) */
  apron?: string;
  /** a whistle on a cord (the coach) */
  whistle?: boolean;
  /** hat/accessory colour (cap, band, pin) */
  acc?: string;
  /** lashes at the outer corner (Mom, classmates) */
  lashes?: boolean;
};

const b = (cm: number, o: Partial<Build> & { head?: [number, number] } = {}): Build => ({
  head: o.head ?? [66, 60],
  neck: o.neck ?? 3,
  torso: o.torso ?? Math.round(cm * 0.27),
  shoulder: o.shoulder ?? 44,
  hip: o.hip ?? 40,
  arm: o.arm ?? Math.round(cm * 0.29),
  limb: o.limb ?? 9,
});

/** The leg length a build leaves for a height. */
export const legOf = (L: NvLook) => L.cm - L.build.head[1] - L.build.neck - L.build.torso;

export const NV = {
  /** "you": the hero, 156 cm, mustard hoodie, the sprout tuft (planted in S2, paid off later) */
  you: {
    key: 'you', label: '"you" (bạn)', cm: 156,
    skin: '#F4C9A1', cheek: '#F2847C', hair: '#3A2620', hairStyle: 'sprout', iris: '#4A2A1A',
    top: '#E9A93A', topStyle: 'hoodie', trim: '#FFF1D2', bottom: '#2E3446', shoe: '#F4F1EA',
    build: b(156, { head: [68, 61], neck: 2, torso: 40, shoulder: 40, hip: 47, arm: 44, limb: 9 }),
    eye: 1.06, freckles: true,
  },
  /** Mom: 160 cm (150 by the end), teal cardigan, apron at home, low bun with a wooden pin */
  mom: {
    key: 'mom', label: 'Mẹ', cm: 160,
    skin: '#EBB98F', cheek: '#E9756F', hair: '#3E2A24', hairStyle: 'bunPin', iris: '#4E301E',
    top: '#4F8C88', topStyle: 'cardigan', trim: '#F4E6CC', bottom: '#3B3446', shoe: '#7A5A4A',
    build: b(160, { head: [64, 57], neck: 3, torso: 45, shoulder: 40, hip: 52, arm: 46, limb: 8.6 }),
    eye: 0.95, mole: [0.34, 0.74], lashes: true, apron: '#F2E3C6', acc: '#B07A45',
  },
  /** the best friend: 172 cm, green jacket, curly cloud */
  friend: {
    key: 'friend', label: 'Bạn thân', cm: 172,
    skin: '#B57A55', cheek: '#D9675F', hair: '#22160F', hairStyle: 'cloud', iris: '#2A170E',
    top: '#5E8A4A', topStyle: 'jacket', trim: '#E9C46A', bottom: '#2C2C38', shoe: '#D9534F',
    build: b(172, { head: [66, 59], neck: 3, torso: 48, shoulder: 46, hip: 48, arm: 50, limb: 9.4 }),
    eye: 0.98,
  },
  /** the coach (HLV): 183 cm, red track jacket with white stripes, cap and whistle */
  coach: {
    key: 'coach', label: 'HLV', cm: 183,
    skin: '#D39A70', cheek: '#D8665C', hair: '#4A3C36', hairStyle: 'cap', iris: '#3A2418',
    top: '#B8322E', topStyle: 'track', trim: '#F4F1EA', bottom: '#2A2D38', shoe: '#F2F2F2',
    build: b(183, { head: [68, 58], neck: 4, torso: 55, shoulder: 60, hip: 52, arm: 56, limb: 11 }),
    eye: 0.84, mustache: true, whistle: true, acc: '#26324D',
  },
  // ---- supporting cast: each one a hair or accessory of their own
  /** the classmate: red top, long hair */
  classmate: {
    key: 'classmate', label: 'Bạn cùng lớp', cm: 165,
    skin: '#F1CDB0', cheek: '#EE7F7F', hair: '#5A3524', hairStyle: 'long', iris: '#4A2A1A',
    top: '#C8463F', topStyle: 'tee', trim: '#F4E6CC', bottom: '#2D3550', shoe: '#F4F1EA',
    build: b(165, { head: [64, 58], torso: 44, shoulder: 42, hip: 42, arm: 47, limb: 8.6 }),
    eye: 1, lashes: true,
  },
  /** the teacher: navy suit, glasses, neat side parting */
  teacher: {
    key: 'teacher', label: 'Thầy giáo', cm: 181,
    skin: '#DDB08C', cheek: '#D9786E', hair: '#6B6560', hairStyle: 'sidePart', iris: '#3A2418',
    top: '#2E3A5C', topStyle: 'suit', trim: '#C9A24A', bottom: '#2E3A5C', shoe: '#1A1A1E',
    build: b(181, { head: [64, 58], neck: 4, torso: 54, shoulder: 54, hip: 46, arm: 54, limb: 10 }),
    eye: 0.82, specs: true,
  },
  /** a stranger: grey coat, dark bob */
  stranger: {
    key: 'stranger', label: 'Người lạ', cm: 168,
    skin: '#C99A78', cheek: '#D46F66', hair: '#1E1A18', hairStyle: 'bob', iris: '#2E1C12',
    top: '#7C8189', topStyle: 'coat', trim: '#D9D4CA', bottom: '#3A3A42', shoe: '#2A2A2E',
    build: b(168, { head: [64, 58], torso: 48, shoulder: 46, hip: 44, arm: 48, limb: 9 }),
    eye: 0.9, lashes: true,
  },
  /** the homework copier: burnt-orange sweater, buzz cut */
  copier: {
    key: 'copier', label: 'Đứa chép bài', cm: 168,
    skin: '#E2B793', cheek: '#E07A70', hair: '#3A2618', hairStyle: 'buzz', iris: '#3A2418',
    top: '#C0612B', topStyle: 'sweater', trim: '#F2D3A8', bottom: '#2F3A4A', shoe: '#EDE7DC',
    build: b(168, { head: [68, 59], torso: 46, shoulder: 46, hip: 42, arm: 48, limb: 9.4 }),
    eye: 0.96,
  },
  /** the coach's team: matching blue jerseys, sweat band */
  player: {
    key: 'player', label: 'Cầu thủ', cm: 166,
    skin: '#D8B08E', cheek: '#DD7068', hair: '#2A2220', hairStyle: 'headband', iris: '#3A2418',
    top: '#2F6DB5', topStyle: 'jersey', trim: '#F2F2F2', bottom: '#F2F2F2', shoe: '#2A2A30',
    build: b(166, { head: [66, 59], torso: 45, shoulder: 46, hip: 40, arm: 48, limb: 9.4 }),
    eye: 0.95, acc: '#F2F2F2',
  },
  /** lunch friend A: lime top, high ponytail */
  lunchA: {
    key: 'lunchA', label: 'Bạn ăn trưa A', cm: 165,
    skin: '#F0D2B6', cheek: '#EE7F7F', hair: '#7A4A28', hairStyle: 'ponytail', iris: '#4A2A1A',
    top: '#B9C93A', topStyle: 'tee', trim: '#F4F1EA', bottom: '#33384A', shoe: '#F4F1EA',
    build: b(165, { head: [64, 58], torso: 44, shoulder: 42, hip: 42, arm: 47, limb: 8.6 }),
    eye: 1, lashes: true, acc: '#E27A9A',
  },
  /** lunch friend B: violet top, gelled spikes */
  lunchB: {
    key: 'lunchB', label: 'Bạn ăn trưa B', cm: 170,
    skin: '#8E5E42', cheek: '#C9625A', hair: '#1C1612', hairStyle: 'spiky', iris: '#22140C',
    top: '#6E4FA8', topStyle: 'tee', trim: '#E9E4DA', bottom: '#2B2B36', shoe: '#E9E4DA',
    build: b(170, { head: [66, 59], torso: 47, shoulder: 48, hip: 42, arm: 49, limb: 9.4 }),
    eye: 0.96,
  },
  /** lunch friend C: pink top, two small buns */
  lunchC: {
    key: 'lunchC', label: 'Bạn ăn trưa C', cm: 158,
    skin: '#F4DCC8', cheek: '#F08A8A', hair: '#2E2220', hairStyle: 'twinBuns', iris: '#3A2418',
    top: '#E27A9A', topStyle: 'stripeTee', trim: '#FBE3EA', bottom: '#3A3448', shoe: '#F4F1EA',
    build: b(158, { head: [64, 58], torso: 41, shoulder: 40, hip: 40, arm: 45, limb: 8.4 }),
    eye: 1.04, lashes: true, acc: '#FFD36E',
  },
  /** the bike seller: checked shirt, older, balding */
  seller: {
    key: 'seller', label: 'Người bán xe', cm: 176,
    skin: '#D3A27E', cheek: '#D46F66', hair: '#8A847C', hairStyle: 'balding', iris: '#3A2418',
    top: '#5B7FA6', topStyle: 'checked', trim: '#C9D6E6', bottom: '#4A4036', shoe: '#3A2E26',
    build: b(176, { head: [68, 58], neck: 3, torso: 52, shoulder: 52, hip: 50, arm: 52, limb: 10 }),
    eye: 0.82, mustache: true,
  },
  /** the kid in the rule (S-rule shots): cream top with navy stripes, buzz cut */
  kid: {
    key: 'kid', label: 'Đứa trẻ (luật)', cm: 162,
    skin: '#D9A27E', cheek: '#E07A70', hair: '#4A3020', hairStyle: 'tuft', iris: '#3A2418',
    top: '#E8E2D0', topStyle: 'stripeTee', trim: '#2E3446', bottom: '#2C2C38', shoe: '#F4F1EA',
    build: b(162, { head: [68, 60], torso: 42, shoulder: 42, hip: 40, arm: 46, limb: 9 }),
    eye: 1.02,
  },
} satisfies Record<string, NvLook>;

export type NvName = keyof typeof NV;
export const NV_MAIN: NvName[] = ['you', 'mom', 'friend', 'coach'];
export const NV_EXTRA: NvName[] = ['classmate', 'teacher', 'stranger', 'copier', 'player', 'lunchA', 'lunchB', 'lunchC', 'seller', 'kid'];

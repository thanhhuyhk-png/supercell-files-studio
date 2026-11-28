import type { Look3D } from './person';

// The 3D cast for the English episodes. Each character keeps one outfit colour so they read at a glance in a
// crowd (tinh-hoa: "each character locks one clothing colour"). Original designs; heights in cm are their own.
// `base` scales the rig: 1 is 172 cm, so base = cm / 172 and a height tag always matches the body.

const c = (look: Look3D, cm: number) => ({ look, cm, base: Math.round((cm / 172) * 1000) / 1000 });

export const CAST3D = {
  /** "you": the hero, a teenager in a mustard hoodie */
  you: c({ skin: '#F3E6D3', top: '#E9A93A', bottom: '#2E3446', shoe: '#F4F1EA', hair: 'short', hairColor: '#2A2220' }, 156),
  /** Mom: soft teal cardigan, apron at home, hair in a bun */
  mom: c({ skin: '#E9CDB2', top: '#4F8C88', bottom: '#3B3446', shoe: '#7A5A4A', hair: 'bun', hairColor: '#3A2A26', apron: '#F2E3C6', blush: true }, 160),
  /** the best friend: green jacket, curly hair */
  friend: c({ skin: '#B07A58', top: '#5E8A4A', bottom: '#2C2C38', shoe: '#D9534F', hair: 'curly', hairColor: '#231A16' }, 172),
  /** a crush / classmate: red top, long hair */
  classmate: c({ skin: '#F1D9C4', top: '#C8463F', bottom: '#2D3550', shoe: '#F4F1EA', hair: 'long', hairColor: '#5A3524' }, 165),
  /** a teacher or boss: navy suit, glasses */
  teacher: c({ skin: '#D9B99B', top: '#2E3A5C', bottom: '#2E3A5C', shoe: '#1A1A1E', hair: 'buzz', hairColor: '#6B6560', specs: true, stripe: '#C9A24A' }, 181),
  /** a stranger in the street: grey coat */
  stranger: c({ skin: '#C99A78', top: '#7C8189', bottom: '#3A3A42', shoe: '#2A2A2E', hair: 'bob', hairColor: '#1E1A18' }, 168),
  /** the homework copier: burnt-orange sweater, buzz cut */
  copier: c({ skin: '#E2B793', top: '#C0612B', bottom: '#2F3A4A', shoe: '#EDE7DC', hair: 'buzz', hairColor: '#3A2618' }, 168),
  /** the coach: red track jacket with a white stripe */
  coach: c({ skin: '#C9926E', top: '#B8322E', bottom: '#2A2D38', shoe: '#F2F2F2', hair: 'short', hairColor: '#4A4440', stripe: '#F4F1EA' }, 183),
  /** the three lunch friends: lime, violet, pink */
  lunchA: c({ skin: '#F0D2B6', top: '#B9C93A', bottom: '#33384A', shoe: '#F4F1EA', hair: 'bob', hairColor: '#7A4A28' }, 165),
  lunchB: c({ skin: '#8E5E42', top: '#6E4FA8', bottom: '#2B2B36', shoe: '#E9E4DA', hair: 'curly', hairColor: '#1C1612' }, 170),
  lunchC: c({ skin: '#F4DCC8', top: '#E27A9A', bottom: '#3A3448', shoe: '#F4F1EA', hair: 'long', hairColor: '#2E2220' }, 158),
  /** the bike seller: checked shirt (stripe), older */
  seller: c({ skin: '#D3A27E', top: '#5B7FA6', bottom: '#4A4036', shoe: '#3A2E26', hair: 'buzz', hairColor: '#8A847C', stripe: '#C9D6E6' }, 176),
  /** the team that almost made it: matching jerseys */
  player: c({ skin: '#D8B08E', top: '#2F6DB5', bottom: '#F2F2F2', shoe: '#2A2A30', hair: 'short', hairColor: '#2A2220', stripe: '#F2F2F2' }, 166),
};
export type Cast3DName = keyof typeof CAST3D;

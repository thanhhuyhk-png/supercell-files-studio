// Global cues, the same grammar as tools/kelano/wi.py `resolve`, so the sound events, the graphics and the meters all
// name a moment the same way:
//   f:123   an absolute frame            s:4.2   seconds
//   S3+2    2 frames after shot S3's first segment starts (S3#2: its second segment; S3-4: 4 frames before)
//   word+3  3 frames after the word starts (word#2: its second occurrence)

export type CueWord = { w: string; s: number };
export type CueSeg = { shot: string; a: number };

const CUE = /^([^+\-#]+?)(?:#(\d+))?([+-]\d+)?$/;

/** The same normalisation as wi.norm: NFC, lower case, curly apostrophe made straight, only letters, digits, _ and '. */
export const normWord = (w: string) => w.normalize('NFC').toLowerCase().replace(/’/g, "'").replace(/[^\p{L}\p{N}_']/gu, '');

export const makeCue = (words: CueWord[], segments: CueSeg[], fps: number) => {
  const shotIds = new Set(segments.map((s) => s.shot));
  return (cue: string): number => {
    const c = String(cue).trim();
    if (c.startsWith('f:')) return Math.round(Number(c.slice(2)));
    if (c.startsWith('s:')) return Math.round(Number(c.slice(2)) * fps);
    const m = CUE.exec(c);
    if (!m) throw new Error(`Bad cue "${cue}"`);
    const base = m[1];
    const nth = Number(m[2] ?? 1);
    const off = Number(m[3] ?? 0);
    if (shotIds.has(base)) {
      const segs = segments.filter((s) => s.shot === base);
      if (segs.length < nth) throw new Error(`Cue "${cue}": shot ${base} has only ${segs.length} segment(s)`);
      return segs[nth - 1].a + off;
    }
    const t = normWord(base);
    let seen = 0;
    for (const w of words) {
      if (normWord(w.w) === t && ++seen === nth) return Math.round(w.s * fps) + off;
    }
    throw new Error(`Cue word "${base}" (#${nth}) not found`);
  };
};

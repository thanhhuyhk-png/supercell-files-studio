import { loadFont } from '@remotion/fonts';
import { staticFile } from 'remotion';
import { loadFont as loadHand } from '@remotion/google-fonts/PatrickHand';
import { STUDIO } from '../studio.config';

// Three faces, all with full Vietnamese diacritics: a heavy display face for the title card, a mono for on-screen
// readouts (timers, labels, chips), and a handwriting face for chalk and notes. Title and mono load from
// public/fonts/ (OFL, see OFL-BeVietnamPro-IBMPlexMono.txt) so renders work offline; the hand face comes from
// Google Fonts at render time and has a single weight (700 is synthesised). The original Bricolage Grotesque /
// Fragment Mono / Kalam set loaded only Latin glyphs.

const local = (family: string, file: string, weight: string) => loadFont({ family, url: staticFile(`fonts/${file}`), weight });

local('Be Vietnam Pro', 'BeVietnamPro-SemiBold.ttf', '600');
local('Be Vietnam Pro', 'BeVietnamPro-ExtraBold.ttf', '700'); // no Bold cut shipped: 700 uses the ExtraBold file
local('Be Vietnam Pro', 'BeVietnamPro-ExtraBold.ttf', '800');
local('IBM Plex Mono', 'IBMPlexMono-Medium.ttf', '400');
loadHand('normal', { weights: ['400'], subsets: ['latin', 'vietnamese'] });
if (STUDIO.titleFont) loadFont({ family: STUDIO.titleFont.family, url: staticFile(STUDIO.titleFont.file), weight: STUDIO.titleFont.weight });

export const FONT = {
  title: STUDIO.titleFont ? STUDIO.titleFont.family : 'Be Vietnam Pro',
  ui: 'IBM Plex Mono',
  hand: 'Patrick Hand',
};

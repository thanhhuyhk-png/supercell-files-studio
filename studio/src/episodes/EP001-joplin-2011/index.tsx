import { defineEpisode, Timeline } from '../../engine';
import timeline from './timeline.json';
import { SHOTS } from './shots';

export const joplinEP001 = defineEpisode('JoplinEP001', {
  timeline: timeline as Timeline,
  shots: SHOTS,
  bg: '#0D1F26',
});

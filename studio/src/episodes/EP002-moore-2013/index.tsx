import { defineEpisode, Timeline } from '../../engine';
import timeline from './timeline.json';
import { SHOTS } from './shots';

export const mooreEP002 = defineEpisode('MooreEP002', {
  timeline: timeline as Timeline,
  shots: SHOTS,
  bg: '#0D1F26',
});

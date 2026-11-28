import type { DemoChu } from './kieu';

// Demo text in American English (capitals for on-screen graphics).
export const DEMO_EN: DemoChu = {
  phe: { a: 'YOU', b: 'YOUR BODY' },
  bangDiem: { a: 'SLEEP', b: 'AWAKE' },
  the: { so: '02', ten: 'NIGHT THREE', phu: 'WHEN YOUR EYES WON\'T CLOSE' },
  chip: { nhan: 'SHEEP COUNTED', nhan2: 'HOURS OF SLEEP' },
  nghi: { nhan: 'SLEEP PROGRESS', chip: ['MEETING AT 8 AM', 'UNREAD MESSAGES', 'WHY ARE YOU STILL UP?'] },
  ten: { ten: 'NIGHT OWL', thoiQuen: 'STILL ONLINE AT 3 AM' },
  dau: { dong: 'ASLEEP', dong2: 'NOT YET' },
  kim: { tieuDe: 'ALERTNESS SCALE', doan: ['SHARP', 'FOGGY', 'CRASHED'], nhan: '72%' },
  lat: {
    tieuDe: 'SLEEP BOARD',
    hang: ['SHARP     ON TIME', 'YOU       RUNNING LATE', 'MOM       ASLEEP  '],
    hangSau: ['SHARP     ON TIME', 'YOU       LATE 6 MIN', 'MOM       ASLEEP  '],
  },
  tex: { nhan: 'SIGNAL', danh: ['Missed call: Mom', 'Dinner saved', 'Unread messages', 'Alarm 5:30', 'Homework due', 'Fan off?', 'Phone 3%'] },
};

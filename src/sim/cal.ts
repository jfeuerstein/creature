// The calendar the sea keeps: real dates, real moon, seasons, and weather that can be forecast.
import { Rng, hash } from './rng';
export type Season = 'P' | 'S' | 'A' | 'W';
export type Weather = 'clear' | 'cloud' | 'wind' | 'rain' | 'fog' | 'storm' | 'snow';
const DAY = 86400000; const EPOCH = Date.UTC(2026, 0, 1);
/** Game day for a local time. A day begins at 4 in the morning. */
export function dayOf(t: Date) { const d = new Date(t.getTime() - 4 * 3600000); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - EPOCH) / DAY); }
export function dateOf(day: number) { const d = new Date(EPOCH + day * DAY); return { y: d.getUTCFullYear(), m: d.getUTCMonth(), d: d.getUTCDate(), w: d.getUTCDay() }; }
export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
export function dateText(day: number) { const x = dateOf(day); return `${WEEK[x.w]}, ${MONTHS[x.m]} ${x.d}`; }
/** how much of each season there is: spring, summer, autumn, winter. The year turns over about two weeks, not overnight */
export function seasonMix(day: number): [number, number, number, number] { const o: [number, number, number, number] = [0, 0, 0, 0], k = ['P', 'S', 'A', 'W']; for (let i = -7; i <= 7; i++) o[k.indexOf(season(day + i))] += 1 / 15; return o; }
export function season(day: number): Season { const { m, d } = dateOf(day); const k = m * 100 + d; return k >= 220 && k < 521 ? 'P' : k >= 521 && k < 823 ? 'S' : k >= 823 && k < 1122 ? 'A' : 'W'; }
/** each season in two halves of about six weeks, so that the village never wears one look for long. P1 is March to mid April; the last of the old year's lights come down in the second week of January */
export const HALVES = ['P1', 'P2', 'S1', 'S2', 'A1', 'A2', 'W1', 'W2'] as const; export type Half = typeof HALVES[number];
const TURN: [number, number][] = [[1, 13], [3, 1], [4, 15], [6, 1], [7, 15], [9, 1], [10, 15], [12, 1]];
export function half(day: number): Half { const { m, d } = dateOf(day), k = (m + 1) * 100 + d; let n = 6; TURN.forEach(([a, b], i) => { if (k >= a * 100 + b) n = (i + 7) % 8; }); return HALVES[n]; }
export function halfMix(day: number): number[] { const o = HALVES.map(() => 0); for (let i = -5; i <= 5; i++) o[HALVES.indexOf(half(day + i))] += 1 / 11; return o; }
export const SEASON_NAME: Record<Season, string> = { P: 'Spring', S: 'Summer', A: 'Autumn', W: 'Winter' };
const SYN = 29.530588853;
/** 0 new, .5 full. Taken at 9 in the evening UTC of the day. */
export function moon(day: number) { const t = (EPOCH + day * DAY + 21 * 3600000 - Date.UTC(2000, 0, 6, 18, 14)) / DAY / SYN; return t - Math.floor(t); }
export function moonName(p: number) { return ['New moon', 'Young moon', 'Half moon', 'Growing moon', 'Full moon', 'Fading moon', 'Half moon', 'Old moon'][Math.round(p * 8) % 8]; }
/** Tide strength 0 (neap) to 1 (spring), stronger near the equinoxes and when the moon is close. */
export function strength(day: number) {
  const p = moon(day); const s = .5 + .5 * Math.cos(4 * Math.PI * (p - .035)); const per = Math.cos(2 * Math.PI * ((day - 19.5) / 27.55455)); const yr = Math.cos(4 * Math.PI * (day - 79) / 365.25);
  return Math.min(1, Math.max(0, s * (.86 + .07 * per + .05 * yr) + .06));
}
/** How many of the seven seabed bands open at low water today (2 to 7). */
export function bandsOpen(day: number) { return Math.max(2, Math.min(7, Math.round(2.1 + 5.2 * strength(day)))); }
export function isKing(day: number) { return strength(day) > .955; }
export function weather(day: number, seed = 0): Weather {
  const s = season(day); const r = new Rng(hash('wx', seed, day)); const front = Math.sin((day + (seed % 97)) * .83) + Math.sin((day + (seed % 53)) * .31 + 1.7); // slow fronts so bad days cluster
  const w: Record<Weather, number> = { clear: 5 - front * 1.6, cloud: 3, wind: 1.6 + front * .5, rain: 1.7 + front * 1.2, fog: s === 'A' || s === 'P' ? 1.3 : .6, storm: Math.max(0, front - .75) * (s === 'A' || s === 'W' ? 2.6 : 1), snow: s === 'W' ? .8 : 0 };
  return r.weighted(Object.keys(w) as Weather[], (k) => w[k])!;
}
/** the weather over one keeper's shore. The first day is clear, and in the first week it never rains two days running */
export function sky(s: { born: number; seed: number }, day: number): Weather { const n = day - s.born, w = weather(day, s.seed), wet = (x: Weather) => x === 'rain' || x === 'storm' || x === 'fog'; if (n === 0) return 'clear'; return n > 0 && n < 8 && wet(w) && wet(sky(s, day - 1)) ? (hash('dry', s.seed, day) % 2 ? 'cloud' : 'clear') : w; }
export const WX_NAME: Record<Weather, string> = { clear: 'Clear', cloud: 'High cloud', wind: 'Fresh wind', rain: 'Rain', fog: 'Sea fog', storm: 'Storm', snow: 'Snow' };
export function nextWhere(day: number, f: (d: number) => boolean, max = 60) { for (let i = 1; i <= max; i++) if (f(day + i)) return i; return -1; }

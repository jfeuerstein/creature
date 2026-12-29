// Birthdays as something to go to: whose tent is up today, whether you have been, and the keeper's own day, if Pell has it on the form.
import { dateOf } from './cal'; import { here, type Save } from './state';
export const CAKE_N = 12;
/** the keeper's birthday, or not on the form */
export const mine = (s: Save): { m: number; d: number } | null => (s.flags.myM ? { m: s.flags.myM as number, d: s.flags.myD as number } : null);
export function isMine(s: Save, day = s.day) { const b = mine(s); if (!b) return false; const x = dateOf(day); if (b.m === 2 && b.d === 29 && new Date(Date.UTC(x.y, 1, 29)).getUTCMonth() !== 1) return x.m === 1 && x.d === 28; return x.m + 1 === b.m && x.d === b.d; }
export const setMine = (s: Save, m: number, d: number) => { s.flags.myM = m; s.flags.myD = d; };
export const ateCake = (s: Save, who: string) => s.flags['cake:' + who] === dateOf(s.day).y;
/** whose cake is on the table. Yours comes first, if there are two; and nobody lights one without you, so it stands there for two days more */
export function cakeToday(s: Save, on: (day: number) => string | null): { who: string; late: number } | null {
  if (s.days < 3) return null; for (const late of [0, 1, 2]) { const d = s.day - late; if (late && s.days <= late + 1) break; if (isMine(s, d) && !ateCake(s, 'keeper') && here(s, 'ines') && (!late || (s.flags.form ?? 0) <= d)) return { who: 'keeper', late }; const w = on(d); if (w && !ateCake(s, w) && !(late && w === 'marguerite')) return { who: w, late }; } return null;
}
export const CAKE_WHO = ['pell', 'otto', 'hobb', 'ines', 'june', 'quill', 'smalls', 'sepple', 'bram', 'marguerite', 'wick', 'keeper'];
export const cakePhoto = (who: string) => 1.2e6 + CAKE_WHO.indexOf(who);
export const cakeCount = (s: Save) => Object.keys(s.flags).filter((k) => k.startsWith('cake:')).length;
export function eatCake(s: Save, who: string) { s.flags['cake:' + who] = dateOf(s.day).y; s.flags.cakes = (s.flags.cakes ?? 0) + 1; s.today.ate = 'glad'; s.today.news.push('cake:' + who); }

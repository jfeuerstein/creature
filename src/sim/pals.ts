// Known by name: of all the shore crabs, one that is always the same one. You notice it, you name it, and then you go on running into each other.
import { FRIENDS, type Friend } from '../content/friends'; import { Rng, hash } from './rng'; import type { Save } from './state';
/** n: the name you gave it. part: how many of its five chapters have happened. last: the day of the latest. saw: the last time you met at all */
export interface Pal { n: string; day: number; part: number; last: number; saw: number; times: number }
export type PalKind = 'new' | 'part' | 'again';
export const FRIEND: Record<string, Friend> = Object.fromEntries(FRIENDS.map((f) => [f.id, f]));
/** how many days until the next thing happens to it: more each time, so that one friendship lasts about two months */
const GAP = [4, 9, 13, 18, 22];
export const palOf = (s: Save, id: string): Pal | undefined => s.pals?.[id];
/** you would have to know the kind before you could tell one from another */
const known = (s: Save, id: string) => (s.cre[id]?.met ?? 0) >= 2 && s.cre[id].last < s.day;
const mayName = (s: Save, id: string) => { const n = Object.keys(s.pals).length, gap = n < 2 ? 3 : n < 8 ? 6 : 10; return !s.pals[id] && s.days >= 7 && known(s, id) && s.day - (s.flags.palNew ?? -99) >= gap; };
const mayTell = (s: Save, id: string) => { const p = s.pals[id]; return !!p && p.part < 5 && s.day - p.last >= GAP[p.part]; };
/** who has news today, out of the kinds that could be about: one at most, and never two days running */
export function palToday(s: Save, about: string[], tide: 'day' | 'night'): string | null {
  if (s.days < 7 || s.day - (s.flags.palDay ?? -99) < 2) return null; const l = about.filter((id) => FRIEND[id]); const tell = l.filter((id) => mayTell(s, id)); const r = new Rng(hash(s.seed, s.day, tide, 'pal'));
  if (tell.length && r.chance(.85)) return r.weighted(tell, (id) => s.day - s.pals[id].last) ?? null; const nw = l.filter((id) => mayName(s, id)); return nw.length ? (r.pick(nw) ?? null) : null;
}
/** two of them die in the fifth chapter; somebody else wears the mark after that, and is not greeted by the old name */
export const GONE = new Set(['flatTopshell', 'sandGoby']);
export const about = (s: Save, id: string) => !!s.pals[id] && !(GONE.has(id) && s.pals[id].part >= 5);
export const palPhoto = (id: string) => 3e6 + FRIENDS.findIndex((f) => f.id === id);
export const palKind = (s: Save, id: string): PalKind => (!s.pals[id] ? 'new' : mayTell(s, id) ? 'part' : 'again');
export function namePal(s: Save, id: string, n: string) { s.pals[id] = { n: n.trim().slice(0, 18) || FRIEND[id].names[0], day: s.day, part: 0, last: s.day, saw: s.day, times: 1 }; s.flags.palNew = s.flags.palDay = s.day; s.today.news.push(`pal:${id}:0`); }
/** the next chapter: which one it was, counted from 1 */
export function tellPal(s: Save, id: string): number { const p = s.pals[id]; p.part++; p.last = p.saw = s.day; p.times++; s.flags.palDay = s.day; s.today.news.push(`pal:${id}:${p.part}`); return p.part; }
export function sawPal(s: Save, id: string) { const p = s.pals[id]; p.saw = s.day; p.times++; }
export const fillPal = (t: string, n: string) => t.replaceAll('{n}', n);

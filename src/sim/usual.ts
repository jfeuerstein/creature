// Ordinary days: what Ines has on and what it does for you, what comes to mind about an animal you have met before, and the one fish worth thinking about.
import { CREATURE } from '../content/creatures'; import type { Bait } from '../content/goods'; import { half, season, sky, type Half } from './cal'; import { Rng, hash } from './rng'; import type { Met, Save } from './state';

export type Does = 'warm' | 'strong' | 'light' | 'keen' | 'lucky' | 'night' | 'long' | 'glad';
export const DOES: Record<Does, string> = { warm: 'Warm hands: stones lift easier', strong: 'Strong arms: fish tire sooner', light: 'Light feet: one more chance in every pool', keen: 'Sharp eyes: somebody on the shore is not as usual', lucky: 'Lucky fingers: one more thing in every heap', night: 'A quiet step: nobody minds you after dark', long: 'Nowhere to be: the tide waits a little', glad: 'You smell of it: everybody is pleased to see you' };
/** three things a day, each good for something else. Nothing comes round again within the week if it can be helped */
export function menu(s: Save, all: { id: string; does: string }[]): number[] { const pick = (day: number, not: number[]) => { const r = new Rng(hash(s.seed, day, 'menu')), l = r.shuffle(all.map((_, i) => i).filter((i) => !not.includes(i))), out: number[] = []; for (const i of l) if (out.length < 3 && !out.some((o) => all[o].does === all[i].does) && (all[i].does !== 'night' || s.days > 6)) out.push(i); return out; }; let was: number[] = []; for (let d = s.day - 3; d < s.day; d++) was = [...was, ...pick(d, was.slice(-6))].slice(-9); return pick(s.day, was.slice(-6)); }
export const ate = (s: Save, k: Does) => s.today.ate === k;
/** how long the tide takes to come back, as a share of the usual rate */
export const pace = (s: Save) => (ate(s, 'long') ? .74 : 1);

// ------------------------------------------------------------ what you think when you meet it again
export type Then = 'bigger' | 'smaller' | 'nearly' | 'ten' | 'twentyfive' | 'fifty' | 'long' | 'yesterday' | 'year' | 'tank' | 'named' | 'fled' | 'rain' | 'dark' | 'snow' | 'cold' | 'warm';
/** everything that is true of this meeting, the rarest first */
export function thens(s: Save, id: string, mm: number, m: Met, named = false): Then[] {
  const c = s.cre[id], w = sky(s, s.day), out: Then[] = [], was = m.was; if (!c || !was) return out; const gap = was.at < 0 ? 0 : s.day - was.at;
  if (c.met === 50) out.push('fifty'); if (c.met === 25) out.push('twentyfive'); if (c.met === 10) out.push('ten'); if (s.flags['fled:' + id]) out.push('fled'); if (s.day - c.first >= 360 && !s.flags['yr:' + id]) out.push('year'); if (gap >= 25) out.push('long');
  if (named) out.push('named'); if (mm < c.best && mm > c.best * .95 && c.met > 3) out.push('nearly'); if (was.mm && mm > was.mm * 1.18) out.push('bigger'); else if (was.mm && mm < was.mm * .82) out.push('smaller'); if (gap === 1) out.push('yesterday'); if (s.tanks.some((t) => t?.id === id)) out.push('tank');
  if (s.tide === 'night') out.push('dark'); if (w === 'snow') out.push('snow'); else if (w === 'rain' || w === 'storm') out.push('rain'); else if (s.tide === 'day' && season(s.day) === 'W') out.push('cold'); else if (s.tide === 'day' && season(s.day) === 'S') out.push('warm'); return out;
}
const RARE = new Set<Then>(['fifty', 'twentyfive', 'ten', 'fled', 'year', 'long']);
/** which line, by its place in the list; none this time if everything true has been said lately */
export function past(s: Save, id: string, mm: number, m: Met, all: { k: string }[], named = false): number {
  const l = thens(s, id, mm, m, named), r = new Rng(hash(s.seed, s.day, id, s.cre[id]?.met ?? 0, 'past')); if (!l.length) return -1; const age = (i: number) => s.day - (s.flags['pst:' + i] ?? -999); const of = (k: Then) => all.map((_, i) => i).filter((i) => all[i].k === k && age(i) > 28);
  const top = l.find((k) => RARE.has(k) && of(k).length); const k = top ?? r.weighted(l.filter((q) => of(q).length), (q) => (['named', 'nearly'].includes(q) ? 2 : ['bigger', 'smaller', 'tank', 'yesterday'].includes(q) ? 1.4 : .6)); if (!k || !top && r.chance(.22)) return -1;
  const i = r.pick(of(k)); s.flags['pst:' + i] = s.day; if (k === 'fled') delete s.flags['fled:' + id]; if (k === 'year') s.flags['yr:' + id] = 1; return i;
}
const NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
export const span = (n: number) => (n < 13 ? `${NUM[n]} day${n === 1 ? '' : 's'}` : n < 60 ? `${NUM[Math.round(n / 7)]} weeks` : n < 345 ? `${NUM[Math.round(n / 30.4)]} months` : 'a year');

/** One thing seen from the door. All nine of a half-season go by before one comes back. */
export function dawn(s: Save, all: Partial<Record<Half, string[]>>): string { const l = all[half(s.day)] ?? []; if (!l.length) return ''; const r = new Rng(hash(s.seed, Math.floor(s.day / l.length), 'dawn')); return r.shuffle(l.map((x) => x))[((s.day % l.length) + l.length) % l.length]; }

// ------------------------------------------------------------ the long shadow
/** one shadow in each tide is a good deal longer than the rest, keeps to the back, and is particular about what is on the hook */
export function bigOne(s: Save, l: { c: string; mm: number; big?: boolean; junk?: unknown; odd?: unknown }[], r: Rng) {
  if (s.days < 4) return; const ok = l.filter((q) => !q.junk && !q.odd && CREATURE[q.c]); const q = r.weighted(ok, (q) => { const k = s.cre[q.c]; return !k ? 3 : k.best < CREATURE[q.c].max * .9 ? 1.6 : .5; }); if (!q) return; const c = CREATURE[q.c]; q.big = true; q.mm = Math.round(c.min + (c.max - c.min) * r.range(.84, 1));
}
/** what it will come to. Never the free one, unless it eats nothing else */
export const lureOf = (id: string): Bait => (CREATURE[id].bait.find((b) => b !== 'worm') ?? 'worm') as Bait;

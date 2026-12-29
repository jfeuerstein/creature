// Two things come out of a heap at once, and somebody else has had their eye on it since before you got up. One each.
import { ALL_FINDS, GLAZES, ING, ING_DAY } from '../content/goods';
import { Rng, hash } from './rng';
import { earn, take, type Loot, type Save } from './state';
import type { Bundle } from './plan';

/** the first of the two, the second, and which of them the gull has set her heart on */
export interface Share { a: Loot; b: Loot; want: 0 | 1 }
export interface Gull { /** shares so far */ n: number; /** how well she thinks of you */ trust: number; /** presents left on the step */ gifts: number; /** what she went off with that you have not got */ has: string[]; /** on the step now */ step: Loot | null }
export const GULL_DAY = 4;
const NEXT = [3, 9, 17, 27, 39, 53, 71, 91, 115, 143]; const due = (n: number) => NEXT[n] ?? NEXT[NEXT.length - 1] + (n - NEXT.length + 1) * 34;
export const gullOf = (s: Save): Gull => (s.gull ??= { n: 0, trust: 0, gifts: 0, has: [], step: null });

/** once a day at most, on one heap. Never a machine part, a number or a bottle: those are not hers to want */
export function share(s: Save, l: Bundle[], fresh: boolean, r: Rng) {
  if (!l.length || s.days < GULL_DAY || (s.days > GULL_DAY && !r.chance(.62))) return; const lying = new Set(l.flatMap((b) => b.loot.map((q) => (q?.k === 'find' ? q.id : ''))));
  const miss = ALL_FINDS.filter((f) => !s.finds[f] && !s.gave[f] && !lying.has(f)), old = ALL_FINDS.filter((f) => s.finds[f] || s.gave[f]), ings = ING.filter((i) => s.days >= ING_DAY[i]);
  const glass = (k = 1): Loot => ({ k: 'glass', id: 'glass', n: Math.round((16 + Math.min(34, s.days * .22) + r.int(0, 8)) * k) }), find = (p: string[]): Loot => ({ k: 'find', id: r.pick(p), n: 1 }), few = (not = ''): Loot => ({ k: 'ing', id: r.weighted(ings.filter((g) => g !== not), (g) => 1 / (1 + (s.ing[g] ?? 0)))!, n: r.int(2, 3) });
  const ways: [number, () => [Loot, Loot]][] = [[3, () => { const a = few(); return [a, few(a.id)]; }], [2.2, () => [few(), glass(.8)]]];
  if (fresh && miss.length) { ways.push([3, () => [find(miss), glass(1.35)]]); if (miss.length > 1) ways.push([3, () => { const a = find(miss); return [a, find(miss.filter((f) => f !== a.id))]; }]); ways.push([1.5, () => [find(miss), few()]]); } if (old.length) ways.push([1.4, () => [find(old), glass()]], [1, () => [find(old), few()]]);
  if (s.days >= 6) ways.push([1.2, () => [{ k: 'bait', id: 'feather', n: r.int(3, 5) }, few('rust')]]);
  let [a, b] = r.weighted(ways, (w) => w[0])![1](); if (r.chance(.5)) [a, b] = [b, a]; r.pick(l).two = { a, b, want: r.chance(.5) ? 0 : 1 };
}
/** you have the one, she has the other. What she wanted most counts for more with her */
export function choose(s: Save, t: Share, mine: 0 | 1) {
  const g = gullOf(s), hers = mine ? t.a : t.b, liked = t.want !== mine; g.n++; g.trust += liked ? 3 : 1; if (hers.k === 'find' && !s.finds[hers.id] && !s.gave[hers.id] && !g.has.includes(hers.id)) { g.has.push(hers.id); s.flags['gull:' + hers.id] = s.day; } return liked;
}
/** overnight: when she thinks well enough of you, there is something on the step. What she went off with comes back first */
export function gullNight(s: Save) {
  const g = gullOf(s); g.has = g.has.filter((f) => !s.finds[f] && !s.gave[f]); if (g.step || g.trust < due(g.gifts)) return; const r = new Rng(hash(s.seed, 'step', g.gifts)), miss = ALL_FINDS.filter((f) => !s.finds[f] && !s.gave[f]);
  g.step = g.has.length ? { k: 'find', id: g.has.shift()!, n: 1 } : miss.length && r.chance(.6) ? { k: 'find', id: r.pick(miss), n: 1 } : r.chance(.5) ? { k: 'glass', id: 'glass', n: 40 + r.int(0, 25) + Math.min(60, g.gifts * 5) } : { k: 'ing', id: r.weighted(ING, (i) => 1 / (1 + (s.ing[i] ?? 0)))!, n: 5 };
}
export function takeStep(s: Save) { const g = gullOf(s), l = g.step; if (!l) return null; g.step = null; g.gifts++; if (l.k !== 'glass') take(s, l); else earn(s, l.n); return l; }
/** glazes that nobody has made yet and that this would go into */
export const opens = (s: Save, ing: string) => GLAZES.filter((k) => !s.glazes[k] && k.split('+').includes(ing)).length;

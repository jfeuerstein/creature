// Small things neighbors ask for. Two a day at first, three later; only ones that can be done.
import { CREATURE, CREATURES, low } from '../content/creatures'; import { FINDS } from '../content/goods'; import type { FavorT } from '../content/script';
import { canAppear, zoneOpen } from './plan'; import { Rng, hash } from './rng'; import { givePot, here, homePots, person, planNow, unshelf, type Pot, type Save } from './state';
/** places people ask you to look at: x, z */
export const PLACES: Record<string, [number, number, string]> = { jetty: [9.2, 24, 'the end of the jetty'], lighthouse: [9.6, -16.5, 'the lighthouse'], cottage: [-9.2, -24.4, 'the middle terraces'], street: [0, 60, 'the old street'], steps: [-2.5, 1.2, 'the foot of the steps'], pools: [-6, 24, 'the rock pools'], mussels: [5, 36, 'the mussel beds'], hill: [-1.2, -17, 'the hilltop'], wall: [6, -1.4, 'the harbor wall'], cafe: [6.4, -5.6, 'the café'], yard: [-9.6, -13.4, "Hobb's yard"], shop: [3.6, -7.6, 'the tailor'], library: [-3.4, -16.6, 'the library'], bell: [-5.6, -1.4, 'the bell post'] };
const inCat = (id: string, cat: string) => cat === 'any' || id === cat || (FINDS as Record<string, string[]>)[cat]?.includes(id);
const spare = (s: Save, cat: string) => Object.keys(s.finds).filter((f) => s.finds[f] > 0 && !f.startsWith('keep') && inCat(f, cat)).sort((a, b) => s.finds[b] - s.finds[a])[0];
export function possible(s: Save, f: FavorT): boolean {
  if (!here(s, f.who) || s.tide === 'night') return false; const a = f.arg; const plan = planNow(s);
  switch (f.kind) {
    case 'pot': return s.pots.length > 1 || s.days > 3; case 'find': return s.days > 2 && (a === 'any' || !!spare(s, a) || s.days > 10 && a in FINDS); case 'deliver': return here(s, a) && a !== f.who; case 'fish': return s.days > 1 && (a === 'any' || !!CREATURE[a] && canAppear(s, CREATURE[a], 'day'));
    case 'creature': if (/^[1-7]$/.test(a)) return zoneOpen(s, a) && plan.spots.some((q) => String(q.zone) === a); if (a === 'Q') return true; return plan.spots.some((q) => q.c === a) || plan.shadows.some((q) => q.c === a); case 'glaze': return !!s.glazes[a]; case 'look': return !!PLACES[a] && (a !== 'street' || s.days > 14); case 'lift': case 'glass': case 'weed': return true; default: return false;
  }
}
export function pickFavors(s: Save, all: FavorT[], busy: (who: string) => boolean = () => false): string[] {
  const r = new Rng(hash(s.seed, s.day, 'fav')); const n = s.days < 2 ? 1 : s.days < 12 || s.days > 60 ? 2 : 3, rest = s.days < 60 ? 30 : 55; const out: FavorT[] = []; const pool = all.filter((f) => possible(s, f) && (s.flags['f:' + f.id] ?? -99) < s.day - rest && (s.flags['fp:' + f.id] ?? -99) < s.day - 12);
  const kinds = new Set<string>(); for (let i = 0; i < n; i++) { const f = r.weighted(pool, (f) => (out.some((o) => o.who === f.who) || f.kind === 'find' && favorReady(s, f).ok && s.days < 6 ? 0 : busy(f.who) ? .08 : 1) * (kinds.has(f.kind) ? 0 : 1) * (s.flags['fk:' + f.kind] === s.day - 1 ? .35 : 1) * (s.flags['f:' + f.id] ? .35 : 1.4) * (f.kind === 'pot' && !homePots(s).length ? .5 : 1) * (s.days < 4 && ['lift', 'glass', 'deliver', 'weed'].includes(f.kind) ? 2.5 : 1)); if (!f) break; out.push(f); kinds.add(f.kind); } for (const f of out) { s.flags['fk:' + f.kind] = s.day; s.flags['fp:' + f.id] = s.day; } return out.map((f) => f.id);
}
/** Is the thing asked for in hand? Returns what would be handed over. */
/** the second time they ask, they put it another way */
export const askOf = (s: Save, f: FavorT) => (f.ask2 && s.flags['fn:' + f.id] ? f.ask2 : f.ask); export const thankOf = (s: Save, f: FavorT) => (f.thanks2 && (s.flags['fn:' + f.id] ?? 0) > 0 ? f.thanks2 : f.thanks);
export function favorReady(s: Save, f: FavorT): { ok: boolean; pot?: Pot; find?: string } {
  const a = f.arg, t = s.today; switch (f.kind) {
    case 'pot': { const p = homePots(s).filter((p) => a === 'any' || !a || p.shape === a || (a === 'cup' && p.shape === 'bowl' && p.h < .8 && Math.max(...p.r) < .55)).sort((x, y) => Number(s.shelf.includes('pot:' + x.id)) - Number(s.shelf.includes('pot:' + y.id)) || y.day - x.day)[0]; return { ok: !!p, pot: p }; }
    case 'find': { const x = spare(s, a); return { ok: !!x, find: x }; } case 'deliver': return { ok: t.favors[f.id] === 'ready' }; case 'fish': return { ok: a === 'any' ? t.met.some((c) => CREATURE[c]?.zone === 'Q') : t.met.includes(a) };
    case 'creature': return { ok: /^[1-7Q]$/.test(a) ? t.met.some((c) => CREATURE[c]?.zone === a) : t.met.includes(a) }; case 'glaze': return { ok: homePots(s).some((p) => p.glaze === a), pot: homePots(s).find((p) => p.glaze === a) }; case 'look': return { ok: t.been.includes(a) }; case 'lift': return { ok: t.clean >= (+a || 3) }; case 'glass': return { ok: t.glassN >= (+a || 10) }; case 'weed': return { ok: t.bundles.length >= 2 }; default: return { ok: false };
  }
}
export function favorHint(s: Save, f: FavorT, name: (w: string) => string, find: (id: string) => string): string {
  const a = f.arg, t = s.today; switch (f.kind) {
    case 'pot': return `Make ${a === 'any' || !a ? 'any pot' : 'a ' + a} on the wheel, then hand it over`; case 'find': return a in FINDS ? { sea: 'Something the sea made', street: 'Something from the old street', far: 'Something from far away' }[a as 'sea'] + ', from the strandline' : a === 'any' ? 'Anything washed up' : 'Find ' + find(a); case 'deliver': return `Take the parcel to ${name(a)}`; case 'fish': return a === 'any' ? 'Catch any fish from the jetty' : `Catch a ${low(CREATURE[a]?.name)}`;
    case 'creature': return /^[1-7]$/.test(a) ? `Meet something in the ${ZN[+a]}` : a === 'Q' ? 'Meet something off the jetty' : `Meet ${/^[aeiou]/i.test(CREATURE[a]?.name ?? '') ? 'an' : 'a'} ${low(CREATURE[a]?.name)}`; case 'look': return `Go and look at ${PLACES[a]?.[2]}`; case 'lift': return `Meet ${a || 3} animals without startling them (${Math.min(+a || 3, t.clean)} so far)`; case 'glass': return `Pick up ${a || 10} pieces of sea glass (${Math.min(+a || 10, t.glassN)} so far)`; case 'weed': return `Pull apart two bundles on the strandline (${Math.min(2, t.bundles.length)} so far)`; case 'glaze': return 'A pot in that glaze'; default: return '';
  }
}
export const ZN = ['', 'seaweed under the wall', 'ribbed sand', 'rock pools', 'mussel beds', 'weed flats', 'kelp', 'old street'];
export function payFavor(s: Save, f: FavorT): number { const q = favorReady(s, f); if (q.pot) givePot(s, q.pot, f.who); if (q.find) { s.finds[q.find]--; s.gave[q.find] ??= f.who; if (!s.finds[q.find]) unshelf(s, 'find:' + q.find); } s.today.favors[f.id] = 'done'; s.flags['f:' + f.id] = s.day; s.flags['fn:' + f.id] = (s.flags['fn:' + f.id] ?? 0) + 1; const p = person(s, f.who); p.heart += 2; return f.kind === 'pot' ? 26 : f.kind === 'find' || f.kind === 'creature' ? 20 : 15; }
void CREATURES;

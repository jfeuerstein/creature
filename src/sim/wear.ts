// The peg rail: what hangs on it today, what turns up free, and what the keeper has on.
import { WEAR, WEARS, FIRST_WEAR, type Slot, type Wear } from '../content/wear'; import { CREATURE } from '../content/creatures';
import { season } from './cal'; import { Rng, hash } from './rng'; import type { Save } from './state';
export const RAIL_DAY = 2;
export const owns = (s: Save, id: string) => s.wear.includes(id) || Object.values(FIRST_WEAR).includes(id);
/** things that cannot be bought, and whether they have been earned */
export function earned(s: Save, id: string): boolean {
  switch (id) { case 'crabHat': return Object.keys(s.cre).filter((c) => / crab$/i.test(CREATURE[c]?.name ?? '')).length >= 6; case 'jellyHat': return !!s.sights.carry; case 'gullHat': return Object.keys(s.sights).length >= 8; case 'urchinHat': return Object.keys(s.cre).length >= 40; case 'divingHelmet': return (s.parts.divingBell ?? 0) >= 5; case 'lighthouseHat': return s.log.length >= 14; default: return false; }
}
/** the crate is unpacked slowly: a dozen things in the first weeks, then something new about every five days until midsummer */
const OUT = new Map(WEAR.filter((w) => w.glass > 0).map((w, i) => [w.id, i] as const).sort((a, b) => WEARS[a[0]].day - WEARS[b[0]].day || a[1] * 7 % 41 - b[1] * 7 % 41).map(([id], i) => [id, Math.max(WEARS[id].day, (i - 11) * 5)] as const));
/** What hangs on the pegs today: a hat, something else, and now and then a parcel with your name on it. The same all day, whatever you buy. */
export function rail(s: Save): Wear[] {
  if (s.days < RAIL_DAY) return []; if (s.rail?.day === s.day) return s.rail.ids.map((i) => WEARS[i]).filter(Boolean);
  const r = new Rng(hash(s.seed, s.day, 'rail')), S = season(s.day), last = s.rail?.ids ?? []; const out: Wear[] = [];
  const free = WEAR.find((w) => w.deed && w.id !== 'bespoke' && !owns(s, w.id) && earned(s, w.id)); if (free) out.push(free);
  for (const hats of [true, false]) { if (!hats && s.days > 14 && out.length && r.chance(.45)) break; const l = WEAR.filter((w) => (w.slot === 'hat') === hats && w.glass > 0 && !owns(s, w.id) && s.days >= OUT.get(w.id)! && (!w.seas || w.seas.includes(S))); const w = r.weighted(l, (w) => (last.includes(w.id) ? .06 : 1) * (s.hung.includes(w.id) ? .5 : 1.6) * (w.seas ? 1.5 : 1) * (s.days < 6 && w.glass > 60 ? .3 : 1)); if (w) { out.push(w); if (!s.hung.includes(w.id)) s.hung.push(w.id); } }
  s.rail = { day: s.day, ids: out.map((w) => w.id) }; return out;
}
export function buyWear(s: Save, id: string): boolean { const w = WEARS[id]; if (!w || owns(s, id) || s.glass < w.glass) return false; s.glass -= w.glass; s.wear.push(id); return true; }
export function putOn(s: Save, id: string) { const w = WEARS[id]; if (w && owns(s, id)) s.on[w.slot] = id; }
export const wearing = (s: Save, k: Slot) => s.on[k];
/** what somebody has to say about it, once for each thing */
export function remark(s: Save, ids: string[]): Wear | null { for (const k of ['hat', 'neck', 'coat'] as Slot[]) { const w = WEARS[s.on[k]]; if (w?.say && ids.includes(w.who) && !s.flags['wr:' + w.id]) return w; } return null; }

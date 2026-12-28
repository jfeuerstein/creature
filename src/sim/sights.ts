// Sights: small things that happen on the shore once. One turns up on any day that would otherwise hold nothing the player has never seen.
import map from '../content/map.json';
import { season, weather } from './cal';
import { Rng, hash } from './rng';
import type { Save } from './state';

/** kind is the touch; `after` is the first chance a second one follows; `from` is the player's day */
export interface SightDef { id: string; kind: string; zone: number; t: 'pool' | 'sand'; seasons: string; from: number; after?: string; night?: boolean; stage: string }
export interface SightSpot { id: string; slot: string; seed: number; again: boolean }
export const SIGHTS: SightDef[] = [
  { id: 'hermit', kind: 'hermit', zone: 3, t: 'pool', seasons: 'PSAW', from: 2, stage: 'basinA' },
  { id: 'ice', kind: 'ice', zone: 3, t: 'pool', seasons: 'W', from: 2, stage: 'icePool' },
  { id: 'seal', kind: 'seal', zone: 2, t: 'sand', seasons: 'W', from: 3, stage: 'sandflatRib' },
  { id: 'channel', kind: 'channel', zone: 2, t: 'sand', seasons: 'PSAW', from: 2, stage: 'twoPools' },
  { id: 'pour', kind: 'pour', zone: 1, t: 'pool', seasons: 'PSAW', from: 4, stage: 'anemoneRock' },
  { id: 'cairn', kind: 'cairn', zone: 2, t: 'sand', seasons: 'PSAW', from: 6, stage: 'sandflat' },
  { id: 'still', kind: 'still', zone: 2, t: 'sand', seasons: 'PSAW', from: 6, stage: 'sandflatRib' },
  { id: 'egg', kind: 'egg', zone: 3, t: 'pool', seasons: 'PSAW', from: 6, stage: 'basinB' },
  { id: 'scar', kind: 'scar', zone: 3, t: 'pool', seasons: 'PSAW', from: 9, stage: 'scarRock' },
  { id: 'knock', kind: 'knock', zone: 4, t: 'pool', seasons: 'PSAW', from: 9, stage: 'sandflatMud' },
  { id: 'trail', kind: 'trail', zone: 2, t: 'sand', seasons: 'PSAW', from: 9, stage: 'sandflatMud' },
  { id: 'suit', kind: 'suit', zone: 3, t: 'pool', seasons: 'PSAW', from: 12, stage: 'basinC' },
  { id: 'carry', kind: 'carry', zone: 2, t: 'sand', seasons: 'PSAW', from: 12, stage: 'sandflatRib' },
  { id: 'tangle', kind: 'tangle', zone: 4, t: 'pool', seasons: 'PSAW', from: 12, stage: 'sandflatMud' },
  { id: 'horn', kind: 'horn', zone: 3, t: 'pool', seasons: 'PSAW', from: 16, stage: 'sandflat' },
  { id: 'glow', kind: 'glow', zone: 3, t: 'pool', seasons: 'SA', from: 16, night: true, stage: '' },
  { id: 'hermit2', kind: 'hermit', zone: 3, t: 'pool', seasons: 'PS', from: 40, after: 'hermit', stage: 'basinC' },
  { id: 'cairn2', kind: 'cairn', zone: 2, t: 'sand', seasons: 'PS', from: 40, after: 'cairn', stage: 'sandflat' },
  { id: 'channel2', kind: 'channel', zone: 2, t: 'sand', seasons: 'SA', from: 40, after: 'channel', stage: 'twoPools' },
  { id: 'still2', kind: 'still', zone: 2, t: 'sand', seasons: 'SA', from: 40, after: 'still', stage: 'sandflatRib' },
  { id: 'carry2', kind: 'carry', zone: 2, t: 'sand', seasons: 'AW', from: 40, after: 'carry', stage: 'sandflatRib' },
  { id: 'trail2', kind: 'trail', zone: 2, t: 'sand', seasons: 'AW', from: 40, after: 'trail', stage: 'sandflatMud' },
  { id: 'cairn3', kind: 'cairn', zone: 2, t: 'sand', seasons: 'AW', from: 90, after: 'cairn2', stage: 'sandflat' },
  { id: 'knock2', kind: 'knock', zone: 3, t: 'pool', seasons: 'AW', from: 60, after: 'knock', stage: 'streetfloor' },
];
export const SIGHT: Record<string, SightDef> = Object.fromEntries(SIGHTS.map((x) => [x.id, x]));
/** which line sums it up, for the diary; the rest end on their last one */
const END: Record<string, number> = { cairn: 2, still: 2, knock: 0 }; export const lastSay = (id: string, n: number) => END[SIGHT[id].kind] ?? n - 1;
/** photographs share a store with the diary, which counts in days */
export const sightPhoto = (id: string) => 1e6 + SIGHTS.findIndex((x) => x.id === id);
export const seenSights = (s: Save) => SIGHTS.filter((x) => s.sights?.[x.id]).length;
const SLOTS = map.slots as { id: string; zone: number; x: number; z: number; t: string }[];

/** could this one happen on that day? `day` and `n` let the good-night card look one day ahead */
function fits(s: Save, x: SightDef, day: number, n: number, night: boolean) {
  if (!!x.night !== night || n < x.from || !x.seasons.includes(season(day))) return false; if (x.after && (!s.sights[x.after] || day - s.sights[x.after].day < 30)) return false;
  if (x.id === 'ice' && ['rain', 'storm'].includes(weather(day, s.seed))) return false; return true;
}
/** Which sight, if any, a day holds. `fresh` is how many animals the player has never met are out. */
export function sightOn(s: Save, day: number, n: number, bands: number, fresh: number, night = false): { id: string; again: boolean } | null {
  if (n < 2) return null; const last = Math.max(-99, ...Object.values(s.sights).map((q) => q.last)), gap = day - last; const r = new Rng(hash(s.seed, day, night ? 'sightN' : 'sight'));
  const open = SIGHTS.filter((x) => fits(s, x, day, n, night) && x.zone <= Math.max(3, bands)), left = open.filter((x) => !s.sights[x.id]);
  const every = n <= 20 ? 2 : n <= 45 ? 3 : 5; if (left.length && (fresh < 1 || gap >= every)) return { id: left[0].after ? r.pick(left).id : left[0].id, again: false };
  const old = open.filter((x) => s.sights[x.id] && day - s.sights[x.id].last > 40); if (!left.length && old.length && gap >= 9 && r.chance(.4)) return { id: r.pick(old).id, again: true }; return null;
}
export function placeSight(s: Save, q: { id: string; again: boolean }, taken: string[], bands: number): SightSpot | null {
  const x = SIGHT[q.id], r = new Rng(hash(s.seed, s.day, 'sightAt')); const free = SLOTS.filter((l) => l.zone <= bands && !taken.includes(l.id)); const at = [free.filter((l) => l.zone === x.zone && l.t === x.t), free.filter((l) => l.zone === x.zone), free.filter((l) => l.t === x.t && l.zone <= 4), free].find((l) => l.length);
  return at ? { id: x.id, slot: r.pick(at).id, seed: r.int(1, 1e9), again: q.again } : null;
}
/** logged once it has been seen through to the end */
export function sawSight(s: Save, id: string) { const first = !s.sights[id]; s.sights[id] = { day: first ? s.day : s.sights[id].day, last: s.day, n: (s.sights[id]?.n ?? 0) + 1 }; if (first) s.today.news.push('sight:' + id); s.earned += first ? 12 : 5; s.glass += first ? 12 : 5; return first; }

// What there is to see from the rowing boat besides animals: twelve things, once each, the first of them certain.
import { moonName, moon, season, sky } from './cal';
import { Rng, hash } from './rng';
import type { Save } from './state';

export interface SeaDef { id: string; seasons: string; ok?: (s: Save) => boolean }
export const SEAS: SeaDef[] = [
  { id: 'village', seasons: 'PSAW' }, { id: 'eiders', seasons: 'W' }, { id: 'lightship', seasons: 'PSAW' }, { id: 'floe', seasons: 'W' }, { id: 'doorGull', seasons: 'PSAW', ok: (s) => s.doors > 0 }, { id: 'puffins', seasons: 'PS' }, { id: 'bellBuoy', seasons: 'PSAW' }, { id: 'gannets', seasons: 'S' },
  { id: 'moonroad', seasons: 'PSAW', ok: (s) => /ull|ibbous/.test(moonName(moon(s.day))) && !['storm', 'fog', 'rain'].includes(sky(s, s.day)) }, { id: 'aurora', seasons: 'WA', ok: (s) => !['storm', 'fog', 'rain', 'snow'].includes(sky(s, s.day)) }, { id: 'whale', seasons: 'A' }, { id: 'bottles', seasons: 'PSAW' },
];
/** these want the longer boat, for most of the first year */
const FAR = new Set(['whale', 'aurora', 'moonroad', 'gannets', 'lightship']);
/** the first row out is always the village; after that, one trip in three or so holds something new until there is nothing new left */
export function seaToday(s: Save): string | null {
  if (!s.sea.village) return 'village'; const last = Math.max(...Object.values(s.sea)), left = SEAS.filter((x) => !s.sea[x.id] && x.seasons.includes(season(s.day)) && (!x.ok || x.ok(s)) && (!FAR.has(x.id) || s.ups.includes('slipway') || s.days > 240)); const r = new Rng(hash(s.seed, s.day, 'sea'));
  if (!left.length || s.day - last < 4 || !r.chance(s.day - last > 9 ? .7 : .38)) return null; const short = left.filter((x) => x.seasons.length < 4); return r.pick(short.length && r.chance(.7) ? short : left).id;
}
export function sawSea(s: Save, id: string) { const first = !s.sea[id]; if (first) { s.sea[id] = s.day || 1; s.today.news.push('sea:' + id); } return first; }
/** photographs share a store with the diary, which counts in days */
export const seaPhoto = (id: string) => 1.1e6 + SEAS.findIndex((x) => x.id === id);

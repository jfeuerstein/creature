// What is still missing from the log, near the end of it, and what can be done about each thing today. No screen.
import { BOOK } from '../content/creatures'; import { FINDS, GLAZES, MACHINES } from '../content/goods'; import { canAppear, inSeason, zoneOpen } from './plan'; import { bandsOn, built, currentMachine, tally, type Save } from './state'; import * as Cal from './cal';
/** from this many written down, the log says what is left instead of what there is */
export const NEAR = 240;
export interface Rest { k: 'animal' | 'habit' | 'secret' | 'find' | 'part' | 'glaze' | 'door' | 'page'; id: string; /** days until it can be done; 0 is today */ d: number; n?: number }
const reach = (s: Save, z: string, i: number) => z === 'Q' || z === 'B' || +z <= bandsOn(s, i) || z === '7' && built(s, 'divingBell');
/** the first day it could be met: the season is right and the water goes out far enough */
function when(s: Save, c: (typeof BOOK)[number]) { if (!zoneOpen(s, c.zone)) return 400; for (let i = 0; i < 370; i++) if (inSeason(c, s.day + i) && reach(s, c.zone, i) && (i || !c.need || canAppear(s, c, 'day') || canAppear(s, c, 'night'))) return i; return 400; }
export function rest(s: Save): Rest[] {
  const out: Rest[] = []; for (const c of BOOK) { const k = s.cre[c.id]; if (k && (k.notes & 6) === 6) continue; out.push({ k: !k ? 'animal' : k.notes & 2 ? 'secret' : 'habit', id: c.id, d: when(s, c) }); }
  for (const k of ['sea', 'street', 'far'] as const) { const l = FINDS[k].filter((f) => !s.finds[f] && !s.gave[f]); if (l.length) out.push({ k: 'find', id: l[0], d: 2, n: l.length }); }
  const m = currentMachine(s); if (m) out.push({ k: 'part', id: m, d: s.got.some((q) => q.startsWith(m + ':')) ? 0 : 2, n: MACHINES.reduce((a, q) => a + 5 - (s.parts[q] ?? 0), 0) });
  const g = GLAZES.filter((x) => !s.glazes[x]); if (g.length) { const know = g.find((x) => x.split('+').every((i) => s.ing[i])); out.push({ k: 'glaze', id: know ?? g[0], d: know ? 0 : 2, n: g.length }); }
  if (s.doors < 24) { let d = 40; for (let i = 0; i <= 40; i++) if (s.day + i - s.doorDay >= (built(s, 'divingBell') ? 14 : 9) && (built(s, 'divingBell') || bandsOn(s, i) >= 7)) { d = i; break; } out.push({ k: 'door', id: String(s.doors + 1), d, n: 24 - s.doors }); }
  else if (!s.flags.page) out.push({ k: 'page', id: 'page', d: 0 }); return out.sort((a, b) => a.d - b.d);
}
export const near = (s: Save) => { const t = tally(s).total; return t >= NEAR && t < 365; };
/** the month a thing comes round in, for anything more than three weeks off */
export const monthIn = (s: Save, d: number) => Cal.MONTHS[Cal.dateOf(s.day + d).m];

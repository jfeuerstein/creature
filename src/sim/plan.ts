// What the sea brings today. A plan is fixed when the day starts and depends only on the save at that moment.
import { bigOne } from './usual'; import { share, type Share } from './gull';
import { slipComes } from './late'; import { CREATURES, CREATURE, kindOf, type Creature, type Verb } from '../content/creatures';
import { ALL_FINDS, FINDS, ING, ING_DAY } from '../content/goods';
import map from '../content/map.json';
import { season, sky, dateOf } from './cal';
import { Rng, hash } from './rng';
import { bandsOn, bits, built, OPENS, plateDue, nextPart, sizeOf, type Loot, type Save } from './state'; import { midOf } from './long'; import { placeSight, sightOn, type SightSpot } from './sights'; import { ODDS, oddsOf, type Odd } from '../content/odd'; import { about, palKind, palToday, type PalKind } from './pals';

export interface Spot { id: string; slot: string; zone: number; verb: Verb; c: string; mm: number; seed: number; mood: 'bold' | 'shy' | 'hungry' | 'sleepy' | 'cross'; side: string[]; special: boolean; odd?: Odd; /** the one you know by name, or are about to */ pal?: PalKind }
export type Heap = 'weed' | 'crate' | 'barrel' | 'net';
export interface Bundle { id: string; x: number; z: number; loot: (Loot | null)[]; /** what it came in. Nothing written means weed */ kind?: Heap; /** two things at the bottom of it, one for you and one for the gull */ two?: Share }
export interface Shadow { id: string; c: string; mm: number; /** the long one */ big?: boolean; junk?: Loot; odd?: Odd }
export interface Plan { spots: Spot[]; bundles: Bundle[]; glass: { x: number; z: number; c: number }[]; shadows: Shadow[]; boat: Shadow[]; dive: Spot[]; favors: string[]; special: string; storm: boolean; market: { k: string; id: string; cost: number; n: number }[]; sight?: SightSpot | null }
export const SLOTS = map.slots as { id: string; zone: number; x: number; z: number; t: 'pool' | 'sand' | 'run' }[];
const FITS: Record<string, Verb[]> = { pool: ['lift', 'coax', 'sweep'], sand: ['dig', 'follow'], run: ['sweep', 'follow'] };
/** farther than a small boat likes to go */
const OUT_THERE = new Set(['baskingShark', 'compassJellyfish', 'seaSparkle', 'harborPorpoise']);
const MOODS = ['bold', 'shy', 'hungry', 'sleepy', 'cross'] as const;

export function zoneOpen(s: Save, z: string) {
  if (z === 'Q') return true; if (z === 'B') return built(s, 'rowBoat'); const n = +z; if (n <= 2) return true; if (n === 3) return true; if (n === 4 || n === 5) return s.days >= OPENS[n]; if (n === 6) return built(s, 'shipLantern'); return built(s, 'divingBell');
}
/** Seasons do not arrive all at once: of the animals a season brings, one comes a few days early, the next a week, the last seven weeks. */
const LEAD: Record<string, number> = {}; for (const [q, was] of [['P', 'W'], ['S', 'P'], ['A', 'S'], ['W', 'A']]) { const l = CREATURES.filter((c) => c.seasons.includes(q) && !c.seasons.includes(was)).sort((a, b) => (hash('lead', a.id) % 997) - (hash('lead', b.id) % 997)); l.forEach((c, i) => (LEAD[c.id] = Math.round((i / Math.max(1, l.length - 1)) * 50))); }
export const inSeason = (c: Creature, day: number) => c.seasons.includes(season(day)) || c.seasons.includes(season(day + (LEAD[c.id] ?? 0)));
export function canAppear(s: Save, c: Creature, tide: 'day' | 'night') {
  if (!zoneOpen(s, c.zone)) return false; if (!inSeason(c, s.day) && !(built(s, 'copperBath') && c.seasons.includes('S') && hash(s.seed, s.day, c.id, 'bath') % 6 === 0)) return false; const w = sky(s, s.day), y = sky(s, s.day - 1);
  if (c.need === 'dark') return tide === 'night' || c.zone === 'Q' || c.zone === 'B'; if (c.need === 'storm') return w === 'storm' || y === 'storm' || w === 'wind' && y === 'wind'; if (c.need === 'rain') return w === 'rain' || w === 'storm'; return true;
}
export function want(s: Save, c: Creature) { const k = s.cre[c.id]; const n = k ? bits(k.notes) : 0; const nov = !k ? 2.8 : n < 3 ? (s.days > 200 ? 3 : 1.5) : .45; return { c: 1, u: .5, r: .2 }[c.rarity] * nov * ([.12, .22, .4, .6, .8][s.day - Math.max(k?.last ?? -99, k?.at ?? -99)] ?? 1) * (s.quiet >= 2 && !k ? 3 : 1); }

/** Dr. Quill's animal of the week keeps turning up, in the size she still wants */
const asked = (s: Save, id: string) => s.study?.id === id; const measure = (s: Save, id: string, r: Rng, boost: number) => { let mm = sizeOf(id, r, boost); const q = s.study; if (!q || q.id !== id || !!q.small === !!q.large) return mm; for (let i = 0; i < 12 && (mm < midOf(id)) !== !q.small; i++) mm = sizeOf(id, r, q.small ? .18 : -.18); return mm; };
/** the diving bell reaches the old street whatever the tide is doing */
export function planDive(s: Save, used = new Set<string>()): Spot[] { const r = new Rng(hash(s.seed, s.day, 'dive')); const dive: Spot[] = []; const deep = CREATURES.filter((c) => c.zone === '7' && !used.has(c.id) && canAppear(s, c, 'night') && ['lift', 'coax'].includes(c.verb)); for (let i = 0; i < 2; i++) { const c = r.weighted(deep, (c) => (dive.some((q) => q.c === c.id) ? 0 : want(s, c))); if (c) dive.push({ id: 'v' + i, slot: '', zone: 7, verb: c.verb, c: c.id, mm: measure(s, c.id, r, 0), seed: r.int(1, 1e9), mood: r.pick(MOODS), side: [], special: false }); } return dive; }

/** How much of the year's treasure should have turned up by now. Quick at first, then rationed, so there is always some left. */
export const findsBy = (d: number) => 36 * Math.min(1, Math.pow(d / 335, .6));
export const partsBy = (d: number) => (d < 30 ? 15 * Math.pow(d / 30, .85) : Math.min(60, 15 + (45 * (d - 30)) / 305));

export function makePlan(s: Save, tide: 'day' | 'night'): Plan {
  const r = new Rng(hash(s.seed, s.day, tide)); const w = s.days === 1 ? 'clear' : sky(s, s.day); const storm = w === 'storm' || (s.days > 2 && sky(s, s.day - 1) === 'storm');
  const bands = tide === 'night' ? Math.max(2, bandsOn(s) - 1) : bandsOn(s);
  const open = SLOTS.filter((x) => x.zone <= bands && zoneOpen(s, String(x.zone))); const goal = Math.min(open.length, tide === 'night' ? (s.ups.includes('lantern') ? 5 : 4) : 5 + (bands >= 5 ? 1 : 0) + (bands >= 7 ? 1 : 0)); const spots: Spot[] = []; const used = new Set<string>(); const verbs: Record<string, number> = {}, ways: Record<string, number> = {};
  const pool = CREATURES.filter((c) => c.zone !== 'Q' && c.zone !== 'B' && canAppear(s, c, tide)); const dark = pool.filter((c) => c.need === 'dark');
  const place = (c: Creature | undefined, slot?: (typeof SLOTS)[number]) => {
    if (!c) return false; const ok = open.filter((x) => String(x.zone) === c.zone && FITS[x.t].includes(c.verb) && !spots.some((q) => q.slot === x.id)); const at = slot ?? (ok.length ? r.pick(ok) : undefined); if (!at) return false; used.add(c.id); verbs[c.verb] = (verbs[c.verb] ?? 0) + 1; ways[kindOf(c.id)] = (ways[kindOf(c.id)] ?? 0) + 1;
    const buddies = CREATURES.filter((b) => b.zone === c.zone && b.id !== c.id && b.rarity === 'c' && b.verb === 'lift' && canAppear(s, b, tide)); const side = c.verb === 'lift' && buddies.length && r.chance(.55) ? [r.pick(buddies).id] : [];
    spots.push({ id: `${tide[0]}${spots.length}`, slot: at.id, zone: at.zone, verb: c.verb, c: c.id, mm: measure(s, c.id, r, storm ? .05 : 0), seed: r.int(1, 1e9), mood: r.pick(MOODS), side, special: false }); return true;
  };
  if (s.days === 1 && tide === 'day') { // the first morning is hand-picked: one of each easy touch, close to the steps
    const S = season(s.day); const p = (id: string, slot: string) => { if (CREATURE[id].seasons.includes(S)) place(CREATURE[id], SLOTS.find((x) => x.id === slot)); };
    p('shoreCrab', 'u2'); p('commonCockle', 'r2'); if (S === 'W') { p('cushionStar', 'u3'); p('acornBarnacle', 'w1'); p('razorClam', 'r3'); } else { p('rockGoby', 'u3'); p('glassPrawn', 'u1'); p('razorClam', 'r3'); }
  } else {
    const pal = palToday(s, pool.filter((c) => (tide === 'night' ? c.need === 'dark' : true)).map((c) => c.id), tide); if (pal && place(CREATURE[pal])) spots[spots.length - 1].pal = palKind(s, pal);
    if (tide === 'night') for (const c of r.shuffle(dark.filter((c) => !used.has(c.id))).slice(0, s.ups.includes('lantern') ? 3 : 2)) place(c);
    // no two mornings alike, and no morning the same thing five times: a touch or a temper already on today's shore counts against a third
    const cap = tide === 'night' ? 1 : s.days > 24 ? 99 : s.days <= 3 ? 3 : 2; let news = 0; // first meetings are rationed, so the second week has some too
    const like = (c: Creature) => (used.has(c.id) ? 0 : want(s, c)) * (asked(s, c.id) ? 2 : 1) * (!s.cre[c.id] && news >= cap ? .02 : 1) * [1, .4, .03, .01][Math.min(3, verbs[c.verb] ?? 0)] * [1, .45, .06][Math.min(2, ways[kindOf(c.id)] ?? 0)] * (+c.zone >= bands - 1 ? 1.5 : 1);
    // Quill's animal every other day at least; and on a very low tide, two for the walk to the old street
    if (s.study && tide === 'day' && (s.cre[s.study.id]?.last ?? -9) < s.day - 1 && pool.some((c) => asked(s, c.id))) place(CREATURE[s.study.id]);
    // what Dr. Quill asked for on her slip
    { const q = slipComes(s, tide); if (q && pool.some((c) => c.id === q[0])) { const at = spots.find((x) => x.c === q[0]); if (at) { if (!at.pal) at.odd = q[1]; } else if (place(CREATURE[q[0]])) spots[spots.length - 1].odd = q[1]; } }
    if (bands >= 7) for (let i = 0; i < 2; i++) { const c = r.weighted(pool.filter((c) => c.zone === '7'), like); if (c) place(c); }
    const owed = tide === 'night' ? 0 : s.days <= 8 ? 2 : s.days <= 24 || pool.filter((c) => !s.cre[c.id]).length > 2 && s.day % 2 === 0 ? 1 : 0; let guard = 0; const fresh = pool.filter((c) => !s.cre[c.id]);
    while (spots.length < owed && guard++ < 40) { const c = r.weighted(fresh, like); if (!c) break; if (place(c)) news++; else used.add(c.id); }
    guard = 0; while (spots.length < goal && guard++ < 160) { const c = r.weighted(pool, like); if (!c) break; if (place(c)) news += s.cre[c.id] ? 0 : 1; else used.add(c.id); }
  }
  const dive: Spot[] = built(s, 'divingBell') && tide === 'day' ? planDive(s, used) : [];
  const sg = sightOn(s, s.day, s.days, bands, spots.filter((q) => !s.cre[q.c]).length, tide === 'night'); const sight = sg ? placeSight(s, sg, spots.map((q) => q.slot), bands) : null;
  for (const q of spots) if (!q.pal && about(s, q.c) && hash(s.seed, s.day, q.c, 'pal') % 100 < 45) q.pal = 'again';
  oddities(s, spots, tide);
  const best = [...spots].sort((a, b) => score(s, b) - score(s, a))[0]; if (best) best.special = true;
  // strandline
  const bundles: Bundle[] = []; const n = tide === 'night' ? 1 : storm ? 4 : s.days === 1 ? 2 : s.days < 4 ? 3 : r.int(2, 3); const part = nextPart(s); const lastPart = s.flags.partDay ?? -9; const fitted = Object.values(s.parts).reduce((q, x) => q + x, 0) + s.got.length; const hush = s.quiet >= 2; // two days with nothing new: the sea owes the player one
  const due = !!part && s.days >= 2 && s.day - lastPart >= 2 && (fitted < partsBy(s.days) || (hush && fitted < partsBy(s.days + 30)) || (storm && r.chance(.35)));
  const newFinds = ALL_FINDS.filter((f) => !s.finds[f] && !s.gave[f]); const ings = ING.filter((i) => s.days >= ING_DAY[i]);
  for (let i = 0; i < n; i++) { const x = -9.5 + ((i + .5) / n) * 17 + r.range(-1, 1); const loot: (Loot | null)[] = []; for (let j = 0; j < 6; j++) { const q = r.next(); loot.push(q < .42 ? { k: 'glass', id: 'glass', n: r.int(2, storm ? 7 : 5) } : q < .64 ? { k: 'ing', id: r.weighted(ings, (g) => 1 / (1 + (s.ing[g] ?? 0)))!, n: 1 } : q < .79 ? { k: 'joke', id: String(r.int(0, 1e6)), n: 1 } : null); } bundles.push({ id: `${tide[0]}b${i}`, x, z: r.range(5.4, 7.6), loot }); }
  const put = (l: Loot, b: number, deep = true) => { bundles[b % n].loot[deep ? r.int(3, 5) : r.int(1, 4)] = l; };
  if (bundles.length) { const have = ALL_FINDS.length - newFinds.length; const fresh = newFinds.length > 0 && (s.days === 1 || have < findsBy(s.days) || (hush && !due && have < findsBy(s.days + 45)) || (storm && r.chance(.4))); if (fresh && (tide === 'day' || r.chance(.4))) put({ k: 'find', id: r.pick(newFinds), n: 1 }, r.int(0, n - 1)); const again = ALL_FINDS.filter((f) => s.finds[f] !== undefined || s.gave[f]); if (again.length && r.chance(built(s, 'handCart') ? .5 : .22)) put({ k: 'find', id: r.pick(again), n: 1 }, r.int(0, n - 1), false); if (due && tide === 'day') put({ k: 'part', id: part!, n: 1 }, r.int(0, n - 1)); if (!bundles.some((b) => b.loot.some((l) => l?.k === 'ing'))) put({ k: 'ing', id: r.weighted(ings, (g) => 1 / (1 + (s.ing[g] ?? 0)))!, n: 1 }, 0, false); }
  { const n = tide === 'day' ? plateDue(s) : 0, b = bundles.length ? bundles[hash(s.seed, s.day, 'plate') % bundles.length] : null; if (n && b) { const i = [5, 4, 3, 2, 1].find((j) => !b.loot[j] || ['joke', 'glass'].includes(b.loot[j]!.k)); if (i) b.loot[i] = { k: 'plate', id: String(n), n: 1 }; } }
  if (tide === 'day' && bundles.length && s.days >= 9 && (s.flags.bottles ?? 0) < 26 && s.day - (s.flags.bottleDay ?? s.day - 9) >= 9 && hash(s.seed, s.day, 'bottle') % 3 === 0) { const b = bundles[hash(s.day, s.seed, 'cork') % bundles.length], i = [4, 5, 3, 2, 1].find((j) => !b.loot[j] || ['joke', 'glass'].includes(b.loot[j]!.k)); if (i) b.loot[i] = { k: 'bottle', id: 'messageBottle', n: 1 }; }
  heaps(s, bundles, tide, new Rng(hash(s.seed, s.day, tide, 'heaps'))); if (tide === 'day') share(s, bundles, ALL_FINDS.length - newFinds.length < findsBy(s.days + 20), new Rng(hash(s.seed, s.day, 'share')));
  const glass = Array.from({ length: tide === 'night' ? 6 : 9 + r.int(0, 5) }, () => ({ x: r.range(-10, 7), z: r.range(2, Math.min(68, [0, 9, 20, 31, 41, 51, 61, 72][Math.min(bands, s.days < OPENS[4] ? 3 : s.days < OPENS[5] ? 4 : 7)] - 1)), c: r.weighted([0, 1, 2, 3, 4], (c) => [6, 5, 3, 1, .4][c])! }));
  // high water
  const fish = CREATURES.filter((c) => c.zone === 'Q' && canAppear(s, c, tide)); const shadows: Shadow[] = []; const fn = 5 + (r.chance(.4) ? 1 : 0); for (let i = 0; i < fn; i++) { const c = i === 0 && s.study && fish.some((c) => asked(s, c.id)) ? CREATURE[s.study.id] : r.weighted(fish, (c) => want(s, c) * (shadows.filter((q) => q.c === c.id).length ? .3 : 1)); if (!c) break; const junk = i === fn - 1 && r.chance(.5) ? ({ k: r.chance(.4) ? 'find' : 'glass', id: r.pick(FINDS.street), n: r.int(5, 12) } as Loot) : undefined; if (junk?.k === 'glass') junk.id = 'glass'; shadows.push({ id: `${tide[0]}f${i}`, c: c.id, mm: measure(s, c.id, r, 0), junk }); }
  { const q = slipComes(s, tide); if (q && fish.some((c) => c.id === q[0]) && shadows.length) { const x = shadows.find((x) => x.c === q[0] && !x.junk) ?? shadows[Math.min(1, shadows.length - 1)]; x.c = q[0]; x.odd = q[1]; x.junk = undefined; x.mm = measure(s, q[0], r, 0); } }
  bigOne(s, shadows, new Rng(hash(s.seed, s.day, tide, 'long')));
  const far = CREATURES.filter((c) => c.zone === 'B' && canAppear(s, c, 'night')); const boat: Shadow[] = []; for (let i = 0; i < 2; i++) { const c = r.weighted(far, (c) => want(s, c) * (OUT_THERE.has(c.id) && !s.ups.includes('slipway') ? .12 : 1) * (boat.some((q) => q.c === c.id) ? 0 : 1)); if (c) boat.push({ id: 'o' + i, c: c.id, mm: sizeOf(c.id, r) }); }
  oddities(s, shadows.filter((q) => !q.junk && !q.big), tide, .3, IN_HAND); oddities(s, boat, tide, .45);
  const market: Plan['market'] = []; if (dateOf(s.day).w === 3) { for (const f of r.shuffle(newFinds.length > 4 ? newFinds : ALL_FINDS).slice(0, 2)) market.push({ k: 'find', id: f, cost: r.int(70, 140), n: 1 }); for (const g of r.shuffle(ING.filter((i) => s.days >= ING_DAY[i] - 14)).slice(0, 3)) market.push({ k: 'ing', id: g, cost: 8 + ING.indexOf(g) * 5, n: 2 }); if (part && s.days > 6 && r.chance(.4)) market.push({ k: 'part', id: part, cost: r.int(110, 190), n: 1 }); market.push({ k: 'bait', id: r.pick(['mussel', 'feather', 'bread']), cost: 6, n: 4 }); }
  return { spots, bundles, glass, shadows, boat, dive, favors: [], special: best?.c ?? '', storm, market, sight };
}
/** The tide does not send four of the same. One is always weed, the rest come in something, and each kind has what it is good for:
 *  what was made or sent comes in crates, what a glaze wants in barrels, glass and numbers in nets. Only the places change: a day holds what it held. */
function heaps(s: Save, l: Bundle[], tide: 'day' | 'night', r: Rng) {
  if (!l.length || s.days < 3) return; const day3 = s.days === 3 && tide === 'day', other = day3 ? (['crate', 'barrel', 'net'] as Heap[]) : r.shuffle(['crate', 'barrel', 'net'] as Heap[]); const kinds: Heap[] = tide === 'night' ? [r.pick(['weed', 'crate', 'barrel', 'net'] as Heap[])] : r.shuffle(['weed' as Heap, ...other, 'weed' as Heap].slice(0, l.length)); l.forEach((b, i) => { b.kind = kinds[i]; });
  const home = (q: Loot | null): Heap | null => !q ? null : q.k === 'part' || (q.k === 'find' && !FINDS.sea.includes(q.id)) ? 'crate' : q.k === 'ing' ? 'barrel' : q.k === 'plate' || q.k === 'bottle' || (q.k === 'glass' && q.n > 2) ? 'net' : null;
  for (const a of l) for (let i = 0; i < 6; i++) { const h = home(a.loot[i]); if (!h || a.kind === h || !r.chance(.85)) continue; const b = l.find((q) => q.kind === h); if (!b) continue; const j = [5, 4, 3, 2, 1, 0].filter((j) => home(b.loot[j]) !== h); if (!j.length) continue; const k = r.pick(j), t = b.loot[k]; b.loot[k] = a.loot[i]; a.loot[i] = t; }
}
/** a kind keeps to its season, unless that animal is never here then */
const timely = (id: string, k: Odd, S: string) => { const q = ODDS[k].seas; return !q || q.includes(S) || ![...CREATURE[id].seasons].some((x) => q.includes(x)); };
/** kinds that can be told from a fish on a line */
const IN_HAND: Odd[] = ['white', 'gold', 'blue', 'half', 'grown', 'rider', 'eggs'];
/** Somebody you know, but not like this. One on nearly every shore once the first week is over, two on many later; what you have not seen comes first. */
export function oddities(s: Save, l: { c: string; odd?: Odd; pal?: PalKind }[], tide: 'day' | 'night', p = 0, only?: Odd[]) {
  if (s.days < 6) return; const r = new Rng(hash(s.seed, s.day, tide, 'odd', p)), S = season(s.day), night = tide === 'night', seen = s.odd ?? {};
  let n = p ? Number(s.days > 14 && r.chance(p)) : night ? Number(r.chance(.65)) + Number(s.ups.includes('lantern')) : s.days < 9 ? Number(r.chance(.5)) : 1 + Number(s.days >= 28 && r.chance(.55)) + Number(s.days >= 90 && r.chance(.2)); const used = new Set<Odd>();
  while (n-- > 0) { const c = l.filter((q) => !q.odd && !q.pal && s.cre[q.c]).flatMap((q) => oddsOf(q.c).filter((k) => !used.has(k) && (!only || only.includes(k)) && timely(q.c, k, S) && (!ODDS[k].night || night)).map((k) => ({ q, k }))); const x = r.weighted(c, ({ q, k }) => ODDS[k].w * (seen[`${q.c}:${k}`] ? .1 : 1) * (s.day - (s.flags['odd:' + k] ?? -99) < 5 ? .2 : 1)); if (!x) return; x.q.odd = x.k; used.add(x.k); }
}
function score(s: Save, x: Spot) { const c = CREATURE[x.c]; return (!s.cre[x.c] ? 4 : bits(s.cre[x.c].notes) < 3 ? 1 : 0) + { c: 0, u: 2, r: 5 }[c.rarity] + x.zone * .1; }

/** the day after this one, as far as it can be known tonight */
export function peek(s: Save): Plan { return makePlan({ ...s, day: s.day + 1, days: s.days + 1, tide: 'day' } as Save, 'day'); }

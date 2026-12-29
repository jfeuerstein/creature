// Everything the game remembers, and the only code that changes it.
import { FAR_LETTER } from '../content/far'; import { gullNight, type Gull } from './gull';
import { BACK } from '../content/replies'; import { BOOK, CREATURE, CREATURES } from '../content/creatures';
import { ALL_FINDS, FINDS, GLAZE_LOOK, GLAZES, ING, MACHINES, PROJECTS, UPGRADES, partsOf, glazeKey, type Ing, type Machine } from '../content/goods';
import { bandsOpen, dayOf, season, sky, strength, type Weather } from './cal';
import { Rng, hash } from './rng';
import { oddsOf, type Odd } from '../content/odd'; import { inSeason, makePlan, planDive, type Plan, type Spot } from './plan'; import { comfort, type Home } from './home'; import { look, mend, putUp, weekly, type Asked, type News, type Study } from './long';

export interface Cre { met: number; clean: number; best: number; first: number; notes: number; last: number; /** its size and the day, last time */ mm?: number; at?: number }
export interface Pot { id: number; r: number[]; h: number; glaze: string; finish: string; name: string; day: number; to?: string; sold?: boolean; shape: string; score: number }
export interface Person { met: number; heart: number; scene: number; sday: number; talk: number; said: string[]; pot?: number }
export interface Page { day: number; pic: string; lines: string[]; stamps: string[]; best?: string; weather: string; bands: number }
export interface Loot { k: 'glass' | 'ing' | 'find' | 'part' | 'joke' | 'bait' | 'plate' | 'bottle'; id: string; n: number }
export interface Today {
  sight?: boolean; sightN?: boolean; /** how rare the day's picture is */ shot?: number; /** what you have touched in the old street */ deep?: string[]; /** rooms stood in, and the one where you left something */ roomsIn?: number[]; leftIn?: number; plan: Plan; plan2?: Plan; done: string[]; clean: number; news: string[]; bundles: string[]; picked: number[]; fished: string[]; boat: number; casts: number; threw: number; favors: Record<string, 'asked' | 'ready' | 'done'>; talked: string[]; scenes: string[]; stamps: string[]; signed: boolean; night: boolean; door?: boolean; market: string[]; sat?: boolean; creelDone?: boolean; gift?: boolean; met: string[]; glassN: number; dives?: number; lit?: number[]; been: string[]; best?: string; fedTank?: boolean; room?: boolean; turn?: number; spoke?: string[]; /** scenes played out today, for the diary */ told?: string[]; /** what lunch is good for, until tomorrow */ ate?: Does; guest?: boolean;
}
import type { Does } from './usual'; import { pace } from './usual';
import type { Lodging, Leaf, Pane, Slip } from './late';
export interface Save {
  /** the second half of the year: Quill's slip and her Appendix, tenants on the old street, panes in the window */ slip: Slip | null; leaves: Leaf[]; homes: Record<number, Lodging>; panes: Record<number, Pane>; /** big jobs: how many parts have been paid for */ paid: Record<string, number>; /** windows lit across the bay, and the day each lamp went over */ far: Record<number, number>; /** Miss Tew: the page she has now, since when, and the title of each one she has done */ tew: { ask: number | null; on: number; got: Record<number, number> }; /** the gull on the tide line */ gull?: Gull;
  v: number; seed: number; born: number; day: number; days: number; clock: number; tide: 'day' | 'night'; glass: number; earned: number;
  cre: Record<string, Cre>; finds: Record<string, number>; gave: Record<string, string>; ing: Record<string, number>; bait: Record<string, number>; glazes: Record<string, number>; pots: Pot[]; potN: number; shelf: (string | null)[];
  parts: Record<string, number>; got: string[]; kiln: Pot[]; opened: Pot[]; ups: string[]; pend: string[]; projects: string[]; tanks: ({ id: string; since: number; mm: number; odd?: Odd } | null)[]; creel: { bait: string; slot: string; day: number } | null; haul: { id: string; mm: number }[] | null;
  ppl: Record<string, Person>; mail: string[]; read: string[]; /** letters answered: which of the three things was put, on which day, and whether word has come back */ wrote: Record<string, { c: number; d: number; b?: 1 }>; doors: number; doorDay: number; kept: Record<string, 'up' | 'sea'>; flags: Record<string, number>; log: Page[]; today: Today; away: number; quiet: number; visitors: { n: number; glass: number; fav: string } | null; bucket: { id: string; mm: number; odd?: Odd }[]; odd: Record<string, number>; sea: Record<string, number>;
  /** what has been worth telling lately, for the newspaper */ recent: { d: number; k: string }[];
  /** animals known by name */ pals: Record<string, import('./pals').Pal>;
  works: string[]; pads: Record<string, string>; paint: Record<string, number>; stands: (number | null)[]; page: { week: number; offer: string[] } | null; study: Study | null; plates: Record<string, number>; orders: Asked[]; sent: Record<string, number>; reply: number[]; marks: Record<string, number>; rooms: Record<number, number>; sights: Record<string, { day: number; last: number; n: number }>; occ: Record<string, number>; wear: string[]; on: import('../content/face').Look; hung: string[]; rail: { day: number; ids: string[] } | null; home: Home; jokes: number[]; set: { music: number; sfx: number; slow: boolean; text: number; left: boolean; look: number };
}

export const NEIGHBORS = ['pell', 'wick', 'ines', 'sepple', 'bram', 'otto', 'june', 'hobb', 'quill', 'smalls'];
/** Day in the log on which each neighbor first appears. */
export const ARRIVE: Record<string, number> = { pell: 1, wick: 1, bram: 1, ines: 2, hobb: 4, smalls: 6, quill: 8, otto: 13, sepple: 18, june: 25, marguerite: 2 };
export const GIANT = new Set(['harborPorpoise', 'baskingShark', 'congerEel', 'anglerfish', 'thornbackRay', 'seaBass', 'garfish']);

export function newSave(now: Date, seed = hash(now.getTime(), Math.random())): Save {
  const day = dayOf(now); const s: Save = {
    v: 1, seed, born: day, day, days: 1, clock: 0, tide: 'day', glass: 0, earned: 0, cre: {}, finds: {}, gave: {}, ing: { ash: 1, copper: 1, shell: 1 }, bait: { worm: 99 }, glazes: {}, pots: [], potN: 0, shelf: Array(12).fill(null), parts: {}, got: [], kiln: [], opened: [], ups: [], pend: [], projects: [], tanks: Array(4).fill(null), creel: null, haul: null,
    ppl: {}, mail: [], read: [], wrote: {}, doors: 0, doorDay: -99, kept: {}, flags: {}, log: [], today: null as any, away: 0, quiet: 0, visitors: null, bucket: [], set: { music: .7, sfx: .8, slow: false, text: 1, left: false, look: 1 },
  } as any as Save; mend(s);
  s.today = blank(s); return s;
}
function blank(s: Save): Today { return { plan: makePlan(s, 'day'), done: [], clean: 0, news: [], bundles: [], picked: [], fished: [], boat: 0, casts: 0, threw: 0, favors: {}, talked: [], scenes: [], stamps: [], signed: false, night: false, market: [], met: [], glassN: 0, been: [] }; }
/** how far the water goes out, today or some days on. The moon decides, but the first week is arranged: each new stretch of shore is certain to be dry on the day it opens. */
export const OPENS: Record<number, number> = { 4: 4, 5: 8 };
export function bandsOn(s: Save, ahead = 0) { const n = s.days + ahead, b = bandsOpen(s.day + ahead); if (n < OPENS[4]) return 3; if (n < OPENS[5]) return n < OPENS[4] + 2 ? 4 : Math.min(4, Math.max(3, b)); return n < OPENS[5] + 2 ? Math.max(5, b) : Math.max(3, b); }
export function bandsToday(s: Save) { return s.tide === 'night' ? Math.max(2, bandsOn(s) - 1) : bandsOn(s); }
export const wx = (s: Save): Weather => (s.days === 1 ? 'clear' : sky(s, s.day));
export const wxTomorrow = (s: Save): Weather => sky(s, s.day + 1);

// ------------------------------------------------------------ a new day
export interface Morning { fresh: boolean; away: number; pots: Pot[]; haul: { id: string; mm: number }[]; visitors: Save['visitors']; habit: string[]; built: string[]; letters: string[]; week?: News }
/** Bring the save to the real date. Returns what waited for the player, or null if it is the same day. */
export function wake(s: Save, now: Date, letters: { id: string; needs: string[] }[] = []): Morning | null {
  const d = dayOf(now); if (d <= s.day) return null; mend(s);
  const gap = d - s.day; const r = new Rng(hash(s.seed, 'wake', d)); const m: Morning = { fresh: true, away: gap - 1, pots: [], haul: [], visitors: null, habit: [], built: [], letters: [] };
  s.recent = [...s.recent, ...s.today.news.map((k) => ({ d: s.day, k }))].filter((q) => q.d > d - 9).slice(-80); s.quiet = s.today.news.length ? 0 : s.quiet + 1; s.away = gap - 1; s.day = d; s.days += 1; s.clock = 0; s.tide = 'day';
  // kiln
  if (s.kiln.length) { m.pots = s.kiln.map((p) => finish(p, r)); s.opened.push(...m.pots); s.kiln = []; }
  // animals that stayed the night show a habit
  for (const t of s.tanks) if (t && t.since < d) { const c = s.cre[t.id]; if (c && !(c.notes & 2)) { c.notes |= 2; m.habit.push(t.id); } }
  if (s.creel) { const zone = s.creel.slot; const cs = CREATURES.filter((c) => (zone === 'jetty' ? c.zone === 'Q' : c.zone <= '3' && c.zone >= '1') && inSeason(c, d) && !GIANT.has(c.id) && !c.need); const n = 1 + (r.chance(.55) ? 1 : 0) + (r.chance(.2) ? 1 : 0); for (let i = 0; i < n; i++) { const c = r.weighted(cs, (c) => (c.rarity === 'c' ? 1 : c.rarity === 'u' ? .5 : .12) * (s.cre[c.id] ? .6 : 1.5) * (c.bait.includes(s.creel!.bait) ? 3 : 1)); if (c && !m.haul.some((h) => h.id === c.id)) m.haul.push({ id: c.id, mm: sizeOf(c.id, r) }); } s.haul = m.haul; s.creel = null; }
  const v = museum(s, r); if (v) { m.visitors = v; s.visitors = v; }
  m.built = s.pend; for (const b of s.pend) if (b.startsWith('up:')) { const u = b.slice(3); s.ups.push(u); if (u === 'tankroom' || u === 'lantern') s.tanks.push(null, null, null, null); if (u === 'loft') s.shelf.push(...Array(12).fill(null)); } else if (b.startsWith('wk:')) putUp(s, b.slice(3)); else if (b.startsWith('pr:')) s.projects.push(b.slice(3));
  gullNight(s); s.pend = []; if (s.home.sent.length) { s.home.wait.push(...s.home.sent); s.home.sent = []; }
  let nl = s.days === 2 ? 1 : r.chance(.72) ? (r.chance(.25) ? 2 : 1) : 0; const pool = letters.filter((l) => !s.mail.includes(l.id) && !s.read.includes(l.id) && l.needs.every((n) => meets(s, n))); { const i = pool.findIndex((l) => l.id === FAR_LETTER); if (i >= 0) { pool.unshift(...pool.splice(i, 1)); nl ||= 1; } }
  for (let i = 0; i < nl && pool.length; i++) { const l = pool.splice(i === 0 ? 0 : r.int(0, Math.min(5, pool.length - 1)), 1)[0]; s.mail.push(l.id); m.letters.push(l.id); }
  m.week = weekly(s, gap); for (const [id, w] of Object.entries(s.wrote)) if (!w.b && BACK[id] && d - w.d >= 2 + (hash(s.seed, id) % 2)) { w.b = 1; s.mail.push('back:' + id); break; } for (const i of m.week.reply) s.mail.push('reply:' + i); if (m.week.order !== null) s.mail.push('order:' + m.week.order); s.today = blank(s); return m;
}
/** The tide goes out twice on big tides, for everybody after three weeks, and every day once the harbor clock runs. */
export const nightOpen = (s: Save) => s.days >= 3 && (s.days >= 20 || built(s, 'harborClock') || strength(s.day) > .38);
/** The second low water of the same day: darker, shorter, with the animals that hide from the sun. */
export function nightTide(s: Save) { if (s.today.night) return false; s.tide = 'night'; s.clock = 0; s.today.night = true; s.today.plan2 = makePlan(s, 'night'); return true; }
export const planNow = (s: Save) => (s.tide === 'night' && s.today.plan2 ? s.today.plan2 : s.today.plan);

// ------------------------------------------------------------ meeting animals
export function sizeOf(id: string, r: Rng, boost = 0) { const c = CREATURE[id]; const t = Math.min(1, Math.max(0, .42 + r.gauss() * .19 + boost)); const mm = c.min + (c.max - c.min) * t; return mm < 20 ? Math.round(mm * 10) / 10 : Math.round(mm); }
export interface Met { part: 'small' | 'large' | 'calm' | null; first: boolean; note: 0 | 1 | 2 | 4; record: boolean; notes: number; stars: number; glass: number; prev: number; near: number; was?: { mm: number; at: number } }
/** Log a meeting. calm: 0 to 1, how undisturbed it was. stay: how far the player kept watching (1 to 3). */
export function meet(s: Save, id: string, mm: number, calm: number, stay = 1): Met {
  const c = (s.cre[id] ??= { met: 0, clean: 0, best: 0, first: s.day, notes: 0, last: -1 }); const first = c.met === 0; const prev = c.best, was = { mm: c.mm ?? 0, at: c.at ?? c.last }; c.mm = mm; c.at = s.day; const record = !first && mm > c.best;
  c.met++; if (calm > .999) { c.clean++; s.today.clean++; } c.best = Math.max(c.best, mm); if (record) s.recent?.push({ d: s.day, k: `record:${id}:${mm}` }); const part = look(s, id, mm, calm); let note: Met['note'] = 0;
  if (!(c.notes & 1)) note = 1; else if (c.last < s.day || stay >= 3) { if (!(c.notes & 2) && stay >= 2) note = 2; else if (!(c.notes & 4) && c.notes & 2 && stay >= 3 && trust(c)) note = 4; }
  const near = !note && !first && stay >= 3 && c.notes & 2 && !(c.notes & 4) ? Math.max(1, TRUST - c.met) : 0;
  if (note) { c.notes |= note; c.last = s.day; s.today.news.push(`${id}:${note}`); }
  const rare = { c: 0, u: 2, r: 5 }[CREATURE[id].rarity]; const glass = (first ? 6 : 2) + rare + (record ? 3 : 0) + (note === 4 ? 6 : 0); earn(s, glass); s.today.met.push(id);
  return { part, first, note, record, notes: c.notes, stars: Math.min(3, Math.floor(c.clean / 2) + (c.notes === 7 ? 1 : 0)), glass, prev, near, was };
}
/** Seen like this for the first time? Remembered apart from the notes: a year of these is never owed, only met. */
export function meetOdd(s: Save, id: string, k: Odd): { first: boolean; glass: number; n: number; of: number; all: number } {
  const key = `${id}:${k}`, first = !s.odd[key]; if (first) { s.odd[key] = s.day || 1; s.today.news.push('odd:' + key); } s.flags['odd:' + k] = s.day; const glass = (first ? 8 : 3) + (k === 'holding' ? 10 : 0) + (first && (k === 'white' || k === 'half') ? 12 : 0); earn(s, glass); const l = oddsOf(id); return { first, glass, n: l.filter((q) => s.odd[`${id}:${q}`]).length, of: l.length, all: Object.keys(s.odd).length };
}
/** An animal shows its secret only to somebody it has met often enough, and calmly at least once. */
export const TRUST = 4; export const trust = (c: Cre) => c.met >= TRUST && c.clean >= 1;
export const isNew = (s: Save, id: string) => !s.cre[id];
export const bits = (n: number) => (n & 1) + ((n >> 1) & 1) + ((n >> 2) & 1);
export function earn(s: Save, n: number) { n = Math.round(n); s.glass = Math.round(s.glass) + n; s.earned += Math.max(0, n); }
export function spend(s: Save, n: number) { if (s.glass < n) return false; s.glass -= n; return true; }
export function stamp(s: Save, k: string) { if (!s.today.stamps.includes(k)) { s.today.stamps.push(k); return true; } return false; }
export const STAMPS = ['shore', 'strand', 'water', 'favor', 'clay'];

// ------------------------------------------------------------ loot
export function take(s: Save, l: Loot) {
  if (l.k === 'glass') earn(s, l.n); else if (l.k === 'ing') s.ing[l.id] = (s.ing[l.id] ?? 0) + l.n; else if (l.k === 'bait') s.bait[l.id] = (s.bait[l.id] ?? 0) + l.n;
  else if (l.k === 'find') { if (!s.finds[l.id] && !s.gave[l.id]) s.today.news.push('find:' + l.id); s.finds[l.id] = (s.finds[l.id] ?? 0) + 1; }
  else if (l.k === 'plate') { s.flags['plate:' + l.id] = s.day || 1; s.today.news.push('number:' + l.id); }
  else if (l.k === 'part') { if (!s.got.includes(l.id)) { s.got.push(l.id); s.today.news.push('part:' + l.id); } }
}
export function currentMachine(s: Save): Machine | null { return MACHINES.find((m) => (s.parts[m] ?? 0) < 5 && (m !== 'tideBell' || s.doors >= 24)) ?? null; }
/** The next part to be washed up, or null if one is already waiting to be fitted. */
export function nextPart(s: Save): string | null { const m = currentMachine(s); if (!m) return null; const n = s.parts[m] ?? 0; const held = s.got.filter((g) => g.startsWith(m + ':')).length; return n + held < 5 ? `${m}:${n + held + 1}` : null; }
export function fitPart(s: Save): { m: Machine; n: number; done: boolean } | null { const m = currentMachine(s); if (!m) return null; const id = `${m}:${(s.parts[m] ?? 0) + 1}`; const i = s.got.indexOf(id); if (i < 0) return null; s.got.splice(i, 1); s.parts[m] = (s.parts[m] ?? 0) + 1; const done = s.parts[m] === 5; if (done) { s.flags['m:' + m] = s.day; if (m === 'divingBell' && !s.today.plan.dive?.length) s.today.plan.dive = planDive(s); } return { m, n: s.parts[m], done }; }
export const built = (s: Save, m: Machine) => (s.parts[m] ?? 0) >= 5;

// ------------------------------------------------------------ pots
export const POT_N = 14;
export function shapeOf(r: number[], h: number) {
  const max = Math.max(...r), rim = r[r.length - 1], up = r.slice(Math.floor(r.length * .5)); const neck = Math.min(...up), ratio = h / (max * 2);
  if (ratio < .42) return 'dish'; if (ratio < .82 && rim > max * .82) return 'bowl'; if (neck < max * .5 && rim < max * .72) return 'bottle'; if (ratio > 1.25) return 'vase'; if (neck < max * .84 && rim <= max * .97) return 'jar'; return 'cup';
}
export function potScore(r: number[], h: number) { let turn = 0, wob = 0, last = 0; for (let i = 1; i < r.length; i++) { const d = r[i] - r[i - 1]; if (Math.sign(d) !== Math.sign(last) && Math.abs(d) > .012 && last) turn++; if (i > 1) wob += Math.abs(d - (r[i - 1] - r[i - 2])); if (Math.abs(d) > .012) last = d; } const span = Math.max(...r) - Math.min(...r); return Math.round(Math.min(10, 3 + span * 7 + Math.min(3, turn) * 1.1 + Math.abs(h - .9) * 1.2 - Math.max(0, wob - 1.1) * 3)); }
export function firePot(s: Save, r: number[], h: number, a: Ing, b: Ing, name: string): Pot { const p: Pot = { id: ++s.potN, r: r.map((x) => Math.round(x * 1000) / 1000), h: Math.round(h * 1000) / 1000, glaze: glazeKey(a, b), finish: 'raw', name, day: s.day, shape: shapeOf(r, h), score: potScore(r, h) }; s.ing[a]--; s.ing[b]--; s.kiln.push(p); s.today.threw++; stamp(s, 'clay'); return p; }
export const kilnRoom = (s: Save) => (s.ups.includes('kiln2') ? 2 : 1) - s.kiln.length;
const FIN = ['plain', 'plain', 'plain', 'ash', 'run', 'crackle', 'halo', 'gold'];
function finish(p: Pot, r: Rng): Pot { const x = r.next(); const f = x < .45 ? 'plain' : x < .62 ? 'run' : x < .76 ? 'ash' : x < .88 ? 'crackle' : x < .965 ? 'halo' : 'gold'; return { ...p, finish: f }; }
export const FINISH_NAME: Record<string, string> = { raw: 'Unfired', plain: 'Even', run: 'Long run', ash: 'Ash kissed', crackle: 'Fine crackle', halo: 'Flame halo', gold: 'Gold seam' };
/** Put an opened pot on the shelf. Returns true when its glaze is new. */
export function keepPot(s: Save, p: Pot) { const i = s.opened.findIndex((x) => x.id === p.id); if (i >= 0) s.opened.splice(i, 1); s.pots.push(p); const fresh = !s.glazes[p.glaze]; if (fresh) { s.glazes[p.glaze] = s.day; s.today.news.push('glaze:' + p.glaze); } const k = p.glaze + ':' + p.shape; if (!s.marks[k]) { s.marks[k] = s.day; if (!fresh) s.today.news.push('mark:' + k); } return fresh; }
export const potPrice = (p: Pot) => Math.round((9 + p.score * 1.6) * ({ gold: 3, halo: 1.6, crackle: 1.3 }[p.finish] ?? 1));
export const homePots = (s: Save) => s.pots.filter((p) => !p.to && !p.sold);
export function givePot(s: Save, p: Pot, who: string) { p.to = who; const q = person(s, who); q.pot = p.id; q.heart += 2 + (p.finish === 'gold' ? 2 : 0); unshelf(s, 'pot:' + p.id); }
export function sellPot(s: Save, p: Pot) { p.sold = true; unshelf(s, 'pot:' + p.id); const n = potPrice(p); earn(s, n); return n; }
export function unshelf(s: Save, k: string) { const i = s.shelf.indexOf(k); if (i >= 0) s.shelf[i] = null; }

// ------------------------------------------------------------ house and museum
export const giantsOut = GIANT;
const PAIRS: [string, string, string][] = [['peaCrab', 'commonStarfish', 'The crab holds its breath until the star has passed.'], ['cushionStar', 'commonStarfish', 'They have piled up. Nobody is in charge.'], ['shoreCrab', 'velvetSwimmingCrab', 'A long argument about one stone.'], ['glassPrawn', 'rockGoby', 'The prawn is cleaning the goby. The goby has closed its eyes.'], ['seahorse', 'wormPipefish', 'They bow, every morning, on the same blade of weed.'], ['sandGoby', 'brownShrimp', 'Both think the other cannot see them.'], ['lumpsucker', 'seaLemon', 'Two round things, side by side, refusing to leave.'], ['brittleStar', 'porcelainCrab', 'All arms, all sharing the same draft of water.'], ['commonSunstar', 'commonStarfish', 'The smaller star has moved to the far wall.'], ['compassJellyfish', 'whiting', 'The young fish shelter under the bell.'], ['curledOctopus', 'edibleCrab', 'The crab has been given a wide berth. So has the octopus.'], ['dogWhelk', 'acornBarnacle', 'One of them is having lunch, slowly.'], ['cowrie', 'starSeaSquirt', 'A pink bean on a painted meadow.'], ['seaStickleback', 'sandSmelt', 'He is guarding a nest against nobody at all.']];
export function pairNow(s: Save) { const h = s.tanks.map((t) => t?.id); return PAIRS.filter(([a, b]) => h.includes(a) && h.includes(b)); }
export function appeal(s: Save) { let a = 0; for (const t of s.tanks) if (t) a += { c: 3, u: 5, r: 9 }[CREATURE[t.id].rarity] + bits(s.cre[t.id]?.notes ?? 0) - Math.min(3, Math.floor((s.day - t.since) / 9)); a += pairNow(s).length * 6; for (const k of s.shelf) if (k?.startsWith('pot:')) a += 1 + (s.pots.find((p) => p.id === +k.slice(4))?.score ?? 0) * .22; else if (k) a += 1.5; if (s.ups.includes('terrace')) a += 8; if (s.projects.includes('bunting')) a += 3; if (s.projects.includes('boxes')) a += 2; a += comfort(s); return Math.max(0, a); }
function museum(s: Save, r: Rng) { const a = appeal(s); const guests = s.tanks.filter(Boolean) as { id: string }[]; if (!guests.length) return null; const n = Math.max(1, Math.round(a * .45 * r.range(.8, 1.25))); const g = Math.round(Math.pow(a, .82) * .95 * r.range(.85, 1.2)) + (s.visitors?.glass ?? 0); return { n, glass: g, fav: r.pick(guests).id }; }
export function settle(s: Save, id: string, mm: number, odd?: Odd) { if (GIANT.has(id) || s.tanks.some((t) => t?.id === id)) return false; const i = s.tanks.indexOf(null); if (i < 0) return false; s.tanks[i] = { id, since: s.day, mm, ...(odd ? { odd } : {}) }; return true; }
export function release(s: Save, i: number) { s.tanks[i] = null; }
interface Job { id: string; glass: number; days: number }
export const jobKey = (id: string) => (UPGRADES.some((x) => x.id === id) ? 'up:' : 'pr:') + id;
/** the glass still owed on a job, and what the next part of it takes */
export const owed = (s: Save, x: Job) => x.glass - Math.round((x.glass * (s.paid[x.id] ?? 0)) / partsOf(x.glass));
export const nextGlass = (s: Save, x: Job) => { const n = partsOf(x.glass), k = s.paid[x.id] ?? 0; return Math.round((x.glass * (k + 1)) / n) - Math.round((x.glass * k) / n); };
export const canBuy = (s: Save, x: Job, all = false) => s.days >= x.days && s.glass >= (all ? owed(s, x) : nextGlass(s, x));
/** put glass into a job: the next part of it, or all that is left. Hobb has it up by the morning */
export function payJob(s: Save, id: string, all = false) {
  const x = [...UPGRADES, ...PROJECTS].find((u) => u.id === id)!, k = jobKey(id); if (!canBuy(s, x, all) || s.ups.includes(id) || s.projects.includes(id) || s.pend.includes(k)) return false; const n = partsOf(x.glass);
  s.glass -= all ? owed(s, x) : nextGlass(s, x); s.paid[id] = all ? n : (s.paid[id] ?? 0) + 1; if (s.paid[id] >= n) { delete s.paid[id]; s.pend = s.pend.filter((p) => p !== 'pt:' + id); s.pend.push(k); if (n > 1) s.flags.sheet = s.day; } else if (!s.pend.includes('pt:' + id)) s.pend.push('pt:' + id); return true;
}
/** what is standing on Hobb's site: the job, and how much of it is up (1 to 3, 4 under its sheet) */
export function site(s: Save): { id: string; at: number } | null {
  const all = [...UPGRADES, ...PROJECTS], done = s.pend.find((p) => /^(up|pr):/.test(p) && partsOf(all.find((x) => x.id === p.slice(3))!.glass) > 1); if (done) return { id: done.slice(3), at: 4 };
  const l = Object.entries(s.paid).map(([id, n]) => { const x = all.find((u) => u.id === id)!; return { id, at: Math.min(3, Math.round(((n - (s.pend.includes('pt:' + id) ? 1 : 0)) / partsOf(x.glass)) * 4)), of: n / partsOf(x.glass) }; }).sort((a, b) => b.of - a.of)[0]; return l ? { id: l.id, at: Math.max(0, l.at) } : null;
}

// ------------------------------------------------------------ people
export function person(s: Save, who: string): Person { return (s.ppl[who] ??= { met: s.day, heart: 0, scene: 0, sday: -99, talk: -99, said: [] }); }
export const here = (s: Save, who: string) => s.days >= (ARRIVE[who] ?? 1) && (who !== 'marguerite' || new Date(Date.UTC(2026, 0, 1) + s.day * 86400000).getUTCDay() === 3);
export function meets(s: Save, need: string): boolean {
  const [k, ...a] = need.split(/\s+/); const v = a.join(' ');
  if (k === 'needs') { if (v === 'pot') return homePots(s).length > 0; const [t, id] = v.split(':'); return t === 'creature' ? !!s.cre[id] : t === 'find' ? !!s.finds[id] || !!s.gave[id] : true; }
  if (k === 'door') return s.doors >= +v; if (k === 'low') return s.clock < .55; if (k === 'high') return s.clock >= .6; if (k === 'season') return season(s.day) === ({ spring: 'P', summer: 'S', autumn: 'A', fall: 'A', winter: 'W' } as any)[v];
  if (k === 'machine') return s.parts[MACHINES[+v - 1]] >= 5; if (k === 'after') { const [w, n] = v.split(' '); return (s.ppl[w]?.scene ?? 0) >= +n; } if (k === 'day') return s.days >= +v; if (k === 'weekday') return new Date(Date.UTC(2026, 0, 1) + s.day * 86400000).getUTCDay() === ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'].indexOf(v); if (k === 'flag') return !!s.flags[v]; return true;
}
/** Days between scenes: quick to make friends, then slower. */
const GAP = [0, 0, 1, 3, 7, 12, 17, 22, 27, 31, 35, 39, 42]; const HEART = [0, 0, 1, 3, 6, 10, 14, 19, 24, 30, 36, 42, 48];
export function sceneFor<X extends { id: string; who: string; n: number; needs: string[] }>(s: Save, who: string, all: X[]): X | null {
  if (s.today.scenes.length >= 3 || s.today.scenes.some((x) => x.startsWith(who + '.'))) return null; const p = s.ppl[who]; const n = (p?.scene ?? 0) + 1; const sc = all.find((x) => x.who === who && x.n === n); if (!sc) return null;
  if (n > 1) { if (s.day - (p?.sday ?? -99) < (GAP[n] ?? 24) || (p?.heart ?? 0) < (HEART[n] ?? 48)) return null; } const late = s.day - (p?.sday ?? -99) > (GAP[n] ?? 24) + 9; return sc.needs.every((x) => meets(s, x) || (late && x.startsWith('weekday'))) ? sc : null; // somebody who never plays on a Monday still gets there
}
export function sawScene(s: Save, who: string, id: string, n: number) { const p = person(s, who); p.scene = Math.max(p.scene, n); p.sday = s.day; p.heart += 1; s.today.scenes.push(id); if (n > 2) s.today.news.push('scene:' + id); }
export function talk(s: Save, who: string) { const p = person(s, who); const first = p.talk !== s.day; if (first) { p.heart += s.today.ate === 'glad' ? 3 : 1; p.talk = s.day; } if (!s.today.talked.includes(who)) s.today.talked.push(who); return first; }

// ------------------------------------------------------------ doorways
export function doorToday(s: Save) { return s.doors < 24 && !s.today.door && s.tide === 'day' && s.days >= 5 && ((bandsToday(s) >= 7 && s.day - s.doorDay >= 9) || (built(s, 'divingBell') && s.day - s.doorDay >= 14)); }
/** each doorway sends its number up the beach a week or so before it can be reached */
export const plateDue = (s: Save) => { const n = s.doors + 1; return n <= 24 && s.days >= 7 && s.day - s.doorDay >= 4 && !s.flags['plate:' + n] ? n : 0; };
export const doorIn = (s: Save) => { for (let i = 0; i <= 40; i++) if (bandsOn(s, i) >= 7 && s.day + i - s.doorDay >= 9 && (i || !s.today.door)) return i; return -1; };
export function openDoor(s: Save) { s.doors++; s.flags['plate:' + s.doors] ??= s.day || 1; s.doorDay = s.day; s.today.door = true; s.today.news.push('door:' + s.doors); return s.doors; }

// ------------------------------------------------------------ the count of 365
export function tally(s: Save) { const notes = BOOK.reduce((a, c) => a + bits(s.cre[c.id]?.notes ?? 0), 0); const parts = MACHINES.reduce((a, m) => a + (s.parts[m] ?? 0), 0); const finds = ALL_FINDS.filter((f) => s.finds[f] || s.gave[f]).length; const gl = GLAZES.filter((g) => s.glazes[g]).length; return { notes, parts, finds, glazes: gl, doors: s.doors, page: s.flags.page ? 1 : 0, total: notes + parts + finds + gl + s.doors + (s.flags.page ? 1 : 0) }; }
export const metCount = (s: Save) => BOOK.filter((c) => s.cre[c.id]).length;

// ------------------------------------------------------------ time within a visit
export const LOW_END = .5, HIGH = .66;
const LOW_SEC = 9 * 60, TURN_SEC = 100, HIGH_SEC = 5 * 60;
/** Move the visit along by real seconds. Low water, the turn, then high water that stays until the player leaves. */
export function tick(s: Save, dt: number, rate = 1) { const c = s.clock; if (c < LOW_END) s.clock = Math.min(LOW_END, c + (dt * rate * pace(s) * LOW_END) / LOW_SEC); else if (c < HIGH) s.clock = Math.min(HIGH, c + (dt * (HIGH - LOW_END)) / TURN_SEC); else s.clock = Math.min(1, c + (dt * (1 - HIGH)) / HIGH_SEC); }
/** 0 at low water, 1 at high water */
export function level(clock: number) { const t = Math.min(1, Math.max(0, (clock - LOW_END) / (HIGH - LOW_END))); return t * t * (3 - 2 * t); }
/** Light of the visit: 0 late morning, .5 golden hour, .66 dusk, 1 night. */
export function light(s: Save) { return s.tide === 'night' ? 1 : s.clock < LOW_END ? s.clock * .9 : s.clock < HIGH ? .45 + ((s.clock - LOW_END) / (HIGH - LOW_END)) * .25 : .7 + ((s.clock - HIGH) / (1 - HIGH)) * .3; }
export { FINDS, GLAZE_LOOK, ING };

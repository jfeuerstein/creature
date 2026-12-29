// What keeps a year going once the first shore is known: Hobb's order book, Dr. Quill's question of the week, postcards that want pots,
// ordinary days on the old street, and the twelve dates the village keeps. All of it waits for the player, and none of it runs out of time.
import { FIRST_WEAR } from '../content/wear'; import { BOOK, CREATURE, CREATURES } from '../content/creatures'; import { ALL_FINDS, FINDS, GLAZES, ING, glazeKey, type Ing } from '../content/goods'; import { ORDERS } from '../content/more'; import { PADS, PAINTS, PAINT_GLASS, STAND_GLASS, WORK_GLASS } from '../content/works';
import { dateOf } from './cal'; import { Rng, hash } from './rng'; import { blankHome } from './home'; import { GIANT, bandsToday, doorToday, earn, here, homePots, person, potPrice, unshelf, type Loot, type Pot, type Save } from './state'; import { canAppear, inSeason, zoneOpen } from './plan'; import { roomCall } from './late';

export interface Study { id: string; day: number; small: number; large: number; calm: number }
export interface Asked { i: number; glaze: string; day: number }
/** weeks turn on a Monday */
export const week = (day: number) => Math.floor((day + 3) / 7); export const monday = (day: number) => dateOf(day).w === 1;

// ------------------------------------------------------------ Hobb's order book
export const BOOK_DAY = 16; export const ALL_WORKS = [...PADS.flatMap((p) => p.at), ...STAND_GLASS.map((_, i) => 'stand:' + i), ...Object.keys(PAINTS).flatMap((b) => PAINT_GLASS.map((_, i) => `paint:${b}:${i}`))];
export function workGlass(id: string) { const [k, , n] = id.split(':'); return k === 'stand' ? STAND_GLASS[+id.slice(6)] : k === 'paint' ? PAINT_GLASS[+n] : WORK_GLASS[id]; }
export const ownsWork = (s: Save, id: string) => s.works.includes(id) || s.pend.includes('wk:' + id);
export const padOf = (id: string) => PADS.find((p) => p.at.includes(id));
/** Monday's page: one thing for a spot, one roof, one of either. Never two for the same spot. What is not bought comes round again. */
export function newPage(s: Save) {
  const r = new Rng(hash(s.seed, 'book', week(s.day))); const purse = 170 + Math.max(0, s.days - BOOK_DAY) * 3.2; const last = s.page?.offer ?? []; const stand = STAND_GLASS.findIndex((_, i) => !ownsWork(s, 'stand:' + i)); const out: string[] = [];
  const ok = (id: string) => !ownsWork(s, id) && !out.includes(id) && (!id.startsWith('stand') || id === 'stand:' + stand) && (!id.startsWith('paint') || !out.some((o) => o.startsWith('paint'))) && !out.some((o) => padOf(o) && padOf(o) === padOf(id));
  const like = (id: string) => (last.includes(id) ? .1 : 1) * (workGlass(id) <= purse ? 1 : .08) * (padOf(id) ? 1.3 : 1) * (id.startsWith('stand') ? 5 : 1) * (padOf(id) && !padOf(id)!.at.some((x) => s.works.includes(x)) ? 2.2 : 1);
  for (const f of [(x: string) => !!padOf(x), (x: string) => x.startsWith('paint') || x.startsWith('stand'), () => true]) { const l = ALL_WORKS.filter((x) => ok(x) && f(x)); const p = r.weighted(l.length ? l : ALL_WORKS.filter(ok), like); if (p) out.push(p); }
  s.page = { week: week(s.day), offer: out };
}
export function buyWork(s: Save, id: string) { const n = workGlass(id); if (ownsWork(s, id) || s.glass < n) return false; s.glass -= n; s.pend.push('wk:' + id); return true; }
/** Hobb has finished: it stands on its spot at once */
export function putUp(s: Save, id: string) { if (!s.works.includes(id)) s.works.push(id); const p = padOf(id); if (p) s.pads[p.id] = id; else if (id.startsWith('paint')) { const [, b, n] = id.split(':'); s.paint[b] = +n; } }

// ------------------------------------------------------------ Dr. Quill's question of the week
export const STUDY_DAY = 10; export const midOf = (id: string) => CREATURE[id].min + (CREATURE[id].max - CREATURE[id].min) * .42;
export const studied = (q: Study) => Number(q.small > 0) + Number(q.large > 0) + Number(q.calm > 0);
function newStudy(s: Save) {
  const r = new Rng(hash(s.seed, 'quill', week(s.day))); const l = BOOK.filter((c) => s.cre[c.id] && !s.plates[c.id] && c.zone !== 'B' && !c.need && !GIANT.has(c.id) && zoneOpen(s, c.zone) && inSeason(c, s.day + 9) && canAppear(s, c, 'day'));
  const c = r.weighted(l, (c) => (c.zone === '7' || c.zone === '6' ? .5 : 1) * (s.study?.id === c.id ? .1 : 1)); s.study = c ? { id: c.id, day: s.day, small: 0, large: 0, calm: 0 } : null;
}
/** called for every meeting: does it answer part of her question? */
export function look(s: Save, id: string, mm: number, calm: number): 'small' | 'large' | 'calm' | null { const q = s.study; if (!q || q.id !== id) return null; let got: 'small' | 'large' | 'calm' | null = null; if (calm > .999 && !q.calm) { q.calm = s.day; got = 'calm'; } const k = mm < midOf(id) ? 'small' : 'large'; if (!q[k]) { q[k] = s.day; got = k; } if (got) s.today.news.push('look:' + id + got); return got; }
/** three habits, one of them true; the others belong to animals of the same shore */
export function question(s: Save, habit: (id: string) => string): { id: string; opts: string[]; right: number } | null { const q = s.study; if (!q || studied(q) < 3) return null; const r = new Rng(hash(s.seed, 'ask', q.id)); const z = CREATURES.filter((c) => c.id !== q.id && habit(c.id)); const near = r.shuffle(z.filter((c) => s.cre[c.id])).concat(z).slice(0, 2); const l = r.shuffle([q.id, ...near.map((c) => c.id)]); return { id: q.id, opts: l.map(habit), right: l.indexOf(q.id) }; }
export function givePlate(s: Save, right: boolean) { const q = s.study!; s.plates[q.id] = s.day; s.study = null; s.today.news.push('plate:' + q.id); const n = right ? 45 : 30; earn(s, n); person(s, 'quill').heart += 3; return n; }

// ------------------------------------------------------------ postcards from the mainland
export const ORDER_DAY = 8;
function newOrder(s: Save) {
  if (s.orders.length >= 3) return null; const r = new Rng(hash(s.seed, 'post', s.day)); const from = [...new Set(ORDERS.map((o) => o.from))]; const next = from.map((f) => ORDERS.findIndex((o) => o.from === f && o.n === (s.sent[f] ?? 0) + 1 + s.orders.filter((q) => ORDERS[q.i]?.from === f).length)).filter((i) => i >= 0 && !s.orders.some((q) => ORDERS[q.i].from === ORDERS[i].from));
  const i = r.weighted(next, (i) => 1 / ORDERS[i].n); if (i === undefined || i === null) return null; const have = ING.filter((g) => s.ing[g] !== undefined); const gl = have.flatMap((a, k) => have.slice(k + 1).map((b) => glazeKey(a as Ing, b as Ing))); const glaze = r.weighted(gl, (g) => (s.marks[g + ':' + ORDERS[i].shape] ? .3 : 1) * (s.glazes[g] ? 1 : 1.6)); if (!glaze) return null; s.orders.push({ i, glaze, day: s.day }); return i;
}
export const orderFor = (s: Save, p: Pot) => s.orders.find((o) => ORDERS[o.i]?.shape === p.shape && o.glaze === p.glaze) ?? null;
export const potFor = (s: Save, o: Asked) => homePots(s).filter((p) => p.shape === ORDERS[o.i]?.shape && p.glaze === o.glaze).sort((a, b) => b.score - a.score)[0] ?? null;
export function sendOrder(s: Save, o: Asked, p: Pot) { const n = 55 + Math.round(potPrice(p) * 1.3); p.sold = true; unshelf(s, 'pot:' + p.id); s.orders = s.orders.filter((x) => x !== o); s.sent[ORDERS[o.i].from] = ORDERS[o.i].n; s.reply.push(o.i); earn(s, n); s.today.news.push('order:' + o.i); return n; }
/** a glaze looks different on every shape; six small marks under each one */
export const SHAPES = ['dish', 'bowl', 'cup', 'jar', 'vase', 'bottle'] as const; export const marksOf = (s: Save, g: string) => SHAPES.filter((x) => s.marks[g + ':' + x]).length;

// ------------------------------------------------------------ the old street again
/** A room already opened, on a very low tide with nothing new to open. Rooms not yet seen on an ordinary day come first. */
export function roomToday(s: Save): number { if ((s.today.roomsIn?.length ?? 0) >= 3 || s.tide !== 'day' || !s.doors || bandsToday(s) < 7 || doorToday(s) || s.today.door) return 0; const n = nextRoom(s), v = roomCall(s, n); return v < 0 || (s.today.roomsIn?.length && v < 40) ? 0 : n; }
export function nextRoom(s: Save) { let b = 0, k = -2; for (let n = 1; n <= s.doors; n++) { if (n === s.doors && s.doors > 1 && s.day - s.doorDay < 5) continue; const v = roomCall(s, n); if (v > k) { k = v; b = n; } } return b || 1; }
export const streetFinds = () => FINDS.street;
export function backIn(s: Save, n: number): { first: boolean; loot: Loot[] } { const first = !s.rooms[n]; s.rooms[n] = s.day; s.today.room = true; (s.today.roomsIn ??= []).push(n); if (first) s.today.news.push('room:' + n); const r = new Rng(hash(s.seed, 'room', s.day)); const fresh = ALL_FINDS.filter((f) => !s.finds[f] && !s.gave[f] && FINDS.street.includes(f)); const rare = [...ING].reverse().find((g) => s.ing[g] !== undefined) ?? 'ash'; const loot: Loot[] = [{ k: 'glass', id: 'glass', n: r.int(18, 34) }, { k: 'ing', id: rare, n: 2 }]; if (fresh.length && r.chance(.6)) loot.push({ k: 'find', id: r.pick(fresh), n: 1 }); return { first, loot }; }

// ------------------------------------------------------------ twelve dates
export interface Occ { id: string; m: number; d: number; keep: string; at: [number, number]; lead: string; night?: boolean; low?: boolean }
export const YEAR: Occ[] = [
  { id: 'firstTide', m: 1, d: 1, keep: 'keepPebble', at: [-1.2, 5.6], lead: 'wick', low: true }, { id: 'candles', m: 2, d: 2, keep: 'keepCandle', at: [-1.6, -4.2], lead: 'ines', night: true }, { id: 'kites', m: 3, d: 20, keep: 'keepKite', at: [-1.0, -21.4], lead: 'smalls' }, { id: 'count', m: 4, d: 12, keep: 'keepTally', at: [-1.6, -4.2], lead: 'pell' },
  { id: 'boats', m: 5, d: 3, keep: 'keepBrush', at: [4.2, 3.6], lead: 'bram', low: true }, { id: 'longTable', m: 6, d: 21, keep: 'keepSpoon', at: [-1.2, 8.0], lead: 'ines', low: true }, { id: 'race', m: 7, d: 18, keep: 'keepRosette', at: [-1.6, -2.4], lead: 'bram', night: true }, { id: 'glow', m: 8, d: 9, keep: 'keepGlow', at: [-1.6, -2.4], lead: 'june', night: true },
  { id: 'soup', m: 9, d: 22, keep: 'keepTin', at: [-1.6, -4.4], lead: 'ines' }, { id: 'lanterns', m: 10, d: 31, keep: 'keepLantern', at: [-1.6, -2.4], lead: 'june', night: true }, { id: 'returned', m: 11, d: 14, keep: 'keepLetter', at: [-.4, -5.2], lead: 'pell' }, { id: 'longNight', m: 12, d: 21, keep: 'keepStar', at: [-1.6, -4.4], lead: 'wick', night: true },
];
export const KEEPS = YEAR.map((o) => o.keep);
export const occOn = (day: number) => { const x = dateOf(day); return YEAR.find((o) => o.m === x.m + 1 && o.d === x.d) ?? null; };
/** a year since the first stone was turned over. The village waits for you to come out: it is not today or never */
export const BOUND: Occ = { id: 'bound', m: 0, d: 0, keep: 'keepBook', at: [-1.6, -4.4], lead: 'wick' };
const yearUp = (s: Save) => s.day - s.born >= 365 && (!s.occ.bound || s.flags.boundDay === s.day);
export const occToday = (s: Save) => (s.days > 1 ? occOn(s.day) ?? (yearUp(s) ? BOUND : null) : null); export const occSeen = (s: Save) => { const o = occToday(s); return !!o && s.occ[o.id] === dateOf(s.day).y; };
export function occNext(s: Save, max = 45): { o: Occ; in: number } | null { for (let i = 1; i <= max; i++) { const o = occOn(s.day + i); if (o) return { o, in: i }; } return null; }
export function keepDate(s: Save, o: Occ) { const again = !!s.occ[o.id]; s.occ[o.id] = dateOf(s.day).y; s.finds[o.keep] = (s.finds[o.keep] ?? 0) + 1; if (o === BOUND) s.flags.boundDay = s.day; s.today.news.push('date:' + o.id); return again; }

// ------------------------------------------------------------ each morning
/** old saves learn about new things */
export function mend(s: Save) { s.slip ??= null; s.paid ??= {}; s.far ??= {}; s.tew ??= { ask: null, on: 0, got: {} }; s.leaves ??= []; s.homes ??= {}; s.panes ??= {}; s.wrote ??= {}; s.pals ??= {}; s.recent ??= []; s.works ??= []; s.pads ??= {}; s.paint ??= {}; s.stands ??= []; s.page ??= null; s.study ??= null; s.plates ??= {}; s.orders ??= []; s.sent ??= {}; s.reply ??= []; s.marks ??= {}; s.rooms ??= {}; s.sights ??= {}; s.occ ??= {}; s.jokes ??= []; s.wear ??= []; s.on ??= { ...FIRST_WEAR }; s.hung ??= []; s.rail ??= null; s.odd ??= {}; s.sea ??= {}; s.home ??= blankHome(); for (let i = 1; i <= s.doors; i++) s.flags['plate:' + i] ??= s.day || 1; if (!Object.keys(s.marks).length) for (const p of s.pots) s.marks[p.glaze + ':' + p.shape] = p.day; return s; }
export interface News { page: boolean; study: boolean; order: number | null; reply: number[] }
export function weekly(s: Save, gap: number): News {
  const n: News = { page: false, study: false, order: null, reply: s.reply.splice(0) }; const past = (w: number) => Array.from({ length: Math.min(gap, 7) }, (_, i) => s.day - i).some((d) => dateOf(d).w === w);
  if (s.days >= BOOK_DAY && (!s.page || s.page.week !== week(s.day)) && ALL_WORKS.some((x) => !ownsWork(s, x))) { newPage(s); n.page = true; }
  if (s.days >= STUDY_DAY && here(s, 'quill') && (past(1) || !s.study && s.days === STUDY_DAY) && (!s.study || !canAppear(s, CREATURE[s.study.id], 'day') && s.day - s.study.day > 6)) { newStudy(s); n.study = !!s.study; }
  if (s.days >= ORDER_DAY && (past(0) || s.days === ORDER_DAY)) n.order = newOrder(s); return n;
}
export { GLAZES };

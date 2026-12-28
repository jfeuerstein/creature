// The second half of the year. Dr. Quill's slips ask for something you have not seen a known animal do; the rooms of the old street find tenants;
// and the lighthouse window takes one pane of sea glass after another. Nothing here runs out, and nothing here is owed.
import { CREATURE, CREATURES } from '../content/creatures'; import { oddsOf, ODDS, type Odd } from '../content/odd'; import { FINDS } from '../content/goods';
import { season } from './cal'; import { Rng, hash } from './rng'; import { bandsOn, built, earn, unshelf, type Pot, type Save } from './state'; import { inSeason, zoneOpen } from './plan';

// ------------------------------------------------------------ Dr. Quill's slips
export interface Slip { day: number; opts: [string, Odd][]; pick: number; /** the day it was seen */ ok?: number; /** handed in */ done?: number }
export interface Leaf { c: string; k: Odd; day: number; pic?: number }
export const SLIP_DAY = 40; const IN_HAND: Odd[] = ['white', 'gold', 'blue', 'half', 'grown', 'rider', 'eggs'];
/** could it be seen like that in the coming week? */
function soon(s: Save, id: string, k: Odd) { const c = CREATURE[id], q = ODDS[k].seas; if (c.zone === 'B' || c.zone === '7' || !zoneOpen(s, c.zone) || c.zone === 'Q' && !IN_HAND.includes(k) || c.need === 'storm' || c.need === 'rain') return false; const d = [1, 3, 6].map((n) => s.day + n); return d.every((x) => inSeason(c, x) && (!q || q.includes(season(x)) || ![...c.seasons].some((y) => q.includes(y)))); }
export function slipOptions(s: Save): [string, Odd][] { const r = new Rng(hash(s.seed, s.day, 'slip')), all = CREATURES.filter((c) => s.cre[c.id]).flatMap((c) => oddsOf(c.id).filter((k) => !s.odd[c.id + ':' + k] && soon(s, c.id, k)).map((k) => [c.id, k] as [string, Odd])); const out: [string, Odd][] = []; while (out.length < 3) { const x = r.weighted(all.filter(([c, k]) => out.every(([a, b]) => a !== c && b !== k)), ([, k]) => Math.sqrt(ODDS[k].w)); if (!x) break; out.push(x); } return out; }
export const slipOn = (s: Save): [string, Odd] | null => (s.slip && s.slip.pick >= 0 && !s.slip.ok ? s.slip.opts[s.slip.pick] : null);
/** she holds three out about once a week; one that never turned up can be given back after two */
export function slipDue(s: Save) { const q = s.slip; if (s.days < SLIP_DAY || q && q.pick >= 0 && (q.ok ? !q.done || s.day - q.done < 5 : s.day - q.day < 15)) return false; return slipOptions(s).length === 3; }
export function offerSlips(s: Save) { if (!s.slip || s.slip.pick >= 0 || s.slip.day !== s.day) s.slip = { day: s.day, opts: slipOptions(s), pick: -1 }; return s.slip.opts; }
/** will it come on this tide? Tomorrow perhaps, after that surely */
export function slipComes(s: Save, tide: 'day' | 'night') { const q = slipOn(s); if (!q || s.day === s.slip!.day) return null; const c = CREATURE[q[0]], night = ODDS[q[1]].night || c.need === 'dark'; if (night && c.zone !== 'Q' && tide !== 'night') return null; return s.day - s.slip!.day > 1 || hash(s.seed, s.day, 'slp') % 100 < 55 ? q : null; }
export function slipMet(s: Save, id: string, k: Odd) { const q = slipOn(s); if (!q || q[0] !== id || q[1] !== k) return false; s.slip!.ok = s.day; return true; }
export function slipDone(s: Save, pic?: number) { const q = s.slip!, [c, k] = q.opts[q.pick]; q.done = s.day; s.leaves.push({ c, k, day: s.day, pic }); s.today.news.push(`leaf:${c}:${k}`); const n = s.leaves.length, glass = 45 + Math.min(40, n * 2); earn(s, glass); return { n, glass }; }

// ------------------------------------------------------------ who lives on the old street now
export interface Lodging { /** what was left: "the blue bowl" */ x: string; pot?: number; find?: string; /** where it stands on the floor */ at?: [number, number]; put: number; who?: string; since?: number; saw: number; last: number }
export const LODGERS = 'rockGoby sandGoby butterfish shoreCrab velvetSwimmingCrab porcelainCrab hermitCrab squatLobster edibleCrab spiderCrab peaCrab curledOctopus congerEel lumpsucker seahorse wormPipefish seaStickleback fiveBeardedRockling longSpinedSeaScorpion commonStarfish cushionStar brittleStar commonSunstar beadletAnemone roughPeriwinkle dogWhelk flatTopshell cowrie chiton glassPrawn cottonSpinner seaHare queenScallop scaleWorm'.split(' ');
const S_ = (q: string) => q.split(' ');
/** what each kind of vessel suits: something to get into, something to stand on, something to tie a tail to */
const LIKES: Record<string, string[]> = { dish: S_('commonStarfish cushionStar commonSunstar chiton cowrie brittleStar queenScallop seaHare'), bowl: S_('lumpsucker beadletAnemone porcelainCrab shoreCrab edibleCrab cottonSpinner flatTopshell'), cup: S_('hermitCrab rockGoby peaCrab glassPrawn roughPeriwinkle dogWhelk sandGoby'), jar: S_('curledOctopus squatLobster velvetSwimmingCrab butterfish longSpinedSeaScorpion spiderCrab'), vase: S_('seahorse wormPipefish seaStickleback fiveBeardedRockling scaleWorm'), bottle: S_('curledOctopus congerEel butterfish rockGoby fiveBeardedRockling'), sea: S_('hermitCrab peaCrab seaHare spiderCrab roughPeriwinkle cowrie'), street: S_('rockGoby squatLobster shoreCrab commonStarfish butterfish hermitCrab'), far: S_('curledOctopus seahorse lumpsucker spiderCrab wormPipefish') };
const sort = (s: Save, h: Lodging) => (h.pot ? s.pots.find((p) => p.id === h.pot)?.shape ?? 'bowl' : (Object.keys(FINDS) as (keyof typeof FINDS)[]).find((k) => FINDS[k].includes(h.find!)) ?? 'sea');
/** houses with somebody in them that you have met */
export const lodgers = (s: Save) => Object.values(s.homes).filter((h) => h.who && h.saw).length;
export function leaveIn(s: Save, n: number, x: string, what: { pot?: Pot; find?: string }) { if (what.pot) { what.pot.to = 'street'; unshelf(s, 'pot:' + what.pot.id); } if (what.find) { s.finds[what.find]--; s.gave[what.find] ??= 'street'; if (!s.finds[what.find]) unshelf(s, 'find:' + what.find); } s.homes[n] = { x, pot: what.pot?.id, find: what.find, put: s.day, saw: 0, last: s.day }; s.today.leftIn = n; }
export type Stay = 'first' | 'empty' | 'waiting' | 'new' | 'again';
export function homeState(s: Save, n: number): Stay { if (!s.rooms[n]) return 'first'; const h = s.homes[n]; if (!h) return 'empty'; if (h.who) return h.saw ? 'again' : 'new'; return s.day > h.put && (s.day - h.put > 6 || !lodgers(s) || hash(s.seed, s.day, n, 'mv') % 100 < 70) ? 'new' : 'waiting'; }
export function moveIn(s: Save, n: number): string { const h = s.homes[n]; if (h.who) return h.who; const had = new Set(Object.values(s.homes).map((q) => q.who)), r = new Rng(hash(s.seed, n, h.put, 'who')), l = LIKES[sort(s, h)] ?? []; const w = r.weighted(LODGERS.filter((c) => s.cre[c] && !had.has(c)), (c) => (l.includes(c) ? 8 : 1)) ?? r.pick(LODGERS); h.who = w; h.since = s.day; return w; }
export function metLodger(s: Save, n: number) { const h = s.homes[n]; h.saw = 1; h.last = s.day; s.today.news.push('home:' + n); }
/** something has changed in there since the last look */
export const homeNews = (s: Save, n: number) => { const h = s.homes[n], q = homeState(s, n); return q === 'first' || q === 'new' || q === 'again' && s.day - h.last >= (h.saw < 4 ? 5 : 12); };
export function lookIn(s: Save, n: number) { const h = s.homes[n]; const due = homeNews(s, n); if (due) { h.saw++; h.last = s.day; } return { h, line: Math.max(0, h.saw - 2) % 3, due }; }
/** which room calls loudest: one never stood in, then one with news, then one with nothing in it */
export function roomCall(s: Save, n: number) { const q = homeState(s, n), h = s.homes[n]; if ((s.today.roomsIn ?? []).includes(n)) return -1; return q === 'first' ? (s.today.room ? 3 : 90 - n * .1) : q === 'new' ? 80 : q === 'again' && homeNews(s, n) ? 60 + Math.min(9, s.day - h.last) : q === 'empty' ? (s.today.leftIn ? 4 : 40 - n * .1) : q === 'waiting' ? 10 : 5 + Math.min(4, (s.day - (h?.last ?? 0)) * .1); }

// ------------------------------------------------------------ the window
export interface Pane { c: string; col: number; day: number }
export const PANES = 24, PANE_DAY = 100; /** the first is Hobb's treat; after that each is a little dearer than the last */
export const paneGlass = (s: Save) => { const n = Object.keys(s.panes).length; return n ? 110 + 27 * n : 0; };
export const windowKnown = (s: Save) => s.days >= PANE_DAY && built(s, 'shipLantern');
export const paneWait = (s: Save) => Object.values(s.panes).some((p) => p.day === s.day);
/** the date it went in is on the card */
export function setPane(s: Save, i: number, c: string, col: number) { const g = paneGlass(s); if (s.panes[i] || s.glass < g || paneWait(s)) return false; s.glass -= g; s.panes[i] = { c, col, day: s.day }; s.today.news.push('pane:' + i); return true; }
/** what goes over the hill tonight: the newest first, then the rest in an order of their own */
export function overhead(s: Save): number[] { const l = Object.keys(s.panes).map(Number).sort((a, b) => s.panes[b].day - s.panes[a].day); if (l.length < 2) return l; const [first, ...rest] = l; return [first, ...new Rng(hash(s.seed, s.day, 'over')).shuffle(rest)]; }
void bandsOn;

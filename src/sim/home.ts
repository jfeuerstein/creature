// The front room: what is out, what is in the attic, what is still in its crate, and who has let themselves in.
import { PIECE, PIECES, PLAIN, SLOTS, type Air, type Piece, type Slot } from '../content/home';
import { dateOf } from './cal'; import { Rng, hash } from './rng'; import { built, here, NEIGHBORS, type Save } from './state';
export interface Home { on: Partial<Record<Slot, string>>; own: string[]; photos: (number | null)[]; /** crates standing in the room, unopened */ wait: string[]; /** on its way up from the old street, dry by morning */ sent: string[]; fresh: string; last?: string }
export const blankHome = (): Home => ({ on: {}, own: [], photos: [null, null, null], wait: [], sent: [], fresh: '' });
export const hasPiece = (s: Save, id: string) => PIECE[id]?.from === 'start' || s.home.own.includes(id);
/** in the house, in a crate, or drying: nobody gives you the same thing twice */
export const coming = (s: Save, id: string) => hasPiece(s, id) || s.home.wait.includes(id) || s.home.sent.includes(id);
export const at = (s: Save, k: Slot): string | undefined => { const o = s.home.on[k]; return o === '' ? undefined : o ?? PLAIN[k]; };
export function put(s: Save, k: Slot, id: string) { if (id && (!hasPiece(s, id) || PIECE[id].slot !== k)) return; if (id === (PLAIN[k] ?? '')) delete s.home.on[k]; else s.home.on[k] = id; if (id && id !== PLAIN[k]) s.home.fresh = id; }
export function unpack(s: Save): Piece | null { const id = s.home.wait.shift(); if (!id) return null; if (!hasPiece(s, id)) s.home.own.push(id); return PIECE[id]; }
/** the room has a manner once four things in it agree */
export function air(s: Save): Air | null { const n: Partial<Record<Air, number>> = {}; for (const k of SLOTS) { const id = at(s, k); if (id) { const a = PIECE[id].air; n[a] = (n[a] ?? 0) + 1; } } const [a, c] = (Object.entries(n) as [Air, number][]).sort((x, y) => y[1] - x[1])[0] ?? ['', 0]; return c >= 4 && Object.keys(s.home.on).length >= 3 ? a as Air : null; }
/** people stay longer in a room somebody has thought about */
export const comfort = (s: Save) => Object.values(s.home.on).filter(Boolean).length * .9 + s.home.photos.filter((x) => x !== null).length * .7 + (air(s) ? 5 : 0);
export const pieces = (s: Save) => PIECES.filter((p) => p.from !== 'start' && s.home.own.includes(p.id)).length;
export const PIECES_ALL = PIECES.filter((p) => p.from !== 'start').length;
/** two things tied to the barge's rail each Wednesday: one for the walls while there are any, one to stand on the floor */
export function barge(s: Save): Piece[] {
  if (dateOf(s.day).w !== 3) return []; const r = new Rng(hash(s.seed, s.day, 'home')); const l = PIECES.filter((p) => p.from === 'barge' && !coming(s, p.id)); const out: Piece[] = []; const cap = s.days < 9 ? 100 : s.days < 40 ? 200 : 1e9;
  const flat = (p: Piece) => p.slot === 'wall' || p.slot === 'panel'; for (const f of [false, true, false]) { const p = r.pick(l.filter((p) => flat(p) === f && p.glass! <= cap && !out.includes(p))); if (p) out.push(p); } return out;
}
export function buyPiece(s: Save, id: string): boolean { const p = PIECE[id]; if (!p?.glass || coming(s, id) || s.glass < p.glass) return false; s.glass -= p.glass; s.home.wait.push(id); return true; }
/** what a friend has been keeping for you: the first once they know you, the next when they know you well. One gift a week, whoever it is from */
export function gift(s: Save, who: string): Piece | null { if (s.days < 9 || s.day - (s.flags.pieceGift ?? -99) < 6) return null; const l = PIECES.filter((p) => p.from === who), i = l.findIndex((p) => !coming(s, p.id)); if (i < 0) return null; return (s.ppl[who]?.heart ?? 0) >= [12, 24, 38][i] ? l[i] : null; }
export function take(s: Save, id: string) { if (!coming(s, id)) s.home.wait.push(id); }
/** the trunk that lies in the old street today */
export function trunk(s: Save): Piece | null { if (!built(s, 'divingBell') || (s.flags.trunkDay ?? -9) >= s.day - 3) return null; const l = PIECES.filter((p) => p.from === 'deep' && !coming(s, p.id)); return new Rng(hash(s.seed, 'trunk', PIECES.length - l.length)).pick(l) ?? null; }
/** somebody has let themselves in: about one day in three, after the tide has turned */
export function guest(s: Save): string | null { if (s.days < 7 || s.today.guest) return null; const r = new Rng(hash(s.seed, s.day, 'guest')); if (!r.chance(.4)) return null; const l = NEIGHBORS.filter((w) => here(s, w) && (s.ppl[w]?.heart ?? 0) >= 5 && w !== s.home.last); return r.pick(l) ?? null; }

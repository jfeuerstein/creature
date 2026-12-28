// A walk along the drowned street: where everything stands (always the same), and what is different about it today.
import { Rng, hash } from './rng'; import { trunk } from './home'; import type { Spot } from './plan'; import type { Save } from './state';
/** the street winds a little */
export const mid = (z: number) => 1.5 * Math.sin(z * .085) + .7 * Math.sin(z * .19 + 2);
const row = (r: number) => -5.5 - r * 5 - (r >= 4 ? 7 : 0) - (r >= 8 ? 8 : 0);
/** house number n: x, z, turn */
export const house = (n: number): [number, number, number] => { const r = (n - 1) >> 1, left = n % 2 === 1, z = row(r) - (left ? 0 : 2.5); return [mid(z) + (left ? -3.35 : 3.35), z, left ? .46 : -.46]; };
export const END = row(11) - 8.5; export const TOP = 3;
/** things people left: which, how far along, how far to the side, turn, how much room it takes */
export const LEFT: [string, number, number, number, number][] = [
  ['deepSign', -1.6, 2.5, -.3, .5], ['deepBench', -8.2, 1.95, -.7, .8], ['deepPost', -13.6, -1.85, .3, .55], ['deepPram', -18.8, 1.9, -.6, .6],
  ['deepFount', -26.6, .1, .2, 1.05], ['deepClock', -24.4, 2.5, -.4, .8], ['deepCrates', -28.8, -2.6, .5, .9], ['deepBath', -34.2, -1.9, .5, .8], ['deepBoat', -39.6, 1.8, -.5, .9], ['deepBed', -44.6, -1.8, .4, .9],
  ['deepPiano', -53.2, 1.7, -.35, .9], ['deepTree', -54.6, -1.9, 0, .5], ['deepShop', -50.6, -3.1, .4, 1.2], ['drownedLamp', -60.4, 1.9, .2, .5], ['drownedWell', -66.0, -1.6, 0, .95], ['deepStair', -71.5, 1.9, -.4, 1.0],
];
/** three places the bell can be let down: the top of the street, the fountain, the piano */
export const BELLS = [1.2, -22.6, -48.4];
export interface Dive { bell: number; trunk: { x: number; z: number; id: string } | null; spots: { x: number; z: number; q: Spot }[]; glass: { x: number; z: number; c: number }[]; trail: { pts: [number, number][]; i: number; seen: string } | null; giant: string; n: number }
const GIANTS = ['baskingShark', 'harborPorpoise', 'thornbackRay', 'moonJelly', 'congerEel', 'seaBass'];
/** free ground along both sides of the street */
export function free(): [number, number][] { const l: [number, number][] = []; for (let z = -3.4; z > END + 5; z -= 1.9) for (const s of [-1, 1]) { const x = mid(z) + s * 2.0; if (LEFT.every(([, zz, xx, , r]) => Math.hypot(mid(zz) + xx - x, zz - z) > r + 1.0) && BELLS.every((b) => Math.hypot(mid(b) - x, b - z) > 2)) l.push([x, z]); } return l; }
export function planWalk(s: Save, spots: Spot[], trails: number): Dive {
  const n = s.flags.dives ?? 0, r = new Rng(hash(s.seed, s.day, 'walk')); const bell = n < 2 ? BELLS[0] : BELLS[(n + 1) % 3]; const l = r.shuffle(free()); const near = (a: number, b: number) => { const i = l.findIndex(([, z]) => Math.abs(z - bell) >= a && Math.abs(z - bell) <= b); return i < 0 ? l.pop()! : l.splice(i, 1)[0]; };
  const t = trunk(s), tp = t ? near(9, 26) : null; const sp = spots.map((q) => { const [x, z] = near(4, 20); return { x, z, q }; });
  const glass = Array.from({ length: 11 }, (_, i) => { const z = bell + (i % 2 ? -1 : 1) * r.range(3, 24), zz = Math.max(END + 3, Math.min(TOP - 2, z)); return { x: mid(zz) + r.range(-1.5, 1.5), z: zz, c: r.int(0, 4) }; });
  let trail: Dive['trail'] = null; if (!t && trails) { const dir = bell < -40 ? 1 : -1, z0 = bell + dir * 5; const pts: [number, number][] = Array.from({ length: 7 }, (_, i) => { const z = z0 + dir * i * 2.1; return [mid(z) + Math.sin(i * 1.3 + r.next()) * 1.2, z]; }); trail = { pts, i: (s.flags.trails ?? 0) % trails, seen: '' }; }
  return { bell, trunk: t && tp ? { x: tp[0], z: tp[1], id: t.id } : null, spots: sp, glass, trail, giant: GIANTS[n % GIANTS.length], n };
}

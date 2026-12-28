// What the year does to the village: trees that blossom, fruit, rust and go bare, flowers through the grass, and one or two things people leave out.
import * as T from 'three';
import type { Site } from './street'; import type { Half } from '../sim/cal'; import * as Cal from '../sim/cal'; import { Rng, hash } from '../sim/rng'; import { has, scatter } from '../render/models'; import { groundY } from './shore'; import type { Place } from '../content/layout'; import { BUILDINGS, LATER, TREES } from '../content/layout'; import { PADS } from '../content/works'; import { MACHINE_AT } from '../content/goods';
const V = T.Vector3;
/** the same trees all year: x, z, turn, size */
const ORCHARD: [number, number, number, number][] = [[-4.75, -10.7, .3, .95], [6.1, -12.1, -.4, .9], [10.4, -12.7, 1.1, 1], [14.3, -7.6, .6, 1.05], [-14.5, -9.6, -.5, 1.05], [-2.7, -23.3, .8, 1.1], [6.1, -22.3, -.2, 1.1], [12.6, -21.0, .4, 1], [-11.5, -20.2, .2, .95], [.2, -25.0, 1.9, .9], [-15.4, -3.4, .1, 1.1], [15.4, -3.2, -.3, 1.1]];
const TREE: Record<Half, string> = { P1: 'budTree', P2: 'blossomTree', S1: 'fruitTree', S2: 'orchardTree', A1: 'goldTree', A2: 'rustTree', W1: 'lightTree', W2: 'bareTree' };
type Stood = [string, number, number, number, number, number?];
const daffs: Stood[] = [['daffodils', .5, -8.7, 0, 0], ['daffodils', -9.9, -5.9, .3, 0], ['daffodils', 5.2, -7.3, -.2, 0], ['daffodils', -6.2, -11.3, .4, 0], ['daffodils', 8.7, -11.3, 0, 0], ['daffodils', -.9, -21.3, .2, 0]];
const heaps: Stood[] = [['snowHeap', -10.3, -6.6, .1, 0], ['snowHeap', -3.5, -7.05, 0, 0], ['snowHeap', 4.8, -7.4, .05, 0], ['snowHeap', 5.2, -15.9, .1, 0], ['snowHeap', -11.2, -15.7, .1, 0]];
const holly: Stood[] = [['holly', 7.6, -11.5, .2, .45], ['holly', -11.0, -9.4, -.2, .45], ['holly', -6.1, -11.4, .3, .45]];
const drifts: Stood[] = [['leafDrift', -2.2, -6.1, .2, 0], ['leafDrift', 5.9, -6.6, -.3, 0], ['leafDrift', -9.8, -5.7, .5, 0], ['leafDrift', 8.6, -13.1, 0, 0], ['leafDrift', -6.8, -5.8, 1.2, 0]];
/** what stands out for half a season, how much room it takes, and its size */
const OUT: Record<Half, Stood[]> = {
  P1: [['nestBox', -4.75, -8.7, .1, .35], ['nestBox', 3.9, -20.4, -.2, .35], ...daffs, ['lambs', -5.9, -11.9, .5, .5], ['lambs', 6.9, -11.2, -.6, .5, .9], ['lambs', -1.5, -22.7, .2, .5]],
  P2: [['nestBox', 3.9, -20.4, -.2, .35], ['ribbonPole', -.75, -10.6, 0, .4, .92], ['beeHive', -4.75, -8.7, .2, .5, .8], ['beeHive', 13.1, -8.1, -.4, .6], ['beeHive', -1.4, -22.7, .1, .6], ['lambs', 7.2, -11.3, -.5, .5]],
  S1: [['parasol', -13.0, -7.2, .3, .6], ['parasol', 5.6, -24.2, -.3, .6], ['deckChair', -.55, -6.35, .35, .4, .8], ['deckChair', 4.5, -7.3, -.3, .45, .85], ['lemonade', -5.6, -11.7, .25, .6], ['washLine', 6.9, -11.3, .1, .5], ['deckChair', -13.9, -6.5, .5, .4, .9]],
  S2: [['hayBale', -5.9, -11.8, .3, .75], ['hayBale', 7.1, -11.3, -.5, .75], ['hayBale', -1.4, -22.7, .15, .75], ['hayBale', 13.1, -8.0, .6, .75], ['sunflowers', -4.75, -8.7, 0, .3], ['sunflowers', .55, -9.1, .2, .3], ['sunflowers', -11.0, -9.5, -.2, .3], ['sunflowers', 8.0, -20.6, .1, .3], ['sunflowers', 4.9, -11.0, .1, .3], ['deckChair', 4.6, -7.3, -.3, .45, .85]],
  A1: [['appleBasket', -4.75, -8.55, .2, .5, .8], ['appleBasket', 7.0, -11.3, -.3, .6], ['appleBasket', -1.5, -22.6, .3, .6], ['blackberry', -6.1, -11.7, .3, .7], ['blackberry', 13.0, -8.1, -.3, .7], ['blackberry', -11.1, -13.2, .5, .7], ...drifts.slice(0, 2)],
  A2: [['pumpkins', -4.75, -8.6, .2, .5], ['pumpkins', .55, -8.8, -.2, .45], ['pumpkins', -11.2, -13.2, .4, .5], ['leafPile', -5.9, -11.6, -.3, .55], ['bonfireHeap', 7.3, -11.5, .4, .9], ['leafPile', 13.0, -7.9, .2, .55], ['leafPile', -1.4, -22.6, -.2, .55], ['woodStack', 5.1, -7.35, -.12, .6, .8], ...drifts],
  W1: [['firTree', -4.75, -8.5, .1, .45, .95], ['firTree', .5, -8.75, -.2, .4, .8], ['firTree', 7.4, -11.4, .3, .5, 1.1], ['firTree', 3.7, -20.6, -.3, .5, 1.1], ['woodStack', 5.1, -7.35, -.12, .6, .8], ['sledge', -6.0, -11.6, -.5, .35], holly[1], ...heaps.slice(0, 2)],
  W2: [['snowman', -4.75, -8.6, .15, .5], ['snowman', 3.7, -20.6, -.3, .5], ['sledge', .55, -8.8, -.5, .35], ['birdTable', 7.2, -11.2, .2, .5], ['birdTable', -5.9, -11.7, -.2, .5], ['iceSlide', .3, -5.95, .15, 0, .8], ['woodStack', 5.1, -7.35, -.12, .6, .8], ...holly.slice(1), ...heaps],
};
/** parts that move: which model, which child, how */
const STIR: Record<string, [string, 'x' | 'y' | 'z', 'spin' | 'swing', number, number]> = { ribbonPole: ['ribbons', 'y', 'spin', .22, 0], washLine: ['cloth', 'x', 'swing', 1.3, .16] };
/** what grows through the grass: name, how many clumps, smallest and largest */
const WILD: Record<Half, [string, number, number, number][]> = { P1: [['crocus', 46, .8, 1.25], ['daffodils', 18, .7, 1]], P2: [['bluebells', 60, .8, 1.35], ['foxglove', 14, .8, 1.2]], S1: [['poppy', 34, .7, 1.2], ['foxglove', 24, .9, 1.3], ['strawberry', 16, .7, 1]], S2: [['barley', 64, .9, 1.45], ['poppy', 26, .7, 1.2]], A1: [['heather', 40, .8, 1.3], ['barley', 14, .8, 1.1], ['toadring', 8, .8, 1.2]], A2: [['mushrooms', 26, .7, 1.2], ['conkers', 18, .8, 1.2], ['leafDrift', 20, .8, 1.2], ['toadring', 8, .9, 1.3]], W1: [['snowPatch', 9, .7, 1.2], ['heather', 12, .7, 1]], W2: [['snowPatch', 18, .8, 1.5], ['snowdrops', 26, .9, 1.4], ['frostFern', 22, .9, 1.5]] };

export function dressYear(w: Site): [number, number][] {
  const day = w.g.save.day, q = Cal.half(day), r = new Rng(hash(77, q.charCodeAt(0) * 3 + q.charCodeAt(1))), y = (x: number, z: number) => groundY(x, z); const at = (x: number, z: number, rot: number, k: number, up = 0) => new T.Matrix4().compose(new V(x, y(x, z) + up, z), new T.Quaternion().setFromAxisAngle(new V(0, 1, 0), rot), new V(k, k, k));
  if (has(TREE[q])) { w.town.add(scatter(TREE[q], ORCHARD.map(([x, z, a, k]) => at(x, z, a, k, -.04)))); ORCHARD.forEach(([x, z]) => w.block(x, z, .42)); }
  for (const [n, x, z, rot, room, k = 1] of OUT[q]) { if (!has(n)) continue; const o = w.put([n, x, z, rot, k]); if (room) w.block(x, z, room); const m = STIR[n]; if (m && o) { const c = o.part(m[0]); if (c) w.turn(c, m[1], m[2], m[3], m[4]); } if (n === 'firTree' && z > -12) w.lamp(new V(x, y(x, z) + 1.2, z)); }
  const taken: [number, number, number][] = [...BUILDINGS.map((b) => [b[1], b[2], 2.6] as [number, number, number]), ...([LATER.tailor, LATER.cafe] as Place[]).map((b) => [b[1], b[2], 2.6] as [number, number, number]), ...ORCHARD.map((b) => [b[0], b[1], .7] as [number, number, number]), ...TREES.map((b) => [b[1], b[2], .7] as [number, number, number]), ...PADS.map((p) => [p.x, p.z, 1.3] as [number, number, number]), ...Object.values(MACHINE_AT).map((p) => [p[0], p[1], 1.2] as [number, number, number])];
  for (const [n, count, a, b] of WILD[q]) { if (!has(n)) continue; const m: T.Matrix4[] = []; for (let i = 0; i < count * 6 && m.length < count; i++) { const x = r.range(-17, 17), z = r.range(-29, -10.2); if (taken.some(([u, v, d]) => Math.hypot(x - u, z - v) < d)) continue; const rot = n === 'snowPatch' || n === 'leafDrift' ? r.range(0, 6.28) : r.range(-.7, .7); m.push(at(x, z, rot, r.range(a, b), n === 'snowPatch' ? .015 : -.01)); } if (m.length) w.town.add(scatter(n, m)); }
  return ORCHARD.map(([x, z]) => [x, z]);
}
/** the window boxes change with the flowers */
export const boxOf = (day: number) => { const n = 'flowerBox' + Cal.half(day)[0]; return has(n) ? n : 'flowerBox'; };

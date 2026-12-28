// What the year does to the village: trees that blossom, fruit, rust and go bare, flowers through the grass, and one or two things people leave out.
import * as T from 'three';
import type { Site } from './street'; import type { Season } from '../sim/cal'; import * as Cal from '../sim/cal'; import { Rng, hash } from '../sim/rng'; import { has, scatter } from '../render/models'; import { groundY } from './shore'; import type { Place } from '../content/layout'; import { BUILDINGS, LATER, TREES } from '../content/layout'; import { PADS } from '../content/works'; import { MACHINE_AT } from '../content/goods';
const V = T.Vector3;
/** the same trees all year: x, z, turn, size */
const ORCHARD: [number, number, number, number][] = [[-4.75, -10.7, .3, .95], [6.1, -12.1, -.4, .9], [10.4, -12.7, 1.1, 1], [14.3, -7.6, .6, 1.05], [-14.5, -9.6, -.5, 1.05], [-2.7, -23.3, .8, 1.1], [6.1, -22.3, -.2, 1.1], [12.6, -21.0, .4, 1], [-11.5, -20.2, .2, .95], [.2, -25.0, 1.9, .9], [-15.4, -3.4, .1, 1.1], [15.4, -3.2, -.3, 1.1]];
const TREE: Record<Season, string> = { P: 'blossomTree', S: 'orchardTree', A: 'rustTree', W: 'bareTree' };
/** what stands out for a season, and how much room it takes */
const OUT: Record<Season, [string, number, number, number, number][]> = {
  P: [['nestBox', -4.75, -8.7, .1, .35], ['nestBox', 3.9, -20.4, -.2, .35], ['daffodils', .5, -8.7, 0, 0], ['daffodils', -9.9, -5.9, .3, 0], ['daffodils', 5.2, -7.3, -.2, 0], ['daffodils', -6.2, -11.3, .4, 0], ['daffodils', 8.7, -11.3, 0, 0], ['daffodils', -.9, -21.3, .2, 0]],
  S: [['parasol', -13.0, -7.2, .3, .6], ['parasol', 5.6, -24.2, -.3, .6], ['sunflowers', -4.75, -8.7, 0, .3], ['sunflowers', .55, -9.1, .2, .3], ['sunflowers', -11.0, -9.5, -.2, .3], ['sunflowers', 8.0, -20.6, .1, .3], ['sunflowers', 4.9, -11.0, .1, .3]],
  A: [['pumpkins', -4.75, -8.6, .2, .5], ['pumpkins', .55, -8.8, -.2, .45], ['pumpkins', -11.2, -13.2, .4, .5], ['leafPile', -5.9, -11.6, -.3, .55], ['leafPile', 7.3, -11.4, .4, .55], ['leafPile', 13.0, -7.9, .2, .55], ['leafPile', -1.4, -22.6, -.2, .55], ['leafDrift', -2.2, -6.1, .2, 0], ['leafDrift', 5.9, -6.6, -.3, 0], ['leafDrift', -9.8, -5.7, .5, 0], ['leafDrift', 8.6, -13.1, 0, 0], ['leafDrift', -6.8, -5.8, 1.2, 0]],
  W: [['snowman', -4.75, -8.6, .15, .5], ['snowman', 3.7, -20.6, -.3, .5], ['sledge', .55, -8.8, -.5, .35], ['holly', 7.6, -11.5, .2, .45], ['holly', -11.0, -9.4, -.2, .45], ['holly', -6.1, -11.4, .3, .45], ['snowHeap', -10.3, -6.6, .1, 0], ['snowHeap', -3.5, -7.05, 0, 0], ['snowHeap', 4.8, -7.4, .05, 0], ['snowHeap', 5.2, -15.9, .1, 0], ['snowHeap', -11.2, -15.7, .1, 0]],
};
/** what grows through the grass: name, how many clumps, smallest and largest */
const WILD: Record<Season, [string, number, number, number][]> = { P: [['crocus', 46, .8, 1.25], ['daffodils', 16, .7, 1]], S: [['poppy', 52, .7, 1.2]], A: [['heather', 34, .8, 1.3], ['mushrooms', 26, .7, 1.2], ['leafDrift', 14, .8, 1.2]], W: [['snowPatch', 16, .8, 1.5], ['snowdrops', 26, .9, 1.4]] };

export function dressYear(w: Site): [number, number][] {
  const day = w.g.save.day, q = Cal.season(day), r = new Rng(hash(77, q.charCodeAt(0))), y = (x: number, z: number) => groundY(x, z); const at = (x: number, z: number, rot: number, k: number, up = 0) => new T.Matrix4().compose(new V(x, y(x, z) + up, z), new T.Quaternion().setFromAxisAngle(new V(0, 1, 0), rot), new V(k, k, k));
  if (has(TREE[q])) { w.town.add(scatter(TREE[q], ORCHARD.map(([x, z, a, k]) => at(x, z, a, k, -.04)))); ORCHARD.forEach(([x, z]) => w.block(x, z, .42)); }
  for (const [n, x, z, rot, room] of OUT[q]) { if (!has(n)) continue; w.put([n, x, z, rot]); if (room) w.block(x, z, room); }
  const taken: [number, number, number][] = [...BUILDINGS.map((b) => [b[1], b[2], 2.6] as [number, number, number]), ...([LATER.tailor, LATER.cafe] as Place[]).map((b) => [b[1], b[2], 2.6] as [number, number, number]), ...ORCHARD.map((b) => [b[0], b[1], .7] as [number, number, number]), ...TREES.map((b) => [b[1], b[2], .7] as [number, number, number]), ...PADS.map((p) => [p.x, p.z, 1.3] as [number, number, number]), ...Object.values(MACHINE_AT).map((p) => [p[0], p[1], 1.2] as [number, number, number])];
  for (const [n, count, a, b] of WILD[q]) { if (!has(n)) continue; const m: T.Matrix4[] = []; for (let i = 0; i < count * 6 && m.length < count; i++) { const x = r.range(-17, 17), z = r.range(-29, -10.2); if (taken.some(([u, v, d]) => Math.hypot(x - u, z - v) < d)) continue; const rot = n === 'snowPatch' || n === 'leafDrift' ? r.range(0, 6.28) : r.range(-.7, .7); m.push(at(x, z, rot, r.range(a, b), n === 'snowPatch' ? .015 : -.01)); } if (m.length) w.town.add(scatter(n, m)); }
  return ORCHARD.map(([x, z]) => [x, z]);
}
/** the window boxes change with the flowers */
export const boxOf = (day: number) => { const n = 'flowerBox' + Cal.season(day); return has(n) ? n : 'flowerBox'; };

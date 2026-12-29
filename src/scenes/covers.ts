// What an animal can be under, and how each comes off: every ground of the shore has its own things to lift, and its own way of lifting them.
import * as T from 'three'; import type { Actor } from '../render/models';
/** tilt: a stone. up: straight off, like a lid. slide: along the ground. tip: over on its side. flip: a shell, turned like a coin. peel: weed, rolled up. part: kelp, like curtains. snap: held down by threads */
export type Way = 'tilt' | 'up' | 'slide' | 'tip' | 'flip' | 'peel' | 'part' | 'snap';
export interface Cover { m: string; way: Way; k?: number; name: string }
export const COVERS: Record<number, Cover[]> = {
  2: [{ m: 'coverScallop', way: 'flip', name: 'the shell' }, { m: 'coverOyster', way: 'flip', name: 'the oyster' }, { m: 'coverSaucer', way: 'flip', name: 'the sand dollar' }, { m: 'coverWhelk', way: 'flip', name: 'the shell' }, { m: 'coverPlank', way: 'flip', name: 'the plank' }],
  4: [{ m: 'coverClumpA', way: 'snap', name: 'the mussels' }, { m: 'coverClumpB', way: 'snap', name: 'the mussels' }, { m: 'coverClumpC', way: 'snap', name: 'the mussels' }, { m: 'coverRope', way: 'slide', name: 'the rope' }],
  5: [{ m: 'matA', way: 'peel', name: 'the weed' }, { m: 'matB', way: 'peel', name: 'the weed' }, { m: 'matC', way: 'peel', name: 'the weed' }],
  6: [{ m: 'kelpGateA', way: 'part', name: 'the kelp' }, { m: 'kelpGateB', way: 'part', name: 'the kelp' }, { m: 'coverBoulder', way: 'tilt', name: 'the boulder' }],
  7: [{ m: 'potLid', way: 'up', name: 'the lid' }, { m: 'coverHat', way: 'up', name: 'the hat' }, { m: 'coverColander', way: 'up', name: 'the colander' }, { m: 'coverPlatter', way: 'slide', name: 'the platter' }, { m: 'coverSlate', way: 'slide', name: 'the slate' }, { m: 'coverBucket', way: 'tip', name: 'the bucket' }, { m: 'coverTub', way: 'tip', name: 'the tub' }],
};
export const BEDS: Record<number, string> = { 2: 'bedRib', 4: 'bedMussel', 5: 'bedWeed' };
/** what to do, said while the way is new: when it is the whole ground's, and when it did not work */
export const HOW: Record<Way, [string, string]> = {
  tilt: ['Hold the stone, and pull upward.', 'It rocks. It will come up'], up: ['Lids come up. Slates slide. Buckets tip.', 'Straight up, like a lid'], slide: ['Lids come up. Slates slide. Buckets tip.', 'It slides. Try sideways'],
  tip: ['Lids come up. Slates slide. Buckets tip.', 'Push it over, sideways'], flip: ['One of these shells has legs. Flick over the one that walks.', 'Flick it, like a coin'], peel: ['Roll the weed back, from the near edge.', 'It rolls, like a carpet'],
  part: ['Draw it aside. Wait for the swell to help you.', 'It opens sideways, like curtains'], snap: ['The mussel holds on by three threads. Pull a little, and let each one give.', 'Threads. Pull, and wait'],
};
export const EMPTY: Record<number, string[]> = { 2: ['Only sand, and a ring in it', 'Nobody in. The light was on', 'A very clean shell'], 4: ['Only threads', 'A pearl? No. A pebble', 'More mussels, underneath the mussels'], 5: ['Damp, and that is all', 'A smell of tea', 'Only the pale side'], 6: ['A swirl, where somebody was', 'Only kelp, all the way in', 'The swell got here first'], 7: ['Somebody washed up', 'No soup', 'Dust, if dust could be wet'] };
/** straight up and down with the thumb, or across */
export const across = (w: Way) => w === 'slide' || w === 'tip' || w === 'flip' || w === 'part';
/** ways that stay as you leave them */
export const stays = (w: Way) => w === 'peel' || w === 'flip';
const ease = (t: number) => t * t * (3 - 2 * t), S = Math.sin, cl = (x: number) => Math.max(0, Math.min(1, x));
export interface Posed { g: T.Group; a: Actor; way: Way; dir: number; open: number; x: number; z: number; ox: number; oz: number; wob: number; half: T.Vector3; snaps: number; hop: number; size: number }
/** put its turning edge in the right place: the far side for a stone, one side for things that tip */
export function hinge(s: Posed) { const w = s.way; s.a.position.set(w === 'tip' || w === 'flip' ? -s.dir * s.half.x * .92 : 0, 0, w === 'tilt' || w === 'snap' ? s.half.z * .82 : 0); }
export function poseCover(s: Posed, t: number, held: boolean, surge: number) {
  const g = s.g, a = s.a, o = cl(s.open), e = ease(o), sh = S(t * 38) * s.wob * .05 + (held ? S(t * 15) * s.open * .012 : 0); g.position.set(s.x - a.position.x + s.ox, .06 + s.hop, s.z - a.position.z + s.oz); g.rotation.set(0, 0, sh);
  switch (s.way) {
    case 'tilt': g.rotation.x = -e * 1.12; g.position.y += s.open * .1; break;
    case 'snap': g.rotation.x = -e * 1.12; g.position.y += s.open * .1; for (let i = 1; i <= 3; i++) { const p = a.part('t' + i); if (!p) continue; const on = i > s.snaps; p.rotation.x = on ? e * 1.0 : .9 + S(t * 9 + i) * .2; p.scale.set(on ? 1 - Math.min(.45, o * .8) : 1, on ? 1 + o * 1.3 : .5, on ? 1 + o * 1.5 : .45); p.rotation.z = on && held ? S(t * 50 + i * 2) * .03 * o * 4 : 0; } break;
    case 'up': g.position.y += e * 1.75; g.position.z -= e * .7; g.rotation.x = -e * .5; g.rotation.z += S(t * 2.4) * .06 * e; break;
    case 'slide': g.position.x += s.dir * e * 1.7; g.position.y += S(o * Math.PI) * .05; g.rotation.y = -s.dir * e * .3; g.rotation.x = held ? -.05 : 0; break;
    case 'tip': g.rotation.z -= s.dir * e * 1.82; g.position.y += e * .05; break;
    case 'flip': g.rotation.z -= s.dir * e * Math.PI * .98; g.position.y += e * s.half.y * 1.9 + S(o * Math.PI) * .25; break;
    case 'peel': for (let i = 1; i <= 5; i++) { const p = a.part('s' + i); if (p) p.rotation.x = -ease(cl(o * 5.4 - (5 - i) * .92)) * .98 - (i === 5 && held ? .1 : 0) + S(t * 1.6 + i) * .012; } break;
    case 'part': { const l = a.part('l'), r = a.part('r'), q = e * .98, w = (surge - .5) * .16; if (l) l.rotation.z = q + w * (1 - e) + S(t * 1.1 + s.x) * .03; if (r) r.rotation.z = -q + w * (1 - e) + S(t * 1.2 + s.z) * .03; break; }
  }
}

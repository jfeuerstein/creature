// What your hands do in each drowned room. One thing apiece, on the thing that matters, and then the room tells you the rest.
import * as T from 'three';
import type { Actor } from '../render/models'; import { MAT } from '../render/clay';
const V = T.Vector3; const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), ease = (t: number) => t * t * (3 - 2 * t);
/** clear: brush sand or soot away. pull: drag up or down. turn: drag round or sideways. tip: lean it over until it has poured. hold: press and keep still. rub: go over it, though it will not come off. touch: lay a finger on each */
export type Kind = 'clear' | 'pull' | 'turn' | 'tip' | 'hold' | 'rub' | 'touch';
export interface Act {
  kind: Kind; say: string; how: string; near: number; sound: string;
  /** move the thing: k is how far along, 0 to 1; m is its loose part */
  pose?: (k: number, a: Actor, m: T.Object3D | null, base: T.Vector3) => void;
  /** where the sand or the houses are, from the object's own middle, and how big */
  at?: [number, number, number, number][]; tint?: string[]; flat?: boolean; down?: boolean; spring?: boolean; palms?: boolean; dots?: boolean; bits?: string;
}
const ring = (n: number, r: number, y: number, s: number, z = .8): [number, number, number, number][] => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283; return [Math.cos(a) * r, y + (i % 3) * .03, Math.sin(a) * r * z, s * (.85 + (i * 7 % 5) * .08)]; });
const SAND = ['#CDB28A', '#C2A378', '#D8BE96', '#B8976C'], SOOT = ['#2F2A28', '#3A3432', '#26221F'];
const lid = (ax: 'x' | 'y' | 'z', to: number) => (k: number, _a: Actor, m: T.Object3D | null) => { if (m) m.rotation[ax] = (m.userData.r0 ??= { x: m.rotation.x, y: m.rotation.y, z: m.rotation.z })[ax] + to * ease(k); };
/** lift the whole thing toward the lantern and look at it */
const up = (dy: number, dz: number, rx = 0, ry = 0) => (k: number, a: Actor, _m: T.Object3D | null, b: T.Vector3) => { const e = ease(k); a.position.set(b.x * (1 - e * .8), b.y + dy * e, b.z + dz * e); a.rotation.x = rx * e; a.rotation.y = (a.userData.ry ??= a.rotation.y) * (1 - e) + ry * e; };

export const ACTS: Act[] = [null as unknown as Act,
  { kind: 'tip', say: 'Tip the sand out', how: 'Slide it over onto its side.', near: 1.9, sound: 'silt', bits: '#CDB28A', pose: (k, a, _m, b) => { a.position.y = b.y + Math.min(1, k * 2) * .75; a.rotation.z = -1.95 * ease(Math.min(1, k * 1.3)); } },
  { kind: 'clear', say: 'Rub a plate clean', how: 'Go round it with your thumb.', near: 1.9, sound: 'silt', flat: true, at: [[.02, .8, .28, .15], ...ring(7, .24, .8, .12, .6).map(([x, y, z, s]) => [x + .02, y, z + .28, s] as [number, number, number, number])], tint: SAND },
  { kind: 'pull', say: 'Ease it out', how: 'By the edges. Draw it up.', near: 1.8, sound: 'page', pose: up(.95, .55, .5, 0) },
  { kind: 'turn', say: 'Turn it round', how: 'Slide sideways.', near: 2.6, sound: 'wood', pose: (k, a) => { a.rotation.y = (a.userData.ry ??= a.rotation.y) + Math.PI * 1.05 * ease(k); } },
  { kind: 'pull', say: 'Try a corner', how: 'Give the blanket a tug.', near: 2.3, sound: 'page', spring: true, pose: (k, _a, m) => { if (m) { m.rotation.x = -.30 * Math.sin(Math.min(1, k) * 2.6); m.scale.y = 1 + .12 * Math.sin(k * 3.1); } } },
  { kind: 'hold', say: 'Put your ear to the post', how: 'Press, and keep still.', near: 2.2, sound: 'tick', pose: (k, _a, m) => { if (m) m.rotation.z = Math.sin(k * 40) * .012; } },
  { kind: 'clear', say: 'Brush the floor clear', how: 'Follow the worn place round.', near: 2.3, sound: 'silt', flat: true, at: [...ring(11, .62, .05, .24, .9), [0, .05, 0, .26], [.2, .06, .1, .2]], tint: SAND },
  { kind: 'turn', say: 'Open the book', how: 'Slide the cover across.', near: 1.8, sound: 'page', pose: lid('z', 2.6) },
  { kind: 'pull', say: 'Pick it up', how: 'Lift it to the light.', near: 1.7, sound: 'stone_up', pose: up(.95, .5, .9, .9) },
  { kind: 'pull', say: 'Lift the lid', how: 'Slide up.', near: 2.2, sound: 'wood', pose: lid('x', -1.75) },
  { kind: 'touch', say: 'Touch each front door', how: 'Seven of them, along the shelf.', near: 2.5, sound: 'glass', dots: true, at: [-.93, -.62, -.31, 0, .31, .62, .93].map((x) => [x, 0, .1, .1]) },
  { kind: 'pull', say: 'Take them out of the oilcloth', how: 'Slide up.', near: 1.9, sound: 'page', pose: up(.8, .5, .35, .3) },
  { kind: 'hold', say: 'Put your hands in the marks', how: 'Press and hold, and lean.', near: 2.3, sound: 'wood', palms: true, pose: (k, _a, m) => { if (m) m.rotation.y = -.10 * ease(k); } },
  { kind: 'clear', say: 'Wipe the glass', how: 'The black comes off on your sleeve.', near: 1.8, sound: 'silt', at: [[0, .34, .28, .15], [-.16, .28, .26, .13], [.16, .28, .26, .13], [-.12, .44, .24, .13], [.12, .44, .24, .13], [0, .18, .3, .12], [-.2, .14, .24, .11], [.2, .14, .24, .11]], tint: SOOT },
  { kind: 'turn', say: 'Give it a push', how: 'Slide it along the shelf.', near: 2, sound: 'cloth', pose: (k, a, _m, b) => { a.position.x = b.x + Math.sin(k * Math.PI) * .55; a.rotation.z = Math.sin(k * 14) * .13 * (1 - k * .5); a.position.y = b.y + Math.abs(Math.sin(k * 14)) * .04; } },
  { kind: 'rub', say: 'Scratch at the color', how: 'See if it comes off.', near: 2.6, sound: 'cloth', bits: '#E98B4A' },
  { kind: 'pull', say: 'Pull the rope tight', how: 'Slide down, and lean on it.', near: 2.2, sound: 'rope', down: true, pose: (k, a, m) => { if (m) { m.rotation.x = .5 * ease(k); m.position.y = (m.userData.y0 ??= m.position.y) - .08 * ease(k); } a.rotation.z = Math.sin(k * 20) * .012; } },
  { kind: 'turn', say: 'Try the empty hook', how: 'Slide sideways.', near: 2.3, sound: 'metal', pose: (k, _a, m) => { if (m) m.rotation.z = Math.sin(k * 9.4) * .8 * (1 - k * .8); } },
  { kind: 'turn', say: 'Twist the lid', how: 'Slide round and round.', near: 1.6, sound: 'metal', pose: (k, _a, m) => { if (!m) return; m.rotation.y = k * 7; const e = ease(clamp(k * 3 - 2, 0, 1)); m.position.y = (m.userData.y0 ??= m.position.y) + e * .32; m.position.x = (m.userData.x0 ??= m.position.x) + e * .42; } },
  { kind: 'pull', say: 'Unroll the last fold', how: 'Slide down. It takes both your arms.', near: 2.9, sound: 'cloth', down: true, pose: (k, a, _m, b) => { const s = .38 + .62 * ease(k); a.scale.set(1, s, 1); a.position.y = b.y + (1 - s) * 2.5; } },
  { kind: 'pull', say: 'Lift the glass off', how: 'Slide up, gently.', near: 1.9, sound: 'glass', pose: (k, a) => { const g = (a.userData.dome ??= (() => { const l: T.Object3D[] = []; a.traverse((n) => { if (n.userData.kind === 'glass') l.push(n); }); return l; })()) as T.Object3D[]; for (const m of g) { m.position.y = ease(k) * .8; m.position.x = ease(clamp(k * 2 - 1, 0, 1)) * .5; } } },
  { kind: 'turn', say: 'Spin the loose wheel', how: 'Slide it round.', near: 2.4, sound: 'wood', pose: (k, _a, m) => { if (m) m.rotation.x = k * 9; } },
  { kind: 'pull', say: 'Get your thumb under the wax', how: 'Slide up.', near: 1.9, sound: 'page', pose: (k, _a, m) => { if (m) { m.position.x = (m.userData.x0 ??= m.position.x) + ease(k) * .16; m.rotation.y = -.5 * ease(k); } } },
  { kind: 'clear', say: 'Dig with both hands', how: 'All round it. Keep going.', near: 2.6, sound: 'dig', at: [...ring(9, .85, .05, .4, .8), ...ring(8, .6, .42, .36, .85), ...ring(6, .36, .78, .32, .9), [0, 1.0, .1, .34]], tint: SAND, pose: (k, a) => { a.rotation.z = Math.sin(k * 9) * .05 * k; } },
];

export interface Speck { m: T.Mesh; p: T.Vector3; s: number; hp: number; gone: number }
const LUMP = (() => { const g = new T.SphereGeometry(1, 11, 8), p = g.attributes.position, v = new V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + Math.sin(v.x * 5 + v.y * 3) * .07 + Math.sin(v.z * 7 + v.x * 2) * .06; p.setXYZ(i, v.x * k, v.y * .62 * k, v.z * k); } g.computeVertexNormals(); return g; })();
/** heaps of sand, or a skin of soot, over the thing */
export function specks(act: Act, middle: T.Vector3, base: T.Vector3, on?: T.Object3D): Speck[] {
  const ray = new T.Raycaster(), rest = (x: number, y: number, z: number) => { if (!on || !act.flat) return y; ray.set(new V(x, 5, z), new V(0, -1, 0)); const q = ray.intersectObject(on, true).find((h) => h.face && h.face.normal.y > .3); return q ? q.point.y + .02 : y; };
  return (act.at ?? []).map(([x, y, z, s], i) => { const c = new T.Color(act.tint?.[i % act.tint.length] ?? '#F6D28A'); let geo: T.BufferGeometry = LUMP; if (!act.dots) { geo = LUMP.clone(); const n = geo.attributes.position.count, q = new Float32Array(n * 3); for (let u = 0; u < n; u++) c.toArray(q, u * 3); geo.setAttribute('color', new T.BufferAttribute(q, 3)); }
    const m = new T.Mesh(geo, act.dots ? new T.MeshBasicMaterial({ color: '#FFD98A', transparent: true, opacity: .55 }) : MAT.still), p = act.kind === 'clear' && !act.tint!.includes(SOOT[0]) ? new V(base.x + x, base.y + y, base.z + z) : new V(middle.x + x, act.dots ? middle.y + y : base.y + y, middle.z + z); p.y = rest(p.x, p.y, p.z); m.position.copy(p); m.scale.setScalar(s); m.rotation.y = i * 1.7; m.castShadow = m.receiveShadow = !act.dots; return { m, p, s, hp: 1, gone: 0 }; });
}

// Keeps every conversation readable: who stands where, where the camera goes for each line, and what has to get out of the way.
import * as T from 'three';
import { MAT } from '../render/clay'; import type { Actor } from '../render/models'; import { FEEL } from '../feel';
const V = T.Vector3; const PITCH = .40, clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));

/** a small crowd that fits a tall, narrow screen: staggered rows, going back. The first place is whoever leads. x, z from the middle */
const ROWS: [number, number][] = [[.5, -.5], [-.95, -1.25], [1.95, -1.4], [.35, -2.75], [-1.75, -2.9], [2.45, -3.2], [-.6, -4.3], [1.3, -4.6], [-2.4, -4.6]];
/** the Smalls are short, and stand in front */
const SHORT: [number, number] = [1.75, .55];
export const PLAYER_AT: [number, number] = [-1.75, .85];
/** First Tide: one long row to the water, front to back, everybody facing it */
const LINE: [number, number][] = [[-.55, .1], [.6, -.75], [1.7, -1.6], [-.75, -1.75], [.45, -2.7], [2.75, -2.6], [1.7, -3.7]];
/** round a fire or a big pot: a half ring, with nobody straight behind it */
const RING: [number, number][] = [[-2.15, .45], [1.9, .3], [-1.8, -1.0], [1.7, -1.3], [-1.35, -2.5], [.95, -2.9], [2.5, -2.8], [-.4, -4.0], [-2.7, -2.5]];
export const RINGED = ['soup', 'longNight'], RING_AT: [number, number] = [-2.45, 2.1], RING_SHORT: [number, number] = [1.6, 1.9];
export type Seat = { who: string; x: number; z: number; f: number };
/** a place for each of them round here, on ground that will take them */
export function seats(at: { x: number; z: number }, who: string[], ok: (x: number, z: number) => boolean, date = ''): Seat[] { const ring = RINGED.includes(date), rows = date === 'firstTide' ? LINE : ring ? RING : ROWS, me = ring ? RING_AT : PLAYER_AT;
  const out: Seat[] = [], taken: [number, number][] = [[at.x + me[0], at.z + me[1]]]; let row = 0;
  for (const w of who) {
    const s = w === 'smalls'; const want = s ? ring ? RING_SHORT : SHORT : rows[Math.min(rows.length - 1, row++)]; let best: [number, number] | null = null;
    for (const [dx, dz] of [[0, 0], [.5, 0], [-.5, 0], [0, .6], [0, -.6], [.9, .4], [-.9, .4], [.9, -.6], [-.9, -.6], [1.5, 0], [-1.5, 0], [0, 1.3], [1.6, 1], [-1.6, 1], [2.4, 0], [-2.4, 0]]) { const x = at.x + want[0] + dx, z = at.z + want[1] + dz; if (taken.every(([a, b]) => Math.hypot(a - x, b - z) > (s ? 1.5 : 1.2)) && ok(x, z)) { best = [x, z]; break; } }
    const [x, z] = best ?? [at.x + want[0], at.z + want[1]]; taken.push([x, z]); out.push({ who: w, x, z, f: Math.atan2(at.x - .3 - x, at.z + 3.2 - z) * .85 });
  }
  return out;
}

interface Body { o: T.Object3D; box: T.Box3; big: boolean; litter: boolean }
/** Whole things step out of the light. Nothing is ever sliced open to see past it. */
export class Clearing {
  private bodies: Body[] = []; private gone = new Set<T.Object3D>(); private fade: { m: T.Mesh; was: T.Material }[] = []; private k = 1; private to = 1; blocked = false;
  /** everything that could be in the way, measured once per conversation */
  start(roots: T.Object3D[], keep: Set<T.Object3D>, litter?: T.Object3D) { this.bodies = []; for (const r of roots) for (const o of r.children) { if (keep.has(o) || !o.visible || !(o as Actor).asset || (o as Actor).asset === 'ground' || (o as Actor).asset.startsWith('hill') || (o as Actor).asset.startsWith('cloud')) continue; const box = new T.Box3().setFromObject(o), s = box.getSize(new V()); if (s.x < .01) continue; this.bodies.push({ o, box, big: Math.max(s.x, s.y, s.z) > 4.6, litter: r === litter }); } }
  /** what the tide left lying about goes too, where a crowd is standing */
  sweep(at: { x: number; z: number }) { const l = this.bodies.filter((b) => b.litter && !this.gone.has(b.o) && Math.abs(b.o.position.x - at.x) < 3.4 && b.o.position.z > at.z - 5 && b.o.position.z < at.z + 2.2).map((b) => b.o); if (l.length) this.out(l); }
  /** make room between the camera and these people */
  room(cam: T.Vector3, who: T.Object3D[], near: { x: number; z: number; w: number } | null, extra: T.Object3D[] = []) {
    const pts: T.Vector3[] = []; for (const o of who) { const p = o.position; for (const [x, y] of [[0, 1.5], [0, .85], [-.5, 1.1], [.5, 1.1], [0, .3]]) pts.push(new V(p.x + x, p.y + y, p.z)); } const ray = new T.Ray(), hit = new V(); const hide: T.Object3D[] = []; this.blocked = false;
    const inWay = (b: T.Box3) => pts.some((q) => { const d = q.clone().sub(cam), L = d.length(); ray.origin.copy(cam); ray.direction.copy(d.divideScalar(L)); const h = ray.intersectBox(b, hit); return !!h && h.distanceTo(cam) < L - .42; });
    for (const b of this.bodies) { if (this.gone.has(b.o)) continue; if (inWay(b.box)) { if (b.big) this.blocked = true; else hide.push(b.o); } }
    for (const o of extra) if (!this.gone.has(o)) { const b = new T.Box3().setFromObject(o); if (inWay(b) || near && (Math.abs(o.position.x - near.x) < near.w && o.position.z > near.z - .7 && o.position.z < near.z + 9 || Math.abs(o.position.x - near.x) < near.w * .7 && o.position.z > near.z - 4.6 && o.position.z <= near.z - .7)) hide.push(o); }
    if (hide.length) this.out(hide);
  }
  /** would somebody standing here (moved by dx, dz) cover the face of whoever is talking? A shoulder in front of a sleeve is only a crowd */
  covers(cam: T.Vector3, see: T.Object3D[], o: T.Object3D, dx = 0, dz = 0): number {
    const b = new T.Box3().setFromObject(o), c = b.getCenter(new V()), s = b.getSize(new V()); c.x += dx; c.z += dz; s.x *= .68; s.z *= .5; s.y *= .94; c.y -= s.y * .03; b.setFromCenterAndSize(c, s); const ray = new T.Ray(), hit = new V();
    return see.reduce((most, q) => { const h = Math.min(1.75, (q.userData.tall as number) ?? 1.7), p = q.position; return Math.max(most, [[0, .86], [0, .62], [-.23, .74], [.23, .74]].filter(([x, y]) => { const d = new V(p.x + x * h, p.y + y * h, p.z + .1).sub(cam), L = d.length(); ray.origin.copy(cam); ray.direction.copy(d.divideScalar(L)); const i = ray.intersectBox(b, hit); return !!i && i.distanceTo(cam) < L - .3; }).length); }, 0);
  }
  hide(l: T.Object3D[]) { const n = l.filter((o) => !this.gone.has(o)); if (n.length) this.out(n); }
  /** is there a house between here and them? */
  walled(cam: T.Vector3, who: T.Object3D[]) { const ray = new T.Ray(), hit = new V(); return who.some((o) => [.5, 1.5].some((y) => { const d = new V(o.position.x, o.position.y + y, o.position.z).sub(cam), L = d.length(); ray.origin.copy(cam); ray.direction.copy(d.divideScalar(L)); return this.bodies.some((b) => { if (!b.big) return false; const h = ray.intersectBox(b.box, hit); return !!h && h.distanceTo(cam) < L - .42; }); })); }
  away(o: T.Object3D) { return this.gone.has(o); }
  private settle() { for (const f of this.fade) f.m.material = f.was; this.fade = []; if (this.to === 0) for (const o of this.gone) o.visible = false; }
  private swap(l: T.Object3D[]) { for (const o of l) o.traverse((n) => { const m = n as T.Mesh; if (m.isMesh && (m.material === MAT.clay || m.material === MAT.still || m.material === MAT.folk || m.material === MAT.leaf || m.material === MAT.ever)) { this.fade.push({ m, was: m.material as T.Material }); m.material = MAT.fade; } }); }
  private out(l: T.Object3D[]) { this.settle(); for (const o of l) this.gone.add(o); this.swap(l); this.k = 1; this.to = 0; }
  /** put these back at once: they have something to say */
  back(l: T.Object3D[]) { for (const o of l) if (this.gone.delete(o)) { o.visible = true; o.traverse((n) => { const i = this.fade.findIndex((f) => f.m === n); if (i >= 0) { this.fade[i].m.material = this.fade[i].was; this.fade.splice(i, 1); } }); } }
  end() { this.settle(); const l = [...this.gone]; for (const o of l) o.visible = true; this.gone.clear(); this.swap(l); this.k = 0; this.to = 1; this.bodies = []; }
  tick(dt: number) { if (!this.fade.length && this.k === this.to) return; this.k = clamp(this.k + Math.sign(this.to - this.k) * dt * 5, 0, 1); (MAT.fade as any).loc.uFade.value = this.k; if (this.k === this.to) this.settle(); }
}
/** where the camera will be once it has finished moving */
export const lens = (at: T.Vector3, zoom: number, pitch = PITCH) => { const D = FEEL.dist * zoom; return new V(at.x, at.y + 1.05 + Math.sin(pitch) * D, at.z + Math.cos(pitch) * D); };
/** how far back shows this much from side to side */
export const fit = (w: number) => w / (2 * Math.tan(FEEL.fov * Math.PI / 360) * Math.min(.62, innerWidth / innerHeight)) / FEEL.dist;
export { PITCH };

// What the tide leaves on the strandline. Four kinds, and four things a thumb can do: pull weed apart, draw a nail, rock a barrel, unwind a net.
import * as T from 'three';
import { Actor, has } from '../render/models';
import { dyeWeed, housePlate } from '../render/odd';
import { hash, Rng } from '../sim/rng';
import type { Loot } from '../sim/state';
import type { Bundle, Heap } from '../sim/plan';
import type { Game } from '../game';
import { Set3 } from './close'; import { GullShare, LOOT_LOOK as LOOK } from './gull';
const V = T.Vector3; type V3 = T.Vector3; const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));

/** what is written on the button, on the shore */
export const HEAP: Record<Heap, string> = { weed: 'Pull it apart', crate: 'Get the lid off', barrel: 'Rock the barrel', net: 'Unwind the net' };

/** the part they share: things come out, hang in the air for a moment, and are yours */
abstract class Washed extends Set3 {
  protected loot: { o: T.Object3D | null; p: V3; from: V3; l: Loot; t: number; got: boolean }[] = []; protected busy = 0; protected r: Rng; protected empty = false; private went = false;
  constructor(g: Game, public b: Bundle) { super(g, has('strandset') ? 'strandset' : 'sandflat'); this.r = new Rng(hash(g.save.seed, g.save.day, b.id)); }
  /** let out what lies in one place of the heap */
  protected give(i: number, from: V3, to?: V3, wait = 0) {
    const it = this.b.loot[i]; if (!it) return false; const id = it.k === 'glass' ? 'seaglass' + 'ABCDE'[(it.n + i) % 5] : it.k === 'find' || it.k === 'bottle' ? it.id : it.k === 'ing' ? LOOK[it.id] : ''; const a = this.r.range(0, 6.28), p = to ?? new V(Math.cos(a) * .9, 0, Math.sin(a) * .6 + .3);
    let o: T.Object3D | null = null; if (it.k === 'part') o = this.g.partMesh(it.id, 1); else if (it.k === 'plate') o = housePlate(+it.id); else if (id && has(id)) o = new Actor(id); if (o) { o.position.copy(from); o.scale.setScalar(.01); this.scene.add(o); } this.loot.push({ o, p, from: from.clone(), l: it, t: -wait, got: false }); if (it.k !== 'glass') this.busy = Math.max(this.busy, .5 + wait); return true;
  }
  tick(dt: number) {
    this.busy = Math.max(0, this.busy - dt);
    for (const q of this.loot) { q.t += dt; if (q.t < 0) continue; const small = q.l.k === 'glass'; if (q.o) { const k = Math.min(1, q.t / .42); q.o.position.lerpVectors(q.from, q.p, k); q.o.position.y = Math.max(.3, q.from.y * (1 - k) + .3) + Math.sin(k * Math.PI) * 1.05 + (k >= 1 ? .35 + Math.sin(this.t * 3) * .06 : 0); q.o.rotation.y = Math.floor(this.t * 12) / 12 * 1.4; q.o.scale.setScalar(Math.max(.01, Math.min(1, k * 1.6) * (small ? 1.6 : 1.15))); }
      if (!q.got && q.t > (small ? .6 : 1.05)) { q.got = true; const s = this.scr(q.p.clone().setY(.8)); if (q.o) this.scene.remove(q.o); this.g.takeLoot(q.l, s.x, s.y); } }
    this.gull?.tick(dt); this.move1(dt); if (this.empty && this.busy <= 0 && this.loot.every((q) => q.got) && !this.done) { if (this.b.two && !this.gull) { const two = this.b.two; this.eyeT = new V(0, .75, 1.75); this.zoomT = Math.min(1, 6.4 / this.minH); this.gull = new GullShare(this.g, this.scene, two, (t, sub) => this.goal(t, sub), (p) => this.scr(p), () => { this.shared = true; }); return; } if (this.gull && !this.shared) return; this.done = true; if (!this.went) { this.went = true; this.g.save.flags['did_' + (this.b.kind ?? 'weed')] = 1; setTimeout(() => this.g.bundleDone(this.b), 420); } }
  }
  private gull: GullShare | null = null; private shared = false;
  /** a tap that belongs to the gull, not to the heap */ protected gulled(x: number, y: number) { if (!this.gull) return false; this.gull.tap(x, y); return true; }
  protected knew() { return !!this.g.save.flags['did_' + (this.b.kind ?? 'weed')]; }
  /** odds and ends lying round it, so that no two look alike */
  protected litter(n: number, x: number, z: number, open = false) { const J = ['driftA', 'driftB', 'float', 'shellA', 'shellC', 'shellE', 'dulse', 'lettuce', 'thongweed', 'hook', 'coralline', 'mussels', 'driftC', 'shellF', 'kelpB'].filter(has), r = this.r; for (let i = 0; i < n; i++) { const o = new Actor(r.pick(J), true), s = new T.Box3().setFromObject(o).getSize(new V()), k = r.range(.55, 1.05) / Math.max(s.x, s.y, s.z), an = open ? r.range(-3.7, .55) : r.range(0, 6.28); o.scale.setScalar(k); o.position.set(Math.cos(an) * x, this.top(Math.cos(an) * x, Math.sin(an) * z) - .03, Math.sin(an) * z); o.rotation.set(r.range(-.2, .2), r.range(0, 6.28), r.range(-.25, .25)); this.scene.add(o); } }
  protected abstract move1(dt: number): void;
}

/** things that have been let go of fly off, turn over, and are gone */
interface Off { n: T.Object3D; v: V3; w: V3; t: number }
const fly = (l: Off[], dt: number) => { for (const q of l) { q.t += dt; q.v.y -= 9 * dt; q.n.position.addScaledVector(q.v, dt); q.n.rotation.x += q.w.x * dt; q.n.rotation.y += q.w.y * dt; q.n.rotation.z += q.w.z * dt; if (q.t > 1.1) q.n.visible = false; } };

export class Weed extends Washed {
  private a: Actor | null; private layers: { n: T.Object3D; i: number; gone: number; hits: number }[] = []; private off: Off[] = []; private s0: { x: number; y: number } | null = null; private left = 6;
  constructor(g: Game, b: Bundle) {
    super(g, b); this.width = 3.7; this.minH = 7.9; this.look.set(0, .3, .1); this.a = has('bundle') ? new Actor('bundle') : null; const r = this.r;
    if (this.a) { const a = this.a; a.rotation.y = Math.sin(b.x) * .5; this.scene.add(a); dyeWeed(a, r.int(0, 4), r.range(.25, .7)); a.scale.set(1.25 * r.range(.86, 1.14), 1.25 * r.range(.84, 1.2), 1.25 * r.range(.88, 1.12)); for (let i = 1; i <= 6; i++) { const n = a.part('l' + i); if (n) { n.rotation.y += r.range(-.5, .5); n.scale.multiplyScalar(r.range(.88, 1.14)); } } for (let i = 6; i >= 1; i--) { const n = a.part('l' + i); if (n) this.layers.push({ n, i: 6 - i, gone: 0, hits: i % 3 === 0 ? 2 : 1 }); } }
    this.litter(r.int(2, 4), 1.75, 1.15); this.left = Math.max(1, this.layers.length); this.goal('Pull it apart', this.knew() ? '' : 'Swipe the weed away, one piece at a time.');
  }
  protected move1(dt: number) { fly(this.off, dt); }
  private pull(dx: number, dy: number) {
    const l = this.layers.find((q) => !q.gone); if (!l || this.busy > 0) return; l.hits--; const m = Math.hypot(dx, dy) || 1; if (l.hits > 0) { l.n.position.x += dx / m * .15; l.n.rotation.z += .15; this.g.sfx('brush', { gain: .6, pitch: .7 }); this.shake = .08; this.g.ui.pop(innerWidth / 2, innerHeight * .4, 'It is coming. Once more', '#FFE9C8'); return; }
    const ry = -(this.a?.rotation.y ?? 0), vx = dx / m * 6, vz = dy / m * 6; l.gone = 1; this.off.push({ n: l.n, v: new V(vx * Math.cos(ry) + vz * Math.sin(ry), 3.4, -vx * Math.sin(ry) + vz * Math.cos(ry)), w: new V(4, 0, 3), t: 0 }); this.left--; this.busy = .16; this.g.sfx('pick', { pitch: .8 + l.i * .06 }); this.g.sfx('brush', { gain: .5 }); this.burst(new V(0, .5, 0), 5, '#B99A5E', { up: 1.6, g: 5, s: .08 }); this.give(l.i, new V(0, .3, 0)); if (this.left <= 0) this.empty = true;
  }
  down(x: number, y: number) { if (this.gulled(x, y)) return; this.s0 = { x, y }; } move(x: number, y: number) { const s = this.s0; if (!s) return; if (Math.hypot(x - s.x, y - s.y) > 46) { this.pull(x - s.x, y - s.y); this.s0 = null; } } up(x: number, y: number) { if (this.s0 && Math.hypot(x - this.s0.x, y - this.s0.y) < 14 && !this.knew()) this.goal('Pull it apart', 'Swipe across it, like brushing crumbs off a table.'); this.s0 = null; }
}

/** three boards, two nails to a board. A nail comes out for a slow hand and bites for a quick one */
export class Crate extends Washed {
  crate: Actor; board = 0; pull = 0; private held = false; private y0 = 0; private p0 = 0; private want = 0; private ly = 0; private fast = 0; private tick0 = 0; private slip = 0; private off: Off[] = []; private rest: { p: T.Object3D; n: T.Object3D; py: number; ny: number; s: number }[] = [];
  constructor(g: Game, b: Bundle) {
    super(g, b); this.width = 3.3; this.minH = 7; this.look.set(0, .35, .25); this.pitch = .92; const a = (this.crate = new Actor('washCrate')), r = this.r; a.scale.setScalar(1.22); a.position.y = -.12; a.rotation.set(.05, r.range(-.3, .3), r.range(-.05, .05)); this.scene.add(a);
    for (const i of [3, 2, 1]) { const p = a.part('p' + i)!, n = a.part('n' + i)!; this.rest.push({ p, n, py: p.position.y, ny: n.position.y, s: i === 2 ? -1 : 1 }); } this.litter(r.int(2, 4), 1.9, 1.5, true); this.goal('Get the lid off', this.knew() ? '' : 'Draw the nails: thumb down, then slowly up.');
  }
  private get at() { const q = this.rest[this.board]; return q ? this.crate.localToWorld(q.n.position.clone().setY(q.ny + .15)) : new V(0, .8, 0); }
  protected override hint() { return this.board < 3 && !this.held && this.t > (this.knew() ? 6 : .6) && !this.empty ? { k: 'up' as const, p: this.at } : null; }
  /** where a patient finger would be: for the player that plays by itself */
  aiming(dt: number) { if (this.busy > 0 || this.board > 2) return null; const s = this.scr(this.at); this.auto = this.held ? this.auto + dt * 125 : 0; return { x: s.x, y: this.held ? this.y0 - this.auto : s.y }; } acting = true; private auto = 0;
  protected move1(dt: number) {
    fly(this.off, dt); const q = this.rest[this.board]; if (!q) return; this.slip = Math.max(0, this.slip - dt); this.fast *= Math.exp(-dt * 5); if (!this.held) this.want = Math.max(this.pull > .8 ? this.pull : 0, this.want - dt * .5);
    this.pull += clamp(this.want - this.pull, -dt * 3, dt * 1.5); const k = Math.floor(this.t * 12) / 12, sh = this.held && this.pull > .1 ? Math.sin(k * 61) * .006 : 0; q.n.position.y = q.ny + this.pull * .27; q.p.rotation.z = q.s * this.pull * .3 + sh; q.n.rotation.z = sh * 6;
    const n = Math.floor(this.pull * 9); if (n > this.tick0) { this.g.sfx('creak', { pitch: .82 + n * .05, gain: .55 + n * .04 }); this.shake = .02 + n * .004; } this.tick0 = n;
    if (this.pull >= .985) this.open(q);
  }
  private open(q: { p: T.Object3D; n: T.Object3D; s: number }) {
    const i = this.board, up = this.at; this.board++; this.pull = this.want = this.tick0 = 0; this.held = false; this.busy = .55; this.shake = .16; this.g.sfx('nail'); this.off.push({ n: q.n, v: new V(q.s * 1.2, 4.6, .8), w: new V(5, 0, 9), t: 0 }, { n: q.p, v: new V(-q.s * 1.6, 3.9, i === 2 ? -3.4 : 2.2), w: new V(i === 2 ? -3 : 3, 0, q.s * 3), t: 0 }); this.burst(up, 5, '#E8CB8A', { up: 1.8, g: 5, s: .07 });
    const z = [.4, 0, -.38][i]; let w = .12; for (const j of [i * 2, i * 2 + 1]) if (this.give(j, new V(j % 2 ? .4 : -.4, .55, z), new V((j % 2 ? .75 : -.75) + this.r.range(-.1, .1), 0, z * .8 + .35), w)) w += .28; if (this.board > 2) this.empty = true;
  }
  down(x: number, y: number) { if (this.gulled(x, y)) return; if (this.busy > 0 || this.board > 2) return; this.held = true; this.y0 = this.ly = y; this.p0 = this.pull; }
  move(_x: number, y: number) {
    if (!this.held) return; const d = this.ly - y; this.ly = y; this.fast = this.fast * .82 + Math.max(0, d); this.want = clamp(this.p0 + (this.y0 - y) / 150, 0, 1);
    if (this.fast > (this.g.save.set.slow ? 110 : 62) && this.pull < .8) { this.held = false; this.want = this.pull = Math.min(this.pull, .22); this.slip = .5; this.tick0 = 0; this.fast = 0; this.shake = .14; this.g.sfx('knock', { pitch: 1.3 }); const s = this.scr(this.at); this.g.ui.pop(s.x, s.y - 30, this.r.pick(['It bit. Slower', 'Too quick for it', 'It wants asking twice']), '#FFE9C8'); }
  }
  up() { this.held = false; }
}

/** heavy, round, and with something loose in it. It has its own time, and only gives when you push in it */
export class Barrel extends Washed {
  body: Actor; a = 0; v = 0; private held = false; private x0 = 0; private a0 = 0; private aim = 0; private peak = 0; private side = 0; shook = 0; private roll: T.Object3D; private plug: T.Object3D | null; private off: Off[] = []; private slid = 0; private yaw: number; private near = false;
  constructor(g: Game, b: Bundle) {
    super(g, b); this.width = 3.8; this.minH = 7.4; this.look.set(0, .5, .45); this.pitch = .62; const a = (this.body = new Actor('washBarrel')), r = this.r; a.scale.setScalar(1.18); this.yaw = r.range(-.16, .16); a.rotation.set(.04, this.yaw, 0); a.position.set(0, -.1, -.2); this.scene.add(a); this.roll = a.part('roll')!; this.plug = a.part('plug') ?? null; this.roll.rotation.z = r.range(-.5, .5); this.a0r = this.roll.rotation.z; this.litter(r.int(2, 3), 1.9, 1.7, true);
    this.goal('Rock it', this.knew() ? '' : 'Push it, let it come back, and push again.');
  }
  private a0r = 0;
  protected override hint() { return this.shook === 0 && !this.held && this.t > (this.knew() ? 6 : .6) && Math.abs(this.a) < .2 ? { k: 'side' as const, p: new V(0, 1, .6) } : null; }
  aiming(dt: number) { void dt; if (this.empty) return null; if (!this.held) return { x: 195, y: 430 }; const w = this.v >= 0 ? 1 : -1; return { x: 195 + w * 150, y: 430 }; } acting = true;
  protected move1(dt: number) {
    fly(this.off, dt); const st = 2; for (let i = 0; i < st; i++) { const h = dt / st; let f = -26 * Math.sin(this.a) - .62 * this.v; if (this.held) f += clamp((this.aim - this.a) * 16, -7.6, 7.6); this.v += f * h; this.a = clamp(this.a + this.v * h, -1.35, 1.35); if (Math.abs(this.a) >= 1.35) this.v *= -.3; }
    const q = Math.abs(this.a); if (q > this.peak) this.peak = q; if (Math.sign(this.a) !== this.side && q > .02) { this.side = Math.sign(this.a); if (this.peak > .3) { this.g.sfx('knock', { pitch: .8 + this.peak * .25, gain: .3 + this.peak * .5 }); this.shake = this.peak * .05; } this.near = this.peak > .68; this.peak = 0; }
    this.body.position.x = this.a * .66 * 1.18; this.body.position.y = -.1 + .05 * this.a * this.a; this.roll.rotation.z = this.a0r - this.a; if (this.plug) this.plug.rotation.z = -this.a; this.slid += (this.a - this.slid) * Math.min(1, dt * 6);
    if (q > (this.g.save.set.slow ? .8 : .94) && this.busy <= 0 && !this.empty && this.b1 !== Math.sign(this.a)) this.spill(); if (q < .3) this.b1 = 0;
  }
  private b1 = 0;
  private spill() {
    const s = Math.sign(this.a), i = this.shook++; this.b1 = s; this.busy = .4; this.g.sfx('knock', { pitch: 1.05 }); this.g.sfx('pop', { pitch: .7 }); this.shake = .14; const m = this.body.localToWorld(new V(0, .6, .95)); this.burst(m, 6, '#C9A06A', { up: 1.4, g: 5, s: .07 });
    if (this.plug && i === 0) { this.off.push({ n: this.plug, v: new V(s * 1.4, 2.6, 3.4), w: new V(6, 0, s * 4), t: 0 }); this.plug = null; } let w = 0, any = false; for (const j of [i * 2, i * 2 + 1]) if (this.give(j, m, new V(s * (.35 + (j % 2) * .75) + this.r.range(-.1, .1), 0, 1.75 + (j % 2) * .25), w)) { w += .25; any = true; } if (!any) { const q = this.scr(m); this.g.ui.pop(q.x, q.y, this.r.pick(['Sand', 'Only sea', 'A small sigh']), '#FFE9C8'); } if (this.shook > 2) this.empty = true; else if (i === 0) this.goal('Rock it', 'There is more. You can hear it.');
  }
  down(x: number, y: number) { if (this.gulled(x, y)) return; this.held = true; this.x0 = x; this.a1 = this.a; this.aim = this.a; } private a1 = 0;
  move(x: number) { if (this.held) this.aim = clamp(this.a1 + (x - this.x0) / 92, -1.5, 1.5); }
  up() { this.held = false; if (this.near && this.shook === 0 && !this.knew()) this.goal('Rock it', 'Nearly. Push as it comes back.'); }
}

/** round and round, and it does not matter which way as long as you keep to it */
export class NetBall extends Washed {
  ball: Actor; turns = 0; private held = false; private an = 0; private sum = 0; private way = 0; private lit = 0; private loops: T.Object3D[] = []; private off: Off[] = []; private end: T.Object3D | null; private core: T.Object3D; private spin = 0; private open = 0; private e0 = 0; private wrong = 0;
  constructor(g: Game, b: Bundle) {
    super(g, b); this.width = 3.7; this.minH = 7.4; this.look.set(0, .5, .2); this.pitch = 1.0; const a = (this.ball = new Actor('washNet')), r = this.r; a.scale.setScalar(1.28); a.position.y = -.06; a.rotation.y = r.range(-.4, .4); this.scene.add(a); for (let i = 1; i <= 5; i++) this.loops.push(a.part('t' + i)!); this.end = a.part('end') ?? null; if (this.end) this.end.position.y += .07; this.core = a.part('ball')!; this.litter(r.int(2, 3), 1.9, 1.7, true); this.goal('Find the end', this.knew() ? 'And go round.' : 'Take hold, and go round and round it.');
  }
  private get mid() { return this.scr(new V(0, .75, 0)); }
  protected override hint() { if (this.held || this.empty || this.turns > 0 || this.t < (this.knew() ? 6 : .6)) return null; const a = this.t * 2.4; return { k: 'rub' as const, p: new V(Math.cos(a) * 1.35, .5, Math.sin(a) * 1.35) }; }
  aiming(dt: number) { if (this.empty) return null; this.auto += dt * 6.4; const m = this.mid; return { x: m.x + Math.cos(this.auto) * 105, y: m.y + Math.sin(this.auto) * 92 }; } acting = true; private auto = 0;
  protected move1(dt: number) {
    fly(this.off, dt); const l = this.loops[this.turns], p = clamp(Math.abs(this.sum) / 5.9, 0, 1); this.spin *= Math.exp(-dt * 5); const k = Math.floor(this.t * 12) / 12;
    if (l) { l.scale.set(1 + p * .34, 1, 1 + p * .34); l.rotation.y = -this.sum * .55; l.position.y = this.y0(l) + p * .16; } this.core.rotation.y = this.sum * .12 + Math.sin(k * 30) * this.spin * .012; if (this.end) this.end.rotation.y = -this.sum * .9;
    if (this.empty) { this.open = Math.min(1, this.open + dt * 2.6); const o = this.open, e = 1 + Math.sin(Math.min(1, o) * Math.PI) * .12; this.core.scale.set((1 + o * .42) * e, 1 - o * .72, (1 + o * .42) * e); }
  }
  private ys = new Map<T.Object3D, number>(); private y0(o: T.Object3D) { if (!this.ys.has(o)) this.ys.set(o, o.position.y); return this.ys.get(o)!; }
  private loose() {
    const l = this.loops[this.turns], i = this.turns++, w = this.way || 1; this.sum = 0; this.lit = 0; this.busy = .12; this.shake = .05; this.g.sfx('brush', { pitch: .85 + i * .07 }); this.g.sfx('pick', { pitch: .8 + i * .08 }); if (this.end && i === 0) { this.off.push({ n: this.end, v: new V(w * 3, 3, 2), w: new V(0, w * 5, 3), t: 0 }); this.end = null; } this.off.push({ n: l, v: new V(w * 4.6 * (i % 2 ? -1 : 1), 3.6, 1.2), w: new V(2, w * 6, 2), t: 0 });
    const a = this.r.range(-.9, .9), to = (d: number) => new V(Math.sin(a + d) * 1.5, 0, Math.cos(a + d) * 1.2 + .2); if (this.turns < 5) this.give(i, new V(0, 1.1, .3), to(0)); else { this.empty = true; this.shake = .12; this.g.sfx('fit'); this.burst(new V(0, .5, 0), 8, '#7CC4C2', { up: 1.5, g: 4, s: .07 }); this.give(4, new V(-.2, .6, 0), new V(-.8, 0, .7), .1); this.give(5, new V(.2, .6, 0), new V(.8, 0, .6), .4); this.busy = Math.max(this.busy, .6); }
  }
  private angle(x: number, y: number) { const m = this.mid; return Math.atan2((y - m.y) * 1.15, x - m.x); }
  down(x: number, y: number) { if (this.gulled(x, y)) return; if (this.empty) return; this.held = true; this.an = this.angle(x, y); }
  move(x: number, y: number) {
    if (!this.held || this.empty) return; const m = this.mid; if (Math.hypot(x - m.x, y - m.y) < 22) { this.an = this.angle(x, y); return; } const a = this.angle(x, y); let d = a - this.an; if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; this.an = a; if (Math.abs(d) > 1.6) return; this.way ||= Math.abs(this.sum + d) > .5 ? Math.sign(this.sum + d) : 0; if (this.way && Math.sign(d) !== this.way) { this.wrong -= d * this.way; if (this.wrong > 2.4) { this.way = -this.way; this.wrong = 0; this.sum = 0; this.lit = 0; } return; } this.wrong = Math.max(0, this.wrong - Math.abs(d)); this.sum += d; this.spin = Math.min(1, this.spin + Math.abs(d));
    const n = Math.floor(Math.abs(this.sum) / .74); if (n > this.lit) { this.lit = n; this.g.sfx('sweep', { gain: .34, pitch: .9 + n * .05 }); } if (Math.abs(this.sum) >= 5.9 && this.busy <= 0) this.loose();
  }
  up() { this.held = false; }
}
/** the right way in for each */
export function strand(g: Game, b: Bundle): Set3 { const k = b.kind; return k === 'crate' && has('washCrate') ? new Crate(g, b) : k === 'barrel' && has('washBarrel') ? new Barrel(g, b) : k === 'net' && has('washNet') ? new NetBall(g, b) : new Weed(g, b); }
/** what lies on the shore for it */
export const heapModel = (b: Bundle) => ({ weed: 'bundle', crate: 'washCrate', barrel: 'washBarrel', net: 'washNet' })[b.kind ?? 'weed'];

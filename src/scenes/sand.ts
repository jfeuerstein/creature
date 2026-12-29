// Under the sand, and four ways of asking. A cockle spits, a razor clam wants salt, a lugworm lies along a line, and a hopper will not keep still.
import * as T from 'three';
import type { Game } from '../game';
import type { Spot } from '../sim/plan';
import { FEEL } from '../feel';
import { creatureAct } from '../render/puppet';
import { Actor, has } from '../render/models';
import { Rng } from '../sim/rng';
import { Dig, dug, ground, Meeting } from './close';
const V = T.Vector3; const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)); const ease = (t: number) => t * t * (3 - 2 * t);

const WET = new T.CircleGeometry(1, 14).rotateX(-Math.PI / 2), WETM = new T.MeshBasicMaterial({ color: '#5A3520', transparent: true, opacity: .55, depthWrite: false });
/** the spade, the holes it leaves, and what happens when there is nobody home */
abstract class Sand extends Meeting {
  protected r: Rng; private spade: Actor | null; private dig = 0; private dug1: (() => void) | null = null; private holes: T.Object3D[] = []; protected spot0 = new V(); protected known: boolean;
  constructor(g: Game, s: Spot, sub: string, title = '') {
    super(g, s, ground('sandflat', s)); this.r = new Rng(s.seed); this.pitch = 1.08; this.look.z = -.1; this.known = !!g.save.cre[s.c]; this.spade = has('spade') ? new Actor('spade') : null; if (this.spade) { this.spade.visible = false; this.scene.add(this.spade); } this.pips(g.chances); const n = g.save.flags['sand_' + s.c] ?? 0; this.goal(title || g.text.sign(s.c), n < 3 ? sub : '');
  }
  protected learned() { const f = this.g.save.flags, k = 'sand_' + this.spot.c; f[k] = (f[k] ?? 0) + 1; }
  protected on(id: string, x: number, z: number, k = 1, turn = 0) { const a = new Actor(id, true); a.position.set(x, this.top(x, z) + .01, z); a.rotation.y = turn; a.scale.setScalar(k); this.scene.add(a); return a; }
  /** a spade goes in at a place; what it finds is decided when it lands */
  protected spadeAt(p: T.Vector3, then: () => void) { if (this.dig > 0) return; this.spot0.copy(p); this.dig = .26; this.dug1 = then; }
  protected get digging() { return this.dig > 0; }
  protected hole(x: number, z: number, k = .52) { const h = has('digHole') ? dug(k) : new T.Group(); h.position.set(x, this.top(x, z) - .03, z); h.rotation.y = x * 2 + z; this.scene.add(h); this.holes.push(h); return h; }
  protected miss(p: T.Vector3, say: string) { this.pips(this.calmPips - 1); const q = this.scr(p); this.g.ui.pop(q.x, q.y - 30, say, '#FFD9C0'); if (this.calmPips <= 0) { this.over = true; this.goal('Too deep to follow now'); this.burst(p, 6); setTimeout(() => this.finish({ ok: false, calm: 0, stay: 0 }), 1300); } }
  protected up1(x: number, z: number) { this.learned(); this.g.sfx('meet'); this.startLook(new V(x, .12, z)); }
  play(dt: number) {
    if (this.loupe || this.over) { for (const q of this.holes) if (q.visible) { q.scale.multiplyScalar(Math.exp(-dt * 7)); q.position.y -= dt * .3; if (q.scale.x < .06) q.visible = false; } if (this.spade) this.spade.visible = false; this.tidy(dt); return; }
    if (this.dig > 0) { this.dig -= dt; const k = clamp(this.dig / .26, 0, 1); if (this.spade) { this.spade.visible = true; this.spade.position.set(this.spot0.x + .15, .1 + k * 1.6, this.spot0.z + .55 + k * .4); this.spade.rotation.set(-.5 - k * .5, .2, 0); } if (this.dig <= .1 && this.dug1) { const f = this.dug1; this.dug1 = null; this.burst(this.spot0.clone().setY(.2), 9, '#C9A172', { up: 2, r: 1.4, g: 5, s: .13 }); this.g.sfx('dig'); this.shake = .12; f(); } } else if (this.spade?.visible) { this.dig -= dt; this.spade.position.y += dt * 1.5; if (this.dig < -.35) this.spade.visible = false; }
    this.live(dt);
  }
  protected tidy(_dt: number) {} protected abstract live(dt: number): void;
  acting = true; abstract aiming(dt: number): { x: number; y: number } | null;
}

/** a bed of dimples. When a cockle shuts, it spits. One of them spits higher than the rest */
export class Cockles extends Sand {
  private beds: { x: number; z: number; a: Actor }[] = []; private who = 0; private wait = 1; private jet = 0; private hits = 0; private round = 0; private jets: T.Mesh[] = []; private shown = 0; private need: number;
  constructor(g: Game, s: Spot) {
    super(g, s, 'Cockles spit when they shut. Dig under the highest.'); this.need = this.known ? 2 : 3; const pts: [number, number][] = []; for (let i = 0; i < 90 && pts.length < 7; i++) { const p: [number, number] = [this.r.range(-1.45, 1.45), this.r.range(-2, 1.7)]; if (pts.every((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) > .98)) pts.push(p); }
    pts.forEach(([x, z]) => this.beds.push({ x, z, a: this.on('dimple', x, z, 1.35, this.r.range(0, 6)) })); this.who = this.r.int(0, this.beds.length - 1); const m = new T.MeshStandardMaterial({ color: '#DDF6F4', roughness: .1, transparent: true, opacity: .82 }); for (let i = 0; i < 3; i++) { const q = new T.Mesh(new T.CylinderGeometry(.05, .1, 1, 8).translate(0, .5, 0), m); q.visible = false; this.scene.add(q); this.jets.push(q); }
  }
  protected live(dt: number) {
    this.wait -= dt; if (this.wait <= 0) { this.wait = (this.known ? 1.5 : 1.85) * (this.g.save.set.slow ? 1.35 : 1); this.jet = .7; this.round++; this.shown = 1; const o = this.r.shuffle(this.beds.map((_, i) => i).filter((i) => i !== this.who)).slice(0, 2); [this.who, ...o].forEach((i, j) => { const b = this.beds[i], m = this.jets[j]; if (!b) { m.visible = false; return; } m.position.set(b.x, this.top(b.x, b.z), b.z); m.userData.h = j ? [.4, .62][j - 1] + Math.min(.3, this.hits * .14) : 1.75; m.visible = true; this.burst(new V(b.x, .15 + (j ? .3 : 1.5), b.z), j ? 3 : 9, '#E4F8F6', { up: j ? 1 : 1.8, r: j ? .4 : .8, s: j ? .07 : .11, g: 6, l: .7 }); }); this.g.sfx('squirt', { gain: .7 }); }
    this.jet = Math.max(0, this.jet - dt); const k = Math.floor(this.jet * 12) / 12 / .7, h = Math.sin(clamp(1 - k, 0, 1) * Math.PI) ** .6; for (const m of this.jets) { m.scale.set(1, Math.max(.01, (m.userData.h ?? .3) * h), 1); if (this.jet <= 0) m.visible = false; }
    this.beds.forEach((b, i) => { const n = i === this.who && this.jet > 0 ? 1 + h * .3 : 1; b.a.scale.set(1.35 * n, 1.35, 1.35 * n); });
  }
  protected override tidy() { for (const m of this.jets) m.visible = false; }
  protected override hint() { const b = this.beds[this.who]; return this.g.save.flags.sand_commonCockle || !this.shown || this.hits || this.loupe || this.over || !b ? null : { k: 'tap' as const, p: new V(b.x, .15, b.z) }; }
  pd(x: number, y: number) {
    if (this.over || this.digging) return; const p = this.floorAt(x, y, .1), i = this.beds.reduce((a, b, j) => (Math.hypot(b.x - p.x, b.z - p.z) < Math.hypot(this.beds[a].x - p.x, this.beds[a].z - p.z) ? j : a), 0), b = this.beds[i]; if (!b || Math.hypot(b.x - p.x, b.z - p.z) > .85) return;
    this.spadeAt(new V(b.x, .1, b.z), () => { this.hole(b.x, b.z, .46); b.a.visible = false; this.beds.splice(i, 1); const q = this.scr(new V(b.x, .2, b.z)); if (i !== this.who) { if (i < this.who) this.who--; this.miss(new V(b.x, .2, b.z), 'Nobody home'); return; } this.hits++; this.g.sfx('star', { pitch: .9 + this.hits * .15 }); if (this.hits >= this.need || this.beds.length < 2) { this.g.ui.pop(q.x, q.y - 30, 'Got it'); this.up1(b.x, b.z); return; } this.g.ui.pop(q.x, q.y - 30, 'It has gone next door'); this.who = this.r.int(0, this.beds.length - 1); this.jet = 0; this.wait = .55; });
  }
  aiming() { const b = this.beds[this.who]; if (this.loupe || this.over || !b || !this.shown || this.digging || this.wait > 1.3) return null; return Math.floor(this.t * 5) % 2 ? this.scr(new V(b.x, .1, b.z)) : null; }
}

/** the razor clam as it was sculpted lies a little askew: this is the way it points, breathing end first */
const LIE = new V(-.394, .042, -.918).normalize();
/** a keyhole. A pinch of salt, and it comes up to complain; then it is a matter of who is more patient */
export class Razor extends Sand {
  private kx = 0; private kz = -.15; private key: Actor; private jar: Actor | null; private salt = 0; private need: number; private shake1 = 0; private rise = 0; private pull = 0; private held = false; private y0 = 0; private p0 = 0; private want = 0; private tug = 0; private next = 1.1; private slip = 0; private grains: T.Vector3[] = []; private st: 'salt' | 'draw' | 'out' = 'salt'; private base = .1; private bot = 0; private tick0 = 0; private long = 1.5; private tip = .7; private upright = new T.Quaternion(); private off = new V();
  constructor(g: Game, s: Spot) { super(g, s, 'Salt first. Tap the keyhole.'); this.need = this.known ? 2 : 3; this.kx = this.r.range(-.5, .5); this.base = this.top(this.kx, this.kz) + .06; this.key = this.on('keyhole', this.kx, this.kz, 1.9, .3); this.jar = has('jarSalt') ? new Actor('jarSalt') : null; this.zoomT = this.zoom = .54; this.pitch = .92; this.eyeT = new V(this.kx * .5, .45, this.kz + .25); { const a = this.animal; a.quaternion.setFromUnitVectors(LIE, new V(0, 1, 0)); this.upright.copy(a.quaternion); a.position.set(0, 0, 0); a.updateMatrixWorld(true); const b = new T.Box3().setFromObject(a); this.long = b.max.y - b.min.y; this.tip = b.max.y; this.off.set((b.min.x + b.max.x) / 2, 0, (b.min.z + b.max.z) / 2); a.quaternion.identity(); } if (this.jar) { const z = new T.Box3().setFromObject(this.jar).getSize(new V()); this.jar.scale.setScalar(.62 / z.y); this.jar.position.set(this.kx + .95, this.top(this.kx + .95, .75), .75); this.scene.add(this.jar); } }
  private get at() { return new V(this.kx, .2 + this.long * (this.rise * .2 + this.pull * .7), this.kz); }
  protected live(dt: number) {
    const k12 = Math.floor(this.t * 12) / 12; this.shake1 = Math.max(0, this.shake1 - dt); this.slip = Math.max(0, this.slip - dt);
    if (this.jar) { const to = this.shake1 > 0 ? new V(this.kx + .34, 1.15 + Math.sin(k12 * 34) * .08, this.kz + .1) : new V(this.kx + .95, this.top(this.kx + .95, .75), .75); this.jar.position.lerp(to, 1 - Math.exp(-dt * 14)); this.jar.rotation.z += ((this.shake1 > 0 ? 2.2 : 0) - this.jar.rotation.z) * (1 - Math.exp(-dt * 14)); if (this.shake1 > .1 && Math.random() < dt * 40) this.burst(new V(this.kx + .02, .95, this.kz + .05), 1, '#FFFFFF', { up: -.4, r: .14, s: .035, g: 7, l: .5 }); }
    const a = this.animal, L = this.long; if (this.st !== 'salt') {
      this.rise = Math.min(1, this.rise + dt * 3.4); a.visible = true; this.next -= dt; if (this.next <= 0) { this.next = this.r.range(1.5, 2.3); this.tug = this.known ? .62 : .75; this.g.sfx('creak', { pitch: .7, gain: .5 }); } this.tug = Math.max(0, this.tug - dt);
      const pulling = this.held && this.want > this.pull + .02; if (this.tug > .12 && this.tug < .5 && pulling && this.slip <= 0) { this.slip = .9; this.want = this.pull = Math.max(0, this.pull - .3); this.p0 = this.pull; this.y0 = this.ly; this.g.sfx('startle', { gain: .5 }); this.shake = .14; this.burst(new V(this.kx, .2, this.kz), 6, '#C9A172', { up: 1.6, r: .8, g: 5, s: .1 }); this.miss(new V(this.kx, .6, this.kz), 'It pulls back. Wait for it'); if (this.over) return; }
      if (this.slip <= 0) this.pull += clamp(this.want - this.pull, -dt * 1.5, this.tug > .12 ? 0 : dt * (this.known ? 1.15 : .95)); if (!this.held) { this.want = Math.max(0, this.want - dt * .16); this.pull = Math.max(0, Math.min(this.pull, this.want + .04)); }
      const w = this.tug > 0 ? Math.sin(k12 * 70) * .05 : 0; a.quaternion.copy(this.upright); { const f = a.getObjectByName('razorClam.foot'); if (f) f.visible = this.pull > .8; } a.position.set(this.kx - this.off.x + w * .5, this.base - this.tip + this.rise * L * .26 + this.pull * L * .7 - (this.tug > 0 ? .07 : 0), this.kz - .2 - this.off.z); const n = Math.floor(this.pull * 8); if (n > this.tick0) this.g.sfx('squirt', { gain: .22, pitch: .7 + n * .05 }); this.tick0 = n;
      if (this.pull >= .985) { this.st = 'out'; this.key.visible = false; { const f = a.getObjectByName('razorClam.foot'); if (f) f.visible = true; } this.hole(this.kx, this.kz, .4); a.rotation.set(0, 0, 0); a.position.set(this.kx, this.top(this.kx, this.kz + .1) + .22, this.kz + .1); this.g.sfx('pop', { pitch: .7 }); this.up1(this.kx, this.kz + .1); return; }
    }
  } private ly = 0;
  protected override tidy() { if (this.jar) this.jar.visible = false; this.key.visible = false; }
  protected override hint() { if (this.g.save.flags.sand_razorClam || this.loupe || this.over || this.held || this.shake1 > 0) return null; return this.st === 'salt' ? { k: 'tap' as const, p: new V(this.kx, .15, this.kz) } : { k: 'up' as const, p: this.at }; }
  pd(x: number, y: number) {
    if (this.over || this.shake1 > 0) return; const p = this.floorAt(x, y, .1);
    if (this.st === 'salt') { if (Math.hypot(p.x - this.kx, p.z - this.kz) > .9) return; this.shake1 = .5; this.salt++; this.g.sfx('brush', { pitch: 1.6, gain: .6 }); setTimeout(() => { if (this.over || this.st !== 'salt') return; this.burst(new V(this.kx, .15, this.kz), 4 + this.salt * 2, '#DDF2EE', { up: 1 + this.salt * .5, r: .4, s: .07, g: 5, l: .6 }); this.g.sfx('squirt', { gain: .3 + this.salt * .12 }); if (this.salt >= this.need) { this.st = 'draw'; this.next = 1.4; this.g.sfx('pop', { pitch: .8 }); this.goal('It has come up to see', (this.g.save.flags.sand_razorClam ?? 0) < 3 ? 'Draw it up slowly. When it shakes, stop pulling.' : ''); } }, 430); return; }
    if (this.st === 'draw') { this.held = true; this.y0 = this.ly = y; this.p0 = this.pull; this.want = this.pull; }
  }
  pm(_x: number, y: number) { if (!this.held) return; this.ly = y; this.want = clamp(this.p0 + (this.y0 - y) / 210, 0, 1); } pu() { this.held = false; this.want = this.pull; }
  aiming(dt: number) { if (this.loupe || this.over || this.shake1 > 0) return null; if (this.st === 'salt') return Math.floor(this.t * 4) % 2 ? this.scr(new V(this.kx, .1, this.kz)) : null; if (this.tug > 0 && this.tug < .7) { this.bot = 0; return null; } if (!this.held) { this.bot = 0; return { x: 200, y: 560 }; } this.bot += dt * 210; return { x: 200, y: 560 - this.bot }; }
}

/** a squiggle at one end and a dimple at the other, and a worm lying between them, longer than you would think */
export class Trench extends Sand {
  private a = new V(); private b = new V(); private bow = 0; private u = 0; private held = false; private last = -1; private bub = .4; private rush = 0; private was = 0; private bot = 0; private cast: Actor; private dim: Actor; private back = 0; private wet: T.Mesh[] = [];
  protected override tidy(dt: number) { for (const w of this.wet) w.scale.multiplyScalar(Math.exp(-dt * 6)); }
  constructor(g: Game, s: Spot) {
    super(g, s, 'It lies from the squiggle to the dimple. Follow the bubbles.'); const f = this.r.chance(.5) ? 1 : -1, t = this.r.range(-.5, .5); this.a.set(-1.25 * f, .1, .35 + t); this.b.set(1.25 * f, .1, -.75 - t); this.bow = this.r.range(.55, 1.0) * (this.r.chance(.5) ? 1 : -1);
    this.cast = this.on('wormCast', this.a.x, this.a.z, 1); const z = new T.Box3().setFromObject(this.cast).getSize(new V()); this.cast.scale.setScalar(.85 / Math.max(z.x, z.z)); this.dim = this.on('dimple', this.b.x, this.b.z, 1.7);
  }
  private at(u: number) { const d = this.b.clone().sub(this.a), n = new V(-d.z, 0, d.x).normalize(); return this.a.clone().addScaledVector(d, u).addScaledVector(n, Math.sin(u * Math.PI) * this.bow + Math.sin(u * Math.PI * 2) * .18); }
  protected live(dt: number) {
    this.bub -= dt; if (this.bub <= 0) { this.bub = this.held ? .16 : .26; const u = this.held ? clamp(this.u + this.r.range(.08, .34), 0, 1) : this.r.range(.06, .96), p = this.at(u); this.burst(new V(p.x, this.top(p.x, p.z) + .06, p.z), 2, '#DDF2EE', { up: .9, r: .14, s: .055, g: 3, l: .7 }); this.g.sfx('drip', { gain: .16, pitch: 1.2 + u * .6 }); }
    this.rush *= Math.exp(-dt * 6); this.back = Math.max(0, this.back - dt); this.dim.scale.set(1.7 + Math.sin(this.t * 7) * .1, 1.7, 1.7 + Math.sin(this.t * 7) * .1);
    const k = Math.floor(this.u / .075); if (k > this.last) { for (let i = this.last + 1; i <= k; i++) { const p = this.at(i * .075); this.hole(p.x, p.z, .3).scale.y = .22; const w = new T.Mesh(WET, WETM); w.position.set(p.x, this.top(p.x, p.z) + .045, p.z); w.scale.setScalar(.2 + (i % 3) * .02); w.renderOrder = 3; this.scene.add(w); this.wet.push(w); } this.last = k; this.g.sfx('dig', { gain: .35, pitch: 1.1 + this.u * .5 }); const p = this.at(this.u); this.burst(new V(p.x, .15, p.z), 3, '#C9A172', { up: 1.4, r: .9, g: 5, s: .09 }); this.shake = .03; }
    if (this.u >= .97) { const p = this.at(.5); this.g.ui.pop(this.scr(p).x, this.scr(p).y - 40, 'All of it'); this.up1(p.x, p.z); }
  }
  protected override hint() { return this.g.save.flags.sand_lugworm || this.held || this.u > .1 || this.loupe || this.over || this.t < .8 ? null : { k: 'tap' as const, p: this.a.clone().setY(.2) }; }
  pd(x: number, y: number) { if (this.over) return; const p = this.floorAt(x, y, .1), q = this.at(this.u); if (Math.hypot(p.x - q.x, p.z - q.z) > .8) { if (this.u < .05) this.brief('Start at the squiggle', 'One long trench, with your thumb.', 2200); return; } this.held = true; this.was = this.t; }
  pm(x: number, y: number) {
    if (!this.held || this.over || this.loupe || this.back > 0) return; const p = this.floorAt(x, y, .1); let bu = this.u, bd = 9; for (let u = this.u; u <= Math.min(1, this.u + .2); u += .02) { const q = this.at(u), d = Math.hypot(q.x - p.x, q.z - p.z); if (d < bd) { bd = d; bu = u; } }
    if (bd > .78) { this.held = false; this.back = .3; this.miss(p, 'Only sand here'); return; } const v = (bu - this.u) / Math.max(.016, this.t - this.was); this.was = this.t; this.rush = Math.max(this.rush, v); this.u = Math.max(this.u, bu); void FEEL; void ease;
    if (this.rush > 2.6 && this.u > .15 && this.u < .9) { this.rush = 0; this.held = false; this.back = .35; this.miss(p, 'Too fast. It felt that'); }
  } pu() { this.held = false; }
  aiming(dt: number) { if (this.loupe || this.over || this.t < .8 || this.back > 0) return null; if (!this.held) this.bot = this.u; else this.bot = Math.min(1, this.bot + dt * .42); return this.scr(this.at(this.bot)); }
}

/** it does not go under at all. It goes up, and comes down somewhere else, and is pleased about it */
export class Hopper extends Sand {
  private p = new V(); private q = new V(); private from = new V(); private air = 0; private rest = .9; private hits = 0; private dir = 0; private n = 0;
  constructor(g: Game, s: Spot) { super(g, s, 'Put your hand where it comes down.'); this.p.set(this.r.range(-1, 1), .1, this.r.range(-1.4, .8)); this.from.copy(this.p); this.q.copy(this.p); }
  protected live(dt: number) {
    const slow = this.g.save.set.slow ? .7 : 1, a = this.animal, D = .52; a.visible = true; if (this.air > 0) { this.air = Math.max(0, this.air - dt * slow); const k = 1 - this.air / D; this.p.lerpVectors(this.from, this.q, k); a.position.set(this.p.x, this.top(this.p.x, this.p.z) + .12 + Math.sin(k * Math.PI) * 1.25, this.p.z); a.rotation.set(-k * 6.28, this.dir, 0); if (this.air <= 0) { this.rest = this.r.range(.42, .62) + (this.known ? .1 : .2); this.burst(this.p.clone().setY(.15), 4, '#C9A172', { up: .8, r: .6, g: 5, s: .07 }); this.g.sfx('tap', { pitch: 1.5, gain: .4 }); this.n++; } return; }
    a.rotation.set(0, this.dir, 0); a.position.set(this.p.x, this.top(this.p.x, this.p.z) + .1, this.p.z); creatureAct(a, this.t, { fear: .3 }); this.rest -= dt * slow; if (this.rest < .16) { a.position.y -= .05; a.scale.y = this.k * .8; } else a.scale.y = this.k;
    if (this.rest <= 0 && !this.digging) this.hop();
  }
  private hop() { this.from.copy(this.p); let g = 0; do { const an = this.r.range(0, 6.28), l = this.r.range(.9, 1.7); this.q.set(clamp(this.p.x + Math.cos(an) * l, -1.45, 1.45), .1, clamp(this.p.z + Math.sin(an) * l, -2, 1.5)); } while (this.q.distanceTo(this.p) < .75 && g++ < 9); this.dir = Math.atan2(this.q.x - this.p.x, this.q.z - this.p.z); this.air = .52; this.animal.scale.y = this.k * 1.1; this.g.sfx('pop', { pitch: 1.5, gain: .5 }); }
  protected override hint() { return this.g.save.flags.sand_sandHopper || this.hits || this.loupe || this.over || this.n < 1 ? null : { k: 'tap' as const, p: this.q.clone().setY(.2) }; }
  pd(x: number, y: number) {
    if (this.over || this.digging) return; const p = this.floorAt(x, y, .1); if (Math.abs(p.x) > 3 || p.z > 3.4) return; const near = Math.hypot(p.x - this.q.x, p.z - this.q.z) < .72;
    if (!near) { this.burst(p.clone().setY(.15), 5, '#C9A172', { up: 1, r: .9, g: 5, s: .09 }); this.g.sfx('dig', { gain: .5 }); this.miss(p, this.air > 0 ? 'Not there' : 'It saw that coming'); if (!this.over) this.hop(); return; } this.hits++; this.g.sfx('star', { pitch: .9 + this.hits * .15 }); const s = this.scr(this.q);
    if (this.hits >= 2) { this.g.ui.pop(s.x, s.y - 30, 'Got it'); this.animal.scale.y = this.k; this.animal.rotation.set(0, 0, 0); this.up1(this.q.x, this.q.z); return; } this.g.ui.pop(s.x, s.y - 30, 'Through your fingers'); this.p.copy(this.q); this.hop();
  }
  aiming() { if (this.loupe || this.over || this.air > .3 || (this.air <= 0 && this.rest < .2)) return null; return Math.floor(this.t * 5) % 2 ? this.scr(this.q.clone()) : null; }
}

/** who is under there decides how it is done. A masked crab still has to be chased */
const WAY: Record<string, new (g: Game, s: Spot) => Meeting> = { commonCockle: Cockles, razorClam: Razor, lugworm: Trench, sandHopper: Hopper };
export const sandWay = (g: Game, s: Spot): Meeting => new (WAY[s.c] ?? Dig)(g, s);

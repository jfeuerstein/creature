// Sights: small things that happen on the shore once. Sixteen touches that are used nowhere else, each under a minute.
import * as T from 'three';
import { clayMaterial, MAT } from '../render/clay';
import { Actor, has } from '../render/models';
import { creatureAct } from '../render/puppet';
import { Rng } from '../sim/rng';
import { SIGHT, type SightDef, type SightSpot } from '../sim/sights';
import { SIGHT_TEXT } from '../content/sights';
import { h } from '../ui/ui';
import type { Game } from '../game';
import { Set3 } from './close';
/** one color all over, as clay */
const dyed = (g: T.BufferGeometry, col: string) => { const c = new T.Color(col), n = g.attributes.position.count, a = new Float32Array(n * 4); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b, .1], i * 4); g.setAttribute('color', new T.BufferAttribute(a, 4)); return g; };

const V = T.Vector3; const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), ease = (t: number) => t * t * (3 - 2 * t), near = (dt: number, k: number) => 1 - Math.exp(-dt * k);
type XY = { x: number; y: number } | null;

export abstract class Sight extends Set3 {
  sight = true; over = false; def: SightDef; r: Rng; held = false; fx = 0; fy = 0; bot = 0; private told = -1;
  constructor(g: Game, public q: SightSpot, water = 0) {
    super(g, SIGHT[q.id].stage && has(SIGHT[q.id].stage) ? SIGHT[q.id].stage : SIGHT[q.id].t === 'pool' ? 'basinA' : 'sandflat', water); this.def = SIGHT[q.id]; this.r = new Rng(q.seed); const t = SIGHT_TEXT[q.id]; this.goal(t.sign, t.how); this.zoomT = .82;
  }
  /** each headline is said once, in order */
  line(i: number, sub = '') { if (i <= this.told) return; this.told = i; const t = SIGHT_TEXT[this.q.id].say[i]; if (t) this.goal(t, sub); }
  again(i: number, sub = '') { const t = SIGHT_TEXT[this.q.id].say[i]; if (t) this.goal(t, sub); }
  win(p: T.Vector3, w: number, wait = 1.8) { if (this.over) return; this.over = true; this.g.hold('drag', 0); this.picture(p, w); this.g.sfx('star'); this.burst(p.clone().setY(p.y + .3), 14, '#FFF3D6', { up: 2.4, r: 1.9, s: .07, g: 3 }); void this.g.wait(wait).then(() => { if (this.done) return; this.done = true; void this.g.sight(this.q, this); }); }
  /** true height of the set here, however tall */
  gy(x: number, z: number) { this.set.updateMatrixWorld(true); const q = new T.Raycaster(new V(x, 6, z), new V(0, -1, 0)).intersectObject(this.set, true)[0]; return q ? q.point.y : .1; }
  prop(id: string, x: number, y: number, z: number, k = 1, ry = 0, alt = 'stoneA') { const a = new Actor(has(id) ? id : alt); a.position.set(x, y, z); a.scale.setScalar(k); a.rotation.y = ry; this.scene.add(a); return a; }
  down(x: number, y: number) { if (this.over) return; this.fx = x; this.fy = y; this.held = true; this.press(x, y); } move(x: number, y: number) { if (this.over || !this.held) return; const dx = x - this.fx, dy = y - this.fy; this.fx = x; this.fy = y; this.drag(x, y, dx, dy); } up() { if (!this.held) return; this.held = false; this.g.hold('drag', 0); if (!this.over) this.lift(); }
  press(_x: number, _y: number) {} drag(_x: number, _y: number, _dx: number, _dy: number) {} lift() {}
  /** where a patient finger would be: for the machine that checks everything can be finished */
  abstract aim(dt: number): XY; aiming(dt: number): XY { this.bot += dt; return this.over ? null : this.aim(dt); } acting = true;
}
/** paint laid over the ground: grooves, trails, light */
class Sheet {
  cv = document.createElement('canvas'); c: CanvasRenderingContext2D; tex: T.CanvasTexture; m: T.Mesh; readonly k = 88;
  constructor(set: Sight, public x0: number, public z0: number, public w: number, public d: number, mat: T.MeshStandardMaterial | T.MeshBasicMaterial, y = .02, flat = false) {
    this.cv.width = Math.round(w * this.k); this.cv.height = Math.round(d * this.k); this.c = this.cv.getContext('2d')!; this.c.lineCap = this.c.lineJoin = 'round'; this.tex = new T.CanvasTexture(this.cv); this.tex.colorSpace = T.SRGBColorSpace; mat.map = this.tex; mat.transparent = true; mat.depthWrite = false; mat.polygonOffset = true; mat.polygonOffsetFactor = -6; mat.polygonOffsetUnits = -40;
    const g = new T.PlaneGeometry(w, d, 16, 18).rotateX(-Math.PI / 2).translate(x0 + w / 2, 0, z0 + d / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, (flat ? .1 : set.gy(p.getX(i), p.getZ(i))) + y); g.computeVertexNormals(); this.m = new T.Mesh(g, mat); this.m.renderOrder = 3; this.m.receiveShadow = true; set.scene.add(this.m);
  }
  p(x: number, z: number): [number, number] { return [(x - this.x0) * this.k, (z - this.z0) * this.k]; }
  line(a: P2, b: P2, w: number, col: string, dx = 0, dy = 0) { const c = this.c; c.strokeStyle = col; c.lineWidth = w * this.k; c.beginPath(); const p = this.p(a.x, a.z), q = this.p(b.x, b.z); c.moveTo(p[0] + dx, p[1] + dy); c.lineTo(q[0] + dx, q[1] + dy); c.stroke(); this.tex.needsUpdate = true; }
}
interface P2 { x: number; z: number }
/** where the snail was only passing: the start, between the letters, and home */
const THIN: [number, number][] = [[0, .19], [.61, .77], [.94, 1.1]];
const see = (a: T.Object3D, opacity: number, o: T.MeshStandardMaterialParameters = {}) => { const m = new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity, roughness: .18, depthWrite: false, side: T.DoubleSide, ...o }); a.traverse((n) => { if ((n as T.Mesh).isMesh) { (n as T.Mesh).material = m; n.renderOrder = 4; } }); return m; };
const TINTS = new Map<string, T.Material>(); const dye = (a: T.Object3D, r: number, g: number, b: number) => { const k = `${r},${g},${b}`; let m = TINTS.get(k); if (!m) { m = clayMaterial({}); (m as T.MeshStandardMaterial).color.setRGB(r, g, b); TINTS.set(k, m); } a.traverse((n) => { if ((n as T.Mesh).isMesh && (n as T.Mesh).material !== MAT.glass) (n as T.Mesh).material = m!; }); };
const pool = (s: Sight, x: number, z: number, r: number, y: number) => { const m = new T.Mesh(new T.CircleGeometry(r, 40).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#8FD6CB', transparent: true, opacity: .42, roughness: .06, depthWrite: false })); m.position.set(x, y, z); m.renderOrder = 2; s.scene.add(m); return m; };

// ------------------------------------------------------------ a crab between houses
class Hermit extends Sight {
  crab: Actor; shells: { a: Actor; fit: number; home: T.Vector3; to: T.Vector3 }[] = []; cur: Hermit['shells'][number] | null = null; tryin: Hermit['shells'][number] | null = null; tt = 0; private c = new V(0, .1, -1.0); private jump = 0; private knocks = 0; private wrong = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q, 1.3); this.zoomT = .7; const y = this.gy(0, -1); this.c.y = y; this.crab = this.prop('hermitCrab', 0, y, -1, 1.15, 0, 'shoreCrab'); const ids = this.r.shuffle([['shellSmall', 0], ['shellBig', 1], [q.id === 'hermit2' ? 'shellCup' : 'shellRight', 2]] as [string, number][]); const at = [[-1.45, 1.05], [0, 1.65], [1.45, 1.1]]; ids.forEach(([id, fit], i) => { const p = new V(at[i][0], this.gy(at[i][0], at[i][1]), at[i][1]); this.shells.push({ a: this.prop(id, p.x, p.y, p.z, 1, (i - 1) * -.4, 'dogWhelk'), fit, home: p, to: p.clone() }); }); if (q.id === 'hermit2') { const old = this.crab.part('shell'); if (old) old.scale.multiplyScalar(.82); }
  }
  override hint() { return this.cur || this.tryin || this.wrong || this.over || this.t < 1.2 ? null : { k: 'up' as const, p: this.shells[1].a.position.clone().setY(.4) }; }
  tick(dt: number) {
    const w = this.tryin; for (const s of this.shells) if (s !== w || this.tt < .6) s.a.position.lerp(s.to, near(dt, s === this.cur ? 18 : 7)); const c = this.crab;
    if (!w) { creatureAct(c, this.t, { fear: this.cur ? .15 : .05, move: 0 }); c.rotation.y += ((this.cur ? Math.atan2(this.cur.a.position.x - c.position.x, this.cur.a.position.z - c.position.z) : Math.sin(this.t * .6) * .4) - c.rotation.y) * near(dt, 5); return; }
    this.tt += dt; if (this.tt < .5) return; if (this.tt < 1.9) { creatureAct(c, this.t, { move: .5 }); c.position.z = this.c.z + Math.sin(this.tt * 9) * .05; if (this.tt > .7 + this.knocks * .38 && this.knocks < 3) { this.knocks++; this.g.sfx(this.knocks < 3 ? 'tap' : 'stone_down', { pitch: w.fit === 0 ? 1.7 : w.fit === 1 ? .7 : 1.1, gain: .6 }); this.burst(w.a.position.clone().setY(.5), 2, '#CDB08A', { up: .6, s: .05 }); } return; }
    if (w.fit !== 2) { this.wrong++; this.again(w.fit, w.fit ? 'It would need a carpet.' : 'Try another.'); this.g.sfx('back'); w.to = w.home.clone(); this.tryin = null; this.tt = 0; this.knocks = 0; return; }
    if (!this.jump) { this.again(2); this.jump = .001; this.g.sfx('startle', { gain: .5, pitch: 1.3 }); } this.jump += dt; const k = clamp((this.jump - .5) / .55, 0, 1), old = c.part('shell'); if (this.jump > .5) { if (old && old.visible) { old.visible = false; const o = this.prop('dogWhelk', this.c.x - .1, this.c.y, this.c.z - .3, .8, .4); o.rotation.z = .3; this.g.sfx('squirt', { gain: .5 }); } }
    const to = w.a.position; c.rotation.y += (0 - c.rotation.y) * near(dt, 8); if (k < 1) { c.position.lerpVectors(this.c, new V(this.c.x + .5, this.c.y, this.c.z + .62), k); c.position.y = this.c.y + Math.sin(k * Math.PI) * .65; w.a.position.lerp(new V(this.c.x + .5, this.c.y, this.c.z + .25), near(dt, 9)); w.a.rotation.y *= .9; creatureAct(c, this.t, { move: 1, fear: .4 }); void to; }
    else { if (!this.over) { this.again(3); this.g.sfx('fit'); this.shake = .08; this.win(c.position.clone(), 3.6, 2.6); } const s = Math.sin(this.t * 7) * .06; c.position.x = this.c.x + .5 + Math.sin(this.t * 1.7) * .35; c.rotation.y = Math.cos(this.t * 1.7) * .5; w.a.position.set(c.position.x - Math.sin(c.rotation.y) * .42, c.position.y + .1 + Math.abs(s), c.position.z - Math.cos(c.rotation.y) * .42); w.a.rotation.set(-.15, c.rotation.y, s); creatureAct(c, this.t, { move: .7 }); }
  }
  press(x: number, y: number) { if (this.tryin) return; let b: Hermit['shells'][number] | null = null, d = 80; for (const s of this.shells) { const p = this.scr(s.a.position.clone().setY(.35)), q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; b = s; } } this.cur = b; if (b) { this.g.sfx('stone_up', { gain: .4, pitch: 1.3 }); this.drag(x, y); } }
  drag(x: number, y: number) { if (this.cur) { const p = this.floorAt(x, y - 24, .5); this.cur.to.set(clamp(p.x, -2.3, 2.3), .5, clamp(p.z, -2.6, 2.4)); } }
  lift() { const s = this.cur; this.cur = null; if (!s) return; if (Math.hypot(s.to.x - this.c.x, s.to.z - this.c.z) < 1.55) { this.tryin = s; this.tt = 0; this.knocks = 0; s.to.set(this.c.x + .78, this.c.y, this.c.z + .5); this.g.sfx('stone_down', { gain: .3 }); } else s.to.setY(this.gy(s.to.x, s.to.z)); }
  aim(): XY { if (this.tryin) return null; const s = this.shells.find((q) => q.fit === (this.wrong ? 2 : 0))!; if (!this.cur) { if (this.bot < .8) return null; this.bot = 0; return this.scr(s.a.position.clone().setY(.35)); } const k = clamp(this.bot / .8, 0, 1), a = this.scr(s.home.clone().setY(.35)), b = this.scr(this.c.clone().add(new V(.5, .3, .6))); if (k >= 1) { this.bot = 0; return null; } return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k }; }
}

// ------------------------------------------------------------ a way out
class Channel extends Sight {
  pts: P2[] = []; private S = { x: -.9, z: 1.35 }; private B = { x: .5, z: -2.7 }; private dug: Sheet; private wet: Sheet; private flood = 0; private drawn = 0; private fish: Actor[] = []; private rock: P2 | null = null; private y: number; private way: P2[] = [];
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.pitch = 1.02; this.y = this.gy(0, -.6); this.dug = new Sheet(this, -3, -3.4, 6, 6, new T.MeshStandardMaterial({ roughness: 1 })); this.wet = new Sheet(this, -3, -3.4, 6, 6, new T.MeshStandardMaterial({ roughness: .05 }), .03); pool(this, this.S.x, this.S.z, .72, this.y - .05); pool(this, this.B.x, this.B.z, 1.62, this.y - .06);
    const ids = q.id === 'channel2' ? ['sandGoby', 'rockGoby'] : ['sandSmelt']; ids.forEach((id, i) => this.fish.push(this.prop(id, this.S.x + i * .3, this.y, this.S.z + i * .2, .42, .8))); if (q.id === 'channel2') { this.rock = { x: -.25, z: -.55 }; this.prop('stoneC', this.rock.x, this.y - .1, this.rock.z, .75); }
  }
  override hint() { return this.pts.length || this.held || this.t < 1.2 ? null : { k: 'up' as const, p: new V(this.S.x + .2, .2, this.S.z - .5) }; }
  tick(dt: number) {
    this.fish.forEach((f, i) => { if (!this.flood || this.flood < 1.7 + i * .5) { creatureAct(f, this.t + i, { swim: true, move: .6 + Math.max(0, Math.sin(this.t * 2.2 + i * 2)) }); f.position.set(this.S.x + Math.sin(this.t * .9 + i * 2.4) * .26, this.y - .03 + Math.max(0, Math.sin(this.t * 3 + i)) * .03, this.S.z + Math.cos(this.t * .7 + i * 2) * .2); f.rotation.y = this.t * .9 + i * 2.4; } });
    if (!this.flood) return; this.flood += dt; const W = this.way, n = W.length - 1, to = Math.floor(clamp(this.flood / 1.6, 0, 1) * n); while (this.drawn < to) { const a = W[n - this.drawn], b = W[n - this.drawn - 1]; this.wet.line(a, b, .38, '#5FA79A'); this.wet.line(a, b, .22, '#74B8AA'); this.wet.line(a, b, .03, '#D9F1EA', -8, -8); this.drawn++; if (this.drawn % 4 === 0) this.burst(new V(b.x, this.y + .1, b.z), 1, '#DDF4F0', { up: 1, s: .06, g: 5 }); }
    this.fish.forEach((f, i) => { const k = clamp((this.flood - 1.7 - i * .5) / 2.7, 0, 1); if (k <= 0) return; const u = k * n, a = W[Math.floor(u)], b = W[Math.min(n, Math.floor(u) + 1)], e = u % 1; const x = a.x + (b.x - a.x) * e, z = a.z + (b.z - a.z) * e; if (k < 1) f.rotation.y = Math.atan2(x - f.position.x || .001, z - f.position.z || -.001); f.position.set(k < 1 ? x : this.B.x + Math.sin(this.t * 1.3 + i * 3) * .8, this.y - .02, k < 1 ? z : this.B.z + .5 + Math.cos(this.t * 1.3 + i * 3) * .4); if (k >= 1) f.rotation.y = this.t * 1.3 + i * 3 + Math.PI / 2; creatureAct(f, this.t, { swim: true, move: 1.4 }); if (k > .5) this.line(1); });
    if (this.flood > 4.6 + (this.fish.length - 1) * .5 && !this.over) { this.line(2); this.g.sfx('splash', { gain: .6 }); this.win(new V(this.B.x, .2, this.B.z + .6), 4.6, 2.2); }
  }
  press(x: number, y: number) { this.drag(x, y); }
  drag(x: number, y: number) {
    if (this.flood) return; const p = this.floorAt(x, y, this.y), l = this.pts[this.pts.length - 1] ?? { x: this.S.x, z: this.S.z }; let d = Math.hypot(p.x - l.x, p.z - l.z); if (!this.pts.length ? d > 1.1 : d > .9) return; if (this.rock && Math.hypot(p.x - this.rock.x, p.z - this.rock.z) < .85) { if (Math.random() < .1) this.g.sfx('stone_down', { gain: .15, pitch: 1.4 }); return; } p.x = clamp(p.x, -2.5, 2.5); p.z = clamp(p.z, -3, 2.3);
    if (!this.pts.length) this.pts.push({ x: this.S.x + (p.x - this.S.x) * .6, z: this.S.z + (p.z - this.S.z) * .6 }); d = Math.hypot(p.x - l.x, p.z - l.z); if (d < .06) return; const m = Math.ceil(d / .1), a0 = this.pts[this.pts.length - 1]; for (let i = 1; i <= m; i++) { const a = this.pts[this.pts.length - 1], b = { x: a0.x + (p.x - a0.x) * i / m, z: a0.z + (p.z - a0.z) * i / m }; this.pts.push(b); this.dug.line(a, b, .66, '#E9C99318'); this.dug.line(a, b, .5, '#6B4A2E55'); this.dug.line(a, b, .4, '#7A5638'); this.dug.line(a, b, .24, '#5E4029'); this.dug.line(a, b, .05, '#F2D5A6AA', 14, 14); }
    this.g.hold('drag', .5); if (Math.random() < .35) this.burst(new V(p.x, this.y + .1, p.z), 1, '#D9B98E', { up: .8, s: .08, g: 4 }); if (Math.hypot(p.x - this.B.x, p.z - this.B.z) < 1.72) { this.flood = .001; this.g.hold('drag', 0); this.line(0); this.g.sfx('silt'); this.g.sfx('drip'); this.way = [{ x: this.S.x, z: this.S.z }, ...this.pts, { x: this.B.x, z: this.B.z + .5 }]; }
  }
  aim(): XY { if (this.flood) return null; const k = clamp(this.bot / 3, 0, 1), P: P2[] = this.rock ? [this.S, { x: -1.55, z: .1 }, { x: -1.3, z: -1.1 }, this.B] : [this.S, { x: -.4, z: 0 }, this.B], u = k * (P.length - 1), i = Math.min(P.length - 2, Math.floor(u)), e = u - i; return this.scr(new V(P[i].x + (P[i + 1].x - P[i].x) * e, this.y, P[i].z + (P[i + 1].z - P[i].z) * e)); }
}

// ------------------------------------------------------------ fourteen of them, all shut
class Pour extends Sight {
  all: { a: Actor; crown: T.Object3D | null; wet: number; o: number; k: number }[] = []; private can: Actor; private jet: T.Mesh; private at = new V(0, 1, 0); private n0 = 0; private pour = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q); const D: [number, number, number][] = [[1, 1, 1], [.55, 1.25, .6], [1.25, .95, .7], [1, .8, 1.25]]; const spots: P2[] = []; for (let i = 0; i < 400 && spots.length < 14; i++) { const a = this.r.range(0, 6.28), d = Math.sqrt(this.r.next()), x = Math.cos(a) * d * 1.95, z = -.5 + Math.sin(a) * d * 1.85; if (spots.every((p) => Math.hypot(p.x - x, p.z - z) > .66)) spots.push({ x, z }); }
    for (const p of spots) { const k = this.r.range(.42, .66), a = this.prop('beadletAnemone', p.x, this.gy(p.x, p.z) - .03, p.z, k, this.r.range(0, 6), 'anemoneRed'); const d = this.r.pick(D); if (d[0] !== 1 || d[1] !== 1) dye(a, ...d); const crown = a.part('crown') ?? null; crown?.scale.setScalar(.01); a.scale.set(k, k * .62, k); this.all.push({ a, crown, wet: 0, o: 0, k }); }
    this.can = this.prop('bucket', 1.9, .1, 1.9, 1); const s = new T.Box3().setFromObject(this.can).getSize(new V()); this.can.scale.setScalar(1.15 / Math.max(s.x, s.y, s.z)); this.jet = new T.Mesh(new T.CylinderGeometry(.05, .11, 1, 10, 1).translate(0, -.5, 0), new T.MeshStandardMaterial({ color: '#D8F5F0', transparent: true, opacity: .62, roughness: .05 })); this.jet.visible = false; this.scene.add(this.jet);
  }
  override hint() { return this.held || this.n0 || this.t < 1.2 ? null : { k: 'side' as const, p: new V(0, .8, -.4) }; }
  tick(dt: number) {
    const on = this.held && !this.over; this.pour += ((on ? 1 : 0) - this.pour) * near(dt, 7); const c = this.can, g = this.gy(this.at.x, this.at.z); if (this.held || this.pour > .05) { c.position.lerp(new V(this.at.x + .62, g + 1.75, this.at.z + .1), near(dt, 14)); c.rotation.z = this.pour * 1.75; } else { c.position.lerp(new V(1.9, .1, 1.9), near(dt, 4)); c.rotation.z = 0; }
    this.jet.visible = this.pour > .6; if (this.jet.visible) { this.jet.position.set(this.at.x, g + 1.55, this.at.z); this.jet.scale.set(1 + Math.sin(this.t * 31) * .15, 1.55, 1 + Math.cos(this.t * 27) * .15); this.g.hold('drag', .35); if (Math.random() < dt * 40) this.burst(new V(this.at.x, g + .1, this.at.z), 1, '#DDF4F0', { up: 1.3, r: 1.4, s: .07, g: 6, l: .5 }); }
    for (const q of this.all) { if (this.jet.visible && q.wet < 1 && Math.hypot(q.a.position.x - this.at.x, q.a.position.z - this.at.z) < .62) { q.wet += dt * 1.9; if (q.wet >= 1) { this.n0++; this.g.sfx('note', { pitch: Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31][this.n0 - 1] / 12) * .75, gain: .5 }); this.g.sfx('bubble', { gain: .4 }); if (this.n0 === 1) this.line(0); if (this.n0 === 7) this.line(1); if (this.n0 >= this.all.length) { this.line(2); this.win(new V(0, .8, -.5), 6.4, 2.6); } } }
      if (q.wet >= 1) q.o = Math.min(1, q.o + dt * 1.1); const e = q.o < 1 ? 1 - Math.pow(1 - q.o, 3) * Math.cos(q.o * 9) : 1; if (q.o > 0) { q.crown?.scale.setScalar(Math.max(.01, e)); q.a.scale.set(q.k, q.k * (.62 + .38 * e), q.k); q.a.rotation.z = Math.sin(this.t * 1.6 + q.k * 40) * .05 * e; q.a.rotation.x = Math.cos(this.t * 1.3 + q.k * 40) * .05 * e; } }
  }
  press(x: number, y: number) { this.drag(x, y); } drag(x: number, y: number) { const p = this.floorAt(x, y, .7); this.at.set(clamp(p.x, -2.3, 2.3), 0, clamp(p.z, -2.7, 1.7)); }
  aim(): XY { const q = this.all.filter((a) => a.wet < 1)[0]; return q ? this.scr(q.a.position.clone().setY(.7)) : null; }
}

// ------------------------------------------------------------ somebody in the purse
class Egg extends Sight {
  private a: Actor; private skin: T.MeshStandardMaterial; private pup: T.Object3D | null; private sun: T.Mesh; private to = new V(0, .16, 1.2); private glow = 0; private kick = 0; private n = 0; private next = .8; private S = new V(-.75, 2.4, -2.2);
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.a = this.prop('eggCase', 0, .16, 1.2, 1, .3); const s = this.a.part('skin') ?? this.a; this.skin = see(s, 1, { emissive: '#FF9A2E', emissiveIntensity: 0, roughness: .5, depthWrite: true }); this.pup = this.a.part('embryo') ?? null; this.pup?.traverse((n) => { if ((n as T.Mesh).isMesh) { (n as T.Mesh).material = new T.MeshStandardMaterial({ color: '#4A2410', roughness: .8 }); n.renderOrder = 3; } }); if (this.pup) this.pup.visible = false;
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d')!, gr = c.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, '#FFFBE8'); gr.addColorStop(.22, '#FFE9B0E8'); gr.addColorStop(.5, '#FFC96A55'); gr.addColorStop(1, '#FFC96A00'); c.fillStyle = gr; c.fillRect(0, 0, 128, 128); this.sun = new T.Mesh(new T.PlaneGeometry(5.6, 5.6), new T.MeshBasicMaterial({ map: new T.CanvasTexture(cv), transparent: true, blending: T.AdditiveBlending, depthWrite: false, depthTest: false })); this.sun.position.copy(this.S); this.sun.renderOrder = 1; this.scene.add(this.sun);
  }
  override hint() { return this.held || this.n || this.t < 1.2 ? null : { k: 'up' as const, p: this.a.position.clone() }; }
  tick(dt: number) {
    this.sun.quaternion.copy(this.g.stage.cam.quaternion); this.sun.scale.setScalar(1 + Math.sin(this.t * 1.1) * .04 + this.glow * .3); const a = this.a, up = this.held || this.over; if (!up) this.to.set(clamp(this.to.x, -1.4, 1.4), .16, 1.2); a.position.lerp(this.to, near(dt, 9)); const e = clamp((a.position.y - .16) / 2.4, 0, 1); a.rotation.x = -Math.PI / 2 + e * (Math.PI / 2 - this.pitch); a.rotation.y = .3 * (1 - e);
    const p = this.scr(a.position), s = this.scr(this.S), hit = e > .7 && Math.hypot(p.x - s.x, p.y - s.y) < 62; this.glow = clamp(this.glow + (hit ? dt * 1.4 : -dt * 1.6), 0, 1); const g = ease(this.glow); this.skin.opacity = 1 - g * .5; this.skin.emissiveIntensity = g * .85; if (this.pup) this.pup.visible = g > .12; if (e > .4) this.line(0); this.g.hold('drag', this.held ? .08 : 0);
    if (this.glow >= .95 && !this.over) { this.next -= dt; if (this.next <= 0) { this.n++; this.kick = 1; this.next = .75 + this.r.next() * .7; this.g.sfx('bubble', { gain: .5, pitch: 1.2 }); this.g.sfx('heart', { gain: .15 }); if (this.n === 1) this.line(1); if (this.n >= 4) { this.line(2); this.win(a.position.clone(), 3.4, 2.4); } } }
    this.kick = Math.max(0, this.kick - dt * 1.4); if (this.pup) { this.pup.rotation.z = Math.sin(this.t * 13) * .35 * this.kick + Math.sin(this.t * 1.5) * .06; this.pup.position.x = Math.sin(this.t * 17) * .05 * this.kick; } if (this.kick > 0) a.rotation.z = Math.sin(this.t * 21) * .03 * this.kick;
  }
  press(x: number, y: number) { const p = this.scr(this.a.position); if (Math.hypot(p.x - x, p.y - y) > 110) { this.held = false; return; } this.g.sfx('stone_up', { gain: .3, pitch: 1.5 }); this.drag(x, y); } drag(x: number, y: number) { const p = this.floorAt(x, y - 46, 2.6); this.to.set(clamp(p.x, -2.6, 2.6), 2.6, p.z); }
  aim(): XY { const a = this.scr(new V(0, .16, 1.2)), b = this.scr(this.S), k = clamp((this.bot - .5) / 1.1, 0, 1); if (!this.held && this.bot > .6) this.bot = 0; return this.bot < .3 ? null : { x: a.x + (b.x - a.x) * k, y: a.y + (b.y + 46 - a.y) * k }; }
}

// ------------------------------------------------------------ which mark is home
class Scar extends Sight {
  private at: { id: string; x: number; z: number }[]; private l: Actor; private to = new V(0, 0, 1.5); private y: number; private on: Scar['at'][number] | null = null; private ang: number; private va = 0; private sunk = 0; private a0 = 0; private bad = 0; private grab = false;
  constructor(g: Game, q: SightSpot) { super(g, q, .6); this.y = this.gy(0, 0); const P = this.r.shuffle([[-1.2, -1.25], [1.2, -.95], [-.15, .25]] as [number, number][]); this.at = ['scarA', 'scarB', 'scarC'].map((id, i) => ({ id, x: P[i][0], z: P[i][1] })); for (const s of this.at) this.prop(s.id, s.x, this.y, s.z, 1.1, 0, 'dimple'); this.ang = (this.r.chance(.5) ? 1 : -1) * this.r.range(1.3, 2.5); this.to.set(0, this.y, 1.75); this.l = this.prop('limpetB', 0, this.y, 1.75, 1.02, this.ang, 'commonLimpet'); }
  override hint() { return this.on ? (this.sunk || Math.abs(this.va) > .01 || this.held ? null : { k: 'rub' as const, p: new V(this.on.x, this.y + .5, this.on.z) }) : this.held || this.bad || this.t < 1.2 ? null : { k: 'up' as const, p: this.l.position.clone() }; }
  tick(dt: number) {
    const l = this.l, d = this.to.clone().sub(l.position).setY(0), L = d.length(); if (!this.on) { if (L > .02) { const v = Math.min(L, dt * 2.2); l.position.addScaledVector(d.normalize(), v); l.position.y = this.y + .02 + Math.abs(Math.sin(this.t * 9)) * .02; if (this.held) this.g.hold('drag', .25); } else this.g.hold('drag', 0); for (const s of this.at) { const q = Math.hypot(s.x - l.position.x, s.z - l.position.z); if (q < .2 && L < .35) { if (s.id === 'scarB') { this.on = s; this.g.hold('drag', 0); this.line(1, 'Go round it with your thumb.'); this.g.sfx('stone_down', { gain: .3 }); this.held = false; } else if (this.t - this.bad > 2) { this.bad = this.t; this.again(0, 'It rocks on the rim. Try another.'); this.g.sfx('stone_down', { gain: .5, pitch: 1.3 }); this.shake = .05; this.to.set(l.position.x + (s.x > 0 ? -.5 : .5), this.y, l.position.z + .75); this.held = false; } } } return; }
    const s = this.on; this.ang += this.va; this.va = 0; const off = Math.atan2(Math.sin(this.ang), Math.cos(this.ang)); if (!this.sunk && Math.abs(off) < .13) { this.sunk = .001; this.ang = 0; this.g.sfx('fit'); this.shake = .1; this.burst(new V(s.x, this.y + .2, s.z), 8, '#DDF4F0', { up: 1.2, s: .07, g: 5 }); this.line(2); this.win(new V(s.x, this.y + .2, s.z), 2.8, 2.2); } if (this.sunk) this.sunk = Math.min(1, this.sunk + dt * 4);
    l.position.lerp(new V(s.x, this.y + .07 * (1 - this.sunk) - .03 * this.sunk + (this.held ? Math.sin(this.t * 24) * .006 : 0), s.z), near(dt, 12)); l.rotation.y += Math.atan2(Math.sin(this.ang - l.rotation.y), Math.cos(this.ang - l.rotation.y)) * near(dt, 14); l.rotation.z = (1 - this.sunk) * .05;
  }
  private th(x: number, y: number) { const p = this.scr(this.l.position); return Math.atan2(y - p.y, x - p.x); }
  press(x: number, y: number) { if (this.on) { this.a0 = this.th(x, y); return; } const p = this.scr(this.l.position); this.grab = Math.hypot(p.x - x, p.y - y) < 90; if (this.grab) this.drag(x, y); } drag(x: number, y: number) { if (this.on) { if (this.sunk) return; const a = this.th(x, y); let d = a - this.a0; d = Math.atan2(Math.sin(d), Math.cos(d)); this.a0 = a; this.va -= d; if (Math.abs(d) > .04) this.g.hold('drag', .3); return; } if (!this.grab) return; const p = this.floorAt(x, y, this.y); this.to.set(clamp(p.x, -2, 2), this.y, clamp(p.z, -2.3, 2)); }
  lift() { if (!this.on) this.to.copy(this.l.position); }
  aim(): XY { if (this.on) { if (this.sunk) return null; const p = this.scr(new V(this.on.x, this.y, this.on.z)), dir = Math.atan2(Math.sin(this.ang), Math.cos(this.ang)) > 0 ? 1 : -1, a = this.bot * 1.6 * dir; return { x: p.x + Math.cos(a) * 60, y: p.y + Math.sin(a) * 60 }; } const b = this.at.find((s) => s.id === 'scarB')!; if (this.bot < .4) return this.scr(this.l.position); return this.scr(new V(b.x, this.y, b.z)); }
}

// ------------------------------------------------------------ stones somebody left
class Cairn extends Sight {
  private z0 = .3; private high = .85; private cx = 0; private swing: Actor | null = null; private w = 1; private n = 0; private need: number; private fall = -1; private x = 0; private y = 0; private laid: Actor[] = []; private wob = 0; private gone: { a: Actor; v: T.Vector3 }[] = []; private gap = .8; private base: Actor; private kick = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q); const pre = { cairn: 0, cairn2: 4, cairn3: 6 }[q.id] ?? 0; this.need = q.id === 'cairn3' ? 2 : 3; this.z0 = pre ? 1.35 : .5; const y = this.gy(0, this.z0); this.base = this.prop('cairnBase', 0, y, this.z0, 1); this.high = y + .85; this.look.z = -.1; for (let i = 0; i < pre; i++) { const last = i === pre - 1; const a = this.prop(`cairn${last && q.id === 'cairn3' ? 5 : 1 + (i % 4)}`, this.r.range(-.05, .05), this.high, this.z0, last && q.id === 'cairn3' ? .7 : 1 - i * .08, this.r.range(-.6, .6)); this.high += this.hgt(a); this.laid.push(a); } this.next();
  }
  private hgt(a: Actor) { a.updateMatrixWorld(true); return new T.Box3().setFromObject(a).max.y - a.position.y - .012; }
  private next() { const i = this.laid.length, a = this.prop(`cairn${1 + (this.n % 3)}`, 0, 5, this.z0, Math.max(.5, 1 - i * .07), this.r.range(-.5, .5)); this.swing = a; this.w = .52 * Math.max(.5, 1 - i * .07); this.fall = -1; this.gap = .3; }
  override hint() { return this.n || this.t < 1.4 || this.fall >= 0 ? null : { k: 'tap' as const, p: new V(this.cx, this.high + .3, this.z0) }; }
  tick(dt: number) {
    this.wob = Math.max(0, this.wob - dt * .9); this.kick = Math.max(0, this.kick - dt); const sway = Math.sin(this.t * 6) * this.wob * .035; this.laid.forEach((a, i) => { a.rotation.z = sway * (i + 1) * .5; a.position.x = (a.userData.x ??= a.position.x) + sway * (i + 1) * .16; }); this.eyeT = (this.eyeT ?? new V()).set(0, .3 + Math.max(0, this.high - 1.4) * .5, -.3);
    for (const q of [...this.gone]) { q.v.y -= 9 * dt; q.a.position.addScaledVector(q.v, dt); q.a.rotation.z += dt * 4 * Math.sign(q.v.x || 1); if (q.a.position.y < .2) { if (q.v.y < -2) this.g.sfx('stone_down', { gain: .5 }); q.v.multiplyScalar(.35); q.v.y = Math.abs(q.v.y); q.a.position.y = .2; if (Math.abs(q.v.y) < .4) this.gone.splice(this.gone.indexOf(q), 1); } }
    const a = this.swing; if (!a || this.over) return; if (this.gap > 0) { this.gap -= dt; } if (this.fall < 0) { const sp = (1.45 + this.n * .28) * (this.g.save.set.slow ? .7 : 1); this.x = Math.sin(this.t * sp) * 1.35; this.y = this.high + 1.15 - Math.cos(this.t * sp * 2) * .1; a.position.set(this.x, this.y, this.z0); a.rotation.z = -Math.cos(this.t * sp) * .14; return; }
    this.fall += dt; const y = this.y - 6 * this.fall * this.fall; a.rotation.z *= .8; if (y > this.high) { a.position.y = y; return; }
    const off = this.x - this.cx, lim = this.w * .78; if (Math.abs(off) < lim) { a.position.set(this.x, this.high, this.z0); a.rotation.z = 0; a.userData.x = this.x; this.laid.push(a); this.high += this.hgt(a); this.cx += off * .6; this.wob = Math.min(1.6, .35 + Math.abs(off) / lim); this.shake = .07; this.g.sfx('stone_down', { gain: .8, pitch: 1 + this.n * .12 }); this.burst(new V(this.x, this.high - .2, this.z0 + .2), 4, '#CDB08A', { up: .4, s: .06 }); if (Math.abs(off) < .09) { const q = this.scr(a.position); this.g.ui.pop(q.x, q.y - 40, 'Dead center', '#FFE3A0'); this.g.sfx('star', { gain: .4 }); this.wob = .2; } this.n++; this.line(this.need === 2 ? this.n : this.n - 1); this.swing = null; if (this.n >= this.need) this.win(new V(0, this.high * .55, this.z0), Math.max(3.4, this.high * 1.7), 2.4); else void this.g.wait(.5).then(() => { if (!this.over) this.next(); }); }
    else { this.g.sfx('stone_down', { gain: .5, pitch: 1.3 }); this.gone.push({ a, v: new V(Math.sign(off) * 1.6, 1.4, .4) }); this.wob = 1.2; this.swing = null; this.again(3, 'Wait until it is over the middle.'); void this.g.wait(.7).then(() => { if (!this.over) this.next(); }); }
  }
  press() { if (this.swing && this.fall < 0 && this.gap <= 0) { this.fall = 0; this.g.sfx('tap'); } }
  aim(): XY { return this.swing && this.fall < 0 && this.gap <= 0 && this.t > 1 && Math.abs(this.x - this.cx) < .12 ? this.scr(new V(this.cx, this.high, this.z0)) : null; }
}

// ------------------------------------------------------------ caught
class Tangle extends Sight {
  private crab: Actor; private net: Actor; private L: { o: T.Object3D; d: T.Vector3; k: number; p: T.Vector3; off: boolean }[] = []; private cur: Tangle['L'][number] | null = null; private pinch = 3; private snap = 0; private free = 0; private n = 0; private y: number;
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.y = this.gy(0, -.3); this.crab = this.prop('edibleCrab', 0, this.y, -.3, .82, .2); this.net = this.prop('netTangle', 0, this.y, -.3, 1, 0, 'netRack'); const dirs = [[.81, .58], [-.87, -.5], [.29, -.96], [-.37, .93], [.96, -.3]]; for (let i = 1; i <= 5; i++) { const o = this.net.part('loop' + i); if (!o) continue; const d = new V(dirs[i - 1][0], 0, dirs[i - 1][1]).normalize(); this.L.push({ o, d, k: 0, p: o.position.clone(), off: false }); } if (!this.L.length) for (let i = 0; i < 5; i++) { const o = new T.Object3D(); this.scene.add(o); this.L.push({ o, d: new V(dirs[i][0], 0, dirs[i][1]).normalize(), k: 0, p: o.position.clone(), off: false }); }
  }
  private grip(l: Tangle['L'][number]) { return new V(l.d.x * (.85 + l.k * 1.2), this.y + .4, -.3 + l.d.z * (.8 + l.k * 1.2)); }
  override hint() { return this.n || this.cur || this.t < 1.2 ? null : { k: 'side' as const, p: this.grip(this.L.find((l) => Math.abs(l.d.x) > .7) ?? this.L[0]) }; }
  tick(dt: number) {
    for (const l of this.L) { if (l.off) { l.k = Math.min(1.9, l.k + dt * 2.6); } else if (l !== this.cur) l.k = Math.max(0, l.k - dt * 1.8); l.o.position.copy(l.p).addScaledVector(l.d, l.k * 1.4); l.o.position.y = l.p.y + Math.sin(Math.min(1, l.k) * Math.PI) * .25; } const c = this.crab;
    if (this.free) { this.free += dt; c.position.x = Math.max(0, this.free - .5) * 1.5; c.position.y = this.y + Math.abs(Math.sin(this.t * 13)) * .05; creatureAct(c, this.t, { move: 1 }); return; } const calm = this.n >= 3; creatureAct(c, this.t, { move: this.snap > 0 ? 1 : .15, fear: calm ? 0 : .35 }); c.position.x = this.cur ? Math.sin(this.t * 20) * .015 : 0;
    if (!calm) { this.pinch -= dt; if (this.pinch < .7 && this.pinch + dt >= .7) { this.g.sfx('tap', { pitch: 1.6, gain: .5 }); this.snap = .7; } if (this.pinch <= 0) { this.pinch = 2.4 + this.r.next() * 1.6; this.g.sfx('snap', { gain: .4, pitch: 1.4 }); this.shake = .08; if (this.cur) { const q = this.scr(this.grip(this.cur)); this.g.ui.pop(q.x, q.y - 30, 'Ow'); this.cur.k = Math.max(0, this.cur.k - .45); this.cur = null; this.held = false; this.g.hold('drag', 0); } } } this.snap = Math.max(0, this.snap - dt); const s = this.snap > 0 ? Math.sin((.7 - this.snap) / .7 * Math.PI) : 0; const cl = c.part('clawR'), cq = c.part('clawL'); if (cl) cl.rotation.x -= s * .7; if (cq) cq.rotation.x -= s * .5;
  }
  press(x: number, y: number) { if (this.free) return; let b: Tangle['L'][number] | null = null, d = 86; for (const l of this.L) { if (l.off) continue; const p = this.scr(this.grip(l)), q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; b = l; } } this.cur = b; if (b) this.g.sfx('stone_up', { gain: .3, pitch: 1.6 }); }
  drag(_x: number, _y: number, dx: number, dy: number) { const l = this.cur; if (!l) return; const a = this.scr(new V(0, this.y, -.3)), b = this.scr(new V(l.d.x, this.y, -.3 + l.d.z)), L = Math.hypot(b.x - a.x, b.y - a.y) || 1, along = (dx * (b.x - a.x) + dy * (b.y - a.y)) / L; l.k = clamp(l.k + along / 125, 0, 1); this.g.hold('drag', .4); if (l.k >= .97) { l.off = true; this.cur = null; this.n++; this.g.hold('drag', 0); this.g.sfx('pop', { pitch: 1 + this.n * .1 }); this.g.sfx('sweep', { gain: .5 }); this.burst(this.grip(l), 5, '#D9B98E', { up: 1, s: .08, g: 4 }); if (this.n === 1) this.line(0); if (this.n === 3) this.line(1); if (this.n >= this.L.length) { this.line(2); this.free = .001; this.win(this.crab.position.clone(), 3.6, 2.6); } } }
  lift() { this.cur = null; }
  aim(): XY { const l = this.L.find((q) => !q.off); if (!l || (this.pinch < .8 && this.n < 3)) { this.bot = 0; return null; } const k = clamp((this.bot - .1) / .8, 0, 1); if (this.bot > 1.1) { this.bot = 0; return null; } return this.scr(new V(l.d.x * (.85 + k * 2.3), this.y + .4, -.3 + l.d.z * (.8 + k * 2.3))); }
}

// ------------------------------------------------------------ touch nothing
class Still extends Sight {
  private all: { a: Actor; y: number; k: number; at: number }[] = []; private quiet = 0; private scared = 0; private most = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q); const clams = q.id === 'still2', kinds = clams ? ['razorClam'] : ['sandHopper', 'lugworm', 'shoreCrab', 'commonCockle', 'hermitCrab', 'brownShrimp', 'sandGoby', 'maskedCrab', 'sandMason'].filter(has); const N = clams ? 11 : 9, P: P2[] = []; for (let i = 0; i < 500 && P.length < N; i++) { const x = this.r.range(-2.1, 2.1), z = this.r.range(-2.7, 1.9); if (P.every((p) => Math.hypot(p.x - x, p.z - z) > .95)) P.push({ x, z }); } P.sort((a, b) => a.z - b.z);
    P.forEach((p, i) => { const y = this.gy(p.x, p.z), a = this.prop(kinds[i % kinds.length], p.x, y - 1.2, p.z, clams ? .75 : .55, this.r.range(-.8, .8)); if (clams) { a.rotation.order = 'YXZ'; a.rotation.x = -Math.PI / 2 + .1; a.scale.setScalar(.95); } a.visible = false; this.all.push({ a, y, k: 0, at: 1.3 + (i + (i > 0 ? .4 : 0)) * .78 }); });
  }
  tick(dt: number) {
    if (this.held) { this.quiet = Math.max(0, this.quiet - dt * 4); if (this.scared <= 0 && this.most) { this.again(3, 'Lift your thumb, and wait.'); } this.scared = .5; } else { this.scared -= dt; if (this.scared <= 0) this.quiet += dt; }
    let out = 0; for (const [i, q] of this.all.entries()) { const on = this.quiet > q.at && !this.held; if (on && q.k === 0) { this.g.sfx(i % 3 ? 'bubble' : 'pop', { gain: .35, pitch: .8 + i * .07 }); this.burst(new V(q.a.position.x, q.y + .05, q.a.position.z), 5, '#D9B98E', { up: .9, r: .7, s: .08, g: 4 }); } const was = q.k; q.k = clamp(q.k + (on ? dt * 1.5 : -dt * 5), 0, 1); if (was > .5 && q.k <= .5 && !on) this.burst(new V(q.a.position.x, q.y + .05, q.a.position.z), 3, '#D9B98E', { up: .6, s: .08 }); q.a.visible = q.k > .01; const e = q.k < 1 ? ease(q.k) + Math.sin(q.k * Math.PI) * .12 : 1; q.a.position.y = q.y - (1 - e) * .9 + (this.q.id === 'still2' ? .16 : 0); if (this.q.id !== 'still2') creatureAct(q.a, this.t + i * 1.7, { move: .25 + .5 * Math.max(0, Math.sin(this.t * .8 + i)) }); else q.a.rotation.z = Math.sin(this.t * 1.2 + i) * .05; if (q.k > .8) out++; }
    if (out > this.most) { this.most = out; if (out === 1) this.line(0); if (out === 4) this.line(1); } if (out >= this.all.length && !this.over) { this.line(2); this.win(new V(0, .2, -.4), 6.6, 3); }
  }
  aim(): XY { return null; }
}

// ------------------------------------------------------------ in two hands
class Carry extends Sight {
  private j: Actor; private hands: Actor[] = []; private at = new V(0, 0, 1.55); private to = new V(0, 0, 1.55); private v = 0; private slosh = 0; private y: number; private water: T.Mesh; private spill = 0; private got = false; private mat: T.MeshStandardMaterial | null = null; private gone = 0; private grab = false;
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.y = this.gy(0, 1.5); const jelly = q.id === 'carry'; this.j = this.prop(jelly ? 'moonJelly' : 'curledOctopus', 0, this.y, 1.55, jelly ? .8 : .85, 0, 'combJelly'); if (jelly) this.mat = see(this.j, .72, { emissive: '#B9C6FF', emissiveIntensity: .12 }); for (const s of [1, -1]) if (has(s > 0 ? 'handR' : 'handL')) { const a = this.prop(s > 0 ? 'handR' : 'handL', s * .42, -5, 2.4, .9); a.rotation.set(-.5, Math.PI, s * .55); this.hands.push(a); } this.water = pool(this, 0, 1.55, .5, -5); this.pips(3);
  }
  override hint() { return this.got || this.held || this.t < 1.2 ? null : { k: 'up' as const, p: new V(0, .3, 1.4) }; }
  tick(dt: number) {
    const a = this.at, d = this.to.clone().sub(a).setY(0), L = d.length(); let v = 0; if (this.got && !this.gone && L > .005) { const s = Math.min(L, dt * 3.2, L * near(dt, 6)); a.addScaledVector(d.normalize(), s); v = s / Math.max(dt, .001); } this.v += (v - this.v) * near(dt, 9); const lim = .95 * (this.g.save.set.slow ? 1.4 : 1); this.slosh = clamp(this.slosh + (this.v > lim ? dt * (this.v / lim - .7) * 1.1 : -dt * .8), 0, 1.2); if (this.v > lim && Math.random() < dt * 24) this.burst(a.clone().setY(this.y + 1), 1, '#DDF4F0', { up: 1.3, s: .07, g: 6 });
    if (this.slosh > 1) { this.slosh = .1; this.spill++; this.pips(Math.max(1, this.calmPips - 1)); this.g.sfx('splash', { gain: .5 }); this.again(2, 'Slower. It needs that water.'); this.burst(a.clone().setY(this.y + .9), 9, '#DDF4F0', { up: 2, s: .09, g: 6 }); } this.g.hold('drag', this.got && !this.gone ? clamp(this.v / 3, 0, .5) : 0);
    const h = this.got ? this.y + .75 + Math.sin(this.t * 2) * .03 : this.y, w = Math.sin(this.t * 7) * this.slosh; if (!this.gone) { this.j.position.lerp(new V(a.x, h, a.z), near(dt, 12)); this.j.rotation.z = w * .25; this.j.rotation.x = -clamp(this.v * .06, 0, .3); this.water.position.set(a.x, this.got ? this.j.position.y + .06 : -5, a.z); this.water.rotation.z = w * .2; this.hands.forEach((q, i) => { const s = i ? -1 : 1; q.position.lerp(new V(a.x + s * .42, this.got ? h - .12 : this.y - 1.5, a.z + .62), near(dt, 14)); }); }
    const pulse = 1 + Math.sin(this.t * 2.6) * .07; if (this.mat) { const b = this.j.part('bell'); b?.scale.set(pulse, 2 - pulse, pulse); this.mat.emissiveIntensity = .12 + .1 * Math.sin(this.t * 2.6); } else { creatureAct(this.j, this.t, { move: .3 }); const c = [[1, 1, 1], [1.35, .8, .7], [.7, 1.15, 1.1], [1.25, 1.2, .75], [.95, .8, 1.35]][Math.floor(this.t / 1.3) % 5] as [number, number, number]; dye(this.j, ...c); }
    if (this.got && !this.gone) { if (a.z < 0) this.line(1); if (a.z < -2.35) { this.gone = .001; this.held = false; this.line(3); this.g.sfx('step_wet'); this.g.sfx('splash', { gain: .5 }); this.ripple(a.x, a.z, 1); } }
    if (this.gone) { this.gone += dt; this.water.position.y = -5; this.j.position.z -= dt * .5; this.j.position.y += (this.y + .02 - this.j.position.y) * near(dt, 4); this.j.rotation.x = Math.sin(this.t * 2) * .06; this.hands.forEach((q) => { q.position.z += dt * 3; q.position.y -= dt * 1.2; }); if (this.gone > .5) this.win(this.j.position.clone(), 3.8, 2.2); }
  }
  press(x: number, y: number) { if (this.gone) return; const p = this.scr(this.at.clone().setY(this.y + .4)); this.grab = Math.hypot(p.x - x, p.y - y) < 120; if (this.grab && !this.got) { this.got = true; this.line(0); this.g.sfx('drip'); } } drag(_x: number, _y: number, dx: number, dy: number) { if (!this.grab || this.gone) return; this.to.x = clamp(this.to.x + dx / 62, -1.7, 1.7); this.to.z = clamp(this.to.z + dy / 52, -2.7, 1.8); }
  lift() { this.to.copy(this.at); }
  aim(): XY { const p = this.scr(new V(0, this.y + .4, 1.55)); return { x: p.x, y: p.y - Math.min(this.bot * 34, 250) }; }
}

// ------------------------------------------------------------ somebody answers
class Knock extends Sight {
  private rock: Actor; private tubes: { o: T.Object3D | null; p: T.Vector3; y: number; dip: number }[] = []; private seq: number[] = []; private say_ = 0; private wait_ = 1.4; private i = 0; private mine = false; private round = 0; private y: number; private doorway: boolean;
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.doorway = q.id === 'knock2'; this.y = this.gy(0, -.3); this.rock = this.doorway ? this.prop(has('brokenDoor2') ? 'brokenDoor2' : 'brokenDoor', 0, this.y, -1.6, 1.25) : this.prop('piddockRock', 0, this.y, -.4, 1.15, 0, 'boulderA'); this.rock.updateMatrixWorld(true);
    for (let i = 0; i < 5; i++) { const o = this.doorway ? null : this.rock.part('tube' + (i + 1)) ?? null; let p: T.Vector3; if (o) p = o.getWorldPosition(new V()); else { p = new V(-1.4 + i * .7, this.y + .25, .9 + Math.sin(i * 1.3) * .22); const m = new T.Mesh(new T.SphereGeometry(.2, 18, 12), new T.MeshStandardMaterial({ color: '#D9A441', metalness: .6, roughness: .35 })); m.position.copy(p); m.castShadow = true; this.scene.add(m); this.tubes.push({ o: m, p, y: m.position.y, dip: 0 }); continue; } this.tubes.push({ o, p, y: o.position.y, dip: 0 }); } this.new_();
  }
  private new_() { const n = [2, 3, 4][this.round]; const last = this.seq; this.seq = []; for (let i = 0; i < n; i++) { let k = this.r.int(0, 4); if (k === this.seq[i - 1] || (!i && k === last[0])) k = (k + 2) % 5; this.seq.push(k); } this.mine = false; this.i = 0; this.wait_ = 1.1; }
  private play_(k: number, loud = .6) { const t = this.tubes[k]; t.dip = 1; this.g.sfx('note', { pitch: Math.pow(2, [0, 3, 5, 7, 10][k] / 12) * .7, gain: loud }); this.g.sfx('squirt', { gain: .25, pitch: 1 + k * .1 }); this.burst(t.p.clone().setY(t.p.y + .5), 4, '#DDF4F0', { up: 2.6, r: .35, s: .06, g: 6, l: .6 }); }
  override hint() { return this.mine && !this.round && this.i < this.seq.length && !this.g.save.flags.knocked ? { k: 'tap' as const, p: this.tubes[this.seq[this.i]].p.clone().setY(this.tubes[0].p.y + .3) } : null; }
  tick(dt: number) {
    for (const t of this.tubes) { t.dip = Math.max(0, t.dip - dt * 2.2); if (t.o) { t.o.position.y = t.y - Math.sin(t.dip * Math.PI) * (this.doorway ? .08 : .62); t.o.scale.set(1 + t.dip * .12, 1, 1 + t.dip * .12); } } if (this.over || this.mine) return; this.wait_ -= dt; if (this.wait_ > 0) return;
    if (this.i < this.seq.length) { this.play_(this.seq[this.i++]); this.wait_ = this.i < this.seq.length ? .55 : .5; } else { this.mine = true; this.i = 0; if (this.round === 2) this.line(3); }
  }
  press(x: number, y: number) { if (!this.mine || this.over) return; let b = -1, d = 58; this.tubes.forEach((t, i) => { const p = this.scr(t.p.clone().setY(t.p.y + .3)), q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; b = i; } }); if (b < 0) return; if (b !== this.seq[this.i]) { this.tubes[b].dip = 1; this.g.sfx('back'); this.again(2, 'Listen once more.'); this.mine = false; this.i = 0; this.wait_ = 1; return; } this.play_(b); this.i++; if (this.i < this.seq.length) return; this.round++; if (this.round === 1) { this.line(0); this.g.save.flags.knocked = 1; } if (this.round === 2) this.line(1); if (this.round < 3) { this.new_(); this.wait_ = 1.3; return; } this.mine = false; [0, 1, 2, 3, 4, 3, 2, 1, 0].forEach((k, i) => void this.g.wait(.35 + i * .11).then(() => this.play_(k, .45))); this.win(new V(0, .6, -.2), 4.4, 2.8); }
  aim(): XY { if (!this.mine) { this.bot = 0; return null; } if (this.bot < .3) return null; this.bot = 0; const t = this.tubes[this.seq[this.i]]; return t ? this.scr(t.p.clone().setY(t.p.y + .3)) : null; }
}

// ------------------------------------------------------------ a line in the mud
const BOAT: number[][] = [[-1.9, 1.7], [-1.2, 1.25], [-1.75, .35], [-1.35, .95], [-.6, 1.15], [.4, 1.15], [1.2, .95], [1.75, .3], [.15, .38], [.1, -2.1], [1.35, -.35], [.1, -.15], [.02, -1.9], [-1.0, -.3], [-.05, .02], [-.05, .38], [-1.75, .35]], OI: number[][] = [[-2.1, 1.9], [-1.7, .5], [-1.6, -.9], [-1.25, -1.6], [-.75, -1.75], [-.2, -1.45], [.02, -.6], [-.05, .35], [-.5, .95], [-1.05, .95], [-1.5, .4], [-1.62, -.5], [-1.4, -1.35], [-.95, -1.85], [-.1, -2.15], [.7, -2.1], [1.0, -1.75], [1.0, -.4], [1.0, .95], [1.35, 1.5], [1.9, 1.9]];
class Trail extends Sight {
  private P: P2[] = []; private at = 0; private sheet: Sheet; private snail: Actor; private y: number; private shown = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.pitch = 1.1; const raw = (q.id === 'trail2' ? OI : BOAT).map((p) => new V(p[0], 0, p[1])); const n = raw.length; const c = q.id === 'trail2' ? new T.CatmullRomCurve3(raw, false, 'catmullrom', .5) : null; if (c) for (const p of c.getSpacedPoints(240)) this.P.push({ x: p.x, z: p.z }); else for (let i = 0; i < n - 1; i++) { const m = Math.ceil(raw[i].distanceTo(raw[i + 1]) / .06); for (let k = 0; k < m; k++) { const p = raw[i].clone().lerp(raw[i + 1], k / m); this.P.push({ x: p.x, z: p.z }); } } this.y = this.gy(0, 0); this.sheet = new Sheet(this, -2.8, -3, 5.6, 5.6, new T.MeshStandardMaterial({ roughness: .08 }), .025); this.snail = this.prop('roughPeriwinkle', this.P[0].x, this.y, this.P[0].z, .38); this.reveal(12);
  }
  /** the line shows only a little way ahead */
  private thin(i: number) { const u = i / this.P.length; return this.q.id === 'trail2' && THIN.some(([a, b]) => u >= a && u < b); }
  private reveal(to: number) { const P = this.P; to = Math.min(P.length - 1, to); for (; this.shown < to; this.shown++) { const a = P[this.shown], b = P[this.shown + 1]; this.sheet.line(a, b, .17, '#3B2D2466'); this.sheet.line(a, b, .1, '#8F8374'); } }
  override hint() { return this.at > 6 || this.held || this.t < 1.2 ? null : { k: 'tap' as const, p: new V(this.P[Math.floor(this.at)].x, this.y, this.P[Math.floor(this.at)].z) }; }
  tick(dt: number) { const p = this.P[Math.floor(this.at)], q = this.P[Math.min(this.P.length - 1, Math.floor(this.at) + 3)]; this.snail.position.lerp(new V(p.x, this.gy(p.x, p.z), p.z), near(dt, 12)); if (q !== p) this.snail.rotation.y = Math.atan2(q.x - p.x, q.z - p.z); creatureAct(this.snail, this.t, { move: this.held ? .5 : 0 }); this.g.hold('drag', this.held && !this.over ? .18 : 0); }
  press(x: number, y: number) { this.drag(x, y); }
  drag(x: number, y: number) {
    const p = this.floorAt(x, y, this.y); let i = Math.floor(this.at), b = -1; for (let k = i; k < Math.min(this.P.length, i + 14); k++) if (Math.hypot(this.P[k].x - p.x, this.P[k].z - p.z) < .4) b = k; if (b <= i) { if (b < 0 && this.at > 4) this.line(0); return; } for (; i < b; i++) { const a = this.P[i], c = this.P[i + 1]; if (this.thin(i)) this.sheet.line(a, c, .045, '#CFC6B4'); else { this.sheet.line(a, c, .2, '#E9E3D2'); this.sheet.line(a, c, .06, '#FFFFFF', -3, -3); } } const n0 = Math.floor(this.at / 16), n1 = Math.floor(b / 16); if (n1 > n0) this.g.sfx('note', { pitch: Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24][n1 % 11] / 12) * .8, gain: .3 }); this.at = b; this.reveal(b + 14); const k = b / (this.P.length - 1); if (k > .12) this.line(0); if (k > .5) this.line(1); if (k >= .985) { this.line(2); this.win(new V(0, .1, -.2), 5.4, 2.6); }
  }
  aim(): XY { const p = this.P[Math.min(this.P.length - 1, Math.floor(this.at) + 6)]; return this.bot < .3 ? null : this.scr(new V(p.x, this.y, p.z)); }
}

// ------------------------------------------------------------ nobody in it
class Suit extends Sight {
  private suit: Actor; private lid: T.Object3D | null; private k = 0; private soft: Actor; private weed: { a: Actor; k: number; d: number }[] = []; private found = 0; private C = new V(.75, 0, -1.9); private cur: Suit['weed'][number] | null = null; private opened = 0;
  constructor(g: Game, q: SightSpot) { super(g, q, 1.2); this.zoomT = .7; this.suit = this.prop('crabSuit', -.35, this.gy(-.35, .7), .7, 1.45, .15, 'shoreCrab'); this.lid = this.suit.part('lid') ?? null; this.C.y = this.gy(this.C.x, this.C.z); this.soft = this.prop('softCrab', this.C.x, this.C.y, this.C.z, 1.0, -.1, 'shoreCrab'); this.soft.show('eyes', 'shut'); [[-.5, .25, 1.1], [.35, .5, -.6], [.05, .75, .3]].forEach(([dx, dz, ry], i) => { const a = this.prop(['wrackA', 'wrackB', 'dulse'][i], this.C.x + dx, this.C.y + .62, this.C.z + dz * .8 + .1, 1, ry); a.updateMatrixWorld(true); const s = new T.Box3().setFromObject(a).getSize(new V()); a.scale.setScalar(2.15 / Math.max(s.x, s.z)); this.weed.push({ a, k: 0, d: dx < .1 ? -1 : 1 }); }); }
  override hint() { return this.t < 1.2 || this.held || this.over ? null : this.opened > 1.4 ? { k: 'side' as const, p: this.C.clone().setY(.6) } : this.k < .1 ? { k: 'up' as const, p: new V(-.35, .6, .9) } : null; }
  tick(dt: number) {
    if (this.lid) this.lid.rotation.x = -ease(this.k) * 1.75; if (this.k >= .98) { if (!this.opened) { this.line(0); this.g.sfx('open'); this.g.sfx('glass', { gain: .3, pitch: .8 }); } this.opened += dt; } else if (!this.held && !this.opened) this.k = Math.max(0, this.k - dt * 1.5); if (this.opened > 1.4) { this.line(1, 'Draw the weed aside.'); if (Math.random() < dt * 1.6) this.bubbles(this.C.clone().setY(.5), 1); this.eyeT = (this.eyeT ?? new V()).set(.25, .3, -.75); this.zoomT = .86; }
    for (const w of this.weed) { if (w.k > .6 && w !== this.cur) w.k = Math.min(this.found ? 2.3 : 1.6, w.k + dt * 2); w.a.position.x = this.C.x + (w.a.userData.x ??= w.a.position.x - this.C.x) + w.d * w.k * 1.5; w.a.rotation.z = Math.sin(this.t * 1.4 + w.d) * .05 - w.d * w.k * .3; } if (!this.found && this.weed.every((w) => w.k > .6)) { this.found = .001; this.soft.show('eyes', 'open'); this.g.sfx('meet'); this.line(2); this.win(this.soft.position.clone(), 3.2, 2.8); } if (this.found) this.found += dt; creatureAct(this.soft, this.t, { fear: this.found ? .5 : 0, move: 0 }); this.soft.position.y = this.C.y + Math.abs(Math.sin(this.found * 6)) * .06 * Math.max(0, 1 - this.found);
  }
  press(x: number, y: number) { if (this.opened < 1.4) return; let d = 110; this.cur = null; for (const w of this.weed) { if (w.k > .6) continue; const p = this.scr(w.a.position), q = Math.hypot(p.x - x, p.y - y); if (q < d) { d = q; this.cur = w; } } if (this.cur) this.g.sfx('sweep', { gain: .4 }); }
  drag(_x: number, _y: number, dx: number, dy: number) { if (this.opened < 1.4) { if (!this.opened) { this.k = clamp(this.k - dy / 170, 0, 1); this.g.hold('lift', clamp(Math.abs(dy) / 20, 0, .6)); } return; } if (this.cur) { if (Math.abs(this.cur.k) < .05 && Math.abs(dx) > 1) this.cur.d = Math.sign(dx); this.cur.k = Math.max(0, this.cur.k + dx * this.cur.d / 110); this.g.hold('drag', .3); } }
  lift() { this.cur = null; this.g.hold('lift', 0); }
  aim(): XY { if (this.opened && this.opened < 1.6) { this.bot = 0; return null; } if (this.bot > 1) { this.bot = 0; return null; } if (!this.opened) { const p = this.scr(new V(-.35, .5, .9)); return { x: p.x, y: p.y - this.bot * 220 }; } const w = this.weed.find((q) => q.k <= .6); if (!w) return null; const p = this.scr(new V(this.C.x + (w.a.userData.x ?? 0), w.a.position.y, w.a.position.z)); return { x: p.x + (this.bot < .12 ? 0 : (this.bot - .12) * 150 * w.d), y: p.y }; }
}

// ------------------------------------------------------------ close your eyes
class Seal extends Sight {
  private a: Actor; private lids: HTMLElement[] = []; private shut = false; private left = 2.2; private e = 0; private trust = 0; private miss = 0; private zt = -1.35; private asleep = false; private ok = 0; private y: number; private boot: Actor;
  constructor(g: Game, q: SightSpot) { super(g, q); this.y = this.gy(0, 0); this.pitch = .72; this.zoomT = .72; this.a = this.prop('sealPup', 0, this.y, -1.35, 1.1, .12, 'harborPorpoise'); this.boot = this.prop(has('bootA') ? 'bootA' : 'dryBoots', 0, this.y, 2.15, 1, Math.PI); { const s = new T.Box3().setFromObject(this.boot).getSize(new V()); this.boot.scale.setScalar(1.18 / Math.max(s.x, s.y, s.z)); this.boot.position.set(.42, this.y + .1, 2.0); this.boot.quaternion.setFromEuler(new T.Euler(.82, 0, -.2)).multiply(new T.Quaternion().setFromAxisAngle(new V(0, 1, 0), Math.PI - .3)); const up = new V(0, 1, 0).applyQuaternion(this.boot.quaternion), foot = this.boot.position.clone().addScaledVector(up, .8), knee = foot.clone().addScaledVector(up, 4.4), m = foot.clone().lerp(knee, .5), leg = new T.Mesh(dyed(new T.CylinderGeometry(.5, .25, foot.distanceTo(knee), 20, 6), '#35506B'), MAT.clay); leg.position.copy(m); leg.quaternion.setFromUnitVectors(new V(0, 1, 0), knee.clone().sub(foot).normalize()); leg.castShadow = true; this.scene.add(leg); } for (const k of ['up', 'dn']) { const e = h('div', 'lid ' + k); g.ui.play.prepend(e); this.lids.push(e); } }
  override hint() { return this.shut && !this.held && this.ok < 2 && !this.over ? { k: 'tap' as const, p: new V(0, .3, 1.2) } : null; }
  tick(dt: number) {
    const a = this.a; this.left -= dt; if (!this.asleep && this.left <= 0) { this.shut = !this.shut; this.left = this.shut ? 1.7 + this.trust * .25 : 1.6 + this.r.next() * .9; this.g.sfx(this.shut ? 'calm' : 'bubble', { gain: this.shut ? .45 : .5, pitch: this.shut ? .8 : 1.2 }); a.show('eyes', this.shut ? 'shut' : 'open'); this.ok = 0; if (!this.shut && this.trust === 0) this.line(0, 'When its eyes close, hold your thumb down.'); }
    const match = this.held === this.shut; this.e += ((this.held ? 1 : 0) - this.e) * near(dt, 9); this.lids.forEach((l, i) => { l.style.transform = `translateY(${(i ? 1 : -1) * (1 - this.e) * 100}%)`; }); if (!this.asleep) { if (this.shut && match) { this.ok += dt; if (this.ok > .95) { this.ok = -9; this.trust++; this.g.sfx('heart', { gain: .5 }); const q = this.scr(a.position); this.g.ui.pop(q.x, q.y - 110, ['It blinked back', 'Again', 'Closer', 'Asleep'][Math.min(3, this.trust - 1)], '#FFE3A0'); this.line(Math.min(3, this.trust)); this.zt = [-1.35, -.9, -.2, .62, .62][Math.min(4, this.trust)]; if (this.trust >= 3) { this.asleep = true; a.show('eyes', 'shut'); this.left = 9; void this.g.wait(1.5).then(() => { this.line(3); this.win(a.position.clone().add(new V(0, .3, .5)), 4.2, 3); }); } } } else if (!match && this.held && !this.shut) { this.miss += dt; if (this.miss > .6) { this.miss = -1; this.goal('It is looking at you', 'Open your eyes: lift your thumb.'); } } else this.miss = Math.min(0, this.miss); }
    const mv = Math.abs(this.zt - a.position.z) > .03; if (mv) { a.position.z += Math.sign(this.zt - a.position.z) * dt * .55; a.position.y = this.y + Math.abs(Math.sin(this.t * 6)) * .09; a.rotation.x = Math.sin(this.t * 6) * .05; if (Math.random() < dt * 5) this.burst(a.position.clone().add(new V(0, 0, 1)), 1, '#D9B98E', { up: .4, s: .1 }); } else { a.position.y = this.y; a.rotation.x *= .9; }
    const H = a.part('head'), br = Math.sin(this.t * 1.5); if (H) { const d = this.asleep ? .32 : this.shut ? .12 : -.06; H.rotation.x += (d + br * .02 - H.rotation.x) * near(dt, 4); H.rotation.z += ((this.shut ? .1 : Math.sin(this.t * .7) * .12) - H.rotation.z) * near(dt, 3); } a.scale.set(1.1, 1.1 * (1 + br * .012), 1.1); const f = mv ? Math.sin(this.t * 6) * .5 : 0; const L = a.part('flipL'), R = a.part('flipR'); const u = this.asleep || this.shut ? 0 : Math.max(0, Math.sin(this.t * 1.1)) * .12; if (L) L.rotation.z = -Math.abs(f) - u; if (R) R.rotation.z = Math.abs(f) + u; const T_ = a.part('tail'); if (T_) { T_.rotation.x = .12 + Math.sin(this.t * 1.3) * .1; T_.rotation.y = Math.sin(this.t * .9) * .15; }
  }
  aim(): XY { return this.shut && !this.asleep ? this.scr(new V(0, .3, 1.2)) : null; } exit() { this.lids.forEach((l) => l.remove()); super.exit(); }
}

// ------------------------------------------------------------ the pool has a lid
class Ice extends Sight {
  private lid: Actor; private panes: { o: T.Object3D; c: T.Vector3; p: T.Vector3; taps: number; off: number; drop: T.Vector3 }[] = []; private cur: Ice['panes'][number] | null = null; private n = 0; private y = .1; private crab: Actor; private star: Actor; private moved = 0;
  constructor(g: Game, q: SightSpot) {
    super(g, q, 0); this.lid = this.prop('iceLid', 0, 0, 0, 1, 0, 'pane'); see(this.lid, .62, { emissive: '#CFEFFF', emissiveIntensity: .1, roughness: .12 }); this.lid.updateMatrixWorld(true); pool(this, 0, -.4, 1.75, .02); for (let i = 1; i <= 6; i++) { const o = this.lid.part('pane' + i); if (o) this.panes.push({ o, c: new T.Box3().setFromObject(o).getCenter(new V()), p: o.position.clone(), taps: 0, off: 0, drop: new V() }); }
    this.crab = this.prop('shoreCrab', -.6, -.42, -.7, .5, .6); this.star = this.prop('sandGoby', .5, -.3, -.2, .5, 1);
  }
  override hint() { return this.t < 1.2 || this.n > 1 || this.held || !this.panes.length ? null : { k: (this.panes.some((p) => p.taps > 1 && !p.off) ? 'side' : 'tap') as 'side' | 'tap', p: this.panes[0].c.clone() }; }
  tick(dt: number) {
    creatureAct(this.crab, this.t, { move: .2 + .1 * this.n }); creatureAct(this.star, this.t, { swim: true, move: .6 }); this.star.position.set(Math.sin(this.t * .7) * .9, -.28, -.4 + Math.cos(this.t * .7) * .6); this.star.rotation.y = this.t * .7 + Math.PI / 2;
    for (const [i, p] of this.panes.entries()) { if (p.off) { p.off = Math.min(1, p.off + dt * 1.4); p.o.position.lerp(p.drop, near(dt, 6)); p.o.rotation.z += (.35 * (i % 2 ? 1 : -1) - p.o.rotation.z) * near(dt, 4); p.o.rotation.x += (.25 - p.o.rotation.x) * near(dt, 4); } else if (p !== this.cur) { p.o.position.lerp(p.p.clone().setY(p.p.y + (p.taps > 1 ? .07 : 0)), near(dt, 9)); p.o.rotation.x = p.taps > 1 ? Math.sin(this.t * 2 + i) * .05 : p.taps ? .025 : 0; } }
  }
  private at(x: number, y: number) { let b: Ice['panes'][number] | null = null, d = 90; for (const p of this.panes) { if (p.off) continue; const q = this.scr(p.c), k = Math.hypot(q.x - x, q.y - y); if (k < d) { d = k; b = p; } } return b; }
  press(x: number, y: number) { const p = this.at(x, y); this.moved = 0; if (!p) return; if (p.taps < 2) { p.taps++; const q = this.floorAt(x, y, .15); this.g.sfx('glass', { pitch: p.taps > 1 ? .8 : 1.2, gain: .6 }); this.g.sfx('snap', { gain: .25, pitch: 1.7 }); this.shake = .05; this.burst(q, 7, '#F2FBFF', { up: 1.4, r: 1.2, s: .06, g: 5 }); this.line(0); if (p.taps > 1) { const s = this.scr(p.c); this.g.ui.pop(s.x, s.y - 20, 'Loose'); } return; } this.cur = p; this.g.sfx('stone_up', { gain: .4, pitch: 1.6 }); }
  drag(x: number, y: number, dx: number, dy: number) { const p = this.cur; if (!p) return; this.moved += Math.hypot(dx, dy); const w = this.floorAt(x, y, .6); p.o.position.lerp(p.p.clone().add(new V(w.x - p.c.x, .5, w.z - p.c.z)), .5); if (this.moved > 95) this.out(p, dx, dy); }
  private out(p: Ice['panes'][number], dx: number, dy: number) { this.cur = null; const i = this.n++; const a = Math.atan2(dy, dx), s = Math.abs(dx) + Math.abs(dy) > .5 ? a : p.c.x > 0 ? 0 : Math.PI; const X = Math.cos(s) * 2.55, Z = -.4 + Math.sin(s) * 2.7; p.drop.copy(p.p).add(new V(X - p.c.x, .16 + i * .02, Z - p.c.z)); p.off = .001; this.g.sfx('glass', { pitch: 1 + i * .12, gain: .5 }); this.g.sfx('drip'); if (this.n === 1) this.line(1); if (this.n === 3) this.line(2); if (this.n >= this.panes.length) { this.line(3); this.win(new V(0, 0, -.4), 4.6, 2.8); } }
  lift() { const p = this.cur; if (p && this.moved > 40) this.out(p, p.c.x, p.c.z + .4); this.cur = null; }
  aim(): XY { const p = this.panes.find((q) => !q.off); if (!p) return null; const q = this.scr(p.c); if (p.taps < 2) return Math.floor(this.bot * 5) % 2 ? q : null; if (!this.cur) { this.bot = 0; return Math.random() < .5 ? q : null; } const s = p.c.x >= 0 ? 1 : -1; return { x: q.x + s * Math.min(130, this.bot * 260), y: q.y }; }
}

// ------------------------------------------------------------ a horn that grew
class Horn extends Sight {
  private a: Actor; private breath = 0; private tone = 0; private good = 0; private rings: { m: T.Mesh; t: number; k: number }[] = []; private nxt = 0; private p = 1; private heard = false; private y: number;
  constructor(g: Game, q: SightSpot) { super(g, q); this.y = this.gy(0, .6); this.a = this.prop('kelpHorn', 0, this.y, .4, 1.15, .25, 'driftA'); }
  private mouth() { const b = new T.Box3().setFromObject(this.a); return new V(b.max.x - .2, this.y + 1.0, (b.min.z + b.max.z) / 2); }
  override hint() { return this.good || this.held || this.t < 1.2 ? null : { k: 'tap' as const, p: this.a.position.clone().setY(.6) }; }
  tick(dt: number) {
    const up = this.held || this.heard ? 1 : 0; this.a.position.y += (this.y + up * .75 - this.a.position.y) * near(dt, 7); this.a.rotation.z += (up * .32 - this.a.rotation.z) * near(dt, 6); if (this.held && !this.over && !this.heard) { this.breath += dt; if (this.breath > .55) { this.tone += dt; this.nxt -= dt; this.a.scale.setScalar(1.15 + Math.sin(this.t * 60) * .012); if (this.nxt <= 0) { this.nxt = .42; this.g.sfx('foghorn', { pitch: this.p * 2.1, gain: .3 }); this.ring(this.mouth(), .7 + this.p * .2, '#FFF3D6'); this.shake = .03; } } }
    for (const r of [...this.rings]) { r.t += dt; const k = r.t / 1.1; r.m.scale.setScalar(.3 + k * 2.4 * r.k); (r.m.material as T.MeshBasicMaterial).opacity = Math.max(0, .7 * (1 - k)); r.m.position.y += dt * .5; if (k >= 1) { this.scene.remove(r.m); this.rings.splice(this.rings.indexOf(r), 1); } }
  }
  private ring(p: T.Vector3, k: number, col: string) { const m = new T.Mesh(new T.TorusGeometry(.5, .035, 8, 32), new T.MeshBasicMaterial({ color: col, transparent: true, opacity: .7, depthWrite: false })); m.position.copy(p); m.quaternion.copy(this.g.stage.cam.quaternion); this.scene.add(m); this.rings.push({ m, t: 0, k }); }
  press(x: number) { this.breath = 0; this.tone = 0; this.nxt = 0; this.p = .75 + clamp(x / innerWidth, 0, 1) * .6; this.g.sfx('silt', { gain: .25, pitch: 1.6 }); } drag(x: number) { this.p = .75 + clamp(x / innerWidth, 0, 1) * .6; }
  lift() { if (this.heard) return; if (this.tone < .9) { this.again(0, 'Hold it longer.'); this.g.sfx('squirt', { gain: .4, pitch: .6 }); this.burst(this.mouth(), 4, '#D9B98E', { up: .5, s: .09 }); return; } this.good++; this.again(1, this.good > 1 ? '' : 'Once more, up the hill.'); if (this.good < 2) return; this.heard = true; const p = this.p; void this.g.wait(1.3).then(() => { this.again(2); this.g.sfx('foghorn', { pitch: p, gain: .75 }); this.shake = .12; for (let i = 0; i < 3; i++) void this.g.wait(i * .3).then(() => this.ring(new V(1.2, 1.4, -2.9), 1.7, '#FFD98A')); this.win(this.a.position.clone().add(new V(0, .3, 0)), 4, 3); }); }
  aim(): XY { if (this.heard) return null; const k = this.bot % 2.8; return k > .5 && k < 2.3 ? this.scr(this.a.position.clone().setY(.6)) : null; }
}

// ------------------------------------------------------------ blue
class Glow extends Sight {
  private sheet: Sheet; private L: { a: P2; b: P2; t: number }[] = []; private last: P2 | null = null; private len = 0; private flare = 0; private motes: T.Points;
  constructor(g: Game, q: SightSpot) {
    super(g, q); this.pitch = 1.15; this.set.visible = false; this.scene.background = new T.Color('#04141C'); const w = new T.Mesh(new T.PlaneGeometry(16, 20).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#0A2A36', roughness: .25 })); this.scene.add(w); this.sheet = new Sheet(this, -3.4, -4.2, 6.8, 7.8, new T.MeshBasicMaterial({ blending: T.AdditiveBlending }), .05, true); const n = 160, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) p.set([this.r.range(-3.4, 3.4), .12, this.r.range(-4.2, 3.4)], i * 3); this.motes = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(p, 3)), new T.PointsMaterial({ color: '#6FE3FF', size: .05, transparent: true, opacity: .5 })); this.scene.add(this.motes);
  }
  override hint() { return this.len > 1 || this.held || this.t < 1 ? null : { k: 'side' as const, p: new V(0, .1, -.2) }; }
  tick(dt: number) {
    (this.motes.material as T.PointsMaterial).opacity = .3 + Math.sin(this.t * 1.7) * .15 + this.flare * .4; const c = this.sheet.c; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, this.sheet.cv.width, this.sheet.cv.height); c.globalCompositeOperation = 'lighter'; this.flare = Math.max(0, this.flare - dt * .4); for (const q of this.L) { q.t += dt; const k = Math.max(0, 1 - q.t / 2.6), a = Math.max(k * k, this.flare); if (a < .02) continue; const [x, y] = this.sheet.p(q.a.x, q.a.z), [u, v] = this.sheet.p(q.b.x, q.b.z); for (const [w, o] of [[58, .1], [26, .28], [8, .9]]) { c.strokeStyle = `rgba(${w > 40 ? '20,120,220' : w > 10 ? '50,190,255' : '215,250,255'},${o * a})`; c.lineWidth = w; c.beginPath(); c.moveTo(x, y); c.lineTo(u, v); c.stroke(); } } this.sheet.tex.needsUpdate = true;
  }
  press(x: number, y: number) { const p = this.floorAt(x, y, .15); this.last = { x: p.x, z: p.z }; this.g.sfx('drip'); }
  drag(x: number, y: number) { const p = this.floorAt(x, y, .15), l = this.last; if (!l) return; const d = Math.hypot(p.x - l.x, p.z - l.z); if (d < .05) return; this.L.push({ a: l, b: { x: p.x, z: p.z }, t: 0 }); if (this.L.length > 260) this.L.shift(); this.last = { x: p.x, z: p.z }; this.len += d; this.g.hold('drag', .25); if (Math.floor(this.len / 2) > Math.floor((this.len - d) / 2)) this.g.sfx('note', { pitch: Math.pow(2, [0, 3, 5, 7, 10, 12, 15][Math.floor(this.len / 2) % 7] / 12), gain: .25 }); if (this.len > 2) this.line(0); if (this.len > 14) this.line(1); if (this.len > 30) { this.line(2); this.flare = 1.4; this.g.sfx('fanfare', { gain: .5 }); this.win(new V(0, .1, -.3), 6.4, 3); } }
  aim(): XY { const a = this.bot * 1.9; return this.scr(new V(Math.sin(a) * 1.7, .15, -.4 + Math.sin(a * 2.1) * 1.5)); }
}

const KINDS: Record<string, new (g: Game, q: SightSpot) => Sight> = { hermit: Hermit, channel: Channel, pour: Pour, egg: Egg, scar: Scar, cairn: Cairn, tangle: Tangle, still: Still, carry: Carry, knock: Knock, trail: Trail, suit: Suit, seal: Seal, ice: Ice, horn: Horn, glow: Glow };
export const openSight = (g: Game, q: SightSpot): Sight => new KINDS[SIGHT[q.id].kind](g, q);
/** what stands on the shore to be noticed: model and size */
export const SHOWN: Record<string, [string, number]> = { hermit: ['hermitCrab', .9], channel: ['sandSmelt', .75], pour: ['beadletAnemone', .62], egg: ['eggCase', .9], scar: ['limpetB', .8], cairn: ['cairnBase', 1.6], tangle: ['netTangle', 1.3], still: ['keyhole', .5], carry: ['moonJelly', 1.1], knock: ['piddockRock', 1.7], trail: ['roughPeriwinkle', .6], suit: ['crabSuit', 1.1], seal: ['sealPup', 2.1], ice: ['iceLid', 2.2], horn: ['kelpHorn', 1.6], glow: ['moonJelly', .8] };

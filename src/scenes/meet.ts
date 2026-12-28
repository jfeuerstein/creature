// Six ways to be with an animal, one for each kind of temper. Close.ts finds it; this is what happens between the two of you.
import * as T from 'three';
import { CREATURE, kindOf, type Kind } from '../content/creatures';
import { Actor, has } from '../render/models';
import { creatureAct, shutTo } from '../render/puppet';
import { Rng } from '../sim/rng';
import { FEEL } from '../feel';
import { h } from '../ui/ui';
import type { Meeting as Set3 } from './close';

const V = T.Vector3; const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)); const ease = (t: number) => t * t * (3 - 2 * t); const TAU = Math.PI * 2;
export interface Area { x0: number; x1: number; z0: number; z1: number }
/** what the top of the screen says: the feeling, and how, until you know */
/** the ones that open and shut, each in its own words */
export const SHUT: Record<string, string> = { acornBarnacle: 'Feet in, waiting', sandMason: 'Down its own chimney', beadletAnemone: 'Closed, like a fist', starSeaSquirt: 'Every door shut', stalkedJellyfish: 'All its arms folded', lightBulbSeaSquirt: 'Lights on, doors shut', cupCoral: 'Drawn right in', deadMansFingers: 'Only fingers, so far', queenScallop: 'Shut, and listening' };
export const SAY: Record<Kind, [string, string]> = {
  run: ['It runs from your thumb', 'Use that. Drive it into the ring of stones.'],
  open: ['Shut tight', 'Tap when the ring closes, and a drop will fall.'],
  pull: ['It pulls, you hold', 'Thumb down. Slide up while it rests, and stop when it pulls.'],
  shy: ['Gone indoors', 'Rest your thumb beside it and wait. Then carry it to the ring of stones, slowly.'],
  hide: ['Now where?', 'Watch which mound it goes under. Tap that one.'],
  swim: ['Stay with it', 'Keep your thumb on it. When it looks at you, hold still.'],
};
const COL = ['#F6ECD8', '#E3A93C', '#8CD0C6'];

export abstract class Manner {
  el = h('div', 'loupe'); prog = 0; stage = 1; fear = 0; held = false; tx = innerWidth / 2; ty = innerHeight * .6; state: 'run' | 'end' = 'run'; startled = false; got = 0; time = 0; frozen = 0; warn = 0;
  /** how close the camera leans, and whether it goes along with the animal */
  zoom = .72; follow = 0; rest = 2.2; protected idle = 0; protected rnd: Rng; protected facing: number; protected r = 78; protected dash = false; private last = ''; private note = 0; private seen = false;
  constructor(public s: Set3, public a: Actor, public id: string, public max: number, public quick: boolean, seed: number, public area: Area) { this.rnd = new Rng(seed); this.facing = a.rotation.y; s.g.ui.play.append(this.el); s.g.sfx('calm'); }
  get c() { return this.id === this.s.spot?.c ? this.s.c : CREATURE[this.id]; } get slow() { const g = this.s.g; return (g.save.set.slow ? .7 : 1) * (g.ate('night') && g.save.tide === 'night' ? .72 : 1) * (g.ate('light') ? .86 : 1); } get hard() { return [1, 1.18, 1.36][this.stage - 1]; }
  protected settled() {} abstract tick(dt: number): void; press(_x: number, _y: number) {} drag(_dx: number, _dy: number) {} lift() {}
  /** where a patient finger would be now; null means lifted */
  abstract aim(): { x: number; y: number } | null;
  down(x: number, y: number) { this.held = true; this.tx = x; this.ty = y; this.idle = 0; if (this.state === 'run' && this.walk <= 0 && this.time > .25) this.press(x, y); }
  move(x: number, y: number) { const dx = x - this.tx, dy = y - this.ty; this.tx = x; this.ty = y; this.idle = 0; if (this.state === 'run') this.drag(dx, dy); }
  up() { this.held = false; if (this.state === 'run') this.lift(); }
  end(startled = false) { if (this.state === 'end') return; this.state = 'end'; this.startled = startled; this.el.style.transition = 'opacity .3s,transform .3s'; this.el.style.opacity = '0'; this.el.style.transform = 'scale(1.25)'; this.tidy(); }
  tidy() {}
  private walk = 0; private wf = new V(); private wt = new V();
  /** out from under the stone, into the open */
  protected enter() { const p = this.a.position, A = this.area; this.wt.set(clamp(p.x, A.x0 + .5, A.x1 - .5), p.y, clamp(p.z, A.z0 + .7, A.z1 - .5)); this.wf.copy(p); if (this.wf.distanceTo(this.wt) > .3) this.walk = 1; }
  update(dt: number) {
    if (this.state === 'end') return; if (this.walk > 0) { this.walk = Math.max(0, this.walk - dt * 1.9); const k = ease(1 - this.walk), p = this.a.position; p.lerpVectors(this.wf, this.wt, k); p.y = this.wt.y + Math.abs(Math.sin(k * 14)) * .08; this.face(Math.atan2(this.wt.x - this.wf.x, this.wt.z - this.wf.z), 10, dt); creatureAct(this.a, this.s.t, { move: 1, fear: 0, seed: 1 }); this.el.style.opacity = '0'; if (this.walk <= 0) { this.el.style.opacity = '1'; this.settled(); } return; }
    this.time += dt; this.tick(dt); if (this.state !== 'run') return; const p = this.a.position, q = this.s.scr(new V(p.x, p.y + .35, p.z)); this.el.style.left = q.x + 'px'; this.el.style.top = q.y + 'px'; this.paint();
    if (this.fear > .5 && !this.seen) { this.seen = true; this.s.noticed(); } if (this.fear >= 1) { this.end(true); return; } if (this.prog >= 1) { this.level(q); return; }
    if (this.got > 0 && !this.held) { this.idle += dt; if (this.idle > this.rest) this.end(); } if (this.time > 42) this.end(this.got === 0);
  }
  protected level(q: { x: number; y: number }) {
    const g = this.s.g; this.got = this.stage; g.sfx('star', { pitch: 1 + this.stage * .12 }); this.s.picture(this.a.position); this.s.burst(this.a.position.clone().setY(this.a.position.y + .3), 9, ['#FFF3D6', '#FFD98A', '#C8FFF4'][this.stage - 1], { up: 2.2, r: 1.6, s: .07, g: 3 });
    g.ui.pop(q.x, q.y - 78, this.quick && this.stage < this.max ? 'It knows you' : ['There', 'It carries on', 'It forgot you were here'][this.stage - 1], ['#fff', '#FFE3A0', '#C8FFF4'][this.stage - 1]);
    if (this.stage >= this.max) { this.end(); return; } const lv = document.querySelector('#ui .play .leave span'); if (lv) lv.textContent = 'That is enough'; this.stage++; this.prog = 0; this.note = 0; this.fear *= .5; this.idle = 0; this.next(); this.s.goal(this.stage === 2 ? 'A little longer?' : 'One more secret?', this.again());
  }
  next() {} again() { return 'Go on to learn more, or let it be.'; }
  protected chime(n = 10) { const f = Math.floor(clamp(this.prog, 0, 1) * n); if (f > this.note) this.s.g.sfx('note', { pitch: Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26][f % 12] / 12), gain: .28 }); this.note = f; }
  protected scare(k: number, msg = '') { this.s.noticed(); this.fear = Math.min(1, this.fear + k * (.7 + this.c.nerves * .6) * this.slow); this.s.g.sfx('startle', { gain: .4 }); this.s.shake = .06; if (msg) { const q = this.s.scr(this.a.position); this.s.g.ui.pop(q.x, q.y - 70, msg); } }
  protected face(a: number, k: number, dt: number) { let d = a - this.facing; d = Math.atan2(Math.sin(d), Math.cos(d)); this.facing += d * (1 - Math.exp(-dt * k)); this.a.rotation.y = this.facing; }
  protected paint() {
    const r = this.r, C2 = TAU * r, col = COL[this.stage - 1], prev = this.stage > 1 ? COL[this.stage - 2] : '#ffffff33'; const k = `${Math.round(this.prog * 90)}|${Math.round(this.fear * 40)}|${this.stage}|${r}|${this.dash}|${this.extraKey()}`; if (k === this.last) return; this.last = k;
    this.el.innerHTML = `<svg viewBox="-88 -88 176 176"><circle r="${r}" fill="none" stroke="#0003" stroke-width="14"/><circle r="${r}" fill="none" stroke="${prev}" stroke-width="7"/><circle r="${r}" fill="none" stroke="${col}" stroke-width="9" stroke-linecap="round" stroke-dasharray="${C2 * clamp(this.prog, 0, 1)} ${C2}" transform="rotate(-90)"/>${this.dash ? `<circle r="${r - 12}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="4 9"/>` : ''}${this.fear > .04 ? `<circle r="${r + 11}" fill="none" stroke="#BE4E31" stroke-width="6" stroke-dasharray="${TAU * (r + 11) * this.fear} 999" transform="rotate(90)" stroke-linecap="round"/>` : ''}${this.extra()}</svg>`;
  }
  protected extra() { return ''; } protected extraKey() { return ''; }
  /** a spot in the area well away from the animal */
  protected away(min: number) { const A = this.area, p = this.a.position; let b = new V(p.x, 0, p.z), bd = -1; for (let i = 0; i < 14; i++) { const x = clamp(this.rnd.range(A.x0 + .15, A.x1 - .15), -1.05, 1.05), z = this.rnd.range(A.z0 + .3, A.z1 - .1), d = Math.hypot(x - p.x, z - p.z); if (d > min && d < min + 1.1) return new V(x, 0, z); if (d > bd && d < min + 1.4) { bd = d; b = new V(x, 0, z); } } return b; }
}

/** a ring of small stones around damp sand, with a glint so you know it is meant for something */
class Dish {
  g = new T.Group(); private glow: T.Mesh; k = 0;
  constructor(private s: Set3, y: number) {
    const w = new T.Mesh(new T.CircleGeometry(.60, 30).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#6B4A33', roughness: .35, transparent: true, opacity: .42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -20, polygonOffsetUnits: -500 })); w.position.y = .02; w.receiveShadow = true; this.g.add(w);
    for (let i = 0; i < 12; i++) { const n = 'stone' + 'ABCDEFGH'[(i * 3) % 8]; if (!has(n)) continue; const o = new Actor(n, true), a = i / 12 * TAU; const b = new T.Box3().setFromObject(o), z = b.getSize(new V()); o.scale.setScalar((.30 + (i * 7 % 5) * .03) / Math.max(z.x, z.z)); o.position.set(Math.cos(a) * .72, .0, Math.sin(a) * .72); o.rotation.y = a * 2.3; this.g.add(o); }
    this.glow = new T.Mesh(new T.RingGeometry(.90, .98, 44).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#FFE9B8', transparent: true, opacity: .8, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -20, polygonOffsetUnits: -500 })); this.glow.position.y = .03; this.g.add(this.glow); this.g.position.y = y; this.g.visible = false; s.scene.add(this.g);
  }
  at(p: T.Vector3) { this.g.position.x = p.x; this.g.position.z = p.z; this.g.visible = true; this.k = 0; this.s.g.sfx('drip'); }
  near = 0; tick(dt: number, t: number) { this.k = Math.min(1, this.k + dt * 4); (this.glow.material as T.MeshBasicMaterial).color.set(this.near > .5 ? '#C8FFF4' : '#FFE9B8'); this.g.scale.setScalar(ease(this.k)); this.glow.scale.setScalar(1 + Math.sin(t * 5) * .06 + this.near * .10); (this.glow.material as T.MeshBasicMaterial).opacity = .55 + Math.sin(t * 5) * .25; }
}

// ------------------------------------------------------------------ run: a crab goes the way you are not
export class Run extends Manner {
  private dish: Dish; private v = new V(); private w = 0; private pinch = 0; private inT = 0; private y: number; private crab: boolean; private burstT = 1.5; override zoom = .74;
  constructor(...a: ConstructorParameters<typeof Manner>) { super(...a); this.y = this.a.position.y; this.crab = this.a.parts.has('clawL'); this.dish = new Dish(this.s, this.y - .02); this.w = this.rnd.range(0, TAU); this.enter(); this.next(); }
  override next() { this.dish.at(this.away(1.9)); this.inT = 0; } override again() { return 'It has thought of somewhere else to be.'; } override tidy() { this.dish.g.visible = false; }
  tick(dt: number) {
    const p = this.a.position, A = this.area, n = this.c.nerves, D = this.dish.g.position, max = (1.7 + n * 1.5) * this.hard * this.slow; this.pinch = Math.max(0, this.pinch - dt); let ax = 0, az = 0;
    if (this.held) { const f = this.s.floorAt(this.tx, this.ty, this.y), dx = p.x - f.x, dz = p.z - f.z, d = Math.hypot(dx, dz) || .01, R = 1.75; if (d < .3 && this.pinch <= 0) { this.pinch = .9; this.v.set(dx / d * 4, 0, dz / d * 4); this.scare(.3, this.crab ? 'Pinched' : 'Too close'); } else if (d < R) { const k = (1 - d / R) * 17; ax += dx / d * k; az += dz / d * k; } }
    this.w += (this.rnd.next() - .5) * dt * 9; this.burstT -= dt; if (this.burstT < 0) { this.burstT = this.rnd.range(1.4, 3.2) - n * .8; if (!this.held) { this.v.x += Math.cos(this.w) * 1.6; this.v.z += Math.sin(this.w) * 1.6; } } ax += Math.cos(this.w) * .9; az += Math.sin(this.w) * .9;
    if (p.x < A.x0) ax += (A.x0 - p.x) * 34; if (p.x > A.x1) ax -= (p.x - A.x1) * 34; if (p.z < A.z0) az += (A.z0 - p.z) * 34; if (p.z > A.z1) az -= (p.z - A.z1) * 34;
    const q = Math.hypot(p.x - D.x, p.z - D.z), inside = q < .56; if (inside) { this.inT += dt; ax += (D.x - p.x) * 9; az += (D.z - p.z) * 9; } else this.inT = Math.max(0, this.inT - dt);
    this.v.x += ax * dt; this.v.z += az * dt; this.v.multiplyScalar(Math.exp(-dt * (inside ? 5 : 2.4))); const sp = Math.hypot(this.v.x, this.v.z); if (sp > max * 1.7) this.v.multiplyScalar(max * 1.7 / sp); p.addScaledVector(this.v, dt); p.y = this.y + Math.abs(Math.sin(this.time * 13)) * .05 * Math.min(1, sp);
    if (sp > .25) { const w = Math.atan2(this.v.x, this.v.z) + (this.crab ? Math.PI / 2 : 0); let t = w - this.facing; t = Math.atan2(Math.sin(t), Math.cos(t)); this.face(this.crab && Math.abs(t) > Math.PI / 2 ? w + Math.PI : w, 9, dt); if (Math.random() < dt * sp * 4) this.s.burst(p, 1, '#D9BC90', { up: .5, r: .5, s: .06 }); } else this.face(0, 3, dt);
    const was = this.prog; this.prog = clamp(this.inT / .42, 0, 1); if (was < .1 && this.prog >= .1) this.s.g.sfx('splash', { gain: .35, pitch: 1.4 }); this.fear = Math.max(0, this.fear - dt * .03); this.dish.tick(dt, this.time); creatureAct(this.a, this.s.t, { move: Math.min(1, sp / 1.5), fear: this.pinch > 0 ? .5 : this.held ? .12 : 0, seed: 1 });
  }
  aim() { const p = this.a.position, D = this.dish.g.position, dx = p.x - D.x, dz = p.z - D.z, d = Math.hypot(dx, dz); if (d < .5) return null; return this.s.scr(new V(p.x + dx / d * .85, this.y, p.z + dz / d * .85)); }
}

// ------------------------------------------------------------------ open: something stuck to a rock, which will not be hurried
export class Open extends Manner {
  private ph = 0; private T = 1.25; private beat = 0; private open = 0; private need = 3; private tapped = false; private flash = 0; private bad = 0; private drop: T.Mesh; private dropT = 9; private k0: number; private lookAt = 0; override zoom = .44; override follow = 1; override rest = 3.6;
  constructor(...a: ConstructorParameters<typeof Manner>) { super(...a); this.r = 66; this.k0 = this.a.scale.x; this.drop = new T.Mesh(new T.SphereGeometry(.09, 14, 12).scale(1, 1.35, 1), new T.MeshStandardMaterial({ color: '#BDF0EA', roughness: .04, transparent: true, opacity: .85 })); this.drop.visible = false; this.s.scene.add(this.drop); this.lookAt = this.rnd.range(-.5, .5); }
  override tidy() { shutTo(this.a, 1); } override next() { this.need = 2 + this.stage; this.open = 0; this.ph = 0; this.beat = 0; } override again() { return this.stage === 3 ? 'Let the pale rings go by.' : 'It keeps better time than you do.'; }
  private rests() { return this.stage === 3 && this.beat % 3 === 2; }
  private len() { return (this.stage === 1 ? 1.2 : [1.1, 1.1, .68, .68][this.beat % 4]) / this.slow; }
  tick(dt: number) {
    this.T = this.len(); this.ph += dt / this.T; this.flash = Math.max(0, this.flash - dt * 3); this.bad = Math.max(0, this.bad - dt * 2.4); if (this.ph > 1 + .17 / this.T) { this.ph -= 1; this.beat++; this.tapped = false; if (!this.rests()) this.s.g.sfx('tap', { gain: .12, pitch: .7 }); }
    this.dropT += dt; if (this.dropT < .16) { this.drop.visible = true; const p = this.a.position; this.drop.position.set(p.x, p.y + 2.6 - this.dropT / .16 * 1.9, p.z + .15); } else if (this.drop.visible) { this.drop.visible = false; this.s.ripple(this.a.position.x, this.a.position.z, .35); this.s.burst(this.a.position.clone().setY(this.a.position.y + .7), 6, '#CFF4EE', { up: 1.6, r: 1.1, s: .06, g: 5 }); }
    this.prog += (this.open - this.prog) * (1 - Math.exp(-dt * 10)); if (this.open >= 1 && this.prog > .97) this.prog = 1; const o = this.prog, b = 1 + this.flash * .16 - this.bad * .12; this.a.scale.set(this.k0 * (1 + o * .10) * (2 - b), this.k0 * (.74 + o * .38) * b, this.k0 * (1 + o * .10) * (2 - b)); this.face(this.lookAt + Math.sin(this.time * .5) * .12, 2, dt); creatureAct(this.a, this.s.t * (1 + this.flash), { move: .15 + o * .5 + this.flash * .5, fear: this.bad * .6, seed: 1 }); shutTo(this.a, clamp(o * 1.1 + this.flash * .18 - this.bad * .3, 0, 1)); this.fear = Math.max(0, this.fear - dt * .04);
  }
  override press() {
    if (this.tapped) return; const off = Math.min(Math.abs(this.ph - 1), Math.abs(this.ph)) * this.T, good = off < .17 && !this.rests(); this.tapped = this.ph > .5; const q = this.s.scr(this.a.position);
    if (good) { this.open = Math.min(1, this.open + 1 / this.need); this.flash = 1; this.dropT = 0; const i = Math.round(this.open * this.need); this.s.g.sfx('drip', { pitch: 1 + i * .06 }); this.s.g.sfx('note', { pitch: Math.pow(2, [0, 4, 7, 12, 16, 19, 24][i] / 12), gain: .4 }); if (off < .06) this.s.g.ui.pop(q.x, q.y - 84, 'On the beat', '#FFE3A0'); }
    else { this.open = Math.max(0, this.open - 1 / this.need); this.bad = 1; this.scare(.2, this.rests() ? 'Not that one' : this.ph < .5 ? 'Late' : 'Early'); }
  }
  protected override extra() { const p = clamp(this.ph, 0, 1.2), r = this.r + (1 - Math.min(1, p)) * 78, pale = this.rests(); return `<circle r="${r.toFixed(1)}" fill="none" stroke="${pale ? '#ffffff' : '#FFF3D6'}" stroke-opacity="${pale ? .3 : .35 + p * .6}" stroke-width="${pale ? 3 : 5}" ${pale ? 'stroke-dasharray="3 10"' : ''}/>${this.flash > 0 ? `<circle r="${this.r}" fill="none" stroke="#FFE3A0" stroke-width="${6 + this.flash * 12}" stroke-opacity="${this.flash * .7}"/>` : ''}`; }
  protected override extraKey() { return this.ph.toFixed(2) + this.flash.toFixed(1); }
  aim() { return !this.rests() && !this.tapped && this.ph > .97 && this.ph < 1.06 ? { x: innerWidth / 2, y: innerHeight * .68 } : null; }
}

// ------------------------------------------------------------------ pull: a clam has one idea, which is down
export class Pull extends Manner {
  private d = .12; private pulling = false; private left = 1.1; private y1: number; private sink: number; private rush = 0; private slip = 0; private k0: number; private dig: boolean; private hint = 0; override zoom = .47; override follow = 1; override rest = 2.4;
  constructor(...a: ConstructorParameters<typeof Manner>) { super(...a); const b = new T.Box3().setFromObject(this.a), z = b.getSize(new V()); this.dig = this.c.verb === 'dig' || this.id === 'congerEel'; this.y1 = this.a.position.y + .12; this.sink = this.dig ? Math.min(1.5, z.y * .72 + .1) : z.y * .12; this.k0 = this.a.scale.x; this.d = .1; this.a.position.y = this.y1 - this.sink; }
  override next() { this.d = .22; this.pulling = false; this.left = 1; } override again() { return 'It has got its breath back.'; }
  tick(dt: number) {
    this.left -= dt; const n = this.c.nerves; if (this.left <= 0) { if (this.pulling) { this.pulling = false; this.left = this.rnd.range(1.05, 1.75) / this.hard; } else { this.pulling = true; this.left = this.rnd.range(.7, 1.15) * (1 + n * .2); this.rush = 0; this.s.g.sfx('squirt', { gain: .45, pitch: .8 + n * .4 }); this.s.burst(this.a.position.clone().setY(this.y1), 4, '#D9BC90', { up: 1.4, r: 1, s: .07, g: 5 }); } }
    this.warn = !this.pulling && this.left < .3 ? .1 : 0; this.dash = this.pulling; this.rush = Math.max(0, this.rush - dt * 60); this.slip = Math.max(0, this.slip - dt * 2);
    if (this.held) { if (this.pulling) this.d -= dt * .06; } else this.d -= dt * .55; this.d = clamp(this.d, 0, 1.02); this.prog = this.d >= 1 ? 1 : this.d; this.chime(9);
    const sh = this.pulling ? Math.sin(this.time * 46) * .035 : this.warn ? Math.sin(this.time * 60) * .015 : 0, k = this.dig ? 1 : 1 + this.d * .22 - (this.pulling ? .08 : 0); this.a.position.y += (this.y1 - this.sink * (1 - this.d) - (this.pulling ? .10 : 0) - this.a.position.y) * (1 - Math.exp(-dt * 16)); this.a.scale.set(this.k0 * (2 - k), this.k0 * k, this.k0 * (2 - k)); this.a.rotation.set(0, this.facing, sh * 1.4 + Math.sin(this.time * 1.4) * .04 * this.d); this.fear = Math.max(0, this.fear - dt * .03); creatureAct(this.a, this.s.t, { move: this.pulling ? .9 : .2, fear: this.pulling ? .3 : 0, seed: 1 }); this.s.g.hold('drag', this.held && this.pulling ? .5 : 0);
    if (this.held && this.time > this.hint) { this.hint = this.time + .1; }
  }
  override tidy() { this.s.g.hold('drag', 0); this.a.scale.setScalar(this.k0); this.a.rotation.z = 0; }
  override drag(_dx: number, dy: number) {
    if (dy >= 0) return; if (this.pulling) { this.rush -= dy; if (this.rush > 15 && this.slip <= 0) { this.slip = 1; this.d = Math.max(0, this.d - .34); this.scare(.26, 'It slipped'); this.s.g.sfx('plop', { gain: .5 }); } return; }
    this.d += Math.min(-dy, 26) / (215 * (.8 + this.hard * .2)); if (Math.random() < .12) this.s.burst(this.a.position.clone().setY(this.y1 - .05), 1, '#C9A777', { up: .8, r: .7, s: .06, g: 5 });
  }
  private ay = 0;
  aim() { const x = innerWidth / 2; if (!this.held || this.ay < 90) this.ay = innerHeight * .8; if (!this.pulling && this.left > .12) this.ay -= 3; return { x, y: this.ay }; }
}

// ------------------------------------------------------------------ shy: it will come out when you have stopped being interesting
export class Shy extends Manner {
  private ph: 'wait' | 'carry' = 'wait'; private out = 0; private dish: Dish; private y: number; private spd = 0; private D = 1; private start = 1; private told = 0; private k0: number; private lag = new V(); private hop = 0; private over = 0; private limit = 300; override zoom = .72; override rest = 2.6;
  constructor(...a: ConstructorParameters<typeof Manner>) { super(...a); this.y = this.a.position.y; this.k0 = this.a.scale.x; this.dish = new Dish(this.s, this.y - .02); this.limit = 330 - this.c.nerves * 130; this.enter(); }
  override next() { this.ph = 'wait'; this.out = .4; this.dish.g.visible = false; this.start = 0; this.held = false; } override again() { return 'Put your thumb down again, or let it be.'; } override tidy() { this.dish.g.visible = false; this.a.scale.setScalar(this.k0); }
  private goal() { const f = this.s.floorAt(this.tx, this.ty, this.y); return new V(clamp(f.x, this.area.x0 - .3, this.area.x1 + .3), this.y, clamp(f.z - .62, this.area.z0 - .3, this.area.z1 + .6)); }
  tick(dt: number) {
    const p = this.a.position, n = this.c.nerves; this.spd *= Math.exp(-dt * 7); this.hop = Math.max(0, this.hop - dt * 3); let mv = 0;
    if (this.ph === 'wait') {
      const G = this.goal(), dx = G.x - p.x, dz = G.z - p.z, d = Math.hypot(dx, dz);
      if (this.held) { if (this.spd > 95 && this.out > .25 && this.time - this.told > .7) { this.told = this.time; this.out = 0; this.scare(.2, 'Too quick'); this.s.goal('Back in it goes', 'Rest your thumb. Moving it frightens it.'); this.s.g.sfx('plop', { gain: .3 }); } else if (this.spd < 72) this.out = Math.min(1, this.out + dt * (1.5 - n * .4)); if (!this.start && d > .05) this.start = Math.max(.3, d); if (this.out > .75) { const v = (1.0 + (1 - n) * .35) * this.slow * (.55 + .45 * Math.abs(Math.sin(this.time * 4))); const s = Math.min(d, v * dt); if (d > .02) { p.x += dx / d * s; p.z += dz / d * s; this.face(Math.atan2(dx, dz), 5, dt); mv = .7; } } this.prog = this.out * .12 + .36 * clamp(1 - d / Math.max(this.start || 1, .3), 0, 1); if (d < .12 && this.out > .75) { this.ph = 'carry'; this.hop = 1; this.dish.at(this.away(1.7)); this.D = Math.max(.6, Math.hypot(this.dish.g.position.x - p.x, this.dish.g.position.z - p.z)); this.s.g.sfx('pop'); this.s.goal('Hold it like an egg', 'Carry it to the ring of stones.'); this.lag.copy(p); this.spd = 0; } }
      else { this.out = Math.max(.0, this.out - dt * .5); this.start = 0; this.prog = this.out * .12; }
    } else {
      if (!this.held) { this.ph = 'wait'; this.out = 0; this.start = 0; this.dish.g.visible = false; this.s.g.sfx('plop', { gain: .4 }); if (this.time > 1) { this.scare(.12, 'You set it down'); this.s.goal('Pick it up again', 'Rest your thumb beside it. Then keep hold all the way into the ring.'); } } else {
        const G = this.goal(); this.lag.lerp(G, 1 - Math.exp(-dt * 12)); p.x = this.lag.x; p.z = this.lag.z; const over = Math.max(0, this.spd / (this.limit / this.hard) - 1); this.dash = over > 0; if (over > 0) { this.fear = Math.min(1, this.fear + dt * (1.1 + over * 1.5) * this.slow); if (this.time - this.told > .35) { this.told = this.time; this.s.g.sfx('startle', { gain: .25 }); } } const E = this.dish.g.position, d = Math.hypot(E.x - p.x, E.z - p.z); this.prog = Math.max(this.prog, .5 + .48 * clamp(1 - d / this.D, 0, 1)); this.chime(10); this.a.rotation.z = Math.sin(this.time * 9) * Math.min(.3, this.spd / 900); mv = .25; const th = this.s.floorAt(this.tx, this.ty, this.y), dt2 = Math.hypot(E.x - th.x, E.z - th.z); this.dish.near = d < .9 || dt2 < .8 ? 1 : 0; this.over = dt2 < .6 && this.spd < 60 ? this.over + dt : 0; if (d < .52 || this.over > .22) { this.prog = 1; p.x = E.x; p.z = E.z; this.a.rotation.z = 0; this.s.g.sfx('splash', { gain: .3, pitch: 1.5 }); this.s.ripple(p.x, p.z); this.out = 1; }
      }
    }
    const up = this.ph === 'carry' && this.prog < 1 ? .42 : 0; p.y += (this.y + up + Math.sin(this.hop * Math.PI) * .3 - p.y) * (1 - Math.exp(-dt * 12)); const o = ease(this.out); this.a.scale.set(this.k0 * (.93 + .07 * o), this.k0 * (.72 + .28 * o), this.k0 * (.93 + .07 * o)); if (this.ph === 'wait') this.fear = Math.max(0, this.fear - dt * .05); if (this.dish.g.visible) this.dish.tick(dt, this.time); creatureAct(this.a, this.s.t, { move: mv, fear: o < .4 ? .7 : 0, seed: 1 });
  }
  override press() { this.spd = 0; } override drag(dx: number, dy: number) { this.spd += Math.hypot(dx, dy) * 7; }
  private b = { x: 0, y: 0, n: 0 };
  aim() { const p = this.a.position, b = this.b; if (this.ph === 'wait') { if (b.n !== this.stage || !this.held) { const A = this.area, q = this.s.scr(new V(clamp(p.x + (p.x > 0 ? -.8 : .8), A.x0, A.x1), this.y, p.z + .75)); b.x = q.x; b.y = q.y; b.n = this.stage; } return { x: b.x, y: b.y }; } const q = this.s.scr(new V(this.dish.g.position.x, this.y, this.dish.g.position.z + .62)), dx = q.x - b.x, dy = q.y - b.y, d = Math.hypot(dx, dy) || 1, s = Math.min(d, 1.9); b.x += dx / d * s; b.y += dy / d * s; return { x: b.x, y: b.y }; }
}

// ------------------------------------------------------------------ hide: the oldest trick on any beach
export class Hide extends Manner {
  private m: { o: T.Object3D; x: number; z: number; tx: number; tz: number; fx: number; fz: number; side: number }[] = []; private at = 0; private ph: 'go' | 'dive' | 'shuf' | 'pick' | 'show' = 'go'; private k = 0; private left = 0; private pair: [number, number] | null = null; private from = new V(); private y: number; private hits = 0; private miss = false; private tell = 0; private cz: number; override zoom = .76; override rest = 3.4;
  constructor(...a: ConstructorParameters<typeof Manner>) { super(...a); this.y = this.a.position.y; const A = this.area; this.cz = clamp((A.z0 + A.z1) / 2 + .1, -1, .4); this.deal(3); this.enter(); this.start(); } protected override settled() { this.from.copy(this.a.position); }
  private deal(n: number) { while (this.m.length < n) { const o: T.Object3D = has('sandMound') ? new Actor('sandMound', true) : new T.Mesh(new T.SphereGeometry(.5, 20, 12).scale(1, .5, 1), new T.MeshStandardMaterial({ color: '#D2AE7C' })); const b = new T.Box3().setFromObject(o), z = b.getSize(new V()); o.scale.multiplyScalar(1.12 / Math.max(z.x, z.z)); o.scale.y *= clamp(.62 / (z.y * o.scale.x), .6, 1.9); this.s.scene.add(o); this.m.push({ o, x: 0, z: 0, tx: 0, tz: 0, fx: 0, fz: 0, side: 1 }); } this.m.forEach((q, i) => { const w = n > 3 ? 1.18 : 1.38; q.x = q.tx = (i - (n - 1) / 2) * w; q.z = q.tz = this.cz + (i % 2 ? -.45 : .3); q.o.position.set(q.x, this.y - .12, q.z); }); }
  override next() { this.hits = 0; if (this.stage === 3) this.deal(4); this.start(); } override again() { return this.stage === 3 ? 'Four mounds now.' : 'Faster this time.'; } override tidy() { this.a.visible = true; this.m.forEach((q) => (q.o.visible = false)); }
  private start() { this.ph = 'go'; this.k = 0; this.from.copy(this.a.position); this.at = this.rnd.int(0, this.m.length - 1); this.a.visible = true; this.tell = 0; }
  tick(dt: number) {
    const a = this.a, p = a.position, v = this.hard * this.slow, M = this.m[this.at]; this.k += dt; this.r = 78; this.el.style.opacity = '1'; let mv = 0;
    if (this.ph === 'go') { const e = clamp(this.k / .75 * v, 0, 1); p.set(this.from.x + (M.x - this.from.x) * ease(e), this.y + Math.sin(e * Math.PI) * .35, this.from.z + (M.z + .25 - this.from.z) * ease(e)); this.face(Math.atan2(M.x - this.from.x, M.z - this.from.z), 9, dt); mv = 1; if (e >= 1) { this.ph = 'dive'; this.k = 0; this.s.g.sfx('silt', { gain: .7 }); this.s.burst(new V(M.x, this.y + .2, M.z), 10, '#D9BC90', { up: 1.6, r: 1.3, s: .1, g: 4 }); } }
    else if (this.ph === 'dive') { const e = clamp(this.k / .34, 0, 1); p.set(M.x, this.y - e * 1.0, M.z); a.scale.y = a.scale.x * (1 - e * .4); if (e >= 1) { a.visible = false; a.scale.y = a.scale.x; this.ph = 'shuf'; this.k = 0; this.left = this.hits + 1 + this.stage; this.pair = null; } }
    else if (this.ph === 'shuf') { const T_ = .62 / v; if (!this.pair) { if (this.left <= 0) { this.ph = 'pick'; this.k = 0; this.s.goal('Which one?'); } else { this.left--; let i = this.rnd.chance(.68) ? this.at : this.rnd.int(0, this.m.length - 1), j = this.rnd.int(0, this.m.length - 2); if (j >= i) j++; this.pair = [i, j]; const A = this.m[i], B = this.m[j]; A.fx = A.x; A.fz = A.z; B.fx = B.x; B.fz = B.z; A.tx = B.x; A.tz = B.z; B.tx = A.fx; B.tz = A.fz; A.side = 1; B.side = -1; this.k = 0; this.s.g.sfx('silt', { gain: .45, pitch: 1.1 }); } } if (this.pair) { const e = clamp(this.k / T_, 0, 1), q = ease(e); for (const i of this.pair) { const o = this.m[i]; o.x = o.fx + (o.tx - o.fx) * q; o.z = o.fz + (o.tz - o.fz) * q + Math.sin(q * Math.PI) * .62 * o.side; if (Math.random() < dt * 14) this.s.burst(new V(o.x, this.y, o.z), 1, '#D9BC90', { up: .4, r: .5, s: .07 }); } if (e >= 1) { this.pair = null; this.k = 0; } } p.set(M.x, this.y - 1, M.z); }
    else if (this.ph === 'pick') { p.set(M.x, this.y - .3, M.z); if (this.k > 2.6 && this.tell < 1) { this.tell = 1; this.k = 0; this.s.burst(new V(M.x, this.y + .45, M.z), 3, '#E8D3AC', { up: 1, r: .5, s: .07 }); this.s.bubbles(new V(M.x, this.y + .3, M.z), 2); } else if (this.k > 2.2 && this.tell >= 1) this.tell = 0; }
    else { const e = clamp(this.k / .3, 0, 1); a.visible = true; p.set(M.x, this.y - .4 + e * .4 + Math.sin(clamp(this.k / .55, 0, 1) * Math.PI) * .75, M.z + e * .45); this.face(0, 12, dt); mv = 1; if (this.k > (this.miss ? .95 : .7)) { if (this.miss) this.start(); else { this.hits++; this.prog = this.hits / 2; if (this.hits < 2) this.start(); } } }
    for (const q of this.m) { const w = this.ph === 'pick' ? 0 : 0; q.o.position.set(q.x, this.y - .12 + w, q.z); q.o.scale.y += 0; } this.fear = Math.max(0, this.fear - dt * .01); if (a.visible) creatureAct(a, this.s.t, { move: mv, fear: 0, seed: 1 });
  }
  protected override paint() { if (this.ph === 'shuf' || this.ph === 'pick' || this.ph === 'dive') this.el.style.opacity = '0'; super.paint(); }
  override press(x: number, y: number) {
    if (this.ph !== 'pick') return; let b = -1, bd = 86; this.m.forEach((q, i) => { const s = this.s.scr(new V(q.x, this.y + .2, q.z)), d = Math.hypot(s.x - x, s.y - y); if (d < bd) { bd = d; b = i; } }); if (b < 0) return; const M = this.m[this.at]; this.miss = b !== this.at; this.k = 0; this.ph = 'show'; this.s.burst(new V(M.x, this.y + .3, M.z), 12, '#D9BC90', { up: 2.4, r: 1.6, s: .11, g: 5 });
    if (this.miss) { const w = this.m[b]; this.s.burst(new V(w.x, this.y + .2, w.z), 5, '#D9BC90'); this.scare(.34, 'Over here'); } else { this.s.g.sfx('pop'); this.s.g.sfx('note', { pitch: 1.2 + this.hits * .3, gain: .5 }); }
  }
  private bt = 0;
  aim() { if (this.ph !== 'pick') { this.bt = 0; return null; } if (++this.bt < 8 || this.bt % 6 > 2) return null; const M = this.m[this.at]; return this.s.scr(new V(M.x, this.y + .2, M.z)); }
}

// ------------------------------------------------------------------ swim: keep pace with it, and stop when it looks
export class Swim extends Manner {
  private way = new V(); private wait = 0; private v = new V(); private nextLook = 1.8; private spd = 0; private x = innerWidth / 2; private y = innerHeight * .6; private ang: number; private lastTick = 0; private y0: number; override zoom = .66; override follow = .55; override rest = .9;
  constructor(s: Set3, a: Actor, id: string, max: number, quick: boolean, seed: number, area: Area, private swims = true) { super(s, a, id, max, quick, seed, area); this.way.copy(a.position); this.ang = this.rnd.range(0, TAU); this.y0 = a.position.y; }
  override press(x: number, y: number) { if (this.prog < .02) { this.x = x; this.y = y - 20; } } override drag(dx: number, dy: number) { this.spd += Math.hypot(dx, dy); } override again() { return 'Keep holding to learn more. Let go to stop here.'; }
  tick(dt: number) {
    const n = this.c.nerves, p = this.a.position, A = this.area, g = this.s.g; this.dash = this.frozen > 0;
    if (this.warn > 0) { this.warn -= dt; if (this.warn <= 0) { this.frozen = .75 + n * .5; this.spd = 0; g.sfx('squirt', { gain: .3, pitch: 1.5 }); } }
    else if (this.frozen > 0) { this.frozen -= dt; this.v.multiplyScalar(.7); this.face(0, 13, dt); if (this.held && this.spd > 13 * g.save.set.look) { this.fear = Math.min(1, this.fear + dt * (1.3 + n * 1.6) * this.slow); if (this.lastTick < this.time - .25) { this.lastTick = this.time; g.sfx('startle', { gain: .35 }); } } if (this.frozen <= 0) this.nextLook = this.time + 1.9 + this.rnd.next() * (2.6 - n * 1.2); }
    else {
      if (this.time > this.nextLook && this.prog > .12) { this.warn = .28; this.nextLook = 1e9; } this.wait -= dt; if (this.wait <= 0 || Math.hypot(p.x - this.way.x, p.z - this.way.z) < .35) { this.ang += this.rnd.range(1.7, 3.6) * (this.rnd.chance(.5) ? 1 : -1); const cx = (A.x0 + A.x1) / 2, cz = (A.z0 + A.z1) / 2; this.way.set(cx + Math.cos(this.ang) * (A.x1 - A.x0) * .47, 0, cz + Math.sin(this.ang) * (A.z1 - A.z0) * .47); this.wait = this.rnd.range(.9, 1.7); }
      const dx = this.way.x - p.x, dz = this.way.z - p.z, d = Math.hypot(dx, dz) || 1, v = (.95 + n * 1.35) * this.hard * this.slow * (.75 + .45 * Math.max(0, Math.sin(this.time * 2.1))); this.v.x += (dx / d * v - this.v.x) * (1 - Math.exp(-dt * 3.4)); this.v.z += (dz / d * v - this.v.z) * (1 - Math.exp(-dt * 3.4)); if (Math.hypot(this.v.x, this.v.z) > .1) this.face(Math.atan2(this.v.x, this.v.z), 6, dt);
    }
    p.addScaledVector(this.v, dt); p.y = this.y0 + Math.sin(this.time * 1.7) * .05; creatureAct(this.a, this.s.t, { move: Math.min(1, this.v.length() / 1.6), fear: this.frozen > 0 ? .12 : 0, seed: 1, swim: this.swims });
    const k = 1 - Math.exp(-dt * 13); if (this.held) { this.x += (this.tx - this.x) * k; this.y += (this.ty - 34 - this.y) * k; } const q = this.s.scr(new V(p.x, p.y + .4, p.z)), dist = Math.hypot(q.x - this.x, q.y - this.y), R = 68 * FEEL.lookSize, on = this.held && dist < R; this.spd *= Math.exp(-dt * 9);
    const T1 = FEEL.lookTime * (this.quick && this.stage < this.max ? .7 : 1) * [1.1, 1.2, 1.35][this.stage - 1]; if (on) { this.prog += dt / T1 * (dist < R * .5 ? 1.15 : .75); this.chime(12); } else this.prog = Math.max(0, this.prog - dt * .12); if (this.frozen <= 0) this.fear = Math.max(0, this.fear - dt * .10);
  }
  override up() { super.up(); if (this.got > 0 && this.stage > this.got) this.end(); }
  private f: { x: number; y: number } | null = null;
  aim() { const p = this.a.position, q = this.s.scr(new V(p.x, p.y + .4, p.z)); if ((this.frozen > 0 || this.warn > 0) && this.f) return this.f; return (this.f = { x: q.x, y: q.y + 34 }); }
}

export function manner(s: Set3, a: Actor, id: string, max: number, quick: boolean, seed: number, area: Area, swim: boolean, giant: boolean): Manner {
  const k = giant || swim ? 'swim' : kindOf(id); if (k === 'swim') return new Swim(s, a, id, max, quick, seed, area, true);
  return new { run: Run, open: Open, pull: Pull, shy: Shy, hide: Hide }[k](s, a, id, max, quick, seed, area);
}

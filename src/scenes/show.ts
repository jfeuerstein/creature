import * as T from 'three';
import { Set3 } from './close';
import { Actor, has } from '../render/models';
import { creatureAct } from '../render/puppet';
import { MAT, clayMaterial } from '../render/clay';
import { light } from '../sim/state';
import { CREATURE } from '../content/creatures';
import { Rng, hash } from '../sim/rng';
import type { Game } from '../game';
import { act, type Act } from './acts';

/** A few seconds of one animal being itself, on a stage of its own. The words come after. */
const V = T.Vector3; const FLOOR: Record<string, string[]> = { 1: ['sandbrushWeed', 'sandflat'], 2: ['bedRib', 'sandflatRib'], 3: ['basinA'], 4: ['bedMussel', 'basinB'], 5: ['bedWeed', 'basinC'], 6: ['kelpfloor'], 7: ['streetfloor'], Q: ['kelpfloor'], B: ['kelpfloor'] };
const DOT = new T.IcosahedronGeometry(1, 3); const STAR = (() => { const s = new T.Shape(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, r = i % 2 ? .16 : 1; if (i) s.lineTo(Math.cos(a) * r, Math.sin(a) * r); else s.moveTo(r, 0); } return new T.ShapeGeometry(s); })();
interface Halo { o: T.Mesh; set: (k: number) => void; col: (c: T.Color) => void }
export class Show extends Set3 { indoors = true;
  a: Actor; k = 1; w = 1; h = 1; deep = false; float = 0; dim = 0; flag = false; n = 0; r: Rng; mound: Actor | null = null; private act: Act; private s = 0; private mat = clayMaterial() as T.MeshStandardMaterial; private bits: { m: T.Object3D; v: T.Vector3; l: number; g: number; k: number }[] = []; private air = 0; end: () => void = () => {}; private shot = false; photo: string | null = null; private spot = new T.PointLight('#FFE2B0', 0, 9, 1.2);
  constructor(g: Game, public id: string, public secret: boolean, words: string) {
    const c = CREATURE[id], fl = (FLOOR[c.zone] ?? FLOOR[3]).find(has) ?? 'basinA'; super(g, fl); this.falls?.removeFromParent(); this.falls = null; this.name = 'show'; this.r = new Rng(hash('show', id, secret ? 1 : 0)); this.pitch = .62; this.width = 3.9; this.minH = 8.0; this.look.set(0, .75, .1); this.eye.copy(this.look);
    this.a = new Actor(id); const b = new T.Box3().setFromObject(this.a), z = b.getSize(new V()); const big = c.zone === 'B' ? 2.5 : 1.95; this.k = big / Math.max(z.x, z.z, z.y * 1.15, .01) * (.86 + .14 * Math.min(1, c.max / 300)); this.a.scale.setScalar(this.k); this.w = Math.max(z.x, z.z) * this.k; this.h = z.y * this.k; this.deep = z.z > z.x; this.a.traverse((n) => { const m = n as T.Mesh; if (m.isMesh && m.material === MAT.clay) m.material = this.mat; }); this.scene.add(this.a); const swims = c.verb === 'line' || c.zone === 'B' || ['johnDory', 'ballanWrasse', 'seaStickleback'].includes(id); this.float = swims ? .75 : 0; this.at(0, this.float, .1); this.a.rotation.y = .4;
    this.mound = has('sandMound') ? new Actor('sandMound', true) : null; if (this.mound) { this.mound.visible = false; this.mound.position.set(0, .03, .1); this.scene.add(this.mound); } this.spot.position.set(1.2, 4.2, 2.6); this.scene.add(this.spot);
    this.act = act(this, id, secret); this.goal(words); this.g.ui.play.querySelector('.leave')?.remove(); this.g.ui.play.append(Object.assign(document.createElement('div'), { className: 'iris' }));
  }
  override enter() { super.enter(); this.g.sfx('calm'); }
  at(x: number, y: number, z: number) { this.a.position.set(x, y + .06, z); }
  squash(x: number, y: number) { this.a.scale.set(this.k * x, this.k * y, this.k * x); }
  sfx(n: string, pitch = 1, gain = .6) { this.g.sfx(n, { pitch, gain }); }
  tint(hex: string, k: number) { const c = new T.Color(hex); this.mat.color.setRGB(1, 1, 1).lerp(new T.Color(c.r * 1.5 + .1, c.g * 1.5 + .1, c.b * 1.5 + .1), Math.min(1, k)); this.mat.emissive.copy(c).multiplyScalar(k * (.18 + this.dim * .55)); }
  paint(a: Actor, hex: string, k: number) { const m = clayMaterial() as T.MeshStandardMaterial; m.emissive.set(hex).multiplyScalar(k * .5); a.traverse((n) => { const q = n as T.Mesh; if (q.isMesh && (q.material === MAT.clay || q.material === this.mat)) q.material = m; }); }
  add(n: string, k: number, p: number[]) { const a = new Actor(n); if (CREATURE[n] || n === 'eggCase' || n === 'oddEggs' || n === 'mussels') { const z = new T.Box3().setFromObject(a).getSize(new V()); k *= 1.1 / Math.max(z.x, z.z, z.y, .01); } a.scale.setScalar(k); a.position.set(p[0], p[1] + .05, p[2]); this.scene.add(a); return a; }
  /** another of the same, f of its size */
  twin(f: number) { const a = new Actor(this.id); a.scale.setScalar(this.k * f); this.scene.add(a); creatureAct(a, 0, {}); return a; }
  blob(hex: string, o: number) { const m = new T.Mesh(DOT, new T.MeshStandardMaterial({ color: hex, transparent: true, opacity: o, roughness: .9, depthWrite: false })); m.visible = false; this.scene.add(m); return m; }
  halo(hex: string, w: number): Halo { const u = { c: { value: new T.Color(hex) }, k: { value: 0 } }; const m = new T.Mesh(new T.PlaneGeometry(w * 2, w * 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: T.AdditiveBlending, uniforms: u, vertexShader: 'varying vec2 v;void main(){v=uv-.5;vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.);c.xy+=position.xy;gl_Position=projectionMatrix*c;}', fragmentShader: 'varying vec2 v;uniform vec3 c;uniform float k;void main(){float d=length(v)*2.;gl_FragColor=vec4(c,pow(max(0.,1.-d),2.4)*.6*k);}' })); m.frustumCulled = false; m.userData.on = true; this.scene.add(m); const self = this; let moved = false; m.onBeforeRender = () => { void moved; }; const H = { o: m, set(k: number) { u.k.value = k; if (!m.userData.own && m.position.lengthSq() < .0001) { m.userData.own = true; } if (m.userData.own) m.position.copy(self.a.position).add(new V(0, self.h * .45, 0)); }, col(c: T.Color) { u.c.value.copy(c); } }; return H; }
  private bit(m: T.Object3D, p: T.Vector3, v: T.Vector3, l: number, g: number, k: number) { m.position.copy(p); m.scale.setScalar(.01); this.scene.add(m); this.bits.push({ m, v, l, g, k }); }
  puff(x: number, spread: number, n: number, col = '#D9B98E') { for (let i = 0; i < n; i++) { const a = this.r.next() * 6.28, m = this.blob(col, .85); m.visible = true; this.bit(m, new V(x + Math.cos(a) * spread, .1, .1 + Math.sin(a) * spread * .7), new V(Math.cos(a) * .9, .6 + this.r.next() * .8, Math.sin(a) * .7), .7, 1.8, .07 + this.r.next() * .1); } }
  spark(hex: string, spread: number) { const m = new T.Mesh(STAR, new T.MeshBasicMaterial({ color: hex, transparent: true, side: T.DoubleSide })); this.bit(m, this.a.position.clone().add(new V((this.r.next() - .5) * spread * 1.6, this.r.next() * spread * .8 + .1, (this.r.next() - .3) * spread)), new V(0, .25, 0), .9, 0, .05 + this.r.next() * .08); }
  star(spread: number) { const m = new T.Mesh(STAR, new T.MeshBasicMaterial({ color: '#FFFBEA', transparent: true, side: T.DoubleSide, depthTest: false })); m.renderOrder = 4; this.bit(m, this.a.position.clone().add(new V((this.r.next() - .5) * spread * 1.7, this.h * (.3 + this.r.next() * .6), .3)), new V(), .6, 0, .16 + this.r.next() * .14); }
  streak(p?: T.Vector3, s = 1) { const m = new T.Mesh(DOT, new T.MeshBasicMaterial({ color: '#E8FBFA', transparent: true, opacity: .75 })); const y = p ? p.y + (this.r.next() - .5) * .5 : .15 + this.r.next() * 1.5, z = p ? p.z + (this.r.next() - .5) * .4 : -.9 + this.r.next() * 2; m.userData.long = 1; this.bit(m, new V(p ? p.x : -3.4, y, z), new V(p ? 0 : 9 + this.r.next() * 3, 0, 0), p ? .4 : .75, 0, .1 * (p ? s * 1.4 : 1)); }
  breath(dt: number, x: number, y: number) { this.air += dt; if (this.air > .14) { this.air = 0; const m = has('bubble') ? new Actor('bubble') : this.blob('#DFF6F4', .5); m.visible = true; this.bit(m, this.a.position.clone().add(new V(x + (this.r.next() - .5) * .3, Math.max(.2, y), .2)), new V((this.r.next() - .5) * .3, 1.1, 0), 1.1, -.4, .4 + this.r.next() * .5); } }
  mote() { const m = this.blob('#FFE7A8', .95), a = this.r.next() * 6.28, p = this.a.position.clone().add(new V(Math.cos(a) * 1.9, .5 + this.r.next() * 1.3, Math.sin(a) * 1.1)); m.visible = true; const to = this.a.position.clone().add(new V(0, this.h * .7, .1)).sub(p); this.bit(m, p, to.multiplyScalar(1.15), .85, 0, .04); }
  fall(col: string) { const m = this.blob(col, 1); m.visible = true; this.bit(m, new V((this.r.next() - .5) * .3, 2.6, .2 + (this.r.next() - .5) * .2), new V(0, -1.4, 0), .85, 2.4, .04); }
  tick(dt: number) {
    this.s += dt; const t = Math.min(this.s, this.act.sec + 6); if (this.s <= this.act.sec) this.act.f(t, dt); else { creatureAct(this.a, this.t, { swim: !!this.float }); this.dim *= .94; }
    for (const b of [...this.bits]) { b.l -= dt; b.v.y -= b.g * dt; b.m.position.addScaledVector(b.v, dt); const k = Math.max(.001, b.k * Math.min(1, b.l * 4)); if (b.m.userData.long) b.m.scale.set(k * 6, k * .35, k * .35); else b.m.scale.setScalar(k); if ((b.m as T.Mesh).geometry === STAR) { b.m.lookAt(this.g.stage.cam.position); b.m.rotation.z += this.t * 2; } if (b.l <= 0) { this.scene.remove(b.m); this.bits.splice(this.bits.indexOf(b), 1); } }
    if (!this.shot && this.s >= this.act.peak) { this.shot = true; void this.g.snapOf(new V(this.a.position.x * .6, Math.max(.45, this.a.position.y * .6 + this.h * .35), this.a.position.z * .6 + .1), 3.3).then((u) => (this.photo = u)); } if (this.s > this.act.sec && !this.done) { this.done = true; this.end(); }
  }
  override update(dt: number) { super.update(dt); const d = this.dim, st = this.g.stage; void light; this.scene.environmentIntensity *= 1 - d * .86; st.sun.intensity *= 1 - d * .82; this.spot.intensity = 5 * (1 - d); st.focus = .5; st.blur = .8; }
  /** enough seen */
  override down() { if (this.s > 1.2 && this.shot) this.s = Math.max(this.s, this.act.sec); }
  override quit() { this.s = Math.max(this.s, this.act.sec); }
}

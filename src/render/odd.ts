// What a familiar animal looks like when something about it is not familiar: a color it should not be, a passenger, a clutch of eggs, somebody's crockery.
import * as T from 'three';
import { Actor, has } from './models';
import { MAT } from './clay';
import { creatureAct } from './puppet';
import { Rng } from '../sim/rng';
import type { Mark } from '../content/friends'; import type { Odd } from '../content/odd';

const V = T.Vector3; const CARRY = new Set('shoreCrab velvetSwimmingCrab maskedCrab porcelainCrab squatLobster edibleCrab peaCrab spiderCrab hermitCrab brownShrimp glassPrawn sandHopper seaSlater seahorse wormPipefish'.split(' '));
const RIDERS = ['roughPeriwinkle', 'porcelainCrab', 'cushionStar', 'flatTopshell', 'dogWhelk', 'brittleStar', 'acornBarnacle'], HOMES = ['oddCup', 'oddJar', 'oddTin', 'oddBoot'];
export const riderOf = (id: string, seed: number) => { const l = RIDERS.filter((r) => r !== id && has(r)); return l[seed % l.length]; };
export const homeOf = (seed: number) => { const l = HOMES.filter(has); return l.length ? l[(seed >> 3) % l.length] : null; };
export const HOME_NAME: Record<string, string> = { oddCup: 'in a teacup', oddJar: 'in a jam jar', oddTin: 'in a sardine tin', oddBoot: 'in a small boot' };
const TOYS = ['seaglassA', 'seaglassB', 'seaglassC'];
const lum = (r: number, g: number, b: number) => r * .3 + g * .55 + b * .15;

/** new colors for one animal; its shapes are shared, so it gets its own copy of the paint */
function repaint(a: Actor, f: (c: T.Color, x: number, y: number, z: number) => void) {
  a.updateMatrixWorld(true); const inv = a.matrixWorld.clone().invert(), m = new T.Matrix4(), p = new V(), c = new T.Color();
  a.traverse((n) => { const q = n as T.Mesh; if (!q.isMesh || !q.geometry.attributes.color || q.material === MAT.glass) return; for (let o: T.Object3D | null = q; o && o !== a; o = o.parent) if (o.name.includes('eyes')) return;
    const src = q.geometry.attributes.color, pos = q.geometry.attributes.position, out = new Float32Array(src.count * 3); m.multiplyMatrices(inv, q.matrixWorld); for (let i = 0; i < src.count; i++) { c.setRGB(src.getX(i), src.getY(i), src.getZ(i)); p.fromBufferAttribute(pos, i).applyMatrix4(m); f(c, p.x, p.y, p.z); out[i * 3] = c.r; out[i * 3 + 1] = c.g; out[i * 3 + 2] = c.b; }
    const g = q.geometry.clone(); g.userData = {}; g.setAttribute('color', new T.BufferAttribute(out, 3)); q.geometry = g; });
}
function mean(a: Actor) { let n = 0; const s = new T.Color(0, 0, 0); a.traverse((o) => { const q = o as T.Mesh, c = q.isMesh ? q.geometry.attributes.color : null; if (c) for (let i = 0; i < c.count; i += 7) { s.r += c.getX(i); s.g += c.getY(i); s.b += c.getZ(i); n++; } }); return s.multiplyScalar(1 / Math.max(1, n)); }
const PAINT: Record<string, [string, number]> = { white: ['#F4EDE2', .5], gold: ['#F2A21E', .7], blue: ['#2C6FE0', .8], lit: ['#3FC9B4', .75], shell: ['#D8B083', .35], soft: ['#E9B7A0', .4] };
function paint(a: Actor, how: string, part = 1, where?: (x: number) => boolean) { const [hex, depth] = PAINT[how], to = new T.Color(hex), M = mean(a), L = lum(M.r, M.g, M.b) || .2; repaint(a, (c, x) => { if (where && !where(x)) return; const k = Math.min(1.35, 1 - depth + depth * lum(c.r, c.g, c.b) / L); c.lerp(new T.Color(to.r * k, to.g * k, to.b * k), part); }); }

/** weed is brown, red, green or bleached: `how` picks the lot, k how far it goes */
export const WEEDS = ['#7A4E22', '#7E2B2C', '#4E6B24', '#B8944E', '#5A3B45'];
export function dyeWeed(a: Actor, i: number, k = .6) { const to = new T.Color(WEEDS[i % WEEDS.length]), M = mean(a), L = lum(M.r, M.g, M.b) || .2; repaint(a, (c) => { const q = Math.min(1.8, lum(c.r, c.g, c.b) / L); c.lerp(new T.Color(to.r * q, to.g * q, to.b * q), k); }); }
/** an enamel house number, with only the digits it needs */
export function housePlate(n: number): T.Object3D | null { if (!has('doorPlate')) return null; const a = new Actor('doorPlate', true); for (const [k, p] of a.parts) if (/^(tens|ones|solo)_/.test(k)) p.visible = n < 10 ? k === 'solo_' + n : k === 'tens_' + Math.floor(n / 10) || k === 'ones_' + (n % 10); return a; }
/** how big it is at rest, in its own units */
function measure(a: Actor) { const vis = a.visible; a.visible = true; const p = a.position.clone(), q = a.quaternion.clone(), s = a.scale.clone(); a.position.set(0, 0, 0); a.quaternion.identity(); a.scale.set(1, 1, 1); a.updateMatrixWorld(true); const b = new T.Box3(); a.traverseVisible((n) => { if ((n as T.Mesh).isMesh) b.expandByObject(n); });
  const ray = new T.Raycaster(new V(), new V(0, -1, 0)); const top = (x: number, z: number) => { ray.ray.origin.set(x, b.max.y + 1, z); const h = ray.intersectObject(a, true).find((i) => i.object.visible); return h ? h.point.y : b.max.y * .7; };
  const at = (x: number, z: number) => { const y = top(x, z); return new V(x, y, z); }; const spot = [at(0, 0), at(0, b.min.z * .35), at(b.max.x * .2, b.min.z * .2)]; a.position.copy(p); a.quaternion.copy(q); a.scale.copy(s); a.updateMatrixWorld(true); a.visible = vis; return { b, w: b.max.x - b.min.x, h: b.max.y, d: b.max.z - b.min.z, spot }; }

const stick = (a: Actor, id: string, w: number, p: T.Vector3, ry = 0, rx = 0) => { if (!has(id)) return null; const o = new Actor(id), s = new T.Box3().setFromObject(o).getSize(new V()); o.scale.setScalar(w / Math.max(s.x, s.z, .01)); o.position.copy(p); o.rotation.set(rx, ry, 0); (a.children[0] ?? a).add(o); o.userData.odd = 1; return o; };
/** everything that belongs to the animal itself and goes where it goes */
export function dressOdd(a: Actor, id: string, kind: Odd, seed: number) {
  const m = measure(a), r = new Rng(seed + 77), wide = Math.max(m.w, m.d * .7);
  if (kind === 'white' || kind === 'gold' || kind === 'blue') paint(a, kind);
  else if (kind === 'half') { const c = mean(a), warm = c.r > c.b * 1.15; paint(a, warm ? 'blue' : 'gold', .92, (x) => x > 0); paint(a, 'white', .22, (x) => x <= 0); }
  else if (kind === 'lit') { paint(a, 'lit', .8); a.userData.lit = m.w * 1.5; a.traverse((n) => { const q = n as T.Mesh; if (q.isMesh && q.material !== MAT.glass) { const k = (q.material as T.MeshStandardMaterial).clone() as T.MeshStandardMaterial; k.onBeforeCompile = (q.material as T.Material).onBeforeCompile; k.customProgramCacheKey = (q.material as T.Material).customProgramCacheKey; k.emissive?.set('#1FA08C'); k.emissiveIntensity = .75; q.material = k; } }); }
  else if (kind === 'moult') paint(a, 'soft', .6);
  else if (kind === 'eggs') { if (CARRY.has(id)) stick(a, 'oddEggs', wide * .5, new V(0, Math.max(0, m.b.min.y) + .01, m.b.max.z * .62)); }
  else if (kind === 'grown') { stick(a, 'oddWeed', wide * .42, m.spot[1].clone().add(new V(-wide * .08, -.03, 0)), r.range(-1, 1), -.2); stick(a, 'oddBarnacles', wide * .34, m.spot[2].clone().add(new V(0, -.03, 0)), r.range(0, 6)); stick(a, 'oddWeed', wide * .26, m.spot[0].clone().add(new V(wide * .14, -.03, -.05)), r.range(2, 4), .15); }
  else if (kind === 'rider') { const o = stick(a, riderOf(id, seed), wide * .46, m.spot[0].clone().add(new V(0, -.04, 0)), r.range(-.7, .7)); if (o) a.userData.rider = o; }
  else if (kind === 'hat') { const o = stick(a, 'oddThimble', wide * .24, m.spot[0].clone().add(new V(0, -.03, m.d * .06)), .4, -.12); if (o) o.rotation.z = .16; }
  else if (kind === 'claw') a.userData.claw = 'clawR';
  else if (kind === 'regrow') a.userData.stump = 'arm' + (2 + (seed % 3));
  else if (kind === 'holding') { const o = stick(a, TOYS.find((t, i) => i >= seed % 3 && has(t)) ?? TOYS[0], wide * .24, new V(0, m.h * .42, m.b.max.z * .98), 0); if (o) a.userData.toy = o; }
  else if (kind === 'cup') { const h = homeOf(seed); if (h) { const o = new Actor(h), seat = o.part('seat')?.position ?? new V(0, .1, 0), inner = { oddCup: .95, oddJar: .92, oddTin: 1.21, oddBoot: .76 }[h] ?? .9, k = (wide * .92) / inner; o.scale.setScalar(k); o.position.copy(seat).multiplyScalar(-k); a.add(o); a.children[0].position.y += .001; a.userData.home = o; } }
  pose(a); return m;
}
/** the small thing by which you know one from all the others */
const TAG: Record<Mark, [string, number] | null> = { barnacle: ['oddBarnacles', .4], limpet: ['commonLimpet', .3], weed: ['oddWeed', .42], glass: ['seaglassA', .3], button: ['sailorButton', .27], coral: ['cupCoral', .28], shell: ['cowrie', .28], thread: null, dab: null, feather: null };
const lump = (g: T.BufferGeometry, col: string, gloss = .1) => { const c = new T.Color(col), n = g.attributes.position.count, a = new Float32Array(n * 4); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b, gloss], i * 4); g.setAttribute('color', new T.BufferAttribute(a, 4)); return new T.Mesh(g, MAT.clay); };
export function markPal(a: Actor, mark: Mark) {
  const m = measure(a), w = Math.max(m.w, m.d * .7), top = m.spot[1].clone().lerp(m.spot[0], .5); top.y = Math.max(m.spot[0].y, m.spot[1].y) - .015; const t = TAG[mark]; if (t) { const o = stick(a, t[0], Math.min(w * t[1], .62), top, .5, mark === 'button' ? -.3 : 0); if (o) return a; }
  const g = new T.Group(), q = Math.min(w, 1.7); if (mark === 'thread') { const r = lump(new T.TorusGeometry(q * .17, q * .032, 7, 22), '#B93A2B'); r.rotation.x = Math.PI / 2 - .3; r.position.y = q * .05; const e = lump(new T.CapsuleGeometry(q * .028, q * .2, 3, 6), '#B93A2B'); e.position.set(q * .2, q * .07, q * .1); e.rotation.z = 1.1; g.add(r, e); }
  else if (mark === 'feather') { const L = q * .52, n = 13; /* a gull's feather: a curved shaft, and soft barbs laid along it like fish scales */ for (let i = 0; i < n; i++) { const t = i / (n - 1), w2 = q * .085 * Math.sin(Math.PI * (.16 + t * .74)) + q * .012, x = Math.pow(t, 1.8) * L * .34, y = L * (.18 + t * .82), tip = t > .72; for (const sd of [-1, 1]) { const e = lump(new T.SphereGeometry(1, 8, 5), tip ? '#565C66' : '#F1EDE2'); e.scale.set(w2, q * .042, q * .016); e.position.set(x + sd * w2 * .72, y + q * .012, 0); e.rotation.z = sd * .62 - .3 * t; g.add(e); } const k = lump(new T.SphereGeometry(1, 6, 5), '#CFC6B4'); k.scale.set(q * .016, q * .034, q * .022); k.position.set(x, y, q * .008); g.add(k); } const u = lump(new T.CapsuleGeometry(q * .014, L * .24, 3, 6), '#CFC6B4'); u.position.y = L * .1; g.add(u); g.rotation.set(-.34, .25, .42); }
  else { const d = lump(new T.SphereGeometry(1, 12, 7), '#E5B12F', .5); d.scale.set(q * .17, q * .05, q * .14); g.add(d); const e = lump(new T.SphereGeometry(1, 8, 6), '#E5B12F', .5); e.scale.set(q * .05, q * .02, q * .05); e.position.set(q * .17, -q * .01, q * .06); g.add(e); }
  g.position.copy(top); g.userData.odd = 1; (a.children[0] ?? a).add(g); return a;
}
export function palFigure(id: string, mark: Mark) { const a = new Actor(id); creatureAct(a, .4, {}); return markPal(a, mark); }
/** the parts that the everyday animation would put back */
export function pose(a: Actor) { const u = a.userData; if (u.claw) a.part(u.claw)?.scale.setScalar(1.75); if (u.stump) a.part(u.stump)?.scale.setScalar(.34); }
function halo(a: T.Object3D, w: number, col: string) { const g = new T.PlaneGeometry(w * 2, w * 2).rotateX(-Math.PI / 2), m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { c: { value: new T.Color(col) } }, vertexShader: 'varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform vec3 c;void main(){float d=length(v)*2.;gl_FragColor=vec4(c,pow(max(0.,1.-d),2.2)*.55);}' })); m.position.y = .06; m.userData.halo = 1; a.add(m); }

interface Mate { a: Actor; role: 'mate' | 'young' | 'still'; off: T.Vector3; k: number }
function mates(id: string, kind: Odd, seed: number, w: number): Mate[] {
  const r = new Rng(seed + 3), l: Mate[] = [], add = (asset: string, role: Mate['role'], x: number, z: number, k: number) => { if (!has(asset)) return null; const a = new Actor(asset); a.scale.setScalar(k); l.push({ a, role, off: new V(x, 0, z), k }); if (role === 'young') paint(a, 'white', .3); return a; };
  if (kind === 'pair') add(id, 'mate', w * .95, -w * .3, .86);
  else if (kind === 'young') for (let i = 0; i < 6; i++) add(id, 'young', Math.sin(i * 1.05 - 2.6) * w * .95, Math.cos(i * 1.05 - 2.6) * w * .3 + w * .74, r.range(.27, .37));
  else if (kind === 'moult') { const a = add(id, 'still', -w * .98, -w * .22, .94); if (a) { paint(a, 'shell', .88); a.rotation.y = .7; a.show('eyes', 'shut'); a.rotation.z = .1; } }
  else if (kind === 'eggs' && !CARRY.has(id)) { const a = add('oddLay', 'still', w * .55, w * .42, 1); if (a) a.scale.setScalar(Math.min(1.2, w * .8)); }
  return l;
}
/** in a tank they all move together */
export function oddInTank(a: Actor, id: string, kind: Odd, seed: number) { const m = dressOdd(a, id, kind, seed), w = Math.max(m.w, m.d * .8); for (const q of mates(id, kind, seed, w)) { q.a.position.copy(q.off).setY(0); if (q.role === 'young') q.a.rotation.y = q.off.x; a.add(q.a); } }
/** the whole scene as one object, for cards, tanks and the log */
export function oddFigure(id: string, kind: Odd, seed: number): T.Object3D {
  const g = new T.Group(), a = new Actor(id); g.add(a); const m = dressOdd(a, id, kind, seed), w = Math.max(m.w, m.d * .8); creatureAct(a, .4, {}); pose(a); if (kind === 'asleep') { a.show('eyes', 'shut'); for (let i = 0; i < 2; i++) if (has('oddZ')) { const z = new Actor('oddZ'); z.scale.setScalar(w * (.7 + i * .35)); z.position.set(w * (.28 + i * .24), m.h + w * (.08 + i * .24), 0); z.rotation.z = -.2; g.add(z); } }
  for (const q of mates(id, kind, seed, w)) { q.a.position.copy(q.off).setY(0); if (q.role !== 'still') { creatureAct(q.a, .4 + q.off.x, {}); if (q.role === 'young') q.a.rotation.y = q.off.x * .6; } g.add(q.a); } return g;
}

/** the same thing alive, inside a close-up */
export class OddLife {
  private l: Mate[] = []; private z: Actor[] = []; private trail: T.Vector3[] = []; private w: number; private h: number; private y = 0; private set = false; woke = false; t = 0;
  constructor(private parent: T.Object3D, private a: Actor, public id: string, public kind: Odd, seed: number) {
    const m = dressOdd(a, id, kind, seed); if (a.userData.lit) halo(a, a.userData.lit, '#5FF0D6'); const k = a.scale.x; this.w = Math.max(m.w, m.d * .8) * k; this.h = m.h * k; this.l = mates(id, kind, seed, this.w / k); for (const q of this.l) { q.k *= k; q.off.multiplyScalar(k); q.a.scale.multiplyScalar(k); q.a.visible = false; parent.add(q.a); }
    if (kind === 'asleep' && has('oddZ')) for (let i = 0; i < 3; i++) { const z = new Actor('oddZ'); z.visible = false; parent.add(z); this.z.push(z); }
  }
  /** move: 0 to 1; fear: how frightened. Call after the animal has been posed. */
  update(dt: number, fear: number, out: boolean) {
    this.t += dt; const a = this.a, p = a.position; pose(a); const on = out && a.visible && a.scale.x > .02; for (const q of this.l) q.a.visible = on && (q.role !== 'still' || this.set); if (!on) { for (const z of this.z) z.visible = false; return; }
    if (!this.set) { this.set = true; this.y = p.y; for (const q of this.l) { q.a.position.copy(p).add(q.off); q.a.position.y = this.y; q.a.visible = true; } }
    const last = this.trail[0]; if (!last || last.distanceToSquared(p) > .0016) { this.trail.unshift(p.clone()); if (this.trail.length > 90) this.trail.pop(); }
    this.l.forEach((q, i) => { if (q.role === 'still') return; const o = q.a.position, lag = q.role === 'young' ? 12 + i * 9 : 16, far = this.trail.length > lag; const to = far ? this.trail[lag].clone() : p.clone().add(q.off); if (far && to.distanceTo(p) < this.w * (q.role === 'young' ? .8 : .85)) to.copy(p).add(q.off); to.y = this.y; const d = to.clone().sub(o); d.y = 0; const n = d.length(), v = Math.min(n, dt * (q.role === 'young' ? 2.6 : 2.1)); if (n > .04) { o.addScaledVector(d.normalize(), v); let e = Math.atan2(d.x, d.z) - q.a.rotation.y; e = Math.atan2(Math.sin(e), Math.cos(e)); q.a.rotation.y += e * Math.min(1, dt * 8); } const mv = Math.min(1, v / Math.max(dt, .001) / 1.6); o.y = this.y + Math.abs(Math.sin(this.t * 11 + i)) * mv * .07; creatureAct(q.a, this.t + i * 1.3, { move: mv, fear, seed: i + 2 }); });
    if (a.userData.rider) creatureAct(a.userData.rider, this.t, { fear: fear * .6, seed: 4 });
    if (a.userData.toy) a.userData.toy.rotation.y += dt * .8;
    if (this.kind === 'asleep') { if (fear > .42) this.woke = true; if (!this.woke) a.show('eyes', 'shut'); this.z.forEach((z, i) => { const k = (this.t * .34 + i / 3) % 1; z.visible = !this.woke; const s = this.w * (.42 + k * .55) * Math.min(1, k * 6) * Math.min(1, (1 - k) * 4); z.scale.setScalar(Math.max(.001, s)); z.position.set(p.x + this.w * (.2 + k * .35) + Math.sin(k * 7 + i) * .06, p.y + this.h + k * this.w * .9, p.z); z.rotation.z = Math.sin(k * 5 + i) * .3; }); }
  }
  gone() { for (const q of this.l) if (q.role !== 'still') q.a.visible = false; for (const z of this.z) z.visible = false; void this.parent; }
}

// Stop-motion acting: every pose is held for a twelfth of a second. Parts are turned like real replacement puppets.
import * as T from 'three';
import { Actor } from './models';
export const FPS = 12; export const twos = (t: number) => Math.floor(t * FPS) / FPS;
const S = Math.sin; const rnd = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
export class Puppet {
  t = rnd(performance.now()) * 9; phase = 0; speed = 0; talking = 0; mood = 'smile'; blink = 2; private last = -1; hop = 0; look = 0; lookX = 0; seed = Math.random() * 100; pose = ''; sad = 0; carry = false; wave = 0;
  root: T.Object3D;
  constructor(public a: Actor, public gait: 'walk' | 'hop' | 'glide' | 'shuffle' = 'walk') { this.root = a.children[0]; a.show('mouth', 'smile'); a.show('eyes', 'open'); }
  private doing: { n: string; t: number; d: number } | null = null;
  /** one small physical thing, over in a moment */
  act(n: string) { if (n === 'hop') this.hop = 1; else if (n === 'wave') this.wave = 1.7; else this.doing = { n, t: 0, d: ({ spin: .9, bow: 1.3, duck: 1.9, shake: 1.1, nod: .9, shiver: 1.3, startle: .7, droop: 2.8, laugh: 1.3, point: 1.9, peer: 1.8, stretch: 1.4, turn: 3.2, lift: 1.7, sit: 3.4 } as Record<string, number>)[n] ?? 1 }; }
  rot(n: string, x = 0, y = 0, z = 0) { const p = this.a.part(n); if (p) p.rotation.set(x, y, z); }
  lift(n: string, y: number) { const p = this.a.part(n), r = this.a.rest.get(n); if (p && r) p.position.y = r.p.y + y; }
  update(dt: number) {
    this.t += dt; this.phase += dt * this.speed * 1.55; this.talking = Math.max(0, this.talking - dt); this.hop = Math.max(0, this.hop - dt * 2.2); this.wave = Math.max(0, this.wave - dt); if (this.doing && (this.doing.t += dt) >= this.doing.d) { this.doing = null; this.root.position.z = this.root.position.x = 0; this.root.rotation.y = 0; }
    this.blink -= dt; if (this.blink < -.12) this.blink = 1.8 + rnd(this.t) * 3.4; const k = Math.floor(this.t * FPS); if (k === this.last) return; this.last = k; const t = k / FPS, a = this.a, w = Math.min(1, this.speed / 3), ph = Math.floor(this.phase * 6) / 6 * Math.PI;
    a.show('eyes', this.blink < 0 || this.mood === 'shut' ? 'shut' : 'open'); if (this.talking > 0) { const m = ['o', 'flat', 'grin', 'o', this.mood === 'shut' ? 'flat' : this.mood][Math.floor(rnd(k * .5 | 0) * 5)]; a.show('mouth', m); } else a.show('mouth', this.mood === 'shut' ? 'flat' : this.mood);
    const br = S(t * 1.9 + this.seed) * .5 + .5, j = (rnd(k + this.seed) - .5) * .02; const r = this.root; let y = 0, rz = 0, rx = 0, sy = 1 + br * .012 * (1 - w) + j * .15;
    if (this.gait === 'walk') { const s = S(ph); this.rot('legL', s * .75 * w); this.rot('legR', -s * .75 * w); this.rot('armL', -s * .6 * w + .04 * br, 0, -.05 - br * .03 - w * .1); this.rot('armR', this.carry ? -1.05 + s * .06 : s * .6 * w + .04 * br, 0, .05 + br * .03 + w * .1); y = Math.abs(S(ph)) * .11 * w; rz = S(ph) * .055 * w; rx = .07 * w; sy *= 1 - (1 - Math.abs(S(ph))) * .05 * w; }
    else if (this.gait === 'hop') { const s = Math.abs(S(ph * .8)); y = s * .34 * w; sy *= 1 + (s - .4) * .13 * w; this.rot('armL', 0, 0, -.1 - s * .8 * w - br * .05); this.rot('armR', 0, 0, .1 + s * .8 * w + br * .05); this.rot('legL', s * .5 * w); this.rot('legR', s * .4 * w); }
    else if (this.gait === 'glide') { y = .22 + S(t * 1.3 + this.seed) * .13; rz = S(t * .8) * .05; this.rot('armL', S(t * 1.1) * .12, 0, -.1 - br * .1); this.rot('armR', S(t * 1.1 + 1) * .12, 0, .1 + br * .1); }
    else { rz = S(ph * 1.6) * .045 * w; y = Math.abs(S(ph * 1.6)) * .04 * w; this.rot('armL', .06 * br, 0, -.03 - br * .05); this.rot('armR', .06 * br, 0, .03 + br * .05); this.rot('legsL', 0, S(ph * 2) * .2 * w); this.rot('legsR', 0, -S(ph * 2) * .2 * w); }
    if (this.talking > 0) { const g = S(t * 7 + this.seed); y += Math.abs(g) * .025; this.rot('armR', this.carry ? -1.05 : -.25 - Math.max(0, S(t * 2.3 + this.seed)) * .55, 0, .12); this.rot('armL', -.15 - Math.max(0, S(t * 1.9 + 2 + this.seed)) * .4, 0, -.12); }
    if (this.wave > 0) this.rot('armR', 0, 0, 2.3 + S(t * 11) * .35);
    if (this.hop > 0) { const h = S(this.hop * Math.PI); y += h * .5; sy *= 1 + h * .10; }
    let hx = 0, hy = 0, ry = 0, dz = 0; const D = this.doing; if (D) { const u = Math.floor(D.t * FPS) / FPS / D.d, hold = Math.min(1, u * 5, (1 - u) * 5), arc = S(u * Math.PI); const arms = (x: number, z = .2) => { this.rot('armL', x, 0, -z); this.rot('armR', x, 0, z); };
      if (D.n === 'spin') { ry = u * u * (3 - 2 * u) * Math.PI * 2; y += arc * .2; arms(0, .9); } else if (D.n === 'bow') { rx += hold * .5; hx = hold * .3; } else if (D.n === 'duck') { sy *= 1 - hold * .42; hx = -hold * .2; } else if (D.n === 'shake') hy = S(u * Math.PI * 5) * .55; else if (D.n === 'nod') hx = Math.max(0, S(u * Math.PI * 4)) * .42; else if (D.n === 'shiver') { rz += (k % 2 ? 1 : -1) * .05; arms(-.5, -.1); } else if (D.n === 'startle') { y += arc * .45; dz = -arc * .35; arms(0, 1.4 * hold); a.show('mouth', 'o'); }
      else if (D.n === 'droop') { rx += hold * .14; hx = hold * .5; sy *= 1 - hold * .07; } else if (D.n === 'laugh') { y += Math.abs(S(u * Math.PI * 5)) * .16; hx = -.25 * hold; a.show('mouth', 'grin'); } else if (D.n === 'point') this.rot('armR', -1.5 * hold, 0, .35 * hold); else if (D.n === 'peer') { rx += hold * .3; hx = -.15 * hold; dz = hold * .15; } else if (D.n === 'stretch') { sy *= 1 + hold * .13; arms(-2.6 * hold, .3); } else if (D.n === 'turn') ry = hold * 2.6; else if (D.n === 'lift') { arms(-1.9 * hold, .15); sy *= 1 + hold * .04; } else if (D.n === 'sit') { sy *= 1 - hold * .2; rx -= hold * .1; } }
    this.root.rotation.order = 'YXZ'; this.rot('head', hx + (this.talking > 0 ? S(t * 5 + this.seed) * .05 : 0) + this.lookX + this.sad * .3 + br * .015, hy + this.look + S(t * .45 + this.seed) * .09 * (1 - w), rz * -.6 + S(t * .6 + this.seed * 2) * .03);
    for (let i = 1; i <= 8; i++) { this.rot('hair' + i, S(t * 1.7 + i * 1.3) * .10, 0, S(t * 1.4 + i * 2.1) * .13); this.rot('beard' + i, S(t * 1.5 + i) * .12, 0, S(t * 1.8 + i * 1.7) * .1); this.rot('rib' + i, S(t * 1.2 + i * 1.1) * .16, 0, S(t * 1.0 + i * 1.9) * .13); }
    this.rot('tail', S(t * 1.6) * .06, S(t * 1.6 + this.seed) * .22); this.rot('feelL', S(t * 1.3) * .08, 0, S(t * 1.1) * .1); this.rot('feelR', S(t * 1.4 + 1) * .08, 0, -S(t * 1.2) * .1); this.rot('bill', this.talking > 0 ? .06 + Math.max(0, S(t * 13)) * .26 : 0); this.rot('jaw', this.talking > 0 ? Math.max(0, S(t * 13)) * .2 : 0);
    const bl = a.part('bell'); if (bl) { const p = S(t * 2.1); bl.scale.set(1 + p * .035, 1 - p * .05, 1 + p * .035); } const fr = a.part('frill'); if (fr) fr.scale.set(1 + S(t * 3) * .02, 1, 1 + S(t * 2.6) * .03);
    r.position.y = y; r.position.z = dz; r.rotation.set(rx, ry, rz); r.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy));
  }
}

/** idle life for an animal: whatever parts it has, they move */
export function creatureAct(a: Actor, time: number, act: { move?: number; fear?: number; seed?: number; swim?: boolean } = {}) {
  const t = twos(time), m = act.move ?? 0, f = act.fear ?? 0, sd = act.seed ?? 0, rate = 1 + m * 2.5 + f * 2; const rot = (n: string, x: number, y: number, z: number) => { const p = a.part(n); if (p) p.rotation.set(x, y, z); };
  const amp = 1 - f * .6; rot('legsL', S(t * 3.1 * rate) * (.05 + m * .16), S(t * 4 * rate) * (.06 + m * .2), 0); rot('legsR', S(t * 3.3 * rate + 1) * (.05 + m * .16), -S(t * 4 * rate + .6) * (.06 + m * .2), 0);
  rot('clawL', -f * .5 + S(t * 1.3 + sd) * .10 * amp, .12 * S(t * .9 + sd), f * .35); rot('clawR', -f * .5 + S(t * 1.1 + sd + 2) * .10 * amp, -.12 * S(t * .8 + sd), -f * .35);
  const sw = act.swim ? 1 : .35; rot('tail', 0, S(t * (4.5 + m * 6)) * (.12 + sw * .22), 0); rot('tail2', 0, S(t * (4.5 + m * 6) - .8) * (.12 + sw * .25), 0); rot('finL', 0, 0, S(t * 5) * .22 * (.4 + sw)); rot('finR', 0, 0, -S(t * 5 + .5) * .22 * (.4 + sw)); rot('finD', 0, S(t * 3) * .06, 0); rot('jaw', Math.max(0, S(t * 1.7)) * .12, 0, 0); rot('feel', S(t * 1.9) * .1, S(t * 1.3) * .14, 0); rot('gill', S(t * 1.4) * .06, 0, 0); rot('cerata', S(t * 1.4) * .06, 0, S(t * 1.1) * .05); rot('polyp', 0, 0, 0);
  for (let i = 1; i <= 14; i++) { const n = 'arm' + i; if (a.parts.has(n)) rot(n, S(t * 1.1 + i * 1.7 + sd) * (.07 + m * .15), S(t * .9 + i) * .05, 0); const s = 'seg' + i; if (a.parts.has(s)) rot(s, 0, S(t * (2 + m * 4) - i * .9) * (.09 + m * .14), 0); const p = a.parts.get('polyp' + i); if (p) { const k = 1 - f * .75 + S(t * 1.5 + i * 2) * .06; p.scale.set(k, k, k); } }
  for (const n of ['feet', 'tent', 'foot']) { const p = a.part(n); if (p) { const k = 1 - f * .7; const w = 1 + S(t * 2.2 + sd) * .05; p.scale.set(w * (.5 + k * .5), Math.max(.12, k * (2 - w)), w * (.5 + k * .5)); } }
  const b = a.part('bell'); if (b) { const p = S(t * 2.4); b.scale.set(1 + p * .07, 1 - p * .09, 1 + p * .07); } const ar = a.part('arms'); if (ar) ar.rotation.set(S(t * 1.3) * .1, 0, S(t * 1.1) * .1);
  const bl = (t + sd * 3) % 3.7 < .16 || f > .9; a.show('eyes', bl ? 'shut' : 'open'); const r = a.children[0]; const br = S(t * 2 + sd) * .018; r.scale.set(1 - br * .5, (1 + br) * (1 - f * .13), 1 - br * .5); r.rotation.z = f > .3 ? (rnd(Math.floor(t * 12)) - .5) * .05 : 0;
}

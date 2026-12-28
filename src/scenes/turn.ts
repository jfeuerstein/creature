// The turn of the tide: for a minute and a half the sea throws glass up along its edge, and takes back what nobody picks up.
// What you gather is only in your hands until you are off the sand, so the last few pieces are always a decision.
import * as T from 'three';
import type { Game } from '../game'; import { Actor, has } from '../render/models'; import * as Sim from '../sim/state'; import { height } from '../render/ground';
const RING = new T.RingGeometry(.40, .50, 22), FOAM = new T.MeshBasicMaterial({ color: '#FFFDF2', transparent: true, opacity: .9, depthWrite: false, fog: false });
interface Bit { o: Actor; m: T.Mesh; x: number; t: number; life: number; n: number; out: number; got?: boolean }
export class Turn {
  private bits: Bit[] = []; private wait = 1.2; streak = 0; private k = 0; constructor(private g: Game, private root: T.Object3D) {}
  get on() { const c = this.g.save.clock; return c > Sim.LOW_END + .002 && c < Sim.HIGH - .008; }
  private gone(b: Bit) { b.o.removeFromParent(); b.m.removeFromParent(); (b.m.material as T.Material).dispose(); }
  clear() { for (const b of this.bits) this.gone(b); this.bits = []; this.wait = 1.2; this.streak = 0; }
  /** where the sea meets the sand along this line, looking out from the wall */
  private edge(x: number, y: number) { for (let z = 1.2; z < 76; z += .4) if (height(x, z) < y && height(x, z + 1.6) < y + .06) return z; return 76; }
  update(dt: number, p: T.Vector3, y: number, sand: boolean) {
    const s = this.g.save, r = Math.random; if (!this.on) { if (this.bits.length) this.clear(); if (s.today.turn && !sand) this.bank(); return; }
    if (sand && (this.wait -= dt) <= 0 && this.bits.length < 5) { this.wait = 2.1 + r() * .9; this.k++; const big = this.k % 8 === 5, x = Math.max(-10.6, Math.min(p.x > 6 ? 6.8 : 10.6, p.x + (r() < .5 ? -1 : 1) * (1.6 + r() * 4.2))), a = big && has('buoys') ? new Actor(has('jarGlass') ? 'jarGlass' : 'seaglassB', true) : new Actor('seaglass' + 'ABCDE'[Math.floor(r() * 5)], true); a.scale.setScalar(big ? 1.0 : 2.5); const m = new T.Mesh(RING, FOAM.clone()); m.rotation.x = -Math.PI / 2; m.scale.setScalar(big ? 1.5 : 1); m.renderOrder = 6; this.root.add(a, m); this.bits.push({ o: a, m, x: x > 7 && this.edge(x, y) < 27 ? 6.6 : x, t: 0, life: big ? 7.5 : 6, n: big ? 5 : 1, out: big ? 2.3 : .1 + r() * .7 }); }
    for (const b of [...this.bits]) {
      b.t += dt; const e = this.edge(b.x, y), inn = Math.min(1, b.t / 1.1), away = Math.max(0, (b.t - b.life) / 1.2); if (away >= 1) { this.gone(b); this.bits.splice(this.bits.indexOf(b), 1); this.streak = 0; continue; }
      const z = e + b.out + (1 - inn) * 2.6 + away * 3, bed = height(b.x, z), bob = Math.sin(Math.floor(b.t * 12) / 12 * 4 + b.x) * .06; b.o.position.set(b.x, Math.max(bed + .12, y + .04) + bob, z); b.o.rotation.set(bob * 3, Math.floor(b.t * 12) / 12 * 1.4, bob * 4); b.o.visible = b.m.visible = away < .9; b.m.position.set(b.x, b.o.position.y - bob - .02, z); const pu = (Math.floor(b.t * 12) / 12 * .9) % 1; b.m.scale.setScalar((b.n > 1 ? 1.5 : 1) * (.75 + pu * .7)); (b.m.material as T.MeshBasicMaterial).opacity = (1 - pu) * .95 * Math.min(1, inn * 2) * (1 - away);
      if (sand && Math.hypot(b.x - p.x, z - p.z) < 1.25) { this.gone(b); this.bits.splice(this.bits.indexOf(b), 1); this.streak++; const n = b.n + (this.streak >= 6 ? 1 : 0); s.today.turn = (s.today.turn ?? 0) + n; this.g.turnPick(b.x, y + .5, z, n, this.streak); }
    }
    if (s.today.turn && !sand) this.bank();
  }
  /** off the sand: it is yours */
  private bank() { const s = this.g.save, n = s.today.turn!; s.today.turn = 0; this.g.turnBank(n); this.streak = 0; }
}

// One each. Two things at the bottom of a heap, a gull who saw them first, and a finger that has to choose.
import * as T from 'three';
import { Actor, has } from '../render/models';
import { Puppet } from '../render/puppet';
import { CREATURE } from '../content/creatures';
import { PROJECTS, UPGRADES } from '../content/goods';
import { GULL } from '../content/gull';
import { choose, gullOf, opens, type Share } from '../sim/gull';
import { hash, Rng } from '../sim/rng';
import { nextGlass, type Loot } from '../sim/state';
import { esc, h } from '../ui/ui';
import { ICON } from '../ui/icons';
import type { Game } from '../game';
const V = T.Vector3, /** on clean sand, this side of the heap */ Z0 = 2.55; const ease = (t: number) => t * t * (3 - 2 * t), low = (t: string) => t[0].toLowerCase() + t.slice(1); void CREATURE;
export const LOOT_LOOK: Record<string, string> = { ash: 'driftA', copper: 'spoon', shell: 'shellB', rust: 'hook', coal: 'seaCoal', glass: 'seaglassC', slate: 'slate', salt: 'shellF' };
export const lootModel = (l: Loot) => { const n = l.k === 'glass' ? 'seaglassA' : l.k === 'ing' ? LOOT_LOOK[l.id] : l.k === 'bait' ? 'hook' : l.id; return has(n) ? n : 'shellA'; };
/** what a thing is called, and what it would do for you: the choice is made on this */
export function lootSay(g: Game, l: Loot): [string, string] {
  const s = g.save; if (l.k === 'glass') { const job = [...PROJECTS, ...UPGRADES].filter((x) => x.days <= s.days && !s.ups.includes(x.id) && !s.projects.includes(x.id) && !s.pend.some((p) => p.endsWith(':' + x.id))).map((x) => [x, nextGlass(s, x) - s.glass] as const).filter((q) => q[1] > 0).sort((a, b) => a[1] - b[1])[0]; return [`${l.n} glass`, job ? (l.n >= job[1] ? `Enough for ${low(job[0].name)}` : `Toward ${low(job[0].name)}`) : 'It all goes in the jar']; }
  if (l.k === 'ing') { const n = opens(s, l.id), have = s.ing[l.id] ?? 0; return [`${l.n} ${low(g.text.ing(l.id).name)}`, `You have ${have || 'none'}. ${n ? `Goes in ${n} glaze${n > 1 ? 's' : ''} nobody has made` : 'You know all its glazes'}`]; }
  if (l.k === 'bait') return [`${l.n} feathers`, 'For the big ones off the jetty']; const f = g.text.find(l.id), n = (s.finds[l.id] ?? 0) + (s.gave[l.id] ? 1 : 0); return [f.name, n ? `You have ${n > 1 ? n : 'one'}` : 'Not in your log yet'];
}

export class GullShare {
  private t = 0; private items: T.Object3D[] = []; private bird: Actor | null = null; private pup: Puppet | null = null; private box: HTMLElement | null = null; private at = new V(); private mine = -1; private t1 = 0; private said = false; private r: Rng; private hers: T.Object3D | null = null; over = false; private tick0 = -1;
  constructor(private g: Game, private scene: T.Scene, private two: Share, private goal: (t: string, sub?: string) => void, private scr: (p: T.Vector3) => { x: number; y: number }, private shut: () => void) {
    const s = g.save; this.r = new Rng(hash(s.seed, s.day, 'gull'));
    for (const [i, l] of [two.a, two.b].entries()) { const o = new T.Group(), n = l.k === 'ing' || l.k === 'glass' ? 3 : 1; for (let j = 0; j < n; j++) { const m = new Actor(l.k === 'glass' ? 'seaglass' + 'ABC'[j] : lootModel(l), true), b = new T.Box3().setFromObject(m), z = b.getSize(new V()), k = (n > 1 ? .52 : .95) / Math.max(z.x, z.y, z.z), c = b.getCenter(new V()); m.scale.setScalar(k); m.position.set(-c.x * k, -c.y * k, -c.z * k); const w = new T.Group(); w.add(m); w.position.set(n > 1 ? (j - 1) * .3 : 0, n > 1 ? (j % 2) * .22 : 0, n > 1 ? (j === 1 ? -.1 : .1) : 0); w.rotation.y = j * 1.3; o.add(w); } o.position.set(i ? .84 : -.84, .2, Z0); o.scale.setScalar(.01); this.scene.add(o); this.items.push(o); }
    const near = Math.min(1, gullOf(s).trust / 40); this.at.set((two.want ? .42 : -.42) * (.4 + near * .6), .06, Z0 - 1.55 + near * .4); if (has('gullPost')) { this.bird = new Actor('gullPost'); this.bird.scale.setScalar(.98); this.bird.position.set(4, 3.6, -1); this.scene.add(this.bird); this.pup = new Puppet(this.bird, 'hop'); }
    g.sfx('gull', { gain: .7 }); this.goal(GULL.goal, gullOf(s).n ? this.r.pick(GULL.land[gullOf(s).trust > 45 ? 2 : gullOf(s).trust > 14 ? 1 : 0]) : GULL.first.join(' '));
  }
  private cards() {
    const b = h('div', 'two'); [this.two.a, this.two.b].forEach((l, i) => { const [n, w] = lootSay(this.g, l); const e = h('button', 'clay', `<b>${esc(n)}</b><small>${esc(w)}</small>`, () => this.pick(i as 0 | 1)); if (l.k === 'glass') e.querySelector('b')!.innerHTML = ICON.glass + esc(n); b.append(e); }); this.g.ui.play.append(b); this.box = b;
  }
  tap(x: number, y: number) { if (!this.box || this.mine >= 0) return; const d = this.items.map((o) => { const p = this.scr(o.position.clone()); return Math.hypot(p.x - x, p.y - y); }), i = d[0] < d[1] ? 0 : 1; if (d[i] < 90) this.pick(i as 0 | 1); }
  private pick(i: 0 | 1) { if (this.mine >= 0) return; this.mine = i; this.t1 = this.t; this.box?.remove(); this.box = null; const liked = choose(this.g.save, this.two, i), g = this.g; this.hers = this.items[1 - i]; g.sfx('pick'); const p = this.scr(this.items[i].position.clone()); g.takeLoot(i ? this.two.b : this.two.a, p.x, p.y); this.pup?.act(liked ? 'hop' : 'peer'); this.goal(liked ? 'Hers' : 'Hers, then', this.r.pick(liked ? GULL.liked : GULL.other)); g.touchSave(); }
  private wings(k: number) { const a = this.bird!; for (const [n, d] of [['armL', -1], ['armR', 1]] as const) a.part(n)?.rotation.set(0, d * k * .5, d * k * (1.2 + Math.sin(this.tick0 * 1.9) * .75)); }
  tick(dt: number) {
    this.t += dt; const t = this.t, k12 = Math.floor(t * 12); const fresh = k12 !== this.tick0; this.tick0 = k12; const q = k12 / 12, up = ease(Math.min(1, t / .5));
    this.items.forEach((o, i) => { const gone = this.mine >= 0 ? this.t - this.t1 : 0; if (this.mine === i) { o.position.y = .95 + gone * 2.4; o.position.z = Z0 + gone * 1.6; o.scale.setScalar(Math.max(.01, 1 - gone * 1.9)); return; } if (o === this.hers && gone > .75) return; o.scale.setScalar(Math.max(.01, up)); o.position.y = .2 + .75 * up + Math.sin(q * 2.4 + i * 2) * .05; o.rotation.y = q * .9 + i; });
    const b = this.bird; if (!b || !this.pup) { if (t > .7 && !this.box && this.mine < 0) this.cards(); if (this.mine >= 0 && t - this.t1 > 1.6 && !this.over) { this.over = true; this.shut(); } return; }
    this.pup.update(dt); const inn = Math.min(1, Math.max(0, (t - .35) / 1.1));
    if (this.mine < 0) { if (fresh) { b.position.lerpVectors(new V(3.6, 3.4, Z0 - 4), this.at, 1 - (1 - inn) ** 2); b.position.y = this.at.y + (1 - inn) ** 1.6 * 3.3; b.rotation.y = inn < 1 ? -.7 : (this.two.want ? .42 : -.42) + Math.sin(q * .9) * .1; const l = Math.sin(q * .8) > .55; if (inn >= 1) b.rotation.y = l ? 0 : b.rotation.y; } if (inn < 1) this.wings(1); else if (!this.said) { this.said = true; this.g.sfx('thud', { gain: .3, pitch: 1.5 }); this.pup.act('nod'); this.cards(); } else if (Math.floor(t / 2.6) !== Math.floor((t - dt) / 2.6)) this.pup.act('nod'); return; }
    const w = t - this.t1, to = this.hers!.position; if (w < .75) { if (fresh) { const k = ease(Math.min(1, w / .6)); b.position.lerpVectors(this.at, new V(to.x * .8, .06, to.z - .95), k); b.position.y = .06 + Math.abs(Math.sin(k * 9)) * .2; b.rotation.y = to.x > 0 ? .3 : -.3; } return; }
    const f = Math.max(0, w - 1.25); if (this.hers!.parent !== b) { b.attach(this.hers!); this.g.sfx('gull', { gain: .8, pitch: 1.1 }); } this.hers!.position.lerp(new V(0, 1.3, 1.0), Math.min(1, dt * 9)); if (f > 0) { this.wings(1); if (fresh) { b.position.x += (this.two.want === this.mine ? 1.5 : -1.5) * .083 * (1 + f * 2); b.position.y += .083 * (1.2 + f * 3.4); b.position.z -= .083 * 1.4; b.rotation.y = this.two.want === this.mine ? 1.9 : -1.9; } }
    if (w > 2.9 && !this.over) { this.over = true; this.shut(); }
  }
}

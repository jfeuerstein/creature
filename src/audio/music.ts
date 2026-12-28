// Plays what the bandleader writes: keeps time with a lookahead, tunes up instruments before they are due, and crosses from one place to the next.
import type { Engine } from './engine';
import { Rand, clamp, db } from './dsp';
import { Inst, MIX, root } from './instruments';
import { Ev, Hour, Memory, PLACE, Place, Mood, Scene, Section, clock, formOf, section } from './arrange';
export const LEVEL = 5; // dB, whole band
const PART: Record<Mood, number> = { normal: 0, turn: -2, story: 0, ending: 0.5 };
const HERE: Record<Place, number> = { title: 1, shore: -1, village: 0, quay: 0, house: 0.5, door: -4 };
interface Take { sec: Section; start: number; end: number; ev: (Ev & { at: number; dur: number; cents: number })[]; i: number; keys: Set<string> }
export interface Logged { at: number; dur: number; inst: Inst; m: number; v: number; p: number; section: string }

class Player {
  dry: GainNode; wet: GainNode; hall: GainNode; strips = new Map<Inst, GainNode>(); cur: Take | null = null; next: Take | null = null; dead = false; born: number;
  constructor(private e: Engine, public scene: Scene, private mem: Memory, private r: Rand, public startAt: number, private log?: Logged[]) {
    const c = e.ctx; this.dry = c.createGain(); this.wet = c.createGain(); this.hall = c.createGain(); this.dry.connect(e.music); this.wet.connect(e.musicSend); this.hall.connect(e.musicHall); const few = scene.mood === 'normal' ? Math.max(0, 1.8 - 0.45 * scene.band.length) : 0, g = db(LEVEL + few + PART[scene.mood] + (scene.mood === 'normal' ? HERE[scene.place] : 0)), t = e.now; this.born = t;
    this.dry.gain.setValueAtTime(0, t); this.dry.gain.linearRampToValueAtTime(g, startAt + 0.25); this.wet.gain.setValueAtTime(0, t); this.wet.gain.linearRampToValueAtTime(g, startAt + 0.25); const h = scene.mood === 'turn' ? 0.5 : scene.place === 'door' ? 0.9 : scene.place === 'house' ? 0 : scene.place === 'shore' || scene.place === 'quay' ? 0.22 : 0.1; this.hall.gain.value = h * g; this.dry.connect(this.hall);
  }
  private strip(i: Inst): GainNode { let s = this.strips.get(i); if (!s) { s = this.e.strip(i, this.dry, this.wet, PLACE[this.scene.place].room); this.strips.set(i, s); } return s; }
  private take(start: number): Take {
    const sec = section(this.scene, this.mem, this.r), ck = clock(sec), g = () => (this.r() + this.r() + this.r() - 1.5) / 1.5, keys = new Set<string>(); const form = formOf(this.scene); this.mem.step++; if (this.mem.step % form.length === 0) this.mem.turn++; if (sec.lead) this.mem.fresh = undefined;
    const ev = sec.ev.map((x) => { const mx = MIX[x.inst], m = x.m + (mx.pitched && x.inst !== 'bell' ? sec.key : 0), at = start + ck.at(x.t) + mx.late + g() * (x.p === 3 ? 0.011 : 0.016), dur = Math.max(0.05, ck.at(x.t + x.d) - ck.at(x.t)); keys.add(`i/${x.inst}/${root(x.inst, m)}`); return { ...x, m, v: clamp(x.v * (1 + g() * 0.09), 0.04, 1), at: Math.max(start - 0.02, at), dur, cents: mx.pitched ? g() * 3 : 0 }; }).sort((a, b) => a.at - b.at);
    this.e.bank.want(ev.map((x) => `i/${x.inst}/${root(x.inst, x.m)}`)); return { sec, start, end: start + ck.total, ev, i: 0, keys };
  }
  /** The village has changed around the same tune: finish the phrase, then follow. */
  update(s: Scene, fresh?: string): void { this.scene = s; if (fresh) this.mem.fresh = fresh; if (this.next) { this.mem.step = Math.max(0, this.mem.step - 1); this.next = null; } }
  tick(ahead: number): void {
    if (this.dead) return; const now = this.e.now;
    if (!this.cur) { this.cur = this.take(this.startAt); this.e.key = this.cur.sec.key; }
    const c = this.cur; if (!this.e.offline && c.i === 0 && c.start < now + ahead) { // wait a moment for the first bars to be tuned
      const need = c.ev.filter((x) => x.at < c.start + 4).some((x) => !this.e.bank.has(`i/${x.inst}/${root(x.inst, x.m)}`)); if (need && now - this.born < 6) { const d = now + ahead + 0.05 - c.start; if (d > 0) { c.start += d; c.end += d; for (const x of c.ev) x.at += d; } return; }
    }
    if (now > c.end + 1.5) { const d = now + 0.3 - c.end; this.next = null; c.i = c.ev.length; c.end += d; } // the clock jumped: phone locked, app asleep
    while (c.i < c.ev.length && c.ev[c.i].at < now + ahead) { const x = c.ev[c.i++]; if (x.at < now - 0.08 || this.e.noMusic) continue; const v = this.e.note(x.inst, x.m, x.v, x.at, x.dur, this.strip(x.inst), x.p, x.cents, false); if (v && this.log) this.log.push({ at: x.at, dur: x.dur, inst: x.inst, m: x.m, v: x.v, p: x.p, section: c.sec.name }); }
    if (!this.next && now + ahead > c.end - 5) this.next = this.take(c.end);
    if (c.i >= c.ev.length && this.next && now + ahead >= c.end) { this.cur = this.next; this.next = null; this.e.key = this.cur.sec.key; }
  }
  stop(sec: number): void { if (this.dead) return; this.dead = true; const t = this.e.now, k = sec / 4; for (const g of [this.dry, this.wet, this.hall]) { const v = g.gain.value; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(v, t); g.gain.setTargetAtTime(0, t, k); } if (!this.e.offline) setTimeout(() => { for (const g of [this.dry, this.wet, this.hall, ...this.strips.values()]) g.disconnect(); }, (sec + 2.5) * 1000); }
}

export class Music {
  private p: Player | null = null; private old: Player | null = null; private mem = new Map<string, Memory & { left: number }>(); private want: Scene | null = null; dir = 0; log?: Logged[];
  constructor(private e: Engine, private r: Rand) {}
  private hour(t: number, was?: Hour): Hour { const m = 0.05, d = was === 'day' ? 0.3 + m : 0.3 - m, n = was === 'night' ? 0.76 - m : 0.76 + m; return t < d ? 'day' : t > n ? 'night' : 'dusk'; }
  set(s: { place: Place; time: number; band: string[]; mood?: Mood }): void {
    const w = this.want, hour = this.hour(s.time, w?.hour), mood = s.mood ?? 'normal'; if (w && w.place === s.place && w.mood === mood && w.hour === hour && w.band.length === s.band.length && w.band.every((b, i) => b === s.band[i])) return;
    const n: Scene = { place: s.place, hour, band: s.band.slice(), mood }; this.want = n; const same = w && this.p && w.mood === mood && (w.place === s.place || mood === 'turn' || mood === 'ending');
    const joined = w ? n.band.filter((b) => !w.band.includes(b)) : [], fresh = joined.length === 1 ? joined[0] : undefined; if (same) { this.p!.update(n, fresh); return; }
    const id = mood === 'normal' ? s.place : mood, now = this.e.now; if (w && this.p) { const lm = this.mem.get(w.mood === 'normal' ? w.place : w.mood); if (lm) lm.left = now; } if (this.old) this.old.stop(0.15); if (this.p) this.p.stop(mood === 'turn' ? 3 : 1.8); this.old = this.p;
    let m = this.mem.get(id); if (!m) { m = { step: 0, dir: this.dir, turn: s.place === 'title' ? 0 : Math.floor(this.r() * 4), left: -999 }; this.mem.set(id, m); } else if (now - m.left > 25) { const f = formOf(n); for (let i = 0; i < f.length && /^(gap|rest)/.test(f[m.step % f.length]); i++) m.step++; } // coming back after a while: do not walk in on a silence
    m.dir = this.dir; if (fresh) m.fresh = fresh; this.p = new Player(this.e, n, m, this.r, now + (this.old ? (mood === 'turn' ? 1.6 : 1.1) : 0.12), this.log);
  }
  tick(ahead: number): void { for (const m of this.mem.values()) m.dir = this.dir; this.p?.tick(ahead); }
  get section(): string { return this.p?.cur?.sec.name ?? ''; }
}

// The sea, always there. You can hear which way it is going: leaving, each wave drags pebbles down after it and the shore trickles;
// coming, each wave gathers and brightens before it breaks, and water slaps at the stones; at slack water it only breathes.
import type { Engine } from './engine';
import { Rand, clamp, db } from './dsp';
interface Wave { end: number; nodes: AudioNode[] }
export class Sea {
  private on = false; private level = 0; private dir = -1; private storm = 0; private near = 0.5; private g: Record<string, GainNode> = {}; private f: Record<string, BiquadFilterNode> = {}; private src: Record<string, AudioBufferSourceNode> = {}; private waves: Wave[] = []; private n = 0; private nextWave = 0; private drift = 0; private drifted = 0; private at = new Map<AudioParam, number>();
  constructor(private e: Engine, private r: Rand) {}
  set(level: number, dir: number, storm: number, near: number): void { this.level = clamp(level || 0, 0, 1); this.dir = clamp(dir || 0, -1, 1); this.storm = clamp(storm || 0, 0, 1); this.near = clamp(near || 0, 0, 1); }
  private gain(to: AudioNode, v = 0): GainNode { const g = this.e.ctx.createGain(); g.gain.value = v; g.connect(to); return g; }
  private filter(t: BiquadFilterType, f: number, q: number, to: AudioNode): BiquadFilterNode { const n = this.e.ctx.createBiquadFilter(); n.type = t; n.frequency.value = f; n.Q.value = q; n.connect(to); return n; }
  /** Move a control, but only when it has somewhere to go: some phones never forget an automation event. */
  private to(p: AudioParam, v: number, k = 0.5): void { const was = this.at.get(p); if (was !== undefined && Math.abs(was - v) <= Math.abs(was) * 0.02 + 1e-5) return; this.at.set(p, v); p.setTargetAtTime(v, this.e.now, k); }
  private build(): void {
    const { e } = this; this.on = true; const loop = (id: string, k: string, off = 0) => { const s = e.ctx.createBufferSource(); s.buffer = e.bank.get(k)!.buf; s.loop = true; s.start(e.now, off); return (this.src[id] = s); };
    const all = (this.g.all = this.gain(e.sea, 1)), p = loop('p', 'l/pink'), p2 = loop('p2', 'l/pink', 3.1); loop('sh', 'l/shingle');
    this.g.far = this.gain(all); this.f.far = this.filter('lowpass', 500, 0.5, this.g.far); p.connect(this.f.far); // the open water, a long way off
    this.g.wind = this.gain(all); this.f.wind = this.filter('bandpass', 420, 2.2, this.g.wind); p2.connect(this.f.wind); this.g.trickle = this.gain(all); loop('tr', 'l/trickle').connect(this.g.trickle); this.g.lap = this.gain(all); loop('la', 'l/lap').connect(this.g.lap); this.nextWave = e.now + 0.2;
  }
  /** One wave is a few nodes that live for one wave. Returns the time until the next. */
  private wave(t: number): number {
    const { dir, storm, near, r, src, g: { all } } = this, odd = this.n++ % 2, fall = Math.max(0, -dir), rise = Math.max(0, dir), slack = 1 - Math.abs(dir), big = 0.55 + 0.45 * r() + 0.15 * (this.n % 5 === 0 ? 1 : 0);
    const amp = db(-9.5 + 10 * (near - 0.5) + 3.5 * storm - 7 * slack) * big, up = (0.7 + 2.3 * rise + 1.3 * slack) * (0.85 + 0.3 * r()) * (1 - 0.35 * storm), crest = 0.25 + 0.2 * r(), down = (1.6 + 3.2 * fall + 1.4 * slack) * (0.85 + 0.3 * r()) * (1 - 0.3 * storm);
    const a = t, b = t + up, d = b + crest, z = d + down, open = 0.6 + 0.6 * near + 0.5 * storm, nodes: AudioNode[] = []; const curve = (q: AudioParam, pts: [number, number][]) => { q.setValueAtTime(pts[0][1], pts[0][0]); for (const [x, y] of pts.slice(1)) q.linearRampToValueAtTime(y, x); };
    const g = this.gain(all), f = this.filter('bandpass', 500, 0.45, g); src[odd ? 'p2' : 'p'].connect(f); curve(g.gain, [[a, 0], [a + up * 0.5, amp * 0.28], [b, amp], [d, amp * 0.8], [d + down * 0.35, amp * 0.3], [z, 0]]);
    f.frequency.setValueAtTime((420 - 140 * rise) * open, a); f.frequency.exponentialRampToValueAtTime((950 + 650 * rise - 200 * slack) * open, b); f.frequency.exponentialRampToValueAtTime((700 - 380 * fall) * open, z); // coming in it brightens, going out it darkens
    const foam = this.gain(all), hp = this.filter('highpass', 2600, 0.6, foam), fa = amp * (0.16 + 0.26 * rise + 0.1 * fall) * (0.4 + near * 0.8); src[odd ? 'p' : 'p2'].connect(hp); curve(foam.gain, [[a, 0], [a + up * 0.75, fa * 0.1], [b + 0.08, fa], [d + down * 0.3, fa * 0.35], [z, 0]]); nodes.push(g, f, foam, hp);
    if (fall > 0.05) { const s = this.gain(all), lp = this.filter('lowpass', 4200, 0.5, s), sa = amp * 0.62 * fall * (0.35 + 0.65 * near); src.sh.connect(lp); curve(s.gain, [[b, 0], [d + down * 0.16, sa], [d + down * 0.55, sa * 0.45], [z, 0]]); nodes.push(s, lp); } // pebbles dragged down the beach
    this.waves.push({ end: z, nodes }); return Math.max(up + crest + down * 0.55, (5.2 + 2.6 * r()) * (1 - 0.4 * storm));
  }
  private clear(w: Wave): void { for (const s of [this.src.p, this.src.p2, this.src.sh]) for (const n of w.nodes) if (n instanceof BiquadFilterNode) try { s.disconnect(n); } catch { /* fed by another */ } for (const n of w.nodes) n.disconnect(); }
  tick(ahead: number): void {
    const { e } = this; if (!this.on) this.build(); const t = e.now, { level, dir, storm, near, g, f, src } = this, fall = Math.max(0, -dir), rise = Math.max(0, dir);
    this.to(g.far.gain, db(-26 + 7 * near + 4 * level + 9 * storm)); this.to(f.far.frequency, 330 + 420 * near + 500 * storm + 160 * level);
    this.to(g.trickle.gain, fall * db(-24 + 8 * near) * (1 - 0.6 * level)); this.to(g.lap.gain, db(-24 + 10 * near) * (0.25 * (1 - rise - fall) + rise + 0.45 * level) * (level > 0.05 || rise > 0 ? 1 : 0.4));
    if (t - this.drifted > 0.8) { this.drifted = t; this.drift = clamp(this.drift * 0.7 + (this.r() - 0.5) * 1.1, -0.8, 0.8); this.to(g.wind.gain, storm * db(-14) * (0.75 + 0.5 * clamp(this.drift + 0.5, 0, 1)) + 0.012, 0.9); if (storm > 0) this.to(f.wind.frequency, 420 * Math.pow(2, this.drift * 1.1 + storm * 0.7), 0.9); if (this.r() < 0.3) { this.to(src.tr.playbackRate, 1 + 0.1 * this.drift, 1.5); this.to(src.la.playbackRate, 0.95 - 0.14 * this.drift + 0.12 * storm, 1.5); } } // never quite the same loop twice
    while (this.waves.length && this.waves[0].end < t - 0.2) this.clear(this.waves.shift()!);
    while (this.nextWave < t + ahead) { const at = Math.max(this.nextWave, t); this.nextWave = at + this.wave(at); }
  }
}

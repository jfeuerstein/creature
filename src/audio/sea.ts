// The sea, always there. You can hear which way it is going: leaving, each wave drags pebbles down after it and the shore trickles;
// coming, each wave gathers and brightens before it breaks, and water slaps at the stones; at slack water it only breathes.
import type { Engine } from './engine';
import { Rand, clamp, db } from './dsp';
export class Sea {
  private on = false; private level = 0; private dir = -1; private storm = 0; private near = 0.5; private g: Record<string, GainNode> = {}; private f: Record<string, BiquadFilterNode> = {}; private waves: { f: BiquadFilterNode; g: GainNode; foam: GainNode; sh: GainNode }[] = []; private n = 0; private nextWave = 0; private drift = 0;
  constructor(private e: Engine, private r: Rand) {}
  set(level: number, dir: number, storm: number, near: number): void { this.level = clamp(level || 0, 0, 1); this.dir = clamp(dir || 0, -1, 1); this.storm = clamp(storm || 0, 0, 1); this.near = clamp(near || 0, 0, 1); }
  private build(): void {
    const { e } = this, c = e.ctx; this.on = true; const loop = (k: string, off = 0) => { const s = c.createBufferSource(), b = e.bank.get(k)!; s.buffer = b.buf; s.loop = true; s.start(e.now, off); return s; }; const G = (to: AudioNode, v = 0) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; }; const F = (t: BiquadFilterType, f: number, q: number, to: AudioNode) => { const n = c.createBiquadFilter(); n.type = t; n.frequency.value = f; n.Q.value = q; n.connect(to); return n; };
    const all = (this.g.all = G(e.sea, 1)), p = loop('l/pink'), p2 = loop('l/pink', 3.1);
    this.g.far = G(all); this.f.far = F('lowpass', 500, 0.5, this.g.far); p.connect(this.f.far); // the open water, a long way off
    this.g.wind = G(all); this.f.wind = F('bandpass', 420, 2.2, this.g.wind); p2.connect(this.f.wind);
    this.g.trickle = G(all); loop('l/trickle').connect(this.g.trickle); this.g.lap = G(all); loop('l/lap').connect(this.g.lap);
    const sh = loop('l/shingle'); for (let i = 0; i < 2; i++) { const g = G(all), f = F('bandpass', 700, 0.45, g), foam = G(all), hp = F('highpass', 2600, 0.6, foam), s = G(all), sf = F('lowpass', 4200, 0.5, s); (i ? p2 : p).connect(f); (i ? p : p2).connect(hp); sh.connect(sf); this.waves.push({ f, g, foam, sh: s }); } this.nextWave = e.now + 0.2;
  }
  private wave(t: number): number {
    const { dir, storm, near, r } = this, w = this.waves[this.n++ % 2], fall = Math.max(0, -dir), rise = Math.max(0, dir), slack = 1 - Math.abs(dir), big = 0.55 + 0.45 * r() + 0.15 * (this.n % 5 === 0 ? 1 : 0);
    const amp = db(-11 + 9 * (near - 0.5) + 6 * storm - 7 * slack) * big, up = (0.7 + 2.3 * rise + 1.3 * slack) * (0.85 + 0.3 * r()) * (1 - 0.35 * storm), crest = 0.25 + 0.2 * r(), down = (1.6 + 3.2 * fall + 1.4 * slack) * (0.85 + 0.3 * r()) * (1 - 0.3 * storm);
    const g = w.g.gain, f = w.f.frequency, a = t, b = t + up, d = b + crest, z = d + down; const open = 0.6 + 0.6 * near + 0.5 * storm;
    g.setValueAtTime(0.0001, a); g.linearRampToValueAtTime(amp * 0.28, a + up * 0.5); g.linearRampToValueAtTime(amp, b); g.linearRampToValueAtTime(amp * 0.8, d); g.linearRampToValueAtTime(amp * 0.3, d + down * 0.35); g.linearRampToValueAtTime(0.0001, z);
    f.setValueAtTime((420 - 140 * rise) * open, a); f.exponentialRampToValueAtTime((950 + 650 * rise - 200 * slack) * open, b); f.exponentialRampToValueAtTime((700 - 380 * fall) * open, z);
    const fo = w.foam.gain, fa = amp * (0.16 + 0.26 * rise + 0.1 * fall) * (0.4 + near * 0.8); fo.setValueAtTime(0.0001, a); fo.linearRampToValueAtTime(fa * 0.1, a + up * 0.75); fo.linearRampToValueAtTime(fa, b + 0.08); fo.linearRampToValueAtTime(fa * 0.35, d + down * 0.3); fo.linearRampToValueAtTime(0.0001, z);
    const s = w.sh.gain, sa = amp * 0.62 * fall * (0.35 + 0.65 * near); s.setValueAtTime(0.0001, b); s.linearRampToValueAtTime(sa, d + down * 0.16); s.linearRampToValueAtTime(sa * 0.45, d + down * 0.55); s.linearRampToValueAtTime(0.0001, z);
    return Math.max(up + crest + down * 0.55, (5.2 + 2.6 * r()) * (1 - 0.4 * storm));
  }
  tick(ahead: number): void {
    const { e } = this; if (!this.on) this.build(); const t = e.now, { level, dir, storm, near } = this, fall = Math.max(0, -dir), rise = Math.max(0, dir); const to = (p: AudioParam, v: number, k = 0.5) => p.setTargetAtTime(v, t, k);
    to(this.g.far.gain, db(-19 + 7 * near + 4 * level + 9 * storm)); to(this.f.far.frequency, 330 + 420 * near + 500 * storm + 160 * level);
    to(this.g.trickle.gain, fall * db(-19 + 8 * near) * (1 - 0.6 * level)); to(this.g.lap.gain, db(-23 + 10 * near) * (0.25 * (1 - rise - fall) + rise + 0.45 * level) * (level > 0.05 || rise > 0 ? 1 : 0.4));
    this.drift += (this.r() - 0.5) * 0.35; this.drift *= 0.93; to(this.g.wind.gain, storm * db(-12) * (0.75 + 0.5 * clamp(this.drift + 0.5, 0, 1)) + 0.012, 0.9); to(this.f.wind.frequency, 420 * Math.pow(2, this.drift * 1.3 + storm * 0.7), 0.9);
    while (this.nextWave < t + ahead) { if (this.nextWave < t - 0.5) this.nextWave = t + 0.05; const at = Math.max(this.nextWave, t); this.nextWave = at + this.wave(at); }
  }
}

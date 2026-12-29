// The feel of the game. Each touch is a handmade sound, and small rewards climb the scale of whatever the band is playing.
import type { Engine, Shot } from './engine';
import { FOLEY } from './foley';
import { Inst, MIX, root } from './instruments';
import { Rand, clamp, db } from './dsp';
export type Sfx = 'creak' | 'knock' | 'nail' | 'step_sand' | 'step_stone' | 'step_wood' | 'step_wet' | 'glass' | 'pick' | 'tap' | 'back' | 'open' | 'close' | 'page' | 'stamp' | 'pop' | 'splash' | 'drip' | 'bubble' | 'stone_up' | 'stone_down' | 'silt' | 'startle' | 'calm' | 'meet' | 'star' | 'record' | 'note' | 'dig' | 'squirt' | 'sweep' | 'cast' | 'plop' | 'nibble' | 'bite' | 'snap' | 'catch' | 'pan_lid' | 'bell' | 'kiln' | 'clay' | 'brush' | 'coin' | 'door' | 'letter' | 'gull' | 'foghorn' | 'thunder' | 'fit' | 'machine' | 'fanfare' | 'quest' | 'heart' | 'purr';
export const SFX: Sfx[] = ['creak', 'knock', 'nail', 'step_sand', 'step_stone', 'step_wood', 'step_wet', 'glass', 'pick', 'tap', 'back', 'open', 'close', 'page', 'stamp', 'pop', 'splash', 'drip', 'bubble', 'stone_up', 'stone_down', 'silt', 'startle', 'calm', 'meet', 'star', 'record', 'note', 'dig', 'squirt', 'sweep', 'cast', 'plop', 'nibble', 'bite', 'snap', 'catch', 'pan_lid', 'bell', 'kiln', 'clay', 'brush', 'coin', 'door', 'letter', 'gull', 'foghorn', 'thunder', 'fit', 'machine', 'fanfare', 'quest', 'heart', 'purr'];
/** seconds, instrument, note, strength, seconds held */
type Phrase = [number, Inst, number, number, number][];
const PENT = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]; // in G: G A B D E
const strum = (t: number, i: Inst, ns: number[], v: number, d: number, gap = 0.028): Phrase => ns.map((n, k) => [t + k * gap, i, n, v * (0.85 + 0.05 * k), d]);
const trem = (t: number, n: number, v: number, d: number): Phrase => Array.from({ length: Math.floor(d / 0.075) }, (_, i) => [t + i * 0.075, 'mando', n, v * (0.55 + 0.45 * Math.sin((Math.PI * (i + 1)) / (d / 0.075 + 1))), 0.12]);
export const PHRASES: Record<string, (n: number) => Phrase> = {
  // the call of the tune, but it leaps up instead of falling: an animal has let you see it
  meet: () => [[0, 'kalimba', 71, 0.8, 0.5], [0, 'box', 83, 0.3, 0.5], ...strum(0, 'nylon', [48, 55, 64], 0.42, 0.7, 0.02), [0.34, 'kalimba', 74, 0.85, 0.4], [0.34, 'box', 86, 0.3, 0.4], [0.52, 'kalimba', 79, 1, 1.4], [0.52, 'box', 91, 0.42, 1.4], ...strum(0.52, 'piano', [43, 55, 62, 71], 0.5, 1.5, 0.03), [0.5, 'harmonium', 59, 0.4, 1.3], [0.5, 'harmonium', 62, 0.4, 1.3], [0.86, 'glass', 86, 0.5, 1.2], [1.04, 'glass', 83, 0.42, 1.2], [1.22, 'glass', 91, 0.5, 1.6]],
  // two chords and home, for something no one had seen before
  record: () => [...strum(0, 'piano', [48, 55, 64], 0.5, 0.6), [0, 'kalimba', 76, 0.8, 0.5], [0, 'box', 88, 0.34, 0.4], [0.32, 'kalimba', 74, 0.7, 0.3], [0.32, 'box', 86, 0.26, 0.3], ...strum(0.48, 'piano', [50, 57, 66], 0.52, 0.6), [0.48, 'kalimba', 78, 0.85, 0.5], [0.48, 'box', 90, 0.36, 0.5], [0.8, 'kalimba', 81, 0.75, 0.3], [0.8, 'box', 93, 0.28, 0.3], ...strum(0.98, 'piano', [43, 55, 59, 62], 0.6, 2, 0.035), [0.98, 'kalimba', 83, 1, 1.6], [0.98, 'box', 95, 0.42, 1.6], [0.98, 'kalimba', 79, 0.6, 1.6], [0.95, 'harmonium', 55, 0.5, 1.8], [0.95, 'harmonium', 62, 0.45, 1.8], [0.95, 'harmonium', 67, 0.4, 1.8], ...trem(1.1, 74, 0.45, 1.1), [1.45, 'glass', 86, 0.5, 1.4], [1.62, 'glass', 91, 0.5, 1.4], [1.79, 'glass', 95, 0.5, 1.8]],
  // the whole band, two bars and a landing
  fanfare: () => { const e = 0.15, o: Phrase = []; const mel: [number, number, number][] = [[0, 71, 2], [2, 74, 1], [3, 76, 3], [6, 78, 2], [8, 76, 1], [9, 74, 1], [10, 76, 1], [11, 78, 1], [12, 79, 8]]; for (const [t, m, d] of mel) { o.push([t * e, 'concertina', m, 0.74, d * e * 0.9], [t * e, 'mando', m, 0.8, d * e]); if (t >= 6) o.push([t * e, 'whistle', m + 12, 0.6, d * e * 0.95]); if (t >= 3) o.push([t * e, 'accordion', m - (m === 78 ? 4 : m === 79 ? 5 : 4), 0.5, d * e * 0.9]); } for (const [t, b, c] of [[0, 48, [60, 64, 67]], [3, 43, []], [6, 50, [57, 62, 66]], [9, 45, []], [12, 43, [59, 62, 67]]] as [number, number, number[]][]) { o.push([t * e, 'bass', b, 0.9, t === 12 ? 1.6 : 0.4], [t * e, 'drum', t % 6 ? 1 : 0, t % 6 ? 0.5 : 0.85, 1]); if (c.length) o.push(...strum(t * e, 'piano', c, 0.55, t === 12 ? 2 : 0.8)); } o.push(...trem(12.5 * e, 79, 0.5, 1), [13 * e, 'clap', 0, 0.8, 1], [14 * e, 'clap', 1, 0.75, 1], [15.1 * e, 'clap', 2, 0.7, 1], [16 * e, 'glass', 86, 0.5, 1.5], [17 * e, 'glass', 91, 0.5, 1.5], [18 * e, 'glass', 95, 0.5, 2]); return o; },
  star: (n) => { const p = PENT[Math.min(n + 2, 10)]; return [[0, 'box', 67 + p, 0.8, 0.7], [0.075, 'box', 67 + PENT[Math.min(n + 4, 10)], 0.62, 0.9], [0.075, 'glass', 79 + p, 0.42, 1]]; },
  note: () => [[0.2, 'piano', 74, 0.6, 0.6], [0.36, 'piano', 79, 0.66, 1], [0.36, 'box', 91, 0.22, 0.8]],
  quest: () => [...strum(0, 'nylon', [55, 60, 64], 0.5, 0.6), [0, 'clarinet', 71, 0.6, 0.13], [0.17, 'clarinet', 74, 0.66, 0.15], [0.35, 'clarinet', 76, 0.72, 0.55], [0.35, 'box', 88, 0.3, 0.8]],
  heart: () => [[0, 'heart', 0, 0.8, 0.3], [0.17, 'heart', 1, 0.6, 0.3], ...strum(0.02, 'piano', [60, 64, 71], 0.5, 0.5), [0.6, 'heart', 0, 0.55, 0.3], [0.77, 'heart', 1, 0.4, 0.3], ...strum(0.6, 'piano', [55, 62, 67, 71], 0.52, 1.3), [0.6, 'glass', 83, 0.36, 1.2]],
  calm: () => [[0.05, 'kalimba', 74, 0.42, 0.5], [0.3, 'kalimba', 71, 0.4, 0.5], [0.58, 'kalimba', 67, 0.42, 1.2]],
  catch: () => [...strum(0.2, 'mando', [62, 67, 71, 74, 79], 0.75, 0.9, 0.034)],
  fit: (n) => [[0.16, 'box', 79 + PENT[Math.min(n, 8)], 0.5, 0.7]],
  machine: () => [[1.5, 'harmonium', 55, 0.5, 1.3], [1.5, 'harmonium', 62, 0.5, 1.3], [1.75, 'concertina', 67, 0.4, 1], [1.95, 'kalimba', 71, 0.6, 0.4], [2.2, 'kalimba', 74, 0.6, 0.4], [2.34, 'kalimba', 79, 0.75, 1.2]],
  stamp: () => [[0.03, 'piano', 55, 0.3, 0.5]],
  letter: () => [[0.32, 'kalimba', 74, 0.35, 0.5]],
};
const LOUD: Record<string, number> = { meet: 0, record: 0, fanfare: -2, star: -1, note: 0, quest: 0, heart: 0, calm: -1, catch: -1, fit: -2, machine: -1, stamp: 0, letter: 0 };
const DUCK: Record<string, [number, number]> = { meet: [-9, 1.7], record: [-12, 2.6], fanfare: [-16, 3.2], quest: [-6, 0.8], heart: [-6, 1.4], machine: [-6, 2.6], pan_lid: [-5, 1.6], bell: [-6, 2.5], star: [-3, 0.4], note: [-3, 0.6], foghorn: [-3, 2] };
/** Which foley, its rooms, and whether repeats climb. */
const HOW: Record<string, { s?: string; room?: number; hall?: number; climb?: number; tuned?: boolean; wob?: number }> = {
  glass: { climb: 1.8, tuned: true, room: 0.35, wob: 0.003 }, coin: { climb: 1.5, tuned: true, room: 0.3, wob: 0.003 }, pick: { climb: 1.4, tuned: true, room: 0.15, wob: 0.006 }, pop: { climb: 1.2, tuned: true, room: 0.18, wob: 0.006 }, star: { s: 'sparkle', climb: 2.5, room: 0.4 }, fit: { climb: 20, room: 0.25 },
  drip: { room: 0.5, hall: 0.25 }, note: { s: 'scribble' }, meet: { s: 'sparkle' }, record: { s: 'sparkle' }, gull: { hall: 0.6, wob: 0.06 }, foghorn: { hall: 0.9, wob: 0 }, thunder: { hall: 0.35, wob: 0.08 }, pan_lid: { hall: 0.3, room: 0.2 }, door: { room: 0.4 }, creak: { room: 0.12, wob: 0.05 }, knock: { room: 0.22, wob: 0.03 }, nail: { room: 0.2 }, kiln: { room: 0.4 }, step_wood: { room: 0.25 }, step_stone: { room: 0.2 }, splash: { room: 0.2 }, plop: { room: 0.2 }, stamp: { room: 0.2 }, machine: { room: 0.3 }, stone_down: { room: 0.15 }, stone_up: { room: 0.15 }, bubble: { room: 0.25 }, calm: { room: 0.3 },
};
interface Hold { src: AudioBufferSourceNode; f: BiquadFilterNode; g: GainNode; amt: number; at: number; idle: number }
export class Effects {
  private strips = new Map<Inst, GainNode>(); private run: Record<string, { n: number; at: number }> = {}; private last: Record<string, number> = {}; private holds = new Map<string, Hold>(); private vary: Record<string, number> = {}; private warmed = 99;
  constructor(private e: Engine, private r: Rand) {}
  /** Have the everyday sounds ready before the first touch. */
  warm(): void { const k: string[] = []; for (const [n, [v]] of Object.entries(FOLEY)) for (let i = 0; i < v; i++) k.push(`s/${n}/${i}`); k.sort((a, b) => +/thunder|foghorn|gull|machine|kiln|pan/.test(a) - +/thunder|foghorn|gull|machine|kiln|pan/.test(b)); this.e.bank.want(k); this.e.bank.want(['reel', 'drag', 'spin', 'lift'].map((x) => 'l/' + x)); this.keys(); }
  keys(): void { if (this.warmed === this.e.key) return; this.warmed = this.e.key; const s = new Set<string>(['i/bell/55']); for (const f of Object.values(PHRASES)) for (let n = 0; n < 9; n++) for (const [, i, m] of f(n)) s.add(`i/${i}/${root(i, m + (MIX[i].pitched ? this.e.key : 0))}`); this.e.bank.pin(s); }
  private strip(i: Inst): GainNode { let s = this.strips.get(i); if (!s) { s = this.e.strip(i, this.e.sfx, this.e.sfxRoom, 1.6); this.strips.set(i, s); } return s; }
  private phrase(name: string, n: number, g: number, bend: number): void { const t = this.e.now + 0.012, k = db(LOUD[name] ?? 0) * g; for (const [at, inst, m, v, d] of PHRASES[name](n)) this.e.note(inst, m + (MIX[inst].pitched ? this.e.key : 0), clamp(v * (1 + (this.r() - 0.5) * 0.08) * k, 0.02, 1.3), t + at + this.r() * 0.006, d, this.strip(inst), 5, bend); }
  play(name: Sfx, o: { pitch?: number; gain?: number; pan?: number } = {}): void {
    const e = this.e, now = e.now, g = clamp(o.gain ?? 1, 0, 2), h = HOW[name] ?? {}; if (now - (this.last[name] ?? -9) < 0.022) return; this.last[name] = now; // two in one frame is one
    const asked = o.pitch !== undefined && o.pitch > 0; let n = 0; if (h.climb) { const q = (this.run[name] ??= { n: -1, at: -99 }); q.n = now - q.at < h.climb ? Math.min(q.n + 1, 9) : 0; q.at = now; n = q.n; }
    const d = DUCK[name]; if (d) e.duck(d[0], d[1]); if (name === 'bell') { e.note('bell', 55, Math.min(1.4, g * 1.3), now, 7, this.strip('bell'), 6); return; }
    const s = h.s ?? name; if (FOLEY[s]) { const c = FOLEY[s][0]; let v = Math.floor(this.r() * c); if (c > 1 && v === this.vary[s]) v = (v + 1) % c; if (!e.offline && !e.bank.has(`s/${s}/${v}`)) for (let i = 0; i < c; i++) if (e.bank.has(`s/${s}/${i}`)) v = i; /* whichever take is ready */ this.vary[s] = v; const w = h.wob ?? 0.035; let rate = 1 + (this.r() * 2 - 1) * w; if (h.tuned) rate *= Math.pow(2, (e.key + (asked ? 0 : PENT[n])) / 12); if (asked) rate *= o.pitch!; const opt: Shot = { gain: g * (h.wob === 0 ? 1 : 0.92 + this.r() * 0.16), rate: clamp(rate, 0.25, 4), pan: o.pan, send: h.room ?? 0.08, hall: h.hall, p: 4 }; e.shot(`s/${s}/${v}`, opt); }
    if (PHRASES[name]) this.phrase(name, n, g, asked ? 1200 * Math.log2(o.pitch!) : 0);
  }
  hold(name: 'reel' | 'drag' | 'spin' | 'lift', amount: number): void {
    const a = clamp(amount || 0, 0, 1), e = this.e, t = e.now; let h = this.holds.get(name);
    if (!h) { if (a <= 0) return; const c = e.ctx, b = e.bank.get('l/' + name)!, src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), s = c.createGain(); src.buffer = b.buf; src.loop = true; f.type = 'lowpass'; f.Q.value = name === 'lift' ? 2.2 : 0.7; g.gain.value = 0; s.gain.value = 0.12; src.connect(f); f.connect(g); g.connect(e.sfx); g.connect(s); s.connect(e.sfxRoom); src.start(t, this.r() * 0.8); src.onended = () => { for (const n of [src, f, g, s]) n.disconnect(); }; h = { src, f, g, amt: -1, at: -1, idle: 0 }; this.holds.set(name, h); }
    if (Math.abs(a - h.amt) < 0.012 && !(a === 0 && h.amt > 0)) return; if (t - h.at < 0.03 && a > 0 && h.at > 0) return; h.amt = a; h.at = t;
    const [r0, r1, f0, f1, g0, g1] = { reel: [0.55, 1.25, 2600, 9000, -14, -9], drag: [0.72, 0.55, 700, 4200, -19, -7], spin: [0.62, 0.75, 700, 4200, -17, -8], lift: [0.62, 1.05, 480, 3000, -19, -9] }[name];
    h.src.playbackRate.setTargetAtTime(r0 + r1 * a, t, 0.05); h.f.frequency.setTargetAtTime(f0 * Math.pow(f1 / f0, a), t, 0.05); h.g.gain.setTargetAtTime(a > 0 ? db(g0 + (g1 - g0) * Math.sqrt(a)) : 0, t, a > 0 ? 0.035 : 0.05);
    if (a === 0) { h.src.stop(t + 0.5); this.holds.delete(name); }
  }
  quiet(): void { for (const n of [...this.holds.keys()]) this.hold(n as 'reel', 0); }
}

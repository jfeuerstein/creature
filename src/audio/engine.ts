// The mixing desk: buses, two rooms, a gentle compressor on the band, a limiter on everything, and a count of live voices.
import { Bank, Snd } from './bank';
import { db } from './dsp';
import { Inst, MIX, root } from './instruments';
export const MAX_VOICES = 24;
const TOUCH = 1.33; // touches sit a little above the band
interface Voice { src: AudioBufferSourceNode; g: GainNode; start: number; end: number; p: number }
export interface Shot { when?: number; gain?: number; rate?: number; pan?: number; send?: number; hall?: number; cut?: number; p?: number; to?: AudioNode }

export class Engine {
  bank: Bank; key = 0; voices: Voice[] = []; trace?: Voice[]; only?: (p: number) => boolean; peakVoices = 0; dropped = 0;
  readonly music: GainNode; readonly musicSend: GainNode; readonly musicHall: GainNode; readonly sfx: GainNode; readonly sfxRoom: GainNode; readonly sfxHall: GainNode; readonly sea: GainNode; private duckG: GainNode; private duckS: GainNode; private vm: GainNode; private vs: GainNode; private vmr: GainNode; private vmh: GainNode; private vsr: GainNode; private vsh: GainNode; private verbs: [string, ConvolverNode][];
  constructor(readonly ctx: BaseAudioContext, readonly offline: boolean) {
    this.bank = new Bank(ctx, offline); const G = (v = 1) => { const g = ctx.createGain(); g.gain.value = v; return g; };
    const sum = G(), lim = ctx.createDynamicsCompressor(), trim = G(db(-3.4)), clip = ctx.createWaveShaper(); lim.threshold.value = -6; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.001; lim.release.value = 0.09;
    const c = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = (i - 512) / 512, a = Math.abs(x); c[i] = Math.sign(x) * (a < 0.7 ? a : 0.7 + 0.25 * Math.tanh((a - 0.7) / 0.25)); } clip.curve = c; sum.connect(lim); lim.connect(trim); trim.connect(clip); clip.connect(ctx.destination);
    const comp = ctx.createDynamicsCompressor(), after = G(db(-7)); comp.threshold.value = -26; comp.knee.value = 14; comp.ratio.value = 2.2; comp.attack.value = 0.02; comp.release.value = 0.3; comp.connect(after); after.connect(sum);
    const room = ctx.createConvolver(), hall = ctx.createConvolver(); room.normalize = hall.normalize = false; this.verbs = [['r/room', room], ['r/hall', hall]]; if (offline) this.rooms(); const rin = G(), hin = G(); rin.connect(room); hin.connect(hall); room.connect(sum); hall.connect(sum);
    this.vm = G(); this.vs = G(); this.vmr = G(); this.vmh = G(); this.vsr = G(); this.vsh = G(); this.duckG = G(); this.duckS = G();
    this.music = G(); this.music.connect(this.duckG); this.duckG.connect(this.vm); this.vm.connect(comp); this.musicSend = G(); this.musicSend.connect(this.duckS); this.duckS.connect(this.vmr); this.vmr.connect(rin); this.musicHall = G(); this.musicHall.connect(this.vmh); this.vmh.connect(hin);
    this.sfx = G(); this.sfx.connect(this.vs); this.vs.connect(sum); this.sfxRoom = G(); this.sfxRoom.connect(this.vsr); this.vsr.connect(rin); this.sfxHall = G(); this.sfxHall.connect(this.vsh); this.vsh.connect(hin); this.sea = G(); this.sea.connect(this.vs);
  }
  /** The rooms are built in the worker and moved into when they are ready. */
  rooms(): void { for (const [k, c] of this.verbs) if (!c.buffer && (this.offline || this.bank.has(k))) c.buffer = this.bank.get(k)!.buf; }
  get now() { return this.ctx.currentTime; }
  /** Turned all the way down: do not work for nobody. */
  noMusic = false; noTouch = false;
  volumes(m: number, s: number): void { this.noMusic = !(m > 0); this.noTouch = !(s > 0); const f = (v: number) => Math.pow(Math.min(1, Math.max(0, v || 0)), 1.6), t = this.now; for (const g of [this.vm, this.vmr, this.vmh]) g.gain.setTargetAtTime(f(m), t, 0.04); for (const g of [this.vs, this.vsr, this.vsh]) g.gain.setTargetAtTime(f(s) * TOUCH, t, 0.04); }
  /** The band leans back while something more important speaks. */
  duck(d: number, sec: number): void { const t = this.now; for (const g of [this.duckG, this.duckS]) { const p = g.gain; p.cancelScheduledValues(t); p.setTargetAtTime(db(d), t, 0.05); p.setTargetAtTime(1, t + sec, 0.5); } }
  private room(when: number, end: number, p: number): boolean {
    const v = this.voices; for (let i = v.length - 1; i >= 0; i--) if (v[i].end < this.now - 0.05) v.splice(i, 1);
    let n = 0, weak: Voice | null = null; for (const x of v) if (x.start < when + 0.35 && x.end > when) { n++; if (!weak || x.p < weak.p || (x.p === weak.p && x.end < weak.end)) weak = x; }
    if (n >= MAX_VOICES) { if (!weak || weak.p > p) { this.dropped++; return false; } this.letGo(weak, when); n--; }
    this.peakVoices = Math.max(this.peakVoices, n + 1); void end; return true;
  }
  /** A quick fade from wherever the envelope is, so a stolen voice does not click. */
  private letGo(x: Voice, at: number): void {
    const q = x.g.gain as AudioParam & { cancelAndHoldAtTime?: (t: number) => void }; q.cancelAndHoldAtTime?.(at); q.setTargetAtTime(0, at, 0.012);
    try { x.src.stop(at + 0.07); } catch { /* already stopped */ } x.end = at; this.dropped++;
  }
  /** Phrases are planned ahead and can pile up on each other, so each tick the least important voices over the limit are let go. */
  trim(): void {
    const t = this.now, live = this.voices.filter((x) => x.start < t + 0.1 && x.end > t); if (live.length <= MAX_VOICES) return;
    live.sort((x, y) => x.p - y.p || x.end - y.end);
    for (const x of live.slice(0, live.length - MAX_VOICES)) { this.letGo(x, Math.max(t, x.start)); }
  }
  /** A rendered sound straight to the effects bus. */
  shot(key: string, o: Shot = {}): Voice | null {
    const s = this.bank.get(key), c = this.ctx; if (!s) return null; const t = Math.max(o.when ?? 0, this.now), rate = o.rate ?? 1, end = t + s.buf.duration / rate; if (!this.room(t, end, o.p ?? 4)) return null;
    const src = c.createBufferSource(), g = c.createGain(); src.buffer = s.buf; src.playbackRate.value = rate; g.gain.value = o.gain ?? 1; let last: AudioNode = src; if (o.cut) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = 0.5; f.frequency.value = o.cut; last.connect(f); last = f; } last.connect(g); let out: AudioNode = g; const extra: AudioNode[] = [];
    if (o.pan) { const p = c.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, o.pan)); g.connect(p); out = p; extra.push(p); } out.connect(o.to ?? this.sfx); if (o.send) this.tapTo(out, this.sfxRoom, o.send, extra); if (o.hall) this.tapTo(out, this.sfxHall, o.hall, extra);
    return this.go(src, g, t, end, o.p ?? 4, extra);
  }
  private tapTo(from: AudioNode, to: AudioNode, v: number, extra: AudioNode[]) { const s = this.ctx.createGain(); s.gain.value = v; from.connect(s); s.connect(to); extra.push(s); }
  private go(src: AudioBufferSourceNode, g: GainNode, t: number, end: number, p: number, extra: AudioNode[]): Voice { const v = { src, g, start: t, end, p }; this.voices.push(v); this.trace?.push(v); src.onended = () => { src.disconnect(); g.disconnect(); for (const e of extra) e.disconnect(); }; src.start(t); return v; }
  /** One note of one instrument into a strip made by strip(). v: strength, d: seconds held. */
  note(inst: Inst, m: number, v: number, t: number, d: number, to: AudioNode, p: number, cents = 0, must = true): Voice | null {
    if (this.only && !this.only(p)) return null; const mx = MIX[inst], r = root(inst, m), s: Snd | null = this.bank.get(`i/${inst}/${r}`, must), c = this.ctx; if (!s) { this.dropped++; return null; } t = Math.max(t, this.now); const rate = Math.pow(2, ((mx.pitched ? m - r : 0) + cents / 100) / 12), full = s.buf.duration / rate, rel = mx.rel;
    const end = mx.hold ? t + d + rel * 2.5 : Math.min(t + full, mx.pitched ? t + d + rel * 4 : 1e9); if (!this.room(t, end, p)) return null;
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); src.buffer = s.buf; src.playbackRate.value = rate; f.type = 'lowpass'; f.Q.value = 0.4; const cut = Math.min(c.sampleRate * 0.45, mx.cut * (0.3 + 0.9 * v)); f.frequency.value = cut; const a = v * db(mx.gain) * (0.55 + 0.45 * v); src.connect(f); f.connect(g); g.connect(to);
    if (mx.hold) { src.loop = true; src.loopStart = s.loop![0]; src.loopEnd = s.loop![1]; const at = Math.min(mx.att!, d * 0.5), q = g.gain; q.setValueAtTime(0, t); const long = d > 3; q.linearRampToValueAtTime(a * (long ? 0.5 : d > 1 ? 0.8 : 1), t + at); if (d > 1) { q.linearRampToValueAtTime(a, t + d * 0.55); q.linearRampToValueAtTime(a * (long ? 0.4 : 0.72), t + d); } /* the bellows */ else q.linearRampToValueAtTime(a * 0.88, t + d); q.setTargetAtTime(0, t + d, rel / 2.2); }
    else { g.gain.setValueAtTime(a, t); if (mx.pitched && t + d < t + full - 0.05) g.gain.setTargetAtTime(0, t + d, rel); }
    const vo = this.go(src, g, t, end, p, [f]); src.stop(end + 0.02); return vo;
  }
  /** A channel strip for one instrument: place in the stereo picture and its share of the room. */
  strip(inst: Inst, dry: AudioNode, wet: AudioNode, room = 1): GainNode { const c = this.ctx, i = c.createGain(), p = c.createStereoPanner(), s = c.createGain(); p.pan.value = MIX[inst].pan; s.gain.value = MIX[inst].send * room; i.connect(p); p.connect(dry); p.connect(s); s.connect(wet); return i; }
}

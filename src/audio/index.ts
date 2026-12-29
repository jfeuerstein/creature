// Slackwater's sound: a small handmade band, the sea, and things you can touch. Everything is generated; there are no audio files.
//   first tap:   audio.init()
//   every frame: audio.music({...}); audio.sea(...)      both are cheap and only act on change
//   touches:     audio.sfx('pop'); audio.hold('drag', 0.4) ... audio.hold('drag', 0); audio.voice('pell', line)
// sfx pitch is a speed: 1 as made, 2 an octave up. Leave it out and glass, coin, pick, pop, star and fit climb by themselves when repeated quickly.
// sfx gain is 1 as balanced, up to 2. pan is -1 to 1. When one neighbor joins `band`, that instrument takes the next statement of the tune.
import { rng } from './dsp';
import { Engine } from './engine';
import { Logged, Music } from './music';
import { Effects, Sfx, SFX } from './sfx';
import { Sea } from './sea';
import { Speech, VOICE_CPS } from './voice';
import type { Mood, Place } from './arrange';
export type { Sfx, Mood, Place }; export { SFX, VOICE_CPS };
export interface MusicState { place: Place; time: number; band: string[]; mood?: Mood }
export interface GameAudio {
  init(): Promise<void>; setVolumes(v: { music: number; sfx: number }): void; music(s: MusicState): void; sea(level: number, dir: number, storm: number, near: number): void;
  sfx(name: Sfx, o?: { pitch?: number; gain?: number; pan?: number }): void; hold(name: 'reel' | 'drag' | 'spin' | 'lift', amount: number): void; voice(who: string, text: string): void; sing(who: string[], tune: [number, number][], beat: number, key?: number): void; suspend(): void; resume(): void;
}
const TICK = 90, AHEAD = 0.42; // ms between looks, seconds scheduled ahead

/** The same code runs live and under an OfflineAudioContext: pass one to init() and call tick() yourself. */
export class AudioSystem implements GameAudio {
  engine: Engine | null = null; private band: Music | null = null; private fx: Effects | null = null; private water: Sea | null = null; private speech: Speech | null = null; private timer = 0; private vol = { music: 1, sfx: 1 }; private state: MusicState | null = null; private tide: [number, number, number, number] | null = null; private wanted = true; private starting: Promise<void> | null = null; private armed = false; private lastTime = -1; private stuck = 0; log?: Logged[];
  constructor(private seed = (Date.now() ^ 0x51ac) >>> 0) {}
  init(injected?: BaseAudioContext): Promise<void> {
    if (this.engine) { this.wake(); return Promise.resolve(); } if (this.starting) return this.starting;
    this.starting = (async () => {
      try {
        const w = (typeof window === 'undefined' ? {} : window) as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext }; const AC = w.AudioContext ?? w.webkitAudioContext; if (!injected && !AC) return; const offline = !!injected && 'startRendering' in injected;
        try { const s = (navigator as unknown as { audioSession?: { type: string } }).audioSession; if (s && !offline) s.type = 'ambient'; } catch { /* older Safari: the silent switch is already respected */ }
        const ctx = injected ?? new AC!({ latencyHint: 'interactive' }); if (!offline) { const live = ctx as AudioContext; void live.resume().catch(() => {}); const b = ctx.createBufferSource(); b.buffer = ctx.createBuffer(1, 1, 22050); b.connect(ctx.destination); b.start(); } // inside the tap, before anything slow
        const e = new Engine(ctx, offline), r = rng(this.seed); this.engine = e; this.band = new Music(e, r); this.band.log = this.log; this.fx = new Effects(e, r); this.water = new Sea(e, r); this.speech = new Speech(e, r); e.volumes(this.vol.music, this.vol.sfx); if (this.tide) this.sea(...this.tide); if (!offline) { e.bank.want(['r/room']); if (this.state) this.band.set(this.state); this.band.tick(AHEAD); e.bank.want(['r/hall', 'l/pink', 'l/lap', 'l/shingle', 'l/trickle']); /* the first bars first */ this.fx.warm(); this.listen(ctx as AudioContext); this.timer = window.setInterval(() => this.tick(), TICK); } else if (this.state) this.band.set(this.state);
      } catch (err) { console.warn('audio unavailable', err); }
    })(); return this.starting;
  }
  /** One look ahead. Runs from a timer when live. */
  tick(ahead = AHEAD): void {
    const e = this.engine; if (!e || !this.band) return; try {
      if (!e.offline) { const c = e.ctx as AudioContext; if (c.state !== 'running') { this.stuck = 0; return; } if (c.currentTime === this.lastTime && ++this.stuck > 14) { this.stuck = 0; void c.suspend().then(() => this.wake()).catch(() => {}); } else if (c.currentTime !== this.lastTime) this.stuck = 0; this.lastTime = c.currentTime; e.bank.pump(); e.rooms(); if (!e.bank.has('l/trickle')) { this.band.tick(ahead); return; } }
      this.band.tick(ahead); if (this.tide) this.water!.tick(ahead); if (this.band.section) this.fx!.keys(); e.trim();
    } catch (err) { console.warn('audio tick', err); }
  }
  /** Phones stop us for calls, Siri, the lock button and other apps. Come back when we can; a touch always works. */
  private listen(c: AudioContext): void {
    const back = () => { if (this.wanted && c.state !== 'running' && !document.hidden) this.wake(); }; document.addEventListener('visibilitychange', () => { if (document.hidden) { this.fx?.quiet(); this.speech?.hush(); if (c.state === 'running') void c.suspend().catch(() => {}); } else back(); }); window.addEventListener('pageshow', back); window.addEventListener('focus', back); c.addEventListener('statechange', () => { if ((c.state as string) === 'interrupted' || c.state === 'suspended') this.arm(); });
    for (const ev of ['pointerup', 'touchend', 'keydown'] as const) window.addEventListener(ev, () => { if (this.armed || c.state !== 'running') back(); }, { passive: true, capture: true });
  }
  private arm(): void { this.armed = true; }
  private wake(): void { const c = this.engine?.ctx as AudioContext | undefined; if (!c || !this.wanted || this.engine!.offline || c.state === 'running') return; void c.resume().then(() => { this.armed = false; }).catch(() => this.arm()); }
  setVolumes(v: { music: number; sfx: number }): void { this.vol = { ...v }; this.engine?.volumes(v.music, v.sfx); }
  music(s: MusicState): void { if (!this.band) { this.state = { ...s, band: s.band.slice() }; return; } try { this.band.set(s); } catch (err) { console.warn('audio music', err); } }
  sea(level: number, dir: number, storm: number, near: number): void { this.tide = [level, dir, storm, near]; if (this.band) this.band.dir = dir; this.water?.set(level, dir, storm, near); }
  sfx(name: Sfx, o?: { pitch?: number; gain?: number; pan?: number }): void { if (this.ready()) try { this.fx!.play(name, o); } catch (err) { console.warn('audio sfx', name, err); } }
  hold(name: 'reel' | 'drag' | 'spin' | 'lift', amount: number): void { if (this.ready() || amount === 0) try { this.fx?.hold(name, amount); } catch (err) { console.warn('audio hold', err); } }
  voice(who: string, text: string): void { if (this.ready()) try { this.speech!.say(who, text); } catch (err) { console.warn('audio voice', err); } }
  sing(who: string[], tune: [number, number][], beat: number, key = 220): void { if (this.ready()) try { this.speech!.sing(who, tune, beat, key); } catch (err) { console.warn('audio sing', err); } }
  private ready(): boolean { const e = this.engine; return !!e && !e.noTouch && (e.offline || e.ctx.state === 'running'); }
  suspend(): void { this.wanted = false; const c = this.engine?.ctx as AudioContext | undefined; if (c && !this.engine!.offline) { this.fx?.quiet(); this.speech?.hush(); void c.suspend().catch(() => {}); } }
  resume(): void { this.wanted = true; this.wake(); }
}
export const audio: GameAudio & { init(): Promise<void> } = new AudioSystem();

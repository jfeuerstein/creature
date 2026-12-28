// Test bench for audio-test.html. Not part of the game. Buttons for ears, window.bench for measurement (offline renders of the real code).
import { AudioSystem, SFX, Sfx } from './index';
import { renderKey } from './render';
import { FOLEY } from './foley';
import { VOICES } from './voice';
type Step = [number, 'music' | 'sea' | 'sfx' | 'hold' | 'voice' | 'setVolumes', ...unknown[]];
const b64 = (f: Float32Array) => { const u = new Uint8Array(f.buffer, f.byteOffset, f.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); };
const together = (v: { start: number; end: number }[]) => { const e = v.flatMap((x) => [[x.start, 1], [x.end, -1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); let n = 0, m = 0; for (const [, d] of e) m = Math.max(m, (n += d)); return m; };
const bench = {
  sfx: SFX, foley: Object.keys(FOLEY), voices: Object.keys(VOICES),
  async render(sec: number, steps: Step[], seed = 5, sr = 44100, part?: 'lead' | 'rest') {
    const ctx = new OfflineAudioContext(2, Math.round(sec * sr), sr), a = new AudioSystem(seed); a.log = []; const t0 = performance.now(); await a.init(ctx); const tr = (a.engine!.trace = []) as { start: number; end: number }[]; if (part) a.engine!.only = (p) => (p === 3) === (part === 'lead'); const todo = steps.slice().sort((x, y) => x[0] - y[0]);
    const go = (t: number) => { while (todo.length && todo[0][0] <= t + 1e-6) { const [, fn, ...args] = todo.shift()!; (a as unknown as Record<string, (...x: unknown[]) => void>)[fn](...args); } a.tick(0.42); }; go(0); let maxTick = 0;
    for (let t = 0.05; t < sec; t += 0.05) void ctx.suspend(t).then(() => { const q = performance.now(); go(t); maxTick = Math.max(maxTick, performance.now() - q); void ctx.resume(); });
    const out = await ctx.startRendering(), e = a.engine!; return { sr, l: b64(out.getChannelData(0)), r: b64(out.getChannelData(1)), log: a.log, voices: together(tr), counted: e.peakVoices, dropped: e.dropped, bytes: e.bank.bytes, made: e.bank.made, ms: performance.now() - t0, maxTick };
  },
  key(k: string, sr = 44100) { const t = performance.now(), r = renderKey(k, sr); return { sr: r.sr, l: b64(r.ch[0]), r: b64(r.ch[1] ?? r.ch[0]), loop: r.loop, ms: performance.now() - t }; },
};
(window as unknown as { bench: typeof bench }).bench = bench;

const app = document.getElementById('app')!, a = new AudioSystem(), S = { place: 'title', time: 0, band: [] as string[], mood: 'normal' }, T = [0.3, -1, 0, 0.5]; let live = false;
const row = (t: string) => { const h = document.createElement('h2'), d = document.createElement('div'); h.textContent = t; app.append(h, d); return d; };
const btn = (d: HTMLElement, t: string, f: (b: HTMLButtonElement) => void, on = false) => { const b = document.createElement('button'); b.textContent = t; b.classList.toggle('on', on); b.onclick = () => { void a.init(); live = true; f(b); }; d.append(b); return b; };
const choose = (t: string, k: 'place' | 'mood', v: string[]) => { const d = row(t), bs = v.map((x) => btn(d, x, (b) => { S[k] = x; bs.forEach((q) => q.classList.toggle('on', q === b)); }, S[k] === x)); };
const slide = (d: HTMLElement, t: string, lo: number, hi: number, v: number, f: (v: number) => void) => { const l = document.createElement('label'), i = document.createElement('input'); i.type = 'range'; i.min = '' + lo; i.max = '' + hi; i.step = '0.01'; i.value = '' + v; l.textContent = t; i.oninput = () => f(+i.value); l.append(i); d.append(l); return i; };
choose('Place', 'place', ['title', 'shore', 'village', 'quay', 'house', 'door']); choose('Mood', 'mood', ['normal', 'turn', 'story', 'ending']); slide(row('Time: day, dusk, night'), '', 0, 1, 0, (v) => (S.time = v));
{ const d = row('Band'); for (const w of ['pell', 'wick', 'ines', 'sepple', 'bram', 'otto', 'june', 'hobb', 'quill', 'smalls']) btn(d, w, (b) => { S.band = S.band.includes(w) ? S.band.filter((x) => x !== w) : [...S.band, w]; b.classList.toggle('on'); }); }
{ const d = row('Sea'); (['level', 'direction', 'storm', 'near'] as const).forEach((n, i) => slide(d, n, i === 1 ? -1 : 0, 1, T[i], (v) => (T[i] = v))); }
{ const d = row('Hold (drag the slider)'); for (const n of ['reel', 'drag', 'spin', 'lift'] as const) { const i = slide(d, n, 0, 1, 0, (v) => { void a.init(); live = true; a.hold(n, v); }); i.onchange = () => { i.value = '0'; a.hold(n, 0); }; } }
{ const d = row('Sounds'); for (const n of SFX) btn(d, n, () => a.sfx(n as Sfx)); }
{ const d = row('Voices'), say: Record<string, string> = { pell: "Hold this. No, by the edges. It's registered.", wick: 'Low water, nine forty-one. Keeper... mind the step.', ines: 'Sit, sit, you look thin. Is that a crab in your pocket?', sepple: 'Quite well, thank you! Quite well.', bram: "I could row that blind! ...I'd rather not get wet.", otto: 'Good stone. Holds.', june: 'The light is leaning today. Did you ever ask it why?', hobb: 'Eleven steps from my mark. Twelve is too many.', quill: 'Actually, see my footnote. Page two hundred and six!', smalls: "We found a boot. It's a left one. It was waiting.", marguerite: 'Two glass. For you, two glass and an apology.' }; for (const [w, t] of Object.entries(say)) btn(d, w, () => a.voice(w, t)); }
slide(row('Volume'), 'music', 0, 1, 1, (v) => a.setVolumes({ music: v, sfx: 1 }));
const frame = () => { if (live) { a.music(S as Parameters<typeof a.music>[0]); a.sea(...(T as [number, number, number, number])); } requestAnimationFrame(frame); }; frame(); document.title = 'ready';

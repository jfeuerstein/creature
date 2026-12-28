// The band. Every instrument is modelled in plain code and rendered once per few semitones, then played back as a buffer:
// a live note costs one buffer source, one filter and one gain.
import { Buf, ad, body, db, filt, finish, grit, harm, hash, hz, loud as kl, mixIn, mk, modes, pluck, rng, sat, scale, shape, sustain, table, tap, tone, white } from './dsp';

export interface Rendered { ch: Buf[]; sr: number; loop?: [number, number] }
export type Inst = 'nylon' | 'mando' | 'bass' | 'pizz' | 'piano' | 'kalimba' | 'box' | 'glass' | 'harmonium' | 'accordion' | 'concertina' | 'clarinet' | 'whistle' | 'saw' | 'bottle' | 'bell'
  | 'drum' | 'heart' | 'stone' | 'wood' | 'swish' | 'snare' | 'clap';
/** How each one sits in the mix. gain in dB, pan -1..1, send to the room, cut: filter at full strength in Hz, decay: how fast a stopped note dies (s). */
export interface Mix { gain: number; pan: number; send: number; cut: number; rel: number; att?: number; hold?: boolean; late: number; pitched: boolean }
const P = (gain: number, pan: number, send: number, cut: number, rel: number, late = 0): Mix => ({ gain, pan, send, cut, rel, late, pitched: true });
const S = (gain: number, pan: number, send: number, cut: number, rel: number, att: number, late = 0): Mix => ({ gain, pan, send, cut, rel, att, hold: true, late, pitched: true });
const D = (gain: number, pan: number, send: number, late = 0): Mix => ({ gain, pan, send, cut: 16000, rel: 0.1, late, pitched: false });
export const MIX: Record<Inst, Mix> = {
  nylon: P(-3, -0.18, 0.2, 5200, 0.16), mando: P(-5, 0.3, 0.2, 7500, 0.12), bass: P(-1, 0, 0.07, 3000, 0.12, 0.012), pizz: P(-5, 0.42, 0.24, 6500, 0.1, -0.004), piano: P(-2, 0.05, 0.22, 5200, 0.14, 0.004),
  kalimba: P(-3, -0.08, 0.26, 6500, 0.16), box: P(-7, 0.22, 0.4, 9000, 0.2), glass: P(-9, -0.35, 0.5, 9000, 0.45, 0.02),
  harmonium: S(-6, -0.28, 0.24, 3600, 0.22, 0.14, -0.03), accordion: S(-8, 0.26, 0.22, 4800, 0.12, 0.05, -0.01), concertina: S(-8, 0.46, 0.2, 5200, 0.07, 0.018), clarinet: S(-6, -0.4, 0.26, 4600, 0.1, 0.05, 0.01),
  whistle: S(-9, 0.36, 0.34, 8000, 0.08, 0.03), saw: S(-9, 0.12, 0.5, 6000, 0.35, 0.22), bottle: S(-8, -0.12, 0.34, 5000, 0.16, 0.07), bell: P(-4, 0, 0.5, 9000, 2),
  drum: D(-4, 0.02, 0.14, 0.006), heart: D(-3, 0, 0.1), stone: D(-13, -0.5, 0.3), wood: D(-14, 0.34, 0.24), swish: D(-15, 0.14, 0.12), snare: D(-14, 0.14, 0.18), clap: D(-12, 0.1, 0.32),
};
/** Unpitched kits: which sound a "note number" means. */
export const KIT = { drum: 3, heart: 2, stone: 4, wood: 3, swish: 4, snare: 3, clap: 6 } as Partial<Record<Inst, number>>;
export const root = (inst: Inst, m: number) => (KIT[inst] ? ((m % KIT[inst]!) + KIT[inst]!) % KIT[inst]! : inst === 'bell' ? m : 3 * Math.round(m / 3));

const REF = -20; // every note leaves here equally loud; MIX does the balancing
const res = (f: number, c: number, w: number) => Math.exp(-Math.pow(Math.log2(f / c) / w, 2)); // a bump in the spectrum, w in octaves

function strings(inst: Inst, m: number, sr: number): Rendered {
  const f = hz(m), r = rng(hash(inst + m)); let x: Buf;
  if (inst === 'nylon') {
    const sec = 2.4, o = { t60: 3.1 * Math.pow(196 / f, 0.45), f2: 2500, t2: 0.5, pick: 0.27, width: 0.00085 * Math.pow(196 / f, 0.4), noise: 0.06 };
    x = pluck(sec, sr, f, o, r); mixIn(x, pluck(sec, sr, f * 1.0009, { ...o, t60: o.t60 * 1.6, pick: 0.21 }, r), 0, 0.4);
    x = body(x, sr, 0.75, [[102, 9, 0.7], [208, 11, 0.75], [395, 8, 0.4], [1150, 1.4, 0.35]]);
    const th = ad(white(Math.round(0.03 * sr), r), sr, 0.001, 0.006); mixIn(x, filt(th, sr, 'bp', 1500, 0.9), 0, 0.12); modes(x, sr, 0, [[118, 0.1, 0.03]]); filt(x, sr, 'lp', 5200, 0.6);
  } else if (inst === 'mando') {
    const sec = 1.7, o = { t60: 1.5 * Math.pow(440 / f, 0.35), f2: 4200, t2: 0.34, pick: 0.13, width: 0.00026, noise: 0.12 };
    x = pluck(sec, sr, f * 0.9985, o, r); mixIn(x, pluck(sec, sr, f * 1.0016, { ...o, pick: 0.15 }, r), 0.0022 * sr, 0.9);
    x = body(x, sr, 0.55, [[235, 6, 0.5], [480, 6, 0.5], [950, 3, 0.5], [2100, 1.6, 0.6]]); filt(x, sr, 'hp', 150, 0.7); filt(x, sr, 'lp', 7000, 0.6);
    const pk = ad(white(Math.round(0.012 * sr), r), sr, 0.0004, 0.002); mixIn(x, filt(pk, sr, 'bp', 3400, 0.8), 0, 0.22);
  } else if (inst === 'bass') {
    const sec = 1.9, o = { t60: 2.3 * Math.pow(65 / f, 0.3), f2: 900, t2: 0.42, pick: 0.2, width: 0.0024, noise: 0.05 };
    x = pluck(sec, sr, f, o, r); filt(x, sr, 'ls', 120, 0.7, 2); x = body(x, sr, 0.8, [[108, 3, 0.4], [205, 4, 0.5], [720, 1.1, 0.75]]); scale(x, 0.9 / Math.max(...[1e-6, maxAbs(x)])); sat(x, 1.9);
    const th = ad(white(Math.round(0.05 * sr), r), sr, 0.002, 0.009); mixIn(x, filt(th, sr, 'bp', 850, 0.8), 0, 0.16); filt(x, sr, 'lp', 2600, 0.6);
  } else {
    const sec = 0.75, o = { t60: 0.55 * Math.pow(440 / f, 0.5), f2: 2600, t2: 0.11, pick: 0.16, width: 0.0005, noise: 0.08 };
    x = pluck(sec, sr, f, o, r); x = body(x, sr, 0.35, [[285, 7, 0.7], [470, 7, 0.6], [640, 6, 0.45], [1150, 2.4, 0.6], [2500, 2, 0.4]]); filt(x, sr, 'hp', 170, 0.7);
    const th = ad(white(Math.round(0.02 * sr), r), sr, 0.0008, 0.004); mixIn(x, filt(th, sr, 'bp', 1200, 1), 0, 0.16);
  }
  return { ch: [finish(x, sr, REF, 0.12, 0.08)], sr };
}
function maxAbs(x: Buf) { let p = 0; for (let i = 0; i < x.length; i++) p = Math.max(p, Math.abs(x[i])); return p; }

function struck(inst: Inst, m: number, sr: number): Rendered {
  const f = hz(m), r = rng(hash(inst + m)); let x: Buf;
  if (inst === 'piano') {
    x = mk(2.8, sr); const B = 0.00035 * Math.pow(f / 262, 1.2), T = 1.25 * Math.pow(262 / f, 0.55);
    for (const [c, g] of [[-0.6, 0.55], [0.7, 0.45]]) for (let h = 1; h <= 18; h++) {
      const fh = f * Math.pow(2, c / 1200) * h * Math.sqrt(1 + B * h * h); if (fh > 5200) break;
      const a = g * Math.pow(h, -0.55) * Math.exp(-fh / (780 + f * 0.9)) * (0.25 + Math.abs(Math.sin(Math.PI * h * 0.121))) * 2; const t = T / (1 + 0.28 * (h - 1));
      modes(x, sr, 0, [[fh, a * 0.72, t * 0.42], [fh, a * 0.28, t * 1.7]], 1, 0.0045);
    }
    const felt = ad(white(Math.round(0.09 * sr), r), sr, 0.003, 0.016), key = ad(white(Math.round(0.03 * sr), r), sr, 0.001, 0.005); const p = maxAbs(x);
    mixIn(x, filt(felt, sr, 'lp', 330, 0.8), 0, p * 0.55); mixIn(x, filt(key, sr, 'bp', 1050, 1.4), 0.004 * sr, p * 0.07);
  } else if (inst === 'kalimba') {
    x = mk(1.9, sr); const T = 0.52 * Math.pow(392 / f, 0.5);
    modes(x, sr, 0, [[f, 1, T], [f + 0.7, 0.25, T * 1.3], [f * 2.003, 0.2, T * 0.55], [f * 3.01, 0.07, T * 0.4], [f * 5.42, 0.2, 0.11], [f * 8.9, 0.08, 0.04]], 1, 0.0018);
    modes(x, sr, 0, [[176, 0.12, 0.035], [345, 0.08, 0.025]]); const th = ad(white(Math.round(0.02 * sr), r), sr, 0.0008, 0.0035); mixIn(x, filt(th, sr, 'bp', 1900, 0.8), 0, 0.3);
  } else if (inst === 'box') {
    x = mk(2.6, sr); const T = 0.95 * Math.pow(784 / f, 0.5);
    modes(x, sr, 0, [[f, 1, T], [f * 1.0014, 0.3, T * 1.2], [f * 2, 0.12, T * 0.5], [f * 3.01, 0.05, T * 0.3], [f * 6.27, 0.09, 0.09]], 1, 0.0009);
    const th = ad(white(Math.round(0.01 * sr), r), sr, 0.0003, 0.0018); mixIn(x, filt(th, sr, 'bp', 4800, 1), 0, 0.22); modes(x, sr, 0.002, [[2350, 0.03, 0.008]]);
  } else if (inst === 'glass') {
    x = mk(3, sr); const T = 0.9 * Math.pow(784 / f, 0.35);
    modes(x, sr, 0, [[f - 0.2, 0.75, T], [f + 0.25, 0.35, T * 1.15], [f * 2.0, 0.1, T * 0.6], [f * 2.33, 0.05, T * 0.35], [f * 4.26, 0.05, 0.16]], 1, 0.004);
  } else {
    // the tide bell: old, dented, so its pairs of partials beat slowly
    x = mk(6.5, sr); for (const [k, a, t] of [[0.5, 0.5, 3.2], [1, 0.75, 2.4], [1.256, 0.16, 1.5], [1.5, 0.28, 1.3], [2, 1, 1.5], [2.52, 0.24, 0.7], [3.01, 0.42, 0.75], [4.18, 0.3, 0.42], [5.43, 0.2, 0.26], [6.8, 0.12, 0.16]] as [number, number, number][])
      modes(x, sr, 0, [[f * k, a, t], [f * k * (1 + 0.0016 / Math.sqrt(k)), a * 0.55, t * 0.9]], 0.5, 0.0012);
    const th = ad(white(Math.round(0.03 * sr), r), sr, 0.0005, 0.006); mixIn(x, filt(th, sr, 'bp', 1700, 0.7), 0, 0.35);
  }
  return { ch: [finish(x, sr, REF, 0.12, inst === 'bell' ? 0.8 : 0.3)], sr };
}

function blown(inst: Inst, m: number, sr: number): Rendered {
  const f = hz(m), r = rng(hash(inst + m)); let x: Buf; let pre = 0.4, loop = 1.8; const L = (n: number, e: (h: number, f: number) => number) => harm(f, sr, n, e);
  if (inst === 'harmonium') {
    const env = (h: number, q: number) => Math.pow(h, -0.85) * (0.45 + 1.1 * res(q, 520, 0.9) + 0.35 * res(q, 1500, 0.6)) * Math.exp(-q / 2600);
    const t = table(L(26, env)), dk = table(L(26, (h, q) => env(h, q) * Math.exp(-q / 900))), t2 = table(L(26, env), 11), hi = table(harm(f * 2, sr, 12, env), 5); pre = 0.55; loop = 2.2;
    x = sustain(sr, f, [{ cents: -2.5, g: 0.55, t, dark: dk }, { cents: 3.5, g: 0.42, t: t2, dark: dk }, { cents: 1, g: 0.13, oct: 2, t: hi }], { attack: 0.09, pre, loop, bright: 0.45, breath: 0.03, breathF: 1500, breathQ: 0.5, chiff: 1.5, scoop: 7 }, r);
  } else if (inst === 'accordion') {
    const env = (h: number, q: number) => Math.pow(h, -0.6) * (0.4 + 0.9 * res(q, 900, 0.9) + 0.5 * res(q, 2300, 0.5)) * Math.exp(-q / 3000); const t = table(L(28, env)), t2 = table(L(28, env), 12), t3 = table(L(28, env), 13), dk = table(L(28, (h, q) => env(h, q) * Math.exp(-q / 1400)));
    x = sustain(sr, f, [{ cents: 0, g: 0.45, t, dark: dk }, { cents: 11, g: 0.33, t: t2, dark: dk }, { cents: -10, g: 0.3, t: t3, dark: dk }], { attack: 0.035, pre, loop, bright: 0.2, breath: 0.015, breathF: 2200, chiff: 2, scoop: 5 }, r);
  } else if (inst === 'concertina') {
    const env = (h: number, q: number) => Math.pow(h, -0.55) * (0.3 + res(q, 1250, 0.6) + 0.5 * res(q, 2800, 0.4)) * (h % 2 ? 1 : 0.7) * Math.exp(-q / 3300); const t = table(L(28, env));
    x = sustain(sr, f, [{ cents: 0, g: 0.8, t }, { cents: 2, g: 0.1, oct: 2, t: table(harm(f * 2, sr, 12, env), 3) }], { attack: 0.012, pre: 0.25, loop: 1.4, bright: 0.05, breath: 0.02, breathF: 2600, chiff: 3, scoop: 6 }, r); pre = 0.25; loop = 1.4;
  } else if (inst === 'clarinet') {
    const odd = [1, 0.035, 0.62, 0.06, 0.34, 0.09, 0.2, 0.12, 0.13, 0.08, 0.08, 0.05, 0.05]; const k = Math.min(1, 330 / f); const t = table(L(13, (h, q) => (odd[h - 1] ?? 0) * Math.pow(k, (h - 1) * 0.12) * Math.exp(-q / 3400))), dk = table(L(13, (h, q) => (odd[h - 1] ?? 0) * Math.exp(-q / 900)));
    x = sustain(sr, f, [{ cents: 0, g: 0.9, t, dark: dk }], { attack: 0.05, pre, loop, bright: 0.18, vibRate: 5, vibCents: 7, vibAm: 0.06, breath: 0.03, breathF: 1900, breathQ: 0.6, chiff: 1.2, scoop: 14 }, r);
  } else if (inst === 'whistle') {
    const t = table(L(5, (h) => [1, 0.2, 0.07, 0.03, 0.01][h - 1]));
    x = sustain(sr, f, [{ cents: 0, g: 0.9, t }], { attack: 0.03, pre, loop, bright: 0.05, vibRate: 5.4, vibCents: 11, vibAm: 0.07, breath: 0.075, breathF: Math.min(f * 2.1, 5000), breathQ: 1.2, chiff: 3.5, scoop: 26 }, r);
  } else if (inst === 'saw') {
    const t = table(L(6, (h) => [1, 0.13, 0.05, 0.03, 0.012, 0.006][h - 1]));
    x = sustain(sr, f, [{ cents: 0, g: 0.9, t }], { attack: 0.2, pre: 0.6, loop: 2.0, bright: 0.1, vibRate: 5.2, vibCents: 26, vibAm: 0.12, breath: 0.012, breathF: 2600, chiff: 0.5, scoop: 30 }, r); pre = 0.6; loop = 2.0;
  } else {
    const t = table(L(4, (h) => [1, 0.08, 0.05, 0.01][h - 1]));
    x = sustain(sr, f, [{ cents: 0, g: 0.8, t }], { attack: 0.07, pre, loop, bright: 0.05, vibRate: 4, vibCents: 4, vibAm: 0.05, breath: 0.34, breathF: f, breathQ: 5, chiff: 2.4, scoop: 18 }, r); const hiss = tap(x, sr, 'hp', 1500, 0.7); mixIn(x, hiss, 0, 0.4);
  }
  // level only: anything that is not periodic would open the seam
  const mid = x.subarray(Math.round(pre * sr)); let s = 0; for (let i = 0; i < mid.length; i++) s += mid[i]; s /= mid.length; for (let i = 0; i < x.length; i++) x[i] -= s; const k = kl(mid, sr); scale(x, db(REF - k)); for (let i = 0; i < 24; i++) x[i] *= i / 24;
  return { ch: [x], sr, loop: [pre, pre + loop] };
}

function kit(inst: Inst, v: number, sr: number): Rendered {
  const r = rng(hash(inst + v) + 5); let x = mk(0.5, sr); let ref = REF, win = 0.06;
  const burst = (sec: number, a: number, tau: number, type: 'bp' | 'lp' | 'hp', f: number, q: number) => filt(ad(white(Math.round(sec * sr), r), sr, a, tau), sr, type, f, q);
  if (inst === 'drum') { // big frame drum, played with the side of the thumb
    x = mk(0.8, sr); const f = [74, 82, 92][v]; mixIn(x, tone(0.7, sr, (u) => f * (1 + 0.5 * Math.exp(-u * 30)), (u) => Math.exp(-u * 5.2), [1, 0.18, 0.05]), 0, 1); modes(x, sr, 0, [[f * 1.59, 0.4, 0.09], [f * 2.14, 0.3, 0.07], [f * 2.9, 0.22, 0.045], [f * 4.1, 0.14, 0.03]]); mixIn(x, burst(0.06, 0.0012, 0.012, 'bp', 620, 0.7), 0, 0.5); sat(scale(x, 0.7), 1.5);
  } else if (inst === 'heart') { // felt and chest, with enough middle to be heard on a phone
    x = mk(0.6, sr); const f = v ? 66 : 56; mixIn(x, tone(0.5, sr, (u) => f * (1 + 0.7 * Math.exp(-u * 26)), (u) => Math.exp(-u * (v ? 9 : 7)), [1, 0.5, 0.22, 0.1]), 0, 1); mixIn(x, burst(0.08, 0.004, 0.018, 'lp', 260, 0.8), 0, 0.8); sat(scale(x, 0.7), 2.2); filt(x, sr, 'lp', 700, 0.6); shape(x, (u) => (u < 0.01 ? u / 0.01 : 1));
  } else if (inst === 'stone') {
    const f = [1480, 1810, 2140, 2620][v]; modes(x, sr, 0, [[f, 1, 0.014], [f * 1.63, 0.6, 0.009], [f * 2.41, 0.4, 0.006], [f * 0.52, 0.35, 0.012]], 1, 0.0002); modes(x, sr, 0.004 + v * 0.001, [[f * 1.21, 0.5, 0.012], [f * 1.9, 0.3, 0.007]], 1, 0.0002);
  } else if (inst === 'wood') {
    const f = [830, 1080, 640][v]; modes(x, sr, 0, [[f, 1, 0.035], [f * 1.51, 0.35, 0.02], [f * 2.76, 0.3, 0.01], [f * 4.3, 0.12, 0.005]], 1, 0.0004); mixIn(x, burst(0.02, 0.0004, 0.003, 'bp', 2200, 0.8), 0, 0.3);
  } else if (inst === 'swish') { // wire brush drawn round a drum head
    const sec = [0.42, 0.3, 0.36, 0.5][v]; x = filt(white(Math.round(sec * sr), r), sr, 'bp', (u) => 2600 + 2600 * Math.sin(Math.PI * Math.pow(u, 0.7)), 0.55); shape(x, (u) => Math.pow(Math.sin(Math.PI * Math.pow(u, [0.55, 0.45, 0.8, 0.6][v])), 1.6)); mixIn(x, grit(sec, sr, r, 500, 2500, 8000, 0.0012), 0, 0.12); ref = REF; win = 0.12;
  } else if (inst === 'snare') {
    x = mk(0.3, sr); mixIn(x, burst(0.28, 0.003, [0.05, 0.075, 0.035][v], 'bp', 3300, 0.45), 0, 1); mixIn(x, burst(0.1, 0.001, 0.012, 'bp', 1100, 0.8), 0, 0.6); modes(x, sr, 0, [[196, 0.18, 0.04], [330, 0.1, 0.03]]);
  } else { // three small pairs of hands, two takes each: Dot flat and loud, Tuck exact, Fen soft and late
    x = mk(0.35, sr); const k = v % 3, f = [1250, 1650, 1050][k]; for (let i = 0; i < 3; i++) mixIn(x, burst(0.05, 0.0004, 0.0035, 'bp', f * (1 + 0.1 * r()), 1.3), (0.0035 * i + r() * 0.0025) * sr, 0.6); mixIn(x, burst(0.25, 0.0006, [0.028, 0.02, 0.034][k], 'bp', f, 1), 0.011 * sr, 1); mixIn(x, burst(0.1, 0.0006, 0.01, 'bp', f * 2.6, 0.9), 0.011 * sr, 0.35);
  }
  return { ch: [finish(x, sr, ref, win, 0.03)], sr };
}

export function renderInst(inst: Inst, m: number, sr: number): Rendered {
  if (KIT[inst]) return kit(inst, m, sr);
  // no more sample rate than the sound has treble: it saves memory and time
  const r = Math.min(sr, inst === 'bass' ? 16000 : inst === 'mando' || inst === 'pizz' || inst === 'box' || inst === 'glass' || inst === 'kalimba' || inst === 'whistle' || inst === 'concertina' ? 32000 : 24000);
  switch (inst) { case 'nylon': case 'mando': case 'bass': case 'pizz': return strings(inst, m, r); case 'piano': case 'kalimba': case 'box': case 'glass': case 'bell': return struck(inst, m, r); default: return blown(inst, m, r); }
}

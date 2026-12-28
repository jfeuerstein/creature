// Small signal toolkit. Pure functions on Float32Array: no Web Audio here, so it runs in a worker, on the main thread and in tests.
export type Buf = Float32Array;
export type Rand = () => number;
export type Curve = number | ((u: number) => number);
const TAU = Math.PI * 2;

export function rng(seed: number): Rand {
  let a = (seed >>> 0) || 1;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function hash(s: string): number { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; }
export const db = (d: number) => Math.pow(10, d / 20);
export const hz = (m: number) => 440 * Math.pow(2, (m - 69) / 12);
export const clamp = (x: number, a: number, b: number) => (x < a ? a : x > b ? b : x);
export const mk = (sec: number, sr: number): Buf => new Float32Array(Math.max(1, Math.round(sec * sr)));
export function white(n: number, r: Rand): Buf { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = r() * 2 - 1; return x; }
export function mixIn(dst: Buf, src: Buf, at: number, g = 1): Buf { const o = Math.round(at); const n = Math.min(src.length, dst.length - o); for (let i = Math.max(0, -o); i < n; i++) dst[o + i] += src[i] * g; return dst; }
export function scale(x: Buf, g: number): Buf { for (let i = 0; i < x.length; i++) x[i] *= g; return x; }
/** Multiply by an envelope given over 0..1 of the buffer. */
export function shape(x: Buf, f: (u: number) => number): Buf { const n = x.length; let g = f(0); for (let i = 0; i < n; i += 32) { const g1 = f(Math.min(1, (i + 32) / n)); for (let k = 0; k < 32 && i + k < n; k++) x[i + k] *= g + ((g1 - g) * k) / 32; g = g1; } return x; }
/** attack / decay envelope in seconds: smooth rise, exponential fall. */
export function ad(x: Buf, sr: number, a: number, tau: number, hold = 0): Buf { const na = Math.max(1, a * sr), nh = hold * sr; for (let i = 0; i < x.length; i++) x[i] *= i < na ? 0.5 - 0.5 * Math.cos((Math.PI * i) / na) : i < na + nh ? 1 : Math.exp(-(i - na - nh) / (tau * sr)); return x; }

export type FType = 'lp' | 'hp' | 'bp' | 'pk' | 'ls' | 'hs';
/** Biquad in place. The frequency may follow a curve over the buffer. Returns the same buffer. */
export function filt(x: Buf, sr: number, type: FType, f: Curve, q = 0.707, gain = 0): Buf {
  let b0 = 0, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0; const n = x.length, moving = typeof f === 'function';
  const set = (fr: number) => {
    const w = TAU * clamp(fr, 8, sr * 0.46) / sr, c = Math.cos(w), s = Math.sin(w), al = s / (2 * q), A = Math.pow(10, gain / 40); let a0 = 1 + al;
    if (type === 'lp') { b0 = b2 = (1 - c) / 2; b1 = 1 - c; a1 = -2 * c; a2 = 1 - al; }
    else if (type === 'hp') { b0 = b2 = (1 + c) / 2; b1 = -(1 + c); a1 = -2 * c; a2 = 1 - al; }
    else if (type === 'bp') { b0 = al; b1 = 0; b2 = -al; a1 = -2 * c; a2 = 1 - al; }
    else if (type === 'pk') { b0 = 1 + al * A; b1 = -2 * c; b2 = 1 - al * A; a0 = 1 + al / A; a1 = -2 * c; a2 = 1 - al / A; }
    else { const sg = type === 'ls' ? 1 : -1, r = 2 * Math.sqrt(A) * al; b0 = A * (A + 1 - sg * (A - 1) * c + r); b1 = 2 * sg * A * (A - 1 - sg * (A + 1) * c); b2 = A * (A + 1 - sg * (A - 1) * c - r); a0 = A + 1 + sg * (A - 1) * c + r; a1 = -2 * sg * (A - 1 + sg * (A + 1) * c); a2 = A + 1 + sg * (A - 1) * c - r; }
    b0 /= a0; b1 /= a0; b2 /= a0; a1 /= a0; a2 /= a0;
  };
  if (!moving) set(f as number);
  for (let i = 0; i < n; i++) {
    if (moving && (i & 31) === 0) set((f as (u: number) => number)(i / n));
    const v = x[i], y = b0 * v + z1; z1 = b1 * v - a1 * y + z2; z2 = b2 * v - a2 * y; x[i] = y;
  }
  return x;
}
/** Filtered copy, for parallel resonators. */
export const tap = (x: Buf, sr: number, type: FType, f: Curve, q?: number, gain?: number) => filt(x.slice(), sr, type, f, q, gain);
export function body(x: Buf, sr: number, dry: number, res: [number, number, number][]): Buf { const out = scale(x.slice(), dry); for (const [f, q, g] of res) mixIn(out, tap(x, sr, 'bp', f, q), 0, g); return out; }
export function sat(x: Buf, k: number): Buf { const n = Math.tanh(k); for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * k) / n; return x; }

/** Sum of decaying partials [hz, amp, decay time constant], struck at `at` seconds. */
export function modes(x: Buf, sr: number, at: number, list: [number, number, number][], g = 1, attack = 0.0008): Buf {
  const o = Math.round(at * sr), na = Math.max(1, attack * sr);
  for (const [f, a, tau] of list) {
    if (f > sr * 0.45) continue;
    const w = TAU * f / sr, k = Math.exp(-1 / (tau * sr)), c = Math.cos(w) * k, s = Math.sin(w) * k; let re = 1, im = 0; const n = Math.min(x.length - o, Math.ceil(tau * sr * 8));
    for (let i = 0; i < n; i++) { const r2 = re * c - im * s; im = re * s + im * c; re = r2; const e = i < na ? i / na : 1; if (o + i >= 0) x[o + i] += im * a * g * e; }
  }
  return x;
}
/** Oscillator with free pitch and level curves over 0..1. wave: list of harmonic amplitudes. */
export function tone(sec: number, sr: number, f: Curve, amp: Curve, wave: number[] = [1], phase = 0): Buf {
  const x = mk(sec, sr), n = x.length; let p = phase;
  for (let i = 0; i < n; i++) { const u = i / n, fr = typeof f === 'function' ? f(u) : f, am = typeof amp === 'function' ? amp(u) : amp; p += TAU * fr / sr; let y = 0; for (let h = 0; h < wave.length; h++) if (fr * (h + 1) < sr * 0.45) y += wave[h] * Math.sin(p * (h + 1)); x[i] = y * am; }
  return x;
}
/** An air bubble in water: a sine that rises as it nears the surface. */
export function bubble(x: Buf, sr: number, at: number, f: number, g: number, rise = 0.6, tau = 0.03): Buf {
  const o = Math.round(at * sr), n = Math.min(x.length - o, Math.ceil(tau * 7 * sr)); let p = 0; const na = 0.0015 * sr;
  for (let i = 0; i < n; i++) { const t = i / sr; p += TAU * f * (1 + rise * (t / (tau * 3))) / sr; if (o + i >= 0) x[o + i] += Math.sin(p) * g * Math.exp(-t / tau) * (i < na ? i / na : 1); }
  return x;
}
/** Many tiny impacts through random small resonances: sand, gravel, crumbs. density(u) = grains per second. */
export function grit(sec: number, sr: number, r: Rand, density: Curve, lo: number, hi: number, tau = 0.0025, amp: Curve = 1): Buf {
  const x = mk(sec, sr), n = x.length; const step = Math.round(sr / 1000);
  for (let i = 0; i < n; i += step) {
    const u = i / n, d = typeof density === 'function' ? density(u) : density; if (r() > d / 1000) continue;
    const f = lo * Math.pow(hi / lo, r()), a = (typeof amp === 'function' ? amp(u) : amp) * (0.15 + 0.85 * Math.pow(r(), 3)), at = (i + r() * step) / sr;
    modes(x, sr, at, [[f, a, tau * (0.6 + r())], [f * (1.6 + r()), a * 0.4, tau * 0.5]], 1, 0.0002);
  }
  return x;
}
/** Wet stick and slip: noise pulsed by irregular little releases, seen through a moving mouth-like resonance. */
export function squelch(sec: number, sr: number, r: Rand, f: Curve, rate: Curve, wet = 0.6, q = 2.4): Buf {
  const n = Math.round(sec * sr), x = new Float32Array(n); let next = 0, e = 0;
  for (let i = 0; i < n; i++) {
    if (i >= next) { const u = i / n, rt = typeof rate === 'function' ? rate(u) : rate; next = i + (sr / rt) * (0.35 + 1.3 * r()); e = 0.4 + 0.6 * r(); }
    e *= 1 - 90 / sr; x[i] = (r() * 2 - 1) * (e * wet + (1 - wet) * 0.5);
  }
  const a = tap(x, sr, 'bp', f, q), b = tap(x, sr, 'bp', typeof f === 'function' ? (u) => (f as (u: number) => number)(u) * 2.7 : f * 2.7, q * 1.3);
  return mixIn(scale(a, 1.6), b, 0, 0.8);
}

/** Plucked string: a pulse and a little noise sent round a tuned, damped delay line (Karplus and Strong, extended). */
export function pluck(sec: number, sr: number, f: number, o: { t60: number; f2: number; t2: number; pick: number; width: number; noise: number }, r: Rand): Buf {
  const n = Math.round(sec * sr), y = new Float32Array(n), P = sr / f, w0 = TAU * f / sr, w2 = TAU * Math.min(o.f2, sr * 0.4) / sr;
  const mag = (a: number, w: number) => (1 - a) / Math.sqrt(1 - 2 * a * Math.cos(w) + a * a);
  const want = Math.pow(10, (-3 / f) * (1 / o.t2 - 1 / o.t60)); let lo = 0, hi = 0.98; for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (mag(m, w2) / mag(m, w0) > want) lo = m; else hi = m; }
  const a = (lo + hi) / 2, g = Math.min(0.99999, Math.pow(10, -3 / (f * o.t60)) / mag(a, w0)), dly = Math.atan2(a * Math.sin(w0), 1 - a * Math.cos(w0)) / w0;
  let N = Math.floor(P - dly - 0.15), d = P - dly - N; if (d > 1.15) { N++; d--; } const C = (1 - d) / (1 + d);
  const nw = Math.max(2, Math.round(o.width * sr)), pk = Math.max(1, Math.round(o.pick * P)), ex = new Float32Array(nw + pk + Math.round(P) + 4);
  for (let i = 0; i < nw; i++) { const v = 0.5 - 0.5 * Math.cos((TAU * (i + 0.5)) / nw); ex[i] += v; ex[i + pk] -= v; }
  const nn = Math.round(P); let lpn = 0; for (let i = 0; i < nn; i++) { lpn += ((r() * 2 - 1) - lpn) * 0.45; ex[i] += lpn * o.noise; }
  let lp = 0, ax = 0, ay = 0;
  for (let i = 0; i < n; i++) {
    const back = i >= N ? y[i - N] : 0; lp = (1 - a) * back + a * lp; const v = lp * g; const ap = C * v + ax - C * ay; ax = v; ay = ap;
    y[i] = (i < ex.length ? ex[i] : 0) + ap;
  }
  return y;
}

/** One cycle from harmonic amplitudes, phases scattered so the peak stays low. */
export function table(amps: number[], seed = 7): Buf {
  const N = 2048, t = new Float32Array(N + 1), r = rng(seed);
  amps.forEach((a, h) => { if (!a) return; const ph = r() * TAU, k = TAU * (h + 1) / N; for (let i = 0; i < N; i++) t[i] += a * Math.sin(k * i + ph); });
  let p = 0; for (let i = 0; i < N; i++) p = Math.max(p, Math.abs(t[i])); for (let i = 0; i < N; i++) t[i] /= p || 1; t[N] = t[0]; return t;
}
/** Harmonics under a spectral envelope, limited to the band. */
export function harm(f: number, sr: number, max: number, env: (h: number, f: number) => number): number[] { const o: number[] = []; for (let h = 1; h <= max && h * f < sr * 0.42; h++) o.push(env(h, h * f)); return o; }
export interface Reed { cents: number; g: number; oct?: number; t: Buf; dark?: Buf }
/**
 * A sustained note that loops without a seam: every rate is snapped to a whole number of turns in the loop.
 * Returns attack + loop. The dark table is heard first and gives way to the full one.
 */
export function sustain(sr: number, f: number, reeds: Reed[], o: { attack: number; pre: number; loop: number; bright: number; vibRate?: number; vibCents?: number; vibAm?: number; breath?: number; breathF?: number; breathQ?: number; chiff?: number; scoop?: number }, r: Rand): Buf {
  const nl = Math.round(o.loop * sr), np = Math.round(o.pre * sr), n = np + nl + 4, x = new Float32Array(n), L = nl / sr, snap = (v: number) => Math.max(1, Math.round(v * L)) / L;
  const vr = o.vibRate ? snap(o.vibRate) : 0;
  for (const rd of reeds) {
    const fr = snap(f * (rd.oct ?? 1) * Math.pow(2, rd.cents / 1200)), beta = vr ? ((o.vibCents ?? 0) * 0.0005777 * fr) / vr : 0, p0 = r();
    for (let i = 0; i < n; i++) {
      const t = (i - np) / sr, k = i / (o.attack * sr), sc = o.scoop && i < np ? o.scoop * 0.0005777 * fr * 0.05 * Math.exp(-(i / sr) / 0.05) : 0;
      let p = p0 + fr * t + sc + (vr ? beta * Math.sin(TAU * vr * t) * (i < np ? i / np : 1) / TAU * 1 : 0); p = (p - Math.floor(p)) * 2048; const j = p | 0, q = p - j;
      let v = rd.t[j] + (rd.t[j + 1] - rd.t[j]) * q;
      if (rd.dark && i < np) { const m = Math.min(1, i / (o.bright * sr)); if (m < 1) { const dv = rd.dark[j] + (rd.dark[j + 1] - rd.dark[j]) * q; v = dv + (v - dv) * m; } }
      x[i] += v * rd.g * (k < 1 ? 0.5 - 0.5 * Math.cos(Math.PI * k) : 1) * (vr && o.vibAm ? 1 + o.vibAm * Math.sin(TAU * vr * t + 0.6) * (i < np ? i / np : 1) : 1);
    }
  }
  if (o.breath) {
    const w = white(nl, r), two = new Float32Array(nl * 2); two.set(w); two.set(w, nl); filt(two, sr, 'bp', o.breathF ?? 2000, o.breathQ ?? 0.8);
    for (let i = 0; i < n; i++) { const k = i / (o.attack * 0.5 * sr); x[i] += two[nl + ((((i - np) % nl) + nl) % nl)] * o.breath * (k < 1 ? k : 1 + (o.chiff ?? 0) * Math.exp(-(i / sr - o.attack * 0.5) / 0.03) * (i < np ? 1 - i / np : 0)); }
  }
  return x;
}

/** K weighting (ITU-R BS.1770 shape), then the loudest window in dB. `win` seconds. */
export function kWeight(x: Buf, sr: number): Buf { const y = x.slice(); filt(y, sr, 'hs', 1500, 0.707, 4); return filt(y, sr, 'hp', 38, 0.5); }
export function loud(x: Buf, sr: number, win = 0.1): number {
  const pad = new Float32Array(Math.max(x.length, Math.round(win * sr)) + 8); pad.set(x); const y = kWeight(pad, sr), w = Math.round(win * sr); let s = 0, best = 0;
  for (let i = 0; i < y.length; i++) { s += y[i] * y[i]; if (i >= w) s -= y[i - w] * y[i - w]; if (s > best) best = s; }
  return 10 * Math.log10(best / w + 1e-12) - 0.69;
}
export function peak(x: Buf): number { let p = 0; for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > p) p = a; } return p; }
/** Remove offset, soften both ends, set loudness. Peak is held under `top`. */
export function finish(x: Buf, sr: number, target: number, win = 0.1, tail = 0.02, top = 0.95): Buf {
  filt(x, sr, 'hp', 24, 0.6); const nt = Math.min(x.length, Math.round(tail * sr)); for (let i = 0; i < nt; i++) x[x.length - 1 - i] *= i / nt; const na = Math.min(16, x.length); for (let i = 0; i < na; i++) x[i] *= i / na;
  scale(x, db(target - loud(x, sr, win))); const p = peak(x); if (p > top) scale(x, top / p); return x;
}

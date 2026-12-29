export class Rng {
  private s: number;
  constructor(seed: number) { this.s = (seed ^ 0x9e3779b9) >>> 0; for (let i = 0; i < 4; i++) this.next(); }
  next() { let t = (this.s = (this.s + 0x6d2b79f5) >>> 0); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  range(a: number, b: number) { return a + (b - a) * this.next(); }
  int(a: number, b: number) { return a + Math.floor(this.next() * (b - a + 1)); }
  chance(p: number) { return this.next() < p; }
  pick<T>(a: readonly T[]): T { return a[Math.floor(this.next() * a.length)]; }
  weighted<T>(a: readonly T[], w: (x: T) => number): T | undefined { let s = 0; const ws = a.map((x) => { const v = Math.max(0, w(x)); s += v; return v; }); if (s <= 0) return undefined; let r = this.next() * s; for (let i = 0; i < a.length; i++) { r -= ws[i]; if (r <= 0) return a[i]; } return a[a.length - 1]; }
  shuffle<T>(a: readonly T[]): T[] { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(this.next() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }
  gauss() { return Math.sqrt(-2 * Math.log(1 - this.next())) * Math.cos(6.283185 * this.next()); }
}
/** the nth line out of a list, so that every one of them is said before any is said again */
export function deal<T>(l: readonly T[], n: number, ...salt: (number | string)[]): T { const k = l.length, d = new Rng(hash(...salt, Math.floor(n / k))).shuffle(l); if (k > 3 && n >= k) { const was = new Rng(hash(...salt, Math.floor(n / k) - 1)).shuffle(l); if (d[0] === was[k - 1]) [d[0], d[k >> 1]] = [d[k >> 1], d[0]]; } return d[n % k]; }
export function hash(...a: (number | string)[]) { let h = 2166136261; for (const c of a.join('|')) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }

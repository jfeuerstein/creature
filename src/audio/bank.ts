// Every rendered sound, kept as AudioBuffers. A worker renders ahead of need; anything asked for early is made on the spot.
import type { Rendered } from './instruments';
import { renderKey } from './render';
export interface Snd { buf: AudioBuffer; loop?: [number, number]; used: number; bytes: number }
const LIMIT = 40e6; // bytes of finished sound to keep
export class Bank {
  private have = new Map<string, Snd>(); private asked = new Set<string>(); private queue: string[] = []; private worker: Worker | null = null; private pinned = new Set<string>(); bytes = 0; late = 0; made = 0;
  constructor(private ctx: BaseAudioContext, private offline: boolean) {
    if (offline || typeof Worker === 'undefined') return;
    try {
      this.worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
      this.worker.onmessage = (e: MessageEvent<{ key: string; r?: Rendered }>) => { this.asked.delete(e.data.key); if (e.data.r && !this.have.has(e.data.key)) this.put(e.data.key, e.data.r); };
      this.worker.onerror = () => { this.worker = null; this.queue.push(...this.asked); this.asked.clear(); };
    } catch { this.worker = null; }
  }
  private put(key: string, r: Rendered): Snd {
    const buf = this.ctx.createBuffer(r.ch.length, r.ch[0].length, r.sr); r.ch.forEach((c, i) => buf.getChannelData(i).set(c)); const s: Snd = { buf, loop: r.loop, used: this.ctx.currentTime, bytes: r.ch.length * r.ch[0].length * 4 };
    this.have.set(key, s); this.bytes += s.bytes; this.made++; if (this.bytes > LIMIT) this.trim(); return s;
  }
  private trim() { const now = this.ctx.currentTime; for (const [k, s] of [...this.have].filter(([k, s]) => k[0] === 'i' && !this.pinned.has(k) && now - s.used > 45).sort((a, b) => a[1].used - b[1].used)) { if (this.bytes < LIMIT * 0.8) break; this.have.delete(k); this.bytes -= s.bytes; } }
  /** Keep these for good: rewards must never be late. */
  pin(keys: Iterable<string>): void { this.pinned = new Set(keys); this.want(this.pinned); }
  /** Ask for sounds that will be needed soon. */
  want(keys: Iterable<string>): void { for (const k of keys) { if (this.have.has(k) || this.asked.has(k)) continue; if (this.worker) { this.asked.add(k); this.worker.postMessage({ key: k, sr: this.ctx.sampleRate }); } else if (!this.queue.includes(k)) this.queue.push(k); } }
  has(k: string): boolean { return this.have.has(k); }
  /** `must`: make it now if it is not here yet. */
  get(k: string, must = true): Snd | null { let s = this.have.get(k); if (!s) { if (!must && !this.offline) return null; this.late++; s = this.put(k, renderKey(k, this.ctx.sampleRate)); } s.used = this.ctx.currentTime; return s; }
  /** Without a worker: a few milliseconds of rendering per tick. */
  pump(ms = 5): void { if (this.worker || !this.queue.length) return; const t = performance.now(); while (this.queue.length && performance.now() - t < ms) { const k = this.queue.shift()!; if (!this.have.has(k)) this.put(k, renderKey(k, this.ctx.sampleRate)); } }
  close(): void { this.worker?.terminate(); this.worker = null; }
}

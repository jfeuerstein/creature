// Stained glass, made on the spot: an animal from the log, cut into colored pieces and leaded in. And the light that comes through it at night.
import * as T from 'three'; import { Rng, hash } from '../sim/rng'; import { OVER } from './clay';
/** name, the glass itself, and the paler piece an animal is cut from */
export const GLASS: { n: string; c: string; a: string }[] = [
  { n: 'Sea green', c: '#1F8F86', a: '#F3E2B4' }, { n: 'Amber', c: '#D98F22', a: '#FFF1C9' }, { n: 'Cobalt', c: '#25529E', a: '#F6D9A0' }, { n: 'Rose', c: '#C9586A', a: '#FFE6CF' }, { n: 'Kelp', c: '#6E8F33', a: '#FFF0BE' }, { n: 'Violet', c: '#6C4C97', a: '#F7DDBB' }, { n: 'Ember', c: '#B93F22', a: '#FFD98F' }, { n: 'Milk', c: '#DCCFAE', a: '#FFFBEC' },
];
const S = 256; const made = new Map<string, Promise<HTMLCanvasElement>>();
const cv = (s = S) => { const c = document.createElement('canvas'); c.width = c.height = s; return c; };
/** a pane as it looks with the day behind it */
export function paneArt(id: string, col: number, pic: string, i = 0): Promise<HTMLCanvasElement> {
  const key = `${id}:${col}:${i}`; let p = made.get(key); if (p) return p; p = (async () => {
    const im = new Image(); im.src = pic; try { await im.decode(); } catch { /* a pane with nobody in it */ } const G = GLASS[col] ?? GLASS[0], r = new Rng(hash(id, col, i)), c = cv(), x = c.getContext('2d')!; const base = new T.Color(G.c), hsl = { h: 0, s: 0, l: 0 }; base.getHSL(hsl);
    // pieces of sheet glass round the middle, no two from the same sheet
    const n = r.int(5, 7), a0 = r.range(0, 6.28), cx = S / 2 + r.range(-14, 14), cy = S / 2 + r.range(-10, 14), an = Array.from({ length: n }, (_, k) => a0 + (k + r.range(-.22, .22)) / n * Math.PI * 2);
    for (let k = 0; k < n; k++) { const a = an[k], b = an[(k + 1) % n] + (k === n - 1 ? Math.PI * 2 : 0); x.beginPath(); x.moveTo(cx, cy); x.arc(cx, cy, S, a, b); x.closePath(); const t = new T.Color().setHSL(hsl.h + r.range(-.025, .025), Math.min(1, hsl.s * r.range(.85, 1.15)), Math.min(.9, hsl.l * r.range(.78, 1.28))); x.fillStyle = '#' + t.getHexString(); x.fill(); }
    for (let k = 0; k < 46; k++) { x.globalAlpha = r.range(.04, .12); x.strokeStyle = r.chance(.6) ? '#fff' : '#10201f'; x.lineWidth = r.range(1, 7); x.beginPath(); const yy = r.range(0, S), q = r.range(-26, 26); x.moveTo(-10, yy); x.bezierCurveTo(S * .3, yy + q, S * .7, yy - q, S + 10, yy + r.range(-14, 14)); x.stroke(); } x.globalAlpha = 1; for (let k = 0; k < 9; k++) { x.globalAlpha = .35; x.fillStyle = '#fff'; x.beginPath(); x.ellipse(r.range(8, S - 8), r.range(8, S - 8), r.range(1, 2.6), r.range(1.4, 3.6), 0, 0, 7); x.fill(); } x.globalAlpha = 1;
    x.strokeStyle = '#1d1815'; x.lineWidth = 6; x.lineCap = 'round'; for (const a of an) { x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(a) * S, cy + Math.sin(a) * S); x.stroke(); }
    if (im.width) { // the animal: its own shape, in five tones, with a line of lead round it
      const b = cv(), y = b.getContext('2d', { willReadFrequently: true })!; y.drawImage(im, 0, 0, S, S); const d = y.getImageData(0, 0, S, S), q = d.data; let x0 = S, x1 = 0, y0 = S, y1 = 0; for (let k = 0; k < S * S; k++) if (q[k * 4 + 3] > 90) { const u = k % S, v = (k / S) | 0; x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); }
      const A = new T.Color(G.a), L = new T.Color(), P = new T.Color(); for (let k = 0; k < S * S; k++) { const o = k * 4; if (q[o + 3] < 1) continue; P.setRGB(q[o] / 255, q[o + 1] / 255, q[o + 2] / 255); const l = P.r * .3 + P.g * .55 + P.b * .15, st = Math.min(1, Math.round(Math.pow(l, .75) * 5) / 5 * 1.08); L.copy(A).multiplyScalar(.18 + .86 * st); const m = Math.max(P.r, P.g, P.b, .02); P.multiplyScalar((.25 + .8 * st) / m); L.lerp(P, .42); q[o] = Math.min(255, L.r * 255); q[o + 1] = Math.min(255, L.g * 255); q[o + 2] = Math.min(255, L.b * 255); q[o + 3] = q[o + 3] > 110 ? 255 : 0; }
      y.putImageData(d, 0, 0); const w = Math.max(x1 - x0, 8), hh = Math.max(y1 - y0, 8), k = S * .76 / Math.max(w, hh), dw = w * k, dh = hh * k, dx = (S - dw) / 2, dy = (S - dh) / 2; const m = cv(), z = m.getContext('2d')!; z.drawImage(b, x0, y0, w, hh, dx, dy, dw, dh); z.globalCompositeOperation = 'source-in'; z.fillStyle = '#1d1815'; z.fillRect(0, 0, S, S); for (let t = 0; t < 20; t++) { const a = t / 20 * 6.283; x.drawImage(m, Math.cos(a) * 6.5, Math.sin(a) * 6.5); } x.drawImage(b, x0, y0, w, hh, dx, dy, dw, dh);
    }
    const v = x.createRadialGradient(S * .5, S * .46, S * .2, S * .5, S * .5, S * .75); v.addColorStop(0, 'rgba(255,250,230,.16)'); v.addColorStop(.6, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(10,8,6,.42)'); x.fillStyle = v; x.fillRect(0, 0, S, S); return c;
  })(); made.set(key, p); return p;
}
export async function paneTexture(id: string, col: number, pic: string, i = 0) { const t = new T.CanvasTexture(await paneArt(id, col, pic, i)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }
/** the same pane as light: round at the edges, the way a lamp throws it */
async function thrown(id: string, col: number, pic: string, i: number) { const a = await paneArt(id, col, pic, i), c = cv(), x = c.getContext('2d')!; x.filter = 'blur(1.2px) saturate(1.5) contrast(1.15)'; x.drawImage(a, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'destination-in'; const g = x.createRadialGradient(S / 2, S / 2, S * .3, S / 2, S / 2, S * .5); g.addColorStop(0, '#000'); g.addColorStop(.8, 'rgba(0,0,0,.95)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, S, S); const o = cv(), y = o.getContext('2d')!; y.fillStyle = '#000'; y.fillRect(0, 0, S, S); y.drawImage(c, 0, 0); const t = new T.CanvasTexture(o); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; return t; }

/** After dark the lamp turns behind the window, and one after another the panes go over the hill, the roofs and the water. */
export class Overhead {
  private i = -1; private t = 0; private busy = false; private tex: T.Texture | null = null; readonly LEG = 21; now: number | null = null; k = 0; at = new T.Vector2(); fast = 1; bright = 1.35;
  constructor(private order: number[], private pane: (i: number) => { id: string; col: number; pic: string }, private from: [number, number]) {}
  get len() { return this.order.length; } reset(o: number[]) { this.order = o; this.i = -1; this.t = 0; }
  private async load(i: number) { this.busy = true; const p = this.pane(i), t = await thrown(p.id, p.col, p.pic, i); this.tex?.dispose(); this.tex = t; OVER.tex.value = t; this.now = i; this.busy = false; this.t = 0; }
  /** one of them held in one place while people are talking about it, or somebody else altogether, waving */
  private pin: { x: number; z: number; t: number; wave: boolean } | null = null;
  async hold(p: { id: string; col: number; pic: string; wave?: boolean } | null, x = 0, z = 0) { if (!p) { this.pin = null; this.now = null; this.t = 1e3; return; } this.busy = true; const t = await thrown(p.id, p.col, p.pic, 0); this.tex?.dispose(); this.tex = t; OVER.tex.value = t; this.pin = { x, z, t: 0, wave: !!p.wave }; this.now = -1; this.busy = false; }
  update(dt: number, dark: number) {
    if (this.pin) { const p = this.pin; p.t += dt; const tw = Math.floor(p.t * 12) / 12, x = p.x + (p.wave ? Math.sin(tw * .5) * .5 : Math.min(3.4, tw * .42) - 1.7), k = Math.min(1, p.t * 1.1), s = p.wave ? Math.sin(tw * 3.4) * .3 : Math.sin(tw * .7) * .05; this.at.set(x, p.z); this.k = k; OVER.m.value.set(x, p.z, 1 / (p.wave ? 9.5 : 11), k * this.bright); OVER.r.value.set(Math.cos(s), Math.sin(s)); return; }
    if (!this.order.length || dark < .25) { OVER.m.value.w = this.k = 0; this.now = null; this.t = 1e3; return; } this.t += dt * this.fast; if ((this.now === null || this.t > this.LEG) && !this.busy) { this.i = (this.i + 1) % this.order.length; OVER.m.value.w = 0; void this.load(this.order[this.i]); return; } if (this.busy) return;
    const u = Math.min(1, this.t / this.LEG), j = this.now ?? 0, R = [15, 20, 12, 24][j % 4], a = .05 + u * (Math.PI - .1), x = this.from[0] + Math.cos(a) * R * 1.12, z = this.from[1] + Math.sin(a) * R + 1; const tw = Math.floor(this.t * 12) / 12; this.at.set(x, z); this.k = Math.min(1, u * 9, (1 - u) * 9) * Math.min(1, (dark - .25) * 2.2); const size = 8.5 + R * .14; OVER.m.value.set(x, z, 1 / size, this.k * this.bright * (.94 + .06 * Math.sin(tw * 5.1))); const s = Math.sin(tw * .7) * .05 + (a - Math.PI / 2) * -.16; OVER.r.value.set(Math.cos(s), Math.sin(s));
  }
  stop() { OVER.m.value.w = 0; this.k = 0; }
}

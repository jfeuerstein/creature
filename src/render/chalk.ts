// What is written on Wick's tide board today: the week's high waters, the tide you are in, and a line for how tall you are.
import * as T from 'three';
import { clayMaterial } from './clay';
import { Rng } from '../sim/rng';
import * as Cal from '../sim/cal';
import type { Save } from '../sim/state';

const W = 320, H = 268, SLATE = '#36474A', CHALK = '#F3EEDF', PINK = '#EFA99C', BLUE = '#A9D3D6';
const cv = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
let tex: T.CanvasTexture | null = null, mat: T.Material | null = null, key = '';

/** a line as chalk leaves it: broken, double, and never quite straight */
function rub(x: CanvasRenderingContext2D, r: Rng, p: [number, number][], col: string, w = 3.4, soft = .5) {
  x.strokeStyle = col; x.lineCap = x.lineJoin = 'round';
  for (const [a, k] of [[soft * .5, 1.7], [soft, 1], [.9, .55]] as const) { x.globalAlpha = a; x.lineWidth = w * k; x.beginPath(); p.forEach(([u, v], i) => { const q = [u + r.range(-.7, .7), v + r.range(-.7, .7)] as const; if (i) x.lineTo(...q); else x.moveTo(...q); }); x.stroke(); }
  x.globalAlpha = 1;
}
const line = (x0: number, y0: number, x1: number, y1: number, n = 9): [number, number][] => Array.from({ length: n + 1 }, (_, i) => [x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + Math.sin(i * 1.9) * .9]);

function write(s: Save) {
  const c = cv(), x = c.getContext('2d')!, r = new Rng(s.seed + s.day * 31); x.fillStyle = SLATE; x.fillRect(0, 0, W, H);
  // yesterday, wiped off with a sleeve
  for (let i = 0; i < 26; i++) { x.globalAlpha = r.range(.02, .055); x.strokeStyle = '#DDE6E2'; x.lineWidth = r.range(12, 34); x.lineCap = 'round'; const a = r.range(-.5, .3), px = r.range(0, W), py = r.range(0, H), l = r.range(40, 120); x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + l * .5, py + a * l * .2 - 14, px + l, py + a * l); x.stroke(); } x.globalAlpha = 1;
  const say = (t: string, px: number, py: number, size: number, col = CHALK, turn = 0, al: CanvasTextAlign = 'left') => { x.save(); x.translate(px, py); x.rotate(turn); x.fillStyle = col; x.textAlign = al; x.font = `${size}px 'Bagel Fat One', Nunito, sans-serif`; x.globalAlpha = .9; x.fillText(t, 0, 0); x.restore(); };
  // the last few high waters, each at its own height, with its date
  const y = (k: number) => 74 + (1 - k) * 86, tall = (d: number) => .16 + .84 * Cal.strength(d); const past = [14, 9, 5, 2].map((n) => s.day - n).sort((a, b) => tall(b) - tall(a)); let last = -99;
  for (const d of past) { const at = Math.max(y(tall(d)), last + 21), q = Cal.dateOf(d); last = at; rub(x, r, line(18, at, 104 + r.range(-8, 14), at + r.range(-2, 2)), CHALK, 3); say(`${q.d} ${Cal.MONTHS[q.m].slice(0, 3)}`, 124, at + 5.5, 17, CHALK, r.range(-.04, .04)); }
  // today: up, down, up
  const A = 14 + 22 * Cal.strength(s.day); rub(x, r, Array.from({ length: 41 }, (_, i) => [14 + i * 7.3, 218 - Math.cos(i / 40 * Math.PI * 4) * A * .8] as [number, number]), BLUE, 4.4, .6);
  rub(x, r, line(14, 218, W - 14, 219, 14), CHALK, 1.6, .25); for (const i of [10, 30]) { const u = 14 + i * 7.3, v = 218 + A * .8; rub(x, r, line(u, v + 5, u, v + 12, 2), BLUE, 3); } say(Cal.WEEK[Cal.dateOf(s.day).w].slice(0, 3) + ' ' + Cal.dateOf(s.day).d, 20, 40, 27, CHALK, -.03);
  // the moon, which does all the work
  { const p = Cal.moon(s.day), mx = 282, my = 34, R = 17; x.globalAlpha = .9; x.fillStyle = CHALK; x.beginPath(); const k = Math.cos(p * Math.PI * 2), right = p < .5; x.arc(mx, my, R, -Math.PI / 2, Math.PI / 2, !right); x.ellipse(mx, my, Math.abs(k) * R, R, 0, Math.PI / 2, -Math.PI / 2, right ? k > 0 : k < 0); x.fill(); x.globalAlpha = 1; rub(x, r, Array.from({ length: 19 }, (_, i) => [mx + Math.cos(i / 18 * 6.283) * R, my + Math.sin(i / 18 * 6.283) * R] as [number, number]), CHALK, 1.8, .3); }
  // you, and the crack
  if ((s.ppl.wick?.scene ?? 0) >= 1) { const u = 244, v = 128; rub(x, r, line(206, v, 292, v - 1, 6), PINK, 4.2, .7); rub(x, r, [[u - 12, v + 16], [u - 12, v + 9], [u - 6, v + 4], [u + 6, v + 4], [u + 12, v + 9], [u + 12, v + 16]], PINK, 3); rub(x, r, line(u - 19, v + 17, u + 19, v + 17, 4), PINK, 3.4); rub(x, r, [[u - 10, v + 20], [u - 13, v + 46], [u + 13, v + 46], [u + 10, v + 20]], PINK, 3); say('you', 206, v - 8, 17, PINK, -.05); x.strokeStyle = '#1F2B2D'; x.lineWidth = 2; x.beginPath(); x.moveTo(214, 78); x.lineTo(236, 82); x.lineTo(252, 76); x.lineTo(294, 81); x.stroke(); }
  return c;
}

/** a pane that sits on the slate of `tideBoard`, in the board's own space */
export function chalkOn(s: Save): T.Mesh {
  const k = s.day + ':' + s.seed + ':' + Math.min(1, s.ppl.wick?.scene ?? 0); if (!tex || !mat) { tex = new T.CanvasTexture(cv()); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8; const m = clayMaterial({ print: .5, scale: 1.2 }) as T.MeshStandardMaterial; m.map = tex; mat = m; }
  if (k !== key) { key = k; tex.image = write(s); tex.needsUpdate = true; }
  const g = new T.PlaneGeometry(.80, .67), n = g.attributes.position.count, a = new Float32Array(n * 4).fill(1); for (let i = 0; i < n; i++) a[i * 4 + 3] = .04; g.setAttribute('color', new T.BufferAttribute(a, 4));
  const m = new T.Mesh(g, mat); m.position.set(0, .82, .125); m.rotation.x = -.13; m.receiveShadow = true; return m;
}

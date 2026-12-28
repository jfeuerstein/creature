// What the story has done to people: Pell in the pot you made her, Mr. Sepple without his coat, Bram without his boots, Wick in the coat that waited twelve years.
import * as T from 'three';
import { Actor, has } from '../render/models'; import { potMesh } from '../render/pots'; import type { Save } from '../sim/state';
const V = T.Vector3; const TILT = -15 * Math.PI / 180;
/** hang the pieces of a garment on the matching joints of whoever is wearing it */
function hang(a: Actor, garment: string) { if (!has(garment)) return; const g = new Actor(garment, false); for (const [n, o] of [...g.parts]) { const on = a.part(n); if (!on) continue; o.position.set(0, 0, 0); o.quaternion.identity(); on.add(o); } }
const hide = (a: Actor, ...parts: string[]) => { for (const n of parts) { const p = a.part(n); if (p) p.visible = false; } };

/** changes whenever somebody's looks do, so that pictures of them are drawn again */
export const worn = (id: string, s: Save) => (id === 'pell' && s.flags['moves:pell']) || (id === 'bram' && ((s.ppl.bram?.scene ?? 0) >= 12 || s.flags.bramFeet)) || (id === 'wick' && s.flags.page) || (id === 'sepple' && s.flags.seppleApron) ? '+' : '';

export function wear(a: Actor, id: string, s: Save): (dt: number) => void {
  a.userData.worn = worn(id, s); const f = s.flags, scene = (w: string) => s.ppl[w]?.scene ?? 0; let tick: (dt: number) => void = () => {};
  if (id === 'pell' && f['moves:pell']) { const mine = s.pots.find((p) => p.id === s.ppl.pell?.pot), home = a.part('pot'); if (mine && home) {
    hide(a, 'lid'); home.children.forEach((c) => (c.visible = false)); const wide = Math.max(...mine.r), k = Math.min(.74 / wide, 1.5 / mine.h), m = potMesh(mine, k); m.rotation.x = TILT; m.position.set(0, -.52, 0).applyAxisAngle(new V(1, 0, 0), TILT); home.add(m); } }
  if (id === 'bram' && (scene('bram') >= 12 || f.bramFeet)) hide(a, 'boots');
  if (id === 'wick' && (f.coatOn || f.page)) hang(a, 'wickCoat');
  if (id === 'sepple' && f.seppleApron) { hide(a, 'coat', 'sleeveL', 'sleeveR', 'frill', 'tape'); hang(a, 'seppleApron'); tick = blush(a); }
  return tick;
}

/** a cuttlefish with nothing to hide: whatever he feels goes over his skin, from the middle outward */
const FEEL_HUES = ['#6FA9A0', '#D98C8C', '#E0A84C', '#8FB46A', '#7D9CCB', '#D9774A', '#B493BE'];
function blush(a: Actor) {
  const skin = new T.Color('#B493BE'), dark = new T.Color('#5B3A68'), dir = (c: T.Color) => new V(c.r, c.g, c.b).normalize(), D = [dir(skin), dir(dark)], M = [skin, dark].map((c) => (c.r + c.g + c.b) / 3);
  const parts: { c: T.BufferAttribute; base: Float32Array; idx: number[]; k: number[]; h: number[] }[] = [];
  a.traverse((o) => { const m = o as T.Mesh; if (!m.isMesh || !m.geometry.attributes.color || !m.visible) return; const src = m.geometry.attributes.color as T.BufferAttribute, pos = m.geometry.attributes.position, idx: number[] = [], k: number[] = [], h: number[] = [], v = new V(); const base = new Float32Array(src.count * 3);
    for (let i = 0; i < src.count; i++) { v.set(src.getX(i), src.getY(i), src.getZ(i)); v.toArray(base, i * 3); const l = (v.x + v.y + v.z) / 3; v.normalize(); const j = D.findIndex((q) => q.dot(v) > .985); if (j >= 0) { idx.push(i); k.push((l / M[j]) * (j ? .42 : 1)); h.push(Math.abs(pos.getY(i)) * .5 + Math.abs(pos.getX(i)) * .6); } }
    if (!idx.length) return; const g = m.geometry.clone(); g.userData = {}; const c = new T.BufferAttribute(base.slice(), 3); g.setAttribute('color', c); m.geometry = g; parts.push({ c, base, idx, k, h }); });
  const pick = () => new T.Color(FEEL_HUES[Math.floor(Math.random() * FEEL_HUES.length)]); let from = pick(), to = pick(), t = 0, last = -1; const q = new T.Color();
  return (dt: number) => { t += dt; if (t < 0) return; const f = Math.floor(t * 8); if (f === last) return; last = f; if (t > 2.8) { t = -3 - Math.random() * 6; from = to; to = pick(); return; }
    for (const p of parts) { const arr = p.c.array as Float32Array; for (let n = 0; n < p.idx.length; n++) { const i = p.idx[n] * 3, e = Math.max(0, Math.min(1, t * 1.1 - p.h[n])); q.copy(from).lerp(to, e); arr[i] = q.r * p.k[n]; arr[i + 1] = q.g * p.k[n]; arr[i + 2] = q.b * p.k[n]; } p.c.needsUpdate = true; } };
}

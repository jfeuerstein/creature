// What the keeper has on: hats and neck things hang on the joints, coats are the same coat in another clay.
import * as T from 'three';
import { Actor, has } from '../render/models'; import { COATS } from '../content/wear'; import type { Save } from '../sim/state';
const V = T.Vector3; const lin = (h: string) => new T.Color(h), dir = (c: T.Color) => new V(c.r, c.g, c.b).normalize();
/** the clay the coat is made of in art/player.py */
const CLOTH = lin('#3E7E78'), CD = dir(CLOTH), CM = (CLOTH.r + CLOTH.g + CLOTH.b) / 3; const NO_HAIR = new Set<string>(['divingHelmet']);
type Ground = { mesh: T.Mesh; geo: T.BufferGeometry };
/** every triangle in four, so that a pattern has an edge to sit on */
function finer(g: T.BufferGeometry): T.BufferGeometry {
  const q = g.index ? g.toNonIndexed() : g.clone(), o = new T.BufferGeometry(); for (const [n, a] of Object.entries(q.attributes) as [string, T.BufferAttribute][]) { const k = a.itemSize, out = new Float32Array(a.count * 4 * k); let w = 0; const at = (i: number, j: number) => a.getComponent(i, j);
    for (let t = 0; t < a.count; t += 3) { const mid = (x: number, y: number) => Array.from({ length: k }, (_, j) => (at(x, j) + at(y, j)) / 2), P = [0, 1, 2].map((d) => Array.from({ length: k }, (_, j) => at(t + d, j))), M = [mid(t, t + 1), mid(t + 1, t + 2), mid(t + 2, t)]; for (const p of [P[0], M[0], M[2], M[0], P[1], M[1], M[2], M[1], P[2], M[0], M[1], M[2]]) for (const v of p) out[w++] = v; }
    o.setAttribute(n, new T.BufferAttribute(out, k)); } o.userData = { real: true }; return o;
}
const wave = (x: number) => x - Math.floor(x);
function tint(a: Actor, coat: string) {
  const [c1, c2, how] = COATS[coat] ?? COATS.teal; const base: Ground[] = (a.userData.cloth ??= (() => { const l: Ground[] = []; for (const n of ['body', 'armL', 'armR']) a.part(n)?.children.forEach((m) => { if ((m as T.Mesh).isMesh && (m as T.Mesh).geometry.attributes.color) l.push({ mesh: m as T.Mesh, geo: (m as T.Mesh).geometry }); }); return l; })());
  for (const { mesh, geo } of base) { if (mesh.geometry !== geo) mesh.geometry.dispose(); if (coat === 'teal') { mesh.geometry = geo; continue; }
    let g = geo.clone(); g.userData = { real: true }; if (how) g = finer(finer(g)); const src = g.attributes.color as T.BufferAttribute, pos = g.attributes.position, v = new V(), A = lin(c1), B = lin(c2 ?? c1), arm = mesh.parent !== a.part('body'); const out = new Float32Array(src.count * 3);
    for (let i = 0; i < src.count; i++) { v.set(src.getX(i), src.getY(i), src.getZ(i)); const l = (v.x + v.y + v.z) / 3; const is = v.clone().normalize().dot(CD) > .992; if (!is) { v.toArray(out, i * 3); continue; } const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), an = Math.atan2(x, z) / 6.2832; let two = false;
      if (how === 'stripe') two = wave(y / .13 + .25) > .56; else if (how === 'hem') two = !arm && y < .3 || arm && y < -.36; else if (how === 'check') two = (wave(y / .2) > .5) !== (wave(arm ? x / .2 : an * 8) > .5); else if (how === 'spot') { const row = Math.floor(y / .17), cx = wave((arm ? x / .2 : an * 9) + row * .5) - .5, cy = wave(y / .17) - .5; two = Math.hypot(cx * 1.15, cy) < .27; }
      const c = two ? B : A, k = Math.min(1.5, l / CM); out[i * 3] = c.r * k; out[i * 3 + 1] = c.g * k; out[i * 3 + 2] = c.b * k; }
    g.setAttribute('color', new T.BufferAttribute(out, 3)); mesh.geometry = g; }
}
/** put these on, whatever was on before */
export function dressKeeper(a: Actor, on: { hat: string; neck: string; coat: string }) {
  const key = `${on.hat}|${on.neck}|${on.coat}`; if (a.userData.has === key) return; const old = (a.userData.has as string | undefined)?.split('|') ?? []; a.userData.has = key; const folk = (a.part('body')?.children.find((m) => (m as T.Mesh).isMesh) as T.Mesh | undefined)?.material;
  const hang = (slot: 'hat' | 'neck', id: string, joint: string, own: string, first: string) => { if (old[slot === 'hat' ? 0 : 1] === id) return; const was = a.userData['w:' + slot] as T.Object3D | undefined; was?.removeFromParent(); const mine = a.part(own), on2 = a.part(joint); const ok = id !== first && has(id) && on2; if (mine) mine.visible = !ok; if (!ok) return; const h = new Actor(id); h.traverse((n) => { const m = n as T.Mesh; if (m.isMesh && m.userData.kind === 'clay' && folk) m.material = folk; }); on2!.add(h); a.userData['w:' + slot] = h; };
  hang('hat', on.hat, 'head', 'hat', 'woolHat'); hang('neck', on.neck, 'body', 'scarf', 'scarf'); const hair = a.part('hair'); if (hair) hair.visible = !NO_HAIR.has(on.hat); if (old[2] !== on.coat && (old[2] || on.coat !== 'teal')) tint(a, on.coat);
}
/** a small keeper for pictures */
export function keeperIn(s: Save, extra: Partial<Save['on']> = {}) { const a = new Actor('keeper').folk(); a.show('held', null); const b = a.part('bucket'); if (b) b.visible = false; a.show('eyes', 'open'); a.show('mouth', 'smile'); dressKeeper(a, { ...s.on, ...extra }); return a; }
export const lookKey = (s: Save, extra: Partial<Save['on']> = {}) => { const o = { ...s.on, ...extra }; return `me:${o.hat}|${o.neck}|${o.coat}`; };


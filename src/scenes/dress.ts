// What the keeper has on: hats and neck things hang on the joints, coats are the same coat in another clay.
import * as T from 'three';
import { Actor, has } from '../render/models'; import { COATS } from '../content/wear'; import { DYES, SKINS, faceOf, type Look } from '../content/face'; import type { Save } from '../sim/state';
const V = T.Vector3; const lin = (h: string) => new T.Color(h), dir = (c: T.Color) => new V(c.r, c.g, c.b).normalize();
/** the clay the coat is made of in art/player.py */
const CLOTH = lin('#3E7E78'), CD = dir(CLOTH), CM = (CLOTH.r + CLOTH.g + CLOTH.b) / 3;
type Ground = { mesh: T.Mesh; geo: T.BufferGeometry };
/** every triangle in four, so that a pattern has an edge to sit on */
function finer(g: T.BufferGeometry): T.BufferGeometry {
  const q = g.index ? g.toNonIndexed() : g.clone(), o = new T.BufferGeometry(); for (const [n, a] of Object.entries(q.attributes) as [string, T.BufferAttribute][]) { const k = a.itemSize, out = new Float32Array(a.count * 4 * k); let w = 0; const at = (i: number, j: number) => a.getComponent(i, j);
    for (let t = 0; t < a.count; t += 3) { const mid = (x: number, y: number) => Array.from({ length: k }, (_, j) => (at(x, j) + at(y, j)) / 2), P = [0, 1, 2].map((d) => Array.from({ length: k }, (_, j) => at(t + d, j))), M = [mid(t, t + 1), mid(t + 1, t + 2), mid(t + 2, t)]; for (const p of [P[0], M[0], M[2], M[0], P[1], M[1], M[2], M[1], P[2], M[0], M[1], M[2]]) for (const v of p) out[w++] = v; }
    o.setAttribute(n, new T.BufferAttribute(out, k)); } o.userData = { real: true }; return o;
}
const wave = (x: number) => x - Math.floor(x);
/** the clays the keeper is made of, and what each becomes. Hair is told from skin by how dark it is: baked shadow bends the hue. */
const SKIN = ['#E8B48C', '#DE9474', '#EA8F78'].map(lin), SD = SKIN.map(dir), LOCK = lin('#5A3520'), LD = dir(LOCK), mean = (c: T.Color) => (c.r + c.g + c.b) / 3;
function grounds(a: Actor, k: string, parts: string[]) { return (a.userData[k] ??= parts.flatMap((n) => (a.part(n)?.children ?? []).filter((m) => (m as T.Mesh).isMesh && (m as T.Mesh).geometry.attributes.color).map((m) => ({ mesh: m as T.Mesh, geo: (m as T.Mesh).geometry })))) as Ground[]; }
/** every colored corner of a mesh, one at a time: give back a new color, or nothing to leave it */
function repaint(g: T.BufferGeometry, f: (c: T.Vector3, i: number, l: number) => T.Color | null, by: (c: T.Vector3, l: number) => number) {
  const src = g.attributes.color as T.BufferAttribute, k = src.itemSize, v = new V(), out = new Float32Array(src.count * k); for (let i = 0; i < src.count; i++) { v.set(src.getX(i), src.getY(i), src.getZ(i)); if (k > 3) out[i * k + 3] = src.getW(i); const l = (v.x + v.y + v.z) / 3, c = f(v, i, l); if (!c) { v.toArray(out, i * k); continue; } const q = by(v, l); out[i * k] = c.r * q; out[i * k + 1] = c.g * q; out[i * k + 2] = c.b * q; }
  g.setAttribute('color', new T.BufferAttribute(out, k));
}
const n3 = new V();
/** skin and hair in other clay. `hair` marks meshes that are nothing but hair and what holds it */
function flesh(g: T.BufferGeometry, o: Look, hair: boolean, bald = false) {
  const S = (SKINS[o.skin ?? 'sand'] ?? SKINS.sand).slice(1).map(lin), D = lin((DYES[o.dye ?? 'chestnut'] ?? DYES.chestnut)[1]); let was = 1;
  const at = g.attributes.position; let y = 0; repaint(g, (c, i, l) => { y = bald ? at.getY(i) : 0; n3.copy(c).normalize(); if (n3.dot(LD) > .975 && l < .08) { was = mean(LOCK); return D; } if (hair) return null; let b = -1, m = .972; SD.forEach((d, j) => { const q = n3.dot(d); if (q > m) { m = q; b = j; } }); if (b < 0) return null; was = mean(SKIN[b]); return S[b]; }, (_c, l) => Math.max(Math.min(1.35, l / was), y > .22 ? .92 * T.MathUtils.smoothstep(y, .22, .34) : 0)); // the crown was baked in the shade of the old hair
}
function tint(a: Actor, o: Look) {
  const [c1, c2, how] = COATS[o.coat] ?? COATS.teal, plain = o.coat === 'teal', skin = !!o.skin && o.skin !== 'sand', dye = !!o.dye && o.dye !== 'chestnut', A = lin(c1), B = lin(c2 ?? c1);
  for (const { mesh, geo } of grounds(a, 'cloth', ['body', 'armL', 'armR'])) { if (mesh.geometry !== geo) mesh.geometry.dispose(); const arm = mesh.parent !== a.part('body'); if (plain && !(skin && arm)) { mesh.geometry = geo; continue; }
    let g = geo.clone(); g.userData = { real: true }; if (how) g = finer(finer(g)); const pos = g.attributes.position; if (skin && arm) flesh(g, o, false); if (!plain) repaint(g, (v, i) => { if (n3.copy(v).normalize().dot(CD) <= .992) return null; const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), an = Math.atan2(x, z) / 6.2832; let two = false;
      if (how === 'stripe') two = wave(y / .13 + .25) > .56; else if (how === 'hem') two = !arm && y < .3 || arm && y < -.36; else if (how === 'check') two = (wave(y / .2) > .5) !== (wave(arm ? x / .2 : an * 8) > .5); else if (how === 'spot') { const row = Math.floor(y / .17), cx = wave((arm ? x / .2 : an * 9) + row * .5) - .5, cy = wave(y / .17) - .5; two = Math.hypot(cx * 1.15, cy) < .27; }
      return two ? B : A; }, (_v, l) => Math.min(1.5, l / CM)); mesh.geometry = g; }
  for (const { mesh, geo } of grounds(a, 'flesh', ['head', 'hair'])) { if (mesh.geometry !== geo) mesh.geometry.dispose(); const bald = o.hair === 'hairBald' && mesh.parent === a.part('head'); if (!skin && !dye && !bald) { mesh.geometry = geo; continue; } const g = geo.clone(); g.userData = { real: true };
    if (bald) { const c = g.attributes.color, p = (g.attributes.position as T.BufferAttribute).clone(); for (let i = 0; i < c.count; i++) { n3.set(c.getX(i), c.getY(i), c.getZ(i)); if ((n3.x + n3.y + n3.z) / 3 < .08 && n3.normalize().dot(LD) > .975 && p.getZ(i) > 0) p.setXYZ(i, 0, .3, 0); } g.setAttribute('position', p); }
    flesh(g, o, mesh.parent === a.part('hair'), bald); mesh.geometry = g; }
}
/** on dark clay a dark mouth and a dark lid are lost: they are made in a redder one */
function lips(a: Actor, o: Look) { const deep = ['cedar', 'cocoa', 'peat'].includes(o.skin ?? ''); for (const { mesh, geo } of grounds(a, 'lips', ['mouth_smile', 'mouth_flat', 'mouth_o', 'mouth_grin', 'eyes_shut'])) { if (mesh.geometry !== geo) mesh.geometry.dispose(); if (!deep) { mesh.geometry = geo; continue; } const g = geo.clone(), c = lin(o.skin === 'cedar' ? '#5E1D17' : '#B8573F'); g.userData = { real: true }; repaint(g, (v, _i, l) => (l < .12 && v.x > v.y * 2.4 ? c : null), (_v, l) => Math.min(1.25, Math.max(.75, l / .055))); mesh.geometry = g; } }
/** hats that sit on top of a head of hair and hide none of it */
const SMALL = ['gullHat', 'thriftCrown', 'lampHat'];
/** hair, glasses, whiskers: things that sit on the head and are not hats */
function features(a: Actor, o: Look) {
  const head = a.part('head'); if (!head) return; for (const x of (a.userData.features as T.Object3D[] | undefined) ?? []) x.removeFromParent(); const l: Actor[] = (a.userData.features = []); const bare = o.hat === '' || SMALL.includes(o.hat), own = !o.hair || o.hair === 'mop' || !has(o.hair), id = own ? (bare && has('hairCrop') ? 'hairCrop' : '') : o.hair!, mop = a.part('hair'); if (mop) mop.visible = !id || !bare && id !== 'hairBald';
  const put = (id: string) => { if (!has(id)) return null; const h = new Actor(id); for (const n of ['top', 'low', 'body']) h.part(n)?.children.forEach((m) => { const q = m as T.Mesh; if (q.isMesh && q.geometry.attributes.color && o.dye && o.dye !== 'chestnut') { const g = q.geometry.clone(); g.userData = { real: true }; flesh(g, o, true); q.geometry = g; } }); h.folk(); head.add(h); l.push(h); return h; };
  if (id) { const h = put(id), top = h?.part('top'); if (top) top.visible = bare; } for (const f of faceOf(o)) { const h = put(f); if (h && f === 'faceFreckles' && o.skin && o.skin !== 'sand') { const c = lin((SKINS[o.skin] ?? SKINS.sand)[2]).multiplyScalar(.72); h.part('body')?.children.forEach((m) => { const q = m as T.Mesh; if (!q.isMesh || !q.geometry.attributes.color) return; const g = q.geometry.clone(); g.userData = { real: true }; const was = mean(lin('#C9744F')); repaint(g, () => c, (_v, l) => Math.min(1.3, l / was)); q.geometry = g; }); } }
}
/** the mitten in a close-up has the cuff of the coat you are wearing */
export const cuff = (a: Actor, coat: string) => { if (coat !== 'teal') tint(a, { hat: '', neck: '', coat }); return a; };
/** put these on, whatever was on before */
export function dressKeeper(a: Actor, on: Look) {
  const key = lookOf(on); if (a.userData.has === key) return; const first = !a.userData.has; a.userData.has = key; const old = (a.userData.on as Look | undefined) ?? { hat: '', neck: '', coat: 'teal' }; a.userData.on = { ...on };
  const hang = (slot: 'hat' | 'neck', id: string, joint: string, own: string, mine0: string) => { if (!first && old[slot] === id) return; const was = a.userData['w:' + slot] as T.Object3D | undefined; was?.removeFromParent(); const mine = a.part(own), on2 = a.part(joint); const ok = id !== mine0 && has(id) && on2; if (mine) mine.visible = id !== '' && !ok; if (!ok) return; const h = new Actor(id).folk(); on2!.add(h); a.userData['w:' + slot] = h; };
  hang('hat', on.hat, 'head', 'hat', 'woolHat'); hang('neck', on.neck, 'body', 'scarf', 'scarf'); tint(a, on); features(a, on); lips(a, on);
}
const lookOf = (o: Look) => [o.hat, o.neck, o.coat, o.skin ?? '', o.hair ?? '', o.dye ?? '', o.face ?? ''].join('|');
/** a small keeper for pictures */
export function keeperIn(s: Save, extra: Partial<Save['on']> = {}) { const a = new Actor('keeper').folk(); a.show('held', null); const b = a.part('bucket'); if (b) b.visible = false; a.show('eyes', 'open'); a.show('mouth', 'smile'); dressKeeper(a, { ...s.on, ...extra }); return a; }
export const lookKey = (s: Save, extra: Partial<Save['on']> = {}) => { const o = { ...s.on, ...extra }; return 'me:' + lookOf(o); };


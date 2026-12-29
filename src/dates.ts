// Birthdays, and the small days that nobody makes a fuss about. The words are in content/days.ts; the twelve big dates are in sim/long.ts.
import * as T from 'three'; import type { Actor } from './render/models'; import { MAT } from './render/clay'; import { dateOf } from './sim/cal'; import { here, type Save } from './sim/state'; import { isMine } from './sim/party'; import { YOURS } from './content/cake';
export interface Birthday { m: number; d: number; morning: string; eve: { who: string; t: string }; hello: [string, string]; given: string; none: string; others: { who: string; t: string }[] }
export interface Small { m: number; d: number; morning: string; say: { who: string; t: string }[] }
const mod = Object.values(import.meta.glob('./content/days.ts', { eager: true }))[0] as Partial<{ BIRTHDAYS: Record<string, Birthday>; SMALL: Small[] }> ?? {}; export const BIRTHDAYS = mod.BIRTHDAYS ?? {}, SMALL = mod.SMALL ?? [];
/** a person whose birthday falls on that day, and who lives here by then */
export function birthday(s: Save, day = s.day): string | null { const x = dateOf(day); { const b = BIRTHDAYS.marguerite; if (b && x.w === 3 && s.ppl.marguerite) for (let i = 0; i < 7; i++) { const q = dateOf(day - i); if (q.m + 1 === b.m && q.d === b.d) return 'marguerite'; } } const w = Object.keys(BIRTHDAYS).find((k) => k !== 'marguerite' && BIRTHDAYS[k].m === x.m + 1 && BIRTHDAYS[k].d === x.d); if (!w) return null; return s.ppl[w] || here(s, w) ? w : null; }
export const small = (day: number) => { const x = dateOf(day); return SMALL.find((q) => q.m === x.m + 1 && q.d === x.d) ?? null; };
export const wished = (s: Save, who: string, day = s.day) => s.flags['bd:' + who] === dateOf(day).y;
export function wish(s: Save, who: string) { s.flags['bd:' + who] = dateOf(s.day).y; s.today.news.push('birthday:' + who); }
/** what the day itself makes people say, each thing once */
export function dayLine(s: Save, ids: string[]): { who: string; t: string } | null {
  const once = (k: string, l: { who: string; t: string }) => { if (s.flags['dl:' + k] === s.day) return null; s.flags['dl:' + k] = s.day; return l; }; const mine = ids[0] === 'dot' ? 'smalls' : ids[0];
  if (isMine(s) && YOURS.hello[mine]) { const l = once('me' + mine, { who: mine, t: YOURS.hello[mine] }); if (l) return l; }
  const b = birthday(s), t = birthday(s, s.day + 1), y = birthday(s, s.day - (mine === 'marguerite' ? 7 : 1));
  if (b === mine && !wished(s, b)) { const n = s.flags['bh:' + b] ?? 0; s.flags['bh:' + b] = n + 1; return { who: mine, t: BIRTHDAYS[b].hello[n % 2] }; }
  if (b) for (const o of BIRTHDAYS[b].others) if (ids.includes(o.who)) { const l = once('o' + o.who, o); if (l) return l; }
  if (t && ids.includes(BIRTHDAYS[t].eve.who)) { const l = once('e' + t, BIRTHDAYS[t].eve); if (l) return l; }
  if (y === mine && !wished(s, y, s.day - 1 - (y === 'marguerite' ? 6 : 0))) { const l = once('n' + y, { who: mine, t: BIRTHDAYS[y].none }); if (l) return l; }
  const q = small(s.day); if (q) for (const [i, o] of q.say.entries()) if (ids.includes(o.who)) { const l = once('s' + i, o); if (l) return l; }
  return null;
}
/** the next birthday that somebody has let slip */
export function nextBirthday(s: Save, max = 10): { who: string; in: number } | null { for (let i = 1; i <= max; i++) { const w = birthday(s, s.day + i); if (w && s.ppl[w]) return { who: w, in: i }; } return null; }
const COLS = ['#D4513A', '#E8B23A', '#3E8F88', '#C75A86', '#6C7FC0'];
/** a crown out of folded paper, a little too big */
export function paperCrown(a: Actor, n: number) { const lid = !a.part('head') && a.part('lid'), head = lid || a.part('head'); if (!head || head.getObjectByName('crown')) return; const K = 10, R = .4, g = new T.CylinderGeometry(R, R * .93, .3, K * 2, 1, true), p = g.attributes.position, c = new T.Color(COLS[n % COLS.length]), cc = new Float32Array(p.count * 4); for (let i = 0; i < p.count; i++) { const top = p.getY(i) > 0, k = i % (K * 2 + 1); if (top) p.setY(i, k % 2 ? .02 : .24); const v = top ? 1.12 : .86; cc.set([c.r * v, c.g * v, c.b * v, .05], i * 4); } g.setAttribute('color', new T.BufferAttribute(cc, 4)); g.computeVertexNormals(); const old = MAT.still as T.MeshStandardMaterial, m = new T.Mesh(g, two ??= Object.assign(old.clone(), { side: T.DoubleSide, onBeforeCompile: old.onBeforeCompile, customProgramCacheKey: old.customProgramCacheKey })); m.name = 'crown'; m.castShadow = true; const box = new T.Box3(); head.updateWorldMatrix(true, true); const inv = head.matrixWorld.clone().invert(); head.traverse((o) => { const q = o as T.Mesh; if (q.isMesh) { q.geometry.computeBoundingBox(); box.union(q.geometry.boundingBox!.clone().applyMatrix4(q.matrixWorld).applyMatrix4(inv)); } }); const s = box.getSize(new T.Vector3()); m.scale.setScalar(Math.max(.55, Math.min(.86, s.x * .56))); m.position.set((box.min.x + box.max.x) / 2, box.max.y - (lid ? .3 : .06), (box.min.z + box.max.z) / 2 - .02); m.rotation.set(-.1, n, .12); head.add(m); }
let two: T.Material | null = null;

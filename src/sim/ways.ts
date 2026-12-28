// Finding a way: the shortest walk between two points round whatever stands between them, on a grid of footsteps.
export type Pt = [number, number];
const SIDES: [number, number, number][] = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.415], [1, -1, 1.415], [-1, 1, 1.415], [-1, -1, 1.415]];

/** Can somebody walk in a straight line from a to b? */
export function clear(a: Pt, b: Pt, free: (x: number, z: number) => boolean, step = .15) { const dx = b[0] - a[0], dz = b[1] - a[1], n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / step)); for (let i = 1; i <= n; i++) if (!free(a[0] + dx * i / n, a[1] + dz * i / n)) return false; return true; }

/** The corners of the walk, ending within `close` of the goal, or at the nearest place to it that can be reached. Empty when there is nowhere better to be. */
export function way(from: Pt, to: Pt, free: (x: number, z: number) => boolean, close = .3, cell = .34, limit = 9000): Pt[] {
  if (clear(from, to, free)) return [to];
  // the grid belongs to the ground and not to the walker, so that a gap which was open from over there is still open from here
  const o: Pt = [Math.round(from[0] / cell) * cell, Math.round(from[1] / cell) * cell];
  const W = 4096, key = (i: number, j: number) => (i + 2048) * W + j + 2048, at = (k: number): Pt => [o[0] + (Math.floor(k / W) - 2048) * cell, o[1] + (k % W - 2048) * cell];
  const far = (i: number, j: number) => Math.hypot(o[0] + i * cell - to[0], o[1] + j * cell - to[1]) / cell;
  const g = new Map<number, number>([[key(0, 0), 0]]), prev = new Map<number, number>(), shut = new Map<number, boolean>(), done = new Set<number>(); const H: [number, number, number, number][] = [[far(0, 0), 0, 0, 0]];
  const push = (n: [number, number, number, number]) => { let c = H.push(n) - 1; while (c > 0) { const p = (c - 1) >> 1; if (H[p][0] <= H[c][0]) break; [H[p], H[c]] = [H[c], H[p]]; c = p; } };
  const pop = () => { const top = H[0], last = H.pop()!; if (H.length) { H[0] = last; let c = 0; for (;;) { let m = c; for (const q of [2 * c + 1, 2 * c + 2]) if (q < H.length && H[q][0] < H[m][0]) m = q; if (m === c) break; [H[m], H[c]] = [H[c], H[m]]; c = m; } } return top; };
  let best = key(0, 0), bd = far(0, 0), end = -1;
  while (H.length && done.size < limit) {
    const [, , i, j] = pop(), k = key(i, j); if (done.has(k)) continue; done.add(k); const h = far(i, j); if (h < bd) { bd = h; best = k; } if (h * cell < Math.max(close, cell * .75)) { end = k; break; }
    for (const [di, dj, c] of SIDES) { const a = i + di, b = j + dj, q = key(a, b); if (done.has(q)) continue; let s = shut.get(q); if (s === undefined) { s = !free(o[0] + a * cell, o[1] + b * cell); shut.set(q, s); } if (s) continue; if (di && dj && (shut.get(key(a, j)) || shut.get(key(i, b)))) continue; const cost = g.get(k)! + c; if (cost < (g.get(q) ?? 1e9)) { g.set(q, cost); prev.set(q, k); push([cost + far(a, b), cost, a, b]); } }
  }
  const cells: Pt[] = []; for (let k: number | undefined = end >= 0 ? end : best; k !== undefined; k = prev.get(k)) cells.unshift(at(k)); if (end >= 0 && free(to[0], to[1])) cells.push(to); if (cells.length < 2) return []; cells[0] = from;
  const out: Pt[] = []; let i = 0; while (i < cells.length - 1) { let j = cells.length - 1; while (j > i + 1 && !clear(cells[i], cells[j], free)) j--; out.push(cells[j]); i = j; } return out;
}

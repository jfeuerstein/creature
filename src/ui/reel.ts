// Photographs laid down on a table one after another: a month at the end of a month, the year at the end of everything.
import type { Game } from '../game'; import * as Cal from '../sim/cal'; import * as Store from '../store'; import { sightPhoto } from '../sim/sights'; import { SIGHT_TEXT } from '../content/sights'; import { seaPhoto } from '../sim/sea'; import { SEA_TEXT } from '../content/sea'; import { esc, h } from './ui';
export interface Print { day: number; src: string; say: string }
/** every photograph taken between two days, in order */
export async function printsOf(g: Game, from: number, to: number): Promise<Print[]> {
  const s = g.save, page = new Map(s.log.map((p) => [p.day, p] as const)), days = Array.from({ length: Math.max(0, to - from + 1) }, (_, i) => from + i), seen = new Map([...Object.entries(s.sights).map(([id, v]) => [v.day, { k: sightPhoto(id), t: SIGHT_TEXT[id]?.name ?? '' }] as const), ...Object.entries(s.sea).map(([id, d]) => [d, { k: seaPhoto(id), t: SEA_TEXT[id]?.name ?? '' }] as const)]);
  const all = await Promise.all(days.map(async (day) => { const id = seen.get(day); const src = (id && await Store.getPhoto(id.k)) || await Store.getPhoto(day); return src ? { day, src, say: id ? id.t : page.get(day)?.lines[0] ?? '' } : null; })); return all.filter((x): x is Print => !!x);
}
/** at most n of them, spread over the whole time, with the first and the last */
export const thin = (l: Print[], n: number) => l.length <= n ? l : Array.from({ length: n }, (_, i) => l[Math.round(i * (l.length - 1) / (n - 1))]);
export const monthOf = (day: number) => Cal.MONTHS[Cal.dateOf(day).m];
export function reel(g: Game, title: string, l: Print[], end: string, go: string): Promise<void> {
  if (!l.length) return Promise.resolve();
  return new Promise((ok) => {
    const e = h('div', 'reel'), t = h('h2', 'd', esc(title)), table = h('div', 'table'), cap = h('p', 'cap'), foot = h('div', 'foot'); e.append(t, table, cap, foot); g.ui.root.append(e); g.ui.open++; let i = 0, id = 0, over = false; const N = l.length;
    const finish = () => { if (over) return; over = true; cap.innerHTML = `<b class="d">${esc(end)}</b>`; foot.append(h('button', 'btn', go, () => { e.classList.add('out'); g.sfx('page'); setTimeout(() => { e.remove(); g.ui.open--; ok(); }, 420); })); };
    const next = () => { clearTimeout(id); if (over) return; if (i >= N) return finish(); const p = l[i], last = i === N - 1, k = Math.sin(i * 12.9) * .5; const c = h('figure', 'print', `<img src="${p.src}" alt=""><figcaption>${esc(Cal.dateText(p.day).replace(/^\w+, /, ''))}</figcaption>`); c.style.setProperty('--r', (last ? -1 : k * 18).toFixed(1) + 'deg'); c.style.setProperty('--x', (last ? 0 : Math.sin(i * 7.7) * 32).toFixed(0) + 'px'); c.style.setProperty('--y', (last ? 0 : Math.cos(i * 5.3) * 88).toFixed(0) + 'px'); table.append(c); while (table.childElementCount > 9) table.firstElementChild!.remove(); cap.textContent = p.say; g.sfx('page', { gain: .45 }); i++;
      const w = i <= 2 || N - i < 2 ? 2100 : Math.max(850, 2100 - Math.min(i, N - i) * 230); id = window.setTimeout(next, w); };
    e.addEventListener('pointerdown', (v) => { v.stopPropagation(); if (!(v.target as HTMLElement).closest('button')) next(); }); id = window.setTimeout(next, 1100);
  });
}

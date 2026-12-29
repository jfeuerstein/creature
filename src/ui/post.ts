// Things on paper that did not come from the keeper: the weekly newspaper, and the pages out of bottles.
import type { Game } from '../game'; import { esc, h } from './ui'; import { ICON } from './icons'; import { mmText } from './book';
import { CORRECTIONS, HEAD_FOR, HEADS, LEADERS, LETTERS, LOST, TIDES } from '../content/paper'; import { BOTTLES } from '../content/bottles'; import { CREATURE, low } from '../content/creatures'; import { SIGHT_TEXT } from '../content/sights'; import { SEA_TEXT } from '../content/sea'; import { SCENE } from '../content/words'; import { MARK_TEXT } from '../content/palsay';
import { sightPhoto } from '../sim/sights'; import { seaPhoto } from '../sim/sea'; import { fillPal, FRIEND, palPhoto } from '../sim/pals'; import * as Cal from '../sim/cal'; import * as Sim from '../sim/state';
const at = <T,>(l: T[], n: number) => l[((n % l.length) + l.length) % l.length];
/** a page of somebody else's handwriting. Resolves when it is put away */
function sheetOf(g: Game, cls: string, html: string, btn: string) { return new Promise<void>((done) => { const v = h('div', 'veil'), e = h('div', cls, html); const born = performance.now(); e.append(h('button', 'btn alt', esc(btn), () => { if (performance.now() - born < 350) return; g.sfx('page'); v.remove(); g.ui.open--; done(); })); v.append(e); g.ui.lay(v); g.sfx('page'); }); }

// -------------------------------------------------------------------- bottles
export const bottlesRead = (s: Sim.Save) => Math.min(BOTTLES.length, s.flags.bottles ?? 0);
export async function openBottle(g: Game, i: number, again = false) {
  const b = BOTTLES[i]; if (!b) return; if (!again) { g.sfx('pop', { pitch: .8 }); await g.wait(.25); }
  await sheetOf(g, 'page bottle', `<div class="lines"><p>${esc(b.t)}</p>${b.by ? `<p class="by">${esc(b.by)}</p>` : ''}</div>`, again ? 'Roll it up again' : 'Keep the page');
}
/** the next one in the order they were thrown */
export async function nextBottle(g: Game) { const s = g.save, i = bottlesRead(s); if (i >= BOTTLES.length) return; s.flags.bottles = i + 1; s.flags.bottleDay = s.day; s.today.news.push('bottle:' + i); await openBottle(g, i); g.touchSave(); }
export function bottleShelf(g: Game, body: HTMLElement, back: () => void, then: () => void = () => {}) { const n = bottlesRead(g.save); if (!n) return; body.append(h('div', 'big d', 'Out of bottles'), h('div', 'sub', `${n} page${n > 1 ? 's' : ''} so far, from people you have not met.`)); for (let i = n - 1; i >= 0; i--) { const b = BOTTLES[i]; body.append(h('button', 'item scrap', `<div><small>${esc(b.t.length > 74 ? b.t.slice(0, b.t.lastIndexOf(' ', 72)) + ' ...' : b.t)}</small>${b.by ? `<b>${esc(b.by)}</b>` : ''}</div>`, () => { back(); void openBottle(g, i, true).then(then); })); } }

// -------------------------------------------------------------------- the Slackwater Post
/** a new number is out every seventh day after the press first ran */
export const postDue = (s: Sim.Save) => Sim.built(s, 'printPress') && s.day - (s.flags.postDay ?? -99) >= 7;
interface Story { head: string; text: string; pic: number | string; cap: string }
/** the most particular thing the keeper did this week */
function story(g: Game, n: number): Story | null {
  const s = g.save, l = [...s.recent.filter((q) => q.d > s.day - 8), ...s.today.news.map((k) => ({ d: s.day, k }))].reverse(); const day = (d: number) => Cal.dateText(d).split(',')[0].split(' ')[0]; const f = (p: string) => l.find((q) => q.k.startsWith(p) && !(p === 'pal:' && q.k.endsWith(':0'))); const H = (k: keyof typeof HEAD_FOR, x: string) => at(HEAD_FOR[k], n).replaceAll('{x}', x); const says = (t: string) => `The keeper's log has it as follows: “${t.replace(/\.$/, '')}.”`;
  let q = f('pal:'); if (q) { const [, id, k] = q.k.split(':'), p = s.pals[id], fr = FRIEND[id]; if (p) return { head: H('friend', p.n), text: `The ${low(CREATURE[id].name)} ${MARK_TEXT[fr.mark]} was seen again on ${day(q.d)}. ${says(fillPal(fr.notes[+k - 1], p.n))}`, pic: palPhoto(id), cap: `${p.n}, who was not asked.` }; }
  q = f('sight:'); if (q) { const id = q.k.slice(6), t = SIGHT_TEXT[id]; if (t) return { head: H('sight', t.name), text: `It was over by the time that anybody else got there. ${says(at(t.say, q.d))}`, pic: sightPhoto(id), cap: 'What the keeper saw. Everybody else has seen this picture.' }; }
  q = f('sea:'); if (q) { const id = q.k.slice(4), t = SEA_TEXT[id]; if (t) return { head: H('sea', t.name), text: `Seen on ${day(q.d)}, from the rowing boat. ${says(at(t.say, q.d))}`, pic: seaPhoto(id), cap: 'Taken from a small boat, which was moving.' }; }
  q = f('door:'); if (q) { const t = SCENE['door.' + q.k.slice(5)]?.title ?? 'A Room'; return { head: H('door', t), text: 'Another doorway on the old street has been cleared of silt. The keeper went in with a lantern, and was some time, and came out, and asked whether there was any tea. There was.', pic: q.d, cap: 'The old street, at low water.' }; }
  q = f('record:'); if (q) { const [, id, mm] = q.k.split(':'); return { head: H('record', CREATURE[id].name), text: `It came to ${mmText(+mm)}, on ${day(q.d)}. The last one to hold the title was measured by the same keeper, with the same tape. It has been let go, and has told the others.`, pic: q.d, cap: 'Actual size, if you hold the page a long way off.' }; }
  const pot = s.pots.filter((p) => p.day > s.day - 9).sort((a, b) => b.score - a.score)[0]; if (pot) return { head: H('pot', pot.name), text: `It came out of the kiln this week, and is called that because the keeper says so. Hobb has looked at the bottom of it, and nodded. That is as high as it goes.`, pic: g.potPic(pot), cap: `${pot.name}, resting.` };
  return null;
}
export async function openPost(g: Game) {
  const s = g.save, fresh = postDue(s); if (fresh) { s.flags.postDay = s.day; s.flags.postN = (s.flags.postN ?? 0) + 1; } const n = Math.max(1, s.flags.postN ?? 1), i = n - 1, o = story(g, n);
  const names = 'SMTWTFS', w0 = Cal.dateOf(s.day).w; const tide = Array.from({ length: 7 }, (_, k) => { const b = Sim.bandsOn(s, k); return `<div><i style="height:${8 + b * 6}px"></i><b>${names[(w0 + k) % 7]}</b></div>`; }).join('');
  const lead = `<h3>${esc(at(HEADS, i))}</h3><p>${esc(at(LEADERS, i))}</p>`, letter = at(LETTERS, i);
  const top = o ? `<figure><img alt="" ${typeof o.pic === 'string' ? `src="${o.pic}"` : ''}><figcaption>${esc(o.cap)}</figcaption></figure><h2>${esc(o.head)}</h2><p class="first">${esc(o.text)}</p>` : `<h2>${esc(at(HEADS, i))}</h2><p class="first">${esc(at(LEADERS, i))}</p>`;
  const html = `<div class="scroll"><header><small>Established again by the keeper</small><h1 class="d">The Slackwater Post</h1><div class="rule"><span>No. ${n}</span><span>${esc(Cal.dateText(s.day))}</span><span>One glass, or an egg</span></div></header>${top}<div class="cols">${o ? lead : ''}<h4>Letters</h4><p>${esc(letter.t)}</p><p class="by">${esc(letter.by)}</p>${n > 1 ? `<h4>Corrections</h4><p>${esc(at(CORRECTIONS, i - 1))}</p>` : ''}<h4>Small notices</h4>${[0, 1, 2].map((k) => `<p class="ad">${esc(at(LOST, i * 3 + k))}</p>`).join('')}</div><div class="tides"><h4>How far out, this week</h4><div class="bars">${tide}</div><p class="by">${esc(at(TIDES, i))} <br>Wick, the lighthouse</p></div>${fresh && o ? `<p class="fee">For the story: ${ICON.glass} 12</p>` : ''}</div>`;
  const p = sheetOf(g, 'page news', html, 'Fold it up'); const im = g.ui.root.querySelector<HTMLImageElement>('.news figure img'); if (o && im && typeof o.pic === 'number') { const u = await g.photo(o.pic); if (u) im.src = u; else im.closest('figure')?.remove(); } await p; if (fresh && o) g.gain(12, innerWidth / 2, innerHeight * .5); g.touchSave();
}

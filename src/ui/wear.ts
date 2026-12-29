// The hat rail outside, and the mirror at home.
import type { Game } from '../game'; import { WEAR, FIRST_WEAR, type Slot, type Wear } from '../content/wear'; import * as W from '../sim/wear'; import { keeperIn, lookKey } from '../scenes/dress'; import { DYES, FACE, HAIR, SKINS, faceOf, swapFace, type Look } from '../content/face'; import { has, Actor } from '../render/models'; import { esc, h } from './ui';
const FIRST = Object.values(FIRST_WEAR); const ready = (w: Wear) => w.slot === 'coat' || FIRST.includes(w.id) || has(w.id);
/** the keeper in the mirror, from the waist up for a hat, whole for a coat */
const me = (g: Game, extra: Record<string, string> = {}, yaw = -.35) => g.por.get(lookKey(g.save, extra) + yaw, { obj: () => keeperIn(g.save, extra), yaw, pitch: .12, zoom: 1, show: ['mouth_smile'] });
/** a thing on its own; a coat has to have somebody in it */
export const wearPic = (g: Game, w: Wear) => w.slot !== 'coat' && !FIRST.includes(w.id) ? g.por.get(w.id, { obj: () => new Actor(w.id), yaw: -.5, pitch: .22 }) : g.por.get('coat:' + w.id, { obj: () => keeperIn(g.save, { ...FIRST_WEAR, [w.slot]: w.id }), yaw: -.35, pitch: .16, zoom: 1.12 });
export function openRail(g: Game) {
  const s = g.save, l = W.rail(s).filter(ready); if (!l.length) { g.ui.toast('The pegs are empty.'); return; } let on = l.find((w) => !W.owns(s, w.id)) ?? l[0];
  g.ui.sheet('The hat rail', l.every((w) => W.owns(s, w.id)) ? 'Nothing left today. There will be something else tomorrow.' : 'Glass goes in the biscuit tin. Something else tomorrow.', (b, close) => {
    const draw = () => { b.innerHTML = ''; const own = W.owns(s, on.id), dear = on.glass > s.glass && !own; b.append(h('div', 'mirror', `<img src="${me(g, { [on.slot]: on.id })}" alt=""><i class="slip">${esc(on.slip)}</i>`));
      const row = h('div', 'pegs'); for (const w of l) { const c = h('button', 'cell' + (w === on ? ' on' : ''), `<img src="${wearPic(g, w)}" alt=""><span>${esc(w.name)}</span>${W.owns(s, w.id) ? `<div class="n">✓</div>` : ''}`, () => { on = w; g.sfx('tap'); draw(); }); row.append(c); } if (l.length > 1) b.append(row); else b.append(h('p', 'center d', esc(on.name)));
      const go = h('button', 'btn', own ? s.on[on.slot] === on.id ? 'You have it on' : 'Put it on' : on.glass ? `Put ${on.glass} glass in the tin` : 'Take it. It has your name on it', () => { if (!own) { if (!W.buyWear(s, on.id)) return; g.sfx(on.glass ? 'coin' : 'star'); } else g.sfx('pop'); W.putOn(s, on.id); g.dressed(); if (l.every((w) => W.owns(s, w.id))) close(); else { on = l.find((w) => !W.owns(s, w.id)) ?? on; draw(); } }) as HTMLButtonElement; go.disabled = dear || own && s.on[on.slot] === on.id; b.append(go); if (dear) b.append(h('p', 'center dim', `${on.glass - s.glass} more glass. It may come round again.`)); }; draw();
  }, { fit: true });
}
type Part = 'face' | 'hair'; const faceKey = (o: Look) => [o.skin, o.hair, o.dye, o.face].join();
/** a face is chosen bareheaded, so that it can be seen */
const near = (g: Game, extra: Partial<Look> = {}) => g.por.get(lookKey(g.save, { hat: '', ...extra }) + 'near', { obj: () => keeperIn(g.save, { hat: '', ...extra }), yaw: -.32, pitch: .17, at: ['head', .3, .66], show: ['mouth_smile'] });
/** what each choice looked like last, to stand in while its new picture is being made */
const last = new Map<string, string>();
/** colors of clay, and under them everything that can be done with it, on your own head. Pictures are made one a frame. */
function faceBox(g: Game, b: HTMLElement, tab: Part, again: () => void) {
  const s = g.save, hair = tab === 'hair', dots = h('div', 'dots'), set = (o: Partial<Look>) => { Object.assign(s.on, o); g.sfx('pop'); g.dressed(); again(); };
  for (const [k, v] of Object.entries(hair ? DYES : SKINS)) { const c = h('button', 'daub' + ((hair ? s.on.dye ?? 'chestnut' : s.on.skin ?? 'sand') === k ? ' on' : ''), '', () => set(hair ? { dye: k } : { skin: k })); c.style.background = v[1]; c.setAttribute('aria-label', v[0]); dots.append(c); } b.append(dots);
  const gr = h('div', 'grid four'), jobs: (() => void)[] = []; const cell = (k: string, nm: string, on: boolean, look: Partial<Look>, go: () => void) => { const c = h('button', 'cell head' + (on ? ' on' : ''), `<img alt=""><span>${nm}</span>`, go), im = c.querySelector('img')!; const was = last.get(k); if (was) im.src = was; else im.style.visibility = 'hidden'; jobs.push(() => { const u = near(g, look); last.set(k, u); im.src = u; im.style.visibility = ''; }); gr.append(c); };
  if (hair) for (const [k, nm] of HAIR.filter(([k]) => k === 'mop' || has(k))) cell(k, nm, (s.on.hair ?? 'mop') === k, { hair: k }, () => set({ hair: k })); else for (const [k, nm] of FACE.filter(([k]) => has(k))) cell(k, nm, faceOf(s.on).includes(k), { face: k }, () => set({ face: swapFace(s.on, k) }));
  b.append(gr); const step = () => { if (!gr.isConnected) return; const j = jobs.shift(); if (!j) return; j(); requestAnimationFrame(step); }; requestAnimationFrame(step);
}
const pick = <T,>(l: readonly T[]) => l[Math.floor(Math.random() * l.length)];
/** somebody else entirely */
function anybody(): Partial<Look> { const f: string[] = []; const o: Look = { hat: '', neck: '', coat: '' }; for (let i = 0; i < 2; i++) if (Math.random() < .55) { o.face = swapFace(o, pick(FACE)[0]); } f.push(o.face ?? ''); return { skin: pick(Object.keys(SKINS)), hair: pick(HAIR)[0], dye: pick(Object.keys(DYES)), face: f[0] }; }
/** the first page of the log: who is keeping it */
export function openLikeness(g: Game) {
  return new Promise<void>((done) => { let tab: Part = 'face'; g.save.flags.faced = g.save.day; g.save.flags.faceWas = 1; g.ui.sheet('Page one', 'There is a space for a picture of the keeper.', (b, close) => { const draw = () => { b.innerHTML = ''; b.append(h('div', 'likeness', `<img src="${near(g)}" alt="You"><i>The keeper, from life</i>`)); const t = h('div', 'tabs'); for (const [k, nm] of [['face', 'Face'], ['hair', 'Hair']] as [Part, string][]) t.append(h('button', k === tab ? 'on' : '', nm, () => { tab = k; g.sfx('tap'); draw(); })); b.append(t); faceBox(g, b, tab, draw); const f = h('div', 'foot'); f.append(h('button', 'btn alt', 'Somebody else', () => { Object.assign(g.save.on, anybody()); g.sfx('pop'); g.dressed(); draw(); }), h('button', 'btn', "That's me", close)); b.append(f); }; draw(); }, { noX: true, onClose: () => { g.por.forget('near'); done(); } }); });
}
export function openWear(g: Game) {
  const s = g.save; const T_: [Slot | Part, string][] = [['face', 'Face'], ['hair', 'Hair'], ['hat', 'Hats'], ['neck', 'Neck'], ['coat', 'Coats']]; let tab: Slot | Part = s.flags.faced ? 'hat' : 'face'; s.flags.faced ??= s.day; const n = WEAR.filter((w) => W.owns(s, w.id)).length, was = faceKey(s.on);
  g.ui.sheet('The mirror', `${n} of ${WEAR.length} things to put on`, (b) => { const draw = () => { b.innerHTML = ''; const own = tab === 'face' || tab === 'hair'; b.append(h('div', 'mirror', `<img src="${own ? near(g) : me(g)}" alt="">`)); const t = h('div', 'tabs'); for (const [k, nm] of T_) t.append(h('button', k === tab ? 'on' : '', nm, () => { tab = k; g.sfx('tap'); draw(); })); b.append(t); if (tab === 'face' || tab === 'hair') { faceBox(g, b, tab, draw); return; }
      const gr = h('div', 'grid four'); if (tab !== 'coat') { const k = tab; gr.append(h('button', 'cell none' + (s.on[k] === '' ? ' on' : ''), '<b>&#8211;</b><span>Nothing</span>', () => { Object.assign(s.on, { [k]: '' }); g.sfx('pop'); g.dressed(); draw(); })); } for (const w of WEAR.filter((w) => w.slot === tab && W.owns(s, w.id) && ready(w))) gr.append(h('button', 'cell' + (s.on[tab] === w.id ? ' on' : ''), `<img src="${wearPic(g, w)}" alt=""><span>${esc(w.name)}</span>`, () => { W.putOn(s, w.id); g.sfx('pop'); g.dressed(); draw(); })); b.append(gr);
      const deeds = WEAR.filter((w) => w.slot === tab && w.deed && !W.owns(s, w.id)); if (deeds.length) { b.append(h('div', 'big d mt', 'Not for sale')); for (const w of deeds) b.append(g.ui.item({ icon: 'gift', title: w.deed!, sub: 'and something turns up on the rail with your name on it' })); } const left = WEAR.filter((w) => w.slot === tab && !w.deed && !W.owns(s, w.id)).length; if (left) b.append(h('p', 'center dim', `${left} more will hang on the rail, one day or another.`)); }; draw(); }, { onClose: () => { g.por.forget('near'); if (faceKey(s.on) !== was) s.flags.newFace = s.day; } });
}


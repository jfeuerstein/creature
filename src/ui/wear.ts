// The hat rail outside, and the mirror at home.
import type { Game } from '../game'; import { WEAR, FIRST_WEAR, type Slot, type Wear } from '../content/wear'; import * as W from '../sim/wear'; import { keeperIn, lookKey } from '../scenes/dress'; import { has, Actor } from '../render/models'; import { esc, h } from './ui';
const FIRST = Object.values(FIRST_WEAR); const ready = (w: Wear) => w.slot === 'coat' || FIRST.includes(w.id) || has(w.id);
/** the keeper in the mirror, from the waist up for a hat, whole for a coat */
const me = (g: Game, extra: Record<string, string> = {}, yaw = -.35) => g.por.get(lookKey(g.save, extra) + yaw, { obj: () => keeperIn(g.save, extra), yaw, pitch: .12, zoom: 1, show: ['mouth_smile'] });
/** a thing on its own; a coat has to have somebody in it */
const pic = (g: Game, w: Wear) => w.slot !== 'coat' && !FIRST.includes(w.id) ? g.por.get(w.id, { obj: () => new Actor(w.id), yaw: -.5, pitch: .22 }) : g.por.get('coat:' + w.id, { obj: () => keeperIn(g.save, { ...FIRST_WEAR, [w.slot]: w.id }), yaw: -.35, pitch: .16, zoom: 1.12 });
export function openRail(g: Game) {
  const s = g.save, l = W.rail(s).filter(ready); if (!l.length) { g.ui.toast('The pegs are empty.'); return; } let on = l.find((w) => !W.owns(s, w.id)) ?? l[0];
  g.ui.sheet('The hat rail', l.every((w) => W.owns(s, w.id)) ? 'Nothing left today. There will be something else tomorrow.' : 'Glass goes in the biscuit tin. Something else tomorrow.', (b, close) => {
    const draw = () => { b.innerHTML = ''; const own = W.owns(s, on.id), dear = on.glass > s.glass && !own; b.append(h('div', 'mirror', `<img src="${me(g, { [on.slot]: on.id })}" alt=""><i class="slip">${esc(on.slip)}</i>`));
      const row = h('div', 'pegs'); for (const w of l) { const c = h('button', 'cell' + (w === on ? ' on' : ''), `<img src="${pic(g, w)}" alt=""><span>${esc(w.name)}</span>${W.owns(s, w.id) ? `<div class="n">✓</div>` : ''}`, () => { on = w; g.sfx('tap'); draw(); }); row.append(c); } if (l.length > 1) b.append(row); else b.append(h('p', 'center d', esc(on.name)));
      const go = h('button', 'btn', own ? s.on[on.slot] === on.id ? 'You have it on' : 'Put it on' : on.glass ? `Put ${on.glass} glass in the tin` : 'Take it. It has your name on it', () => { if (!own) { if (!W.buyWear(s, on.id)) return; g.sfx(on.glass ? 'coin' : 'star'); } else g.sfx('pop'); W.putOn(s, on.id); g.dressed(); if (l.every((w) => W.owns(s, w.id))) close(); else { on = l.find((w) => !W.owns(s, w.id)) ?? on; draw(); } }) as HTMLButtonElement; go.disabled = dear || own && s.on[on.slot] === on.id; b.append(go); if (dear) b.append(h('p', 'center dim', `${on.glass - s.glass} more glass. It may come round again.`)); }; draw();
  }, { fit: true });
}
export function openWear(g: Game) {
  const s = g.save; const T_: [Slot, string][] = [['hat', 'Hats'], ['neck', 'Neck'], ['coat', 'Coats']]; let tab: Slot = 'hat'; const n = WEAR.filter((w) => W.owns(s, w.id)).length;
  g.ui.sheet('The mirror', `${n} of ${WEAR.length} things to put on`, (b) => { const draw = () => { b.innerHTML = ''; b.append(h('div', 'mirror', `<img src="${me(g)}" alt="">`)); const t = h('div', 'tabs'); for (const [k, nm] of T_) t.append(h('button', k === tab ? 'on' : '', nm, () => { tab = k; g.sfx('tap'); draw(); })); b.append(t);
      const gr = h('div', 'grid four'); for (const w of WEAR.filter((w) => w.slot === tab && W.owns(s, w.id) && ready(w))) gr.append(h('button', 'cell' + (s.on[tab] === w.id ? ' on' : ''), `<img src="${pic(g, w)}" alt=""><span>${esc(w.name)}</span>`, () => { W.putOn(s, w.id); g.sfx('pop'); g.dressed(); draw(); })); b.append(gr);
      const deeds = WEAR.filter((w) => w.slot === tab && w.deed && !W.owns(s, w.id)); if (deeds.length) { b.append(h('div', 'big d mt', 'Not for sale')); for (const w of deeds) b.append(g.ui.item({ icon: 'gift', title: w.deed!, sub: 'and something turns up on the rail with your name on it' })); } const left = WEAR.filter((w) => w.slot === tab && !w.deed && !W.owns(s, w.id)).length; if (left) b.append(h('p', 'center dim', `${left} more will hang on the rail, one day or another.`)); }; draw(); });
}


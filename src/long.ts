// The long run, as the player meets it: the order book, Dr. Quill's question, postcards, ordinary days, dates, and what is coming up.
import * as T from 'three';
import type { Game } from './game'; import { CREATURE, CREATURES } from './content/creatures'; import { MACHINES } from './content/goods'; import { FROM, OCC_TEXT, ORDERS, ORDINARY, PAINT_TEXT, STUDY, WORK_TEXT } from './content/more'; import type { Line } from './content/script'; import { SCENE } from './content/words'; import { PADS, PAINTS, PAINT_HEX, STANDS } from './content/works';
import * as Cal from './sim/cal'; import * as L from './sim/long'; import { inSeason, zoneOpen } from './sim/plan'; import { Rng, hash } from './sim/rng'; import * as Sim from './sim/state'; import type { Loot, Pot } from './sim/state'; import { Doorway } from './scenes/doorway'; import { SHAPE } from './scenes/wheel'; import { ICON } from './ui/icons'; import { esc, h, type El } from './ui/ui';
const cap = (x: string) => x[0].toUpperCase() + x.slice(1); const an = (x: string) => (/^[aeiou]/i.test(x) ? 'an ' : 'a ') + x; const inDays = (n: number) => (n <= 0 ? 'today' : n === 1 ? 'tomorrow' : `in ${n} days`);
const PLACE: Record<string, string> = { tideHouse: 'The Tide House roof', postOffice: 'The post office roof', workshop: 'The workshop roof', study: 'The library roof', cafe: 'The café roof', lighthouse: 'The lighthouse stripes' };
/** what there is to see when somebody sends you to look */
export const LOOKS: Record<string, string> = {
  'bram.f8': 'The post is perfectly straight. It has a dent in it, at about the height of a lean.', 'hobb.f3': 'You stand on the third step. Nothing. You stand on it harder. Nothing, but harder.', 'hobb.f8': 'It is flat on top. Not a bit flat. Flat, like something that has been sat on.', 'ines.f7': 'There it is. There is a light on and a table out, and it is exactly where it should be.', 'june.f5': 'The lamp is on. You turn round quickly, to catch it out, and it is still on.',
  'otto.f6': 'You jump on it with both feet. The step does not move. A gull does.', 'pell.f5': 'One parcel, half tied, with a brick on top so that it stays. The brick has also been addressed.', 'quill.f3': 'Tick. Tick-tick. It is barnacles, all along the wall, shutting their doors.', 'smalls.f1': 'Mussels. Behind those, mussels. You go on looking for a while, to be fair to them.', 'wick.f2': 'Four dry, nine wet, and one that has not decided.',
};
export const TOTAL = L.ALL_WORKS.length; const BUILD: Record<string, string> = PLACE;
export interface Soon { d: number; t: string; sub: string; icon: string }
export class Long {
  constructor(private g: Game) {} private get s() { return this.g.save; }
  private pick(l: string[], salt: string) { return l.length ? new Rng(hash(this.s.seed, this.s.day, salt)).pick(l) : ''; }

  // ------------------------------------------------------------ what is coming
  soon(): Soon[] {
    const s = this.s, g = this.g, out: Soon[] = []; const add = (d: number, t: string, sub: string, icon: string) => void out.push({ d, t, sub, icon });
    if (s.doors < 24 && s.days >= 4) for (let i = 1; i <= 34; i++) if (Sim.bandsOn(s, i) >= 7 && s.day + i - s.doorDay >= 9) { add(i, `A new doorway on the old street`, `${cap(inDays(i))}, when the water goes right out`, 'door'); break; }
    for (const w of Sim.NEIGHBORS) { const i = (Sim.ARRIVE[w] ?? 1) - s.days; if (i > 0 && i <= 9) { add(i, 'Somebody new on the hill', cap(inDays(i)), 'talk'); break; } }
    const o = L.occNext(s); if (o && o.in <= 30 && OCC_TEXT[o.o.id]) add(o.in, OCC_TEXT[o.o.id].name, cap(inDays(o.in)) + '. ' + OCC_TEXT[o.o.id].board, 'gift');
    const m = Sim.currentMachine(s); if (m) { const n = s.parts[m] ?? 0, have = s.got.some((q) => q.startsWith(m + ':')); add(have ? 0 : 3, `${g.text.mach(m).name}: ${n} of 5`, have ? 'You have a part for it. Take it over.' : `Next: ${g.text.mach(m).parts[n]?.toLowerCase()}. It will wash up.`, 'gear'); }
    const leave = [6, 12, 20].map((k) => [k, CREATURES.filter((c) => !s.cre[c.id] && zoneOpen(s, c.zone) && inSeason(c, s.day) && !inSeason(c, s.day + k)).length]).find((x) => x[1] > 0); if (leave) add(leave[0] - 2, `${leave[1] === 1 ? 'One animal' : leave[1] + ' animals'} you have not met will soon move on`, `Within ${leave[0]} days. They come back every year.`, 'sweep');
    if (s.study) { const q = s.study, miss = [!q.small && 'a small one', !q.large && 'a large one', !q.calm && 'one that never notices you'].filter(Boolean); add(miss.length ? 2 : 0, miss.length ? `For Dr. Quill: ${CREATURE[q.id].name.toLowerCase()}` : 'Dr. Quill is ready for your answer', miss.length ? 'Still wanted: ' + miss.join(', ') : `About the ${CREATURE[q.id].name.toLowerCase()}`, 'log'); }
    for (const a of this.orders()) add(L.potFor(s, a) ? 0 : 4, `${cap(this.wants(a))}`, L.potFor(s, a) ? `You have one. Pell will post it to ${FROM[ORDERS[a.i].from] ?? 'the mainland'}.` : `For ${FROM[ORDERS[a.i].from] ?? 'the mainland'}. No hurry.`, 'wheel');
    const mon = [1, 2, 3, 4, 5, 6, 7].find((i) => L.monday(s.day + i))!; if (s.days + mon >= L.BOOK_DAY && s.works.length < TOTAL) add(mon, "A new page in Hobb's order book", cap(inDays(mon)), 'coin');
    const wed = [1, 2, 3, 4, 5, 6, 7].find((i) => Cal.dateOf(s.day + i).w === 3)!; if (s.days > 1) add(wed + .5, "Marguerite's barge", cap(inDays(wed)), 'boat');
    const S = Cal.season(s.day); for (let i = 1; i <= 16; i++) if (Cal.season(s.day + i) !== S) { add(i, `${Cal.SEASON_NAME[Cal.season(s.day + i)]} begins`, cap(inDays(i)), 'star'); break; }
    return out.sort((a, b) => a.d - b.d);
  }
  /** three lines for the end of a day: near, far, and something you are in the middle of */
  hooks(): Soon[] { const l = this.soon().filter((x) => x.d > 0); const near = l.find((x) => x.icon !== 'coin' && x.icon !== 'boat') ?? l[0]; const far = [...l].reverse().find((x) => x !== near && ['door', 'gift', 'talk', 'star', 'sweep'].includes(x.icon)); const mid = l.find((x) => x !== near && x !== far && ['gear', 'log', 'wheel'].includes(x.icon)) ?? l.find((x) => x !== near && x !== far); return [near, mid, far].filter((x): x is Soon => !!x); }
  rows(b: El, l: Soon[]) { for (const x of l) b.append(this.g.ui.item({ icon: x.icon, title: x.t, sub: x.sub })); }
  morning(m: Sim.Morning): string[] { const w = m.week, o = L.occToday(this.s), out: string[] = []; if (o && OCC_TEXT[o.id]) out.push(`Today: ${OCC_TEXT[o.id].name}`); if (L.roomToday(this.s)) out.push('The old street is out of the water'); if (w?.study) out.push('Dr. Quill has a question'); if (w?.page) out.push("A new page in Hobb's order book"); if (w?.order !== null && w?.order !== undefined) out.push('A postcard from the mainland'); return out; }

  // ------------------------------------------------------------ Hobb's order book
  name(id: string) { const [k, b, n] = id.split(':'); return k === 'stand' ? 'A stand for one of your pots' : k === 'paint' ? `${PLACE[b]}: ${PAINT_TEXT[b]?.[+n] ?? 'a new color'}` : WORK_TEXT[id]?.[0] ?? id; }
  note(id: string) { const [k] = id.split(':'); return k === 'stand' ? 'With something growing in it, whatever the season has.' : k === 'paint' ? 'Two coats. You can have the old color back any time.' : WORK_TEXT[id]?.[1] ?? ''; }
  pic(id: string) { const g = this.g, [k, b, n] = id.split(':'); return k === 'stand' ? g.por.get('potStand', { pitch: .3 }) : k === 'paint' ? `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 60"><path d="M14 20q16-7 32 0l-3 30q-13 6-26 0z" fill="#E9DDC4"/><ellipse cx="30" cy="20" rx="16" ry="5.5" fill="${PAINT_HEX[b][+n]}"/><path d="M40 22q3 12-1 19-4-2-3-18z" fill="${PAINT_HEX[b][+n]}"/><path d="M14 19Q30-6 46 19" fill="none" stroke="#7C7F86" stroke-width="2.4"/></svg>`)}` : g.por.get(id, { pitch: .3, yaw: .35 }); }
  count() { return this.s.works.length; }
  /** the top of the works board */
  page(b: El, close: () => void) {
    const s = this.s, g = this.g; if (s.days < L.BOOK_DAY || !s.page) { b.append(h('p', 'note', s.days < L.BOOK_DAY ? `Hobb is drawing up an order book for the street. First page in ${L.BOOK_DAY - s.days} days.` : '')); return; }
    const left = s.page.offer.filter((x) => !s.works.includes(x)); b.append(h('div', 'big d mt', "This week in Hobb's order book"), h('div', 'sub', `${this.count()} of ${TOTAL} pieces for the street. What you leave comes round again.`)); if (!left.length) b.append(h('p', 'note', s.works.length >= TOTAL ? 'Every page is done. Hobb has bought a new pencil anyway.' : 'That is the whole page. There will be a new one on Monday.'));
    for (const id of left) { const n = L.workGlass(id), pend = s.pend.includes('wk:' + id); b.append(g.ui.item({ img: this.pic(id), title: this.name(id), sub: pend ? 'Hobb is on it. Ready in the morning.' : this.note(id), cost: pend ? '' : n, dis: pend || s.glass < n, act: () => { if (!L.buyWork(s, id)) return; g.sfx('coin'); g.sfx('fit'); close(); g.touchSave(); g.ui.toast('Hobb will have it up by morning'); } })); }
    if (s.works.some((x) => !x.startsWith('stand'))) b.append(h('button', 'btn alt mt', 'Arrange the street', () => { close(); this.arrange(); }));
  }
  /** every spot and roof with something owned for it: tap to change what is there */
  arrange() {
    const s = this.s, g = this.g; g.ui.sheet('Arrange the street', 'Tap to change what stands where. Hobb does not mind.', (b) => { const draw = () => { b.innerHTML = ''; for (const p of PADS) { const own = p.at.filter((x) => s.works.includes(x)); if (!own.length) continue; const now = s.pads[p.id]; b.append(g.ui.item({ img: now ? this.pic(now) : undefined, icon: 'gift', title: p.name, sub: now ? this.name(now) : 'Nothing there', act: () => { const l = [...own, '']; const i = l.indexOf(now ?? ''); s.pads[p.id] = l[(i + 1) % l.length]; g.sfx('fit'); g.touchSave(); draw(); } })); }
      for (const k of Object.keys(PAINTS)) { const own = [0, 1, 2].filter((i) => s.works.includes(`paint:${k}:${i}`)); if (!own.length) continue; const now = s.paint[k] ?? -1; b.append(g.ui.item({ img: now >= 0 ? this.pic(`paint:${k}:${now}`) : undefined, icon: 'home', title: BUILD[k], sub: now >= 0 ? PAINT_TEXT[k]?.[now] ?? 'A new color' : 'The color it always was', act: () => { const l = [-1, ...own]; s.paint[k] = l[(l.indexOf(now) + 1) % l.length]; g.sfx('fit'); g.touchSave(); draw(); } })); } }; draw(); }, { onClose: () => { if (g.mode === g.shore) g.shore.refresh(); } });
  }
  async useWork(id: string) { const g = this.g; if (g.busy) return; const x = WORK_TEXT[id]; g.sfx('calm'); const w = x?.[2], here = w && Sim.here(this.s, w); if (here && this.s.flags['uw:' + id] !== this.s.day) { this.s.flags['uw:' + id] = this.s.day; Sim.person(this.s, w).heart += 1; } await g.scene([{ k: 'note', t: x?.[3] ?? 'It is exactly where it should be.' } as Line]); g.touchSave(); }
  freePots() { const s = this.s; return Sim.homePots(s).filter((p) => !s.stands.includes(p.id)); }
  async stand(i: number) { const s = this.s, g = this.g; if (g.busy) return; const now = s.pots.find((p) => p.id === s.stands[i]); if (!this.freePots().length && !now) { g.ui.toast('It wants a pot. You will have to make one.'); return; } if (now) { const k = await g.ui.ask(null, `${now.name} is doing well out here.`, ['Try another pot', 'Take it home', 'Leave it']); if (k === 2) return; if (k === 1) { s.stands[i] = null; g.shore.refresh(); g.touchSave(); return; } } const p = await g.choosePot('Which pot?', 'It stays yours. It just gets more weather.'); if (!p) return; const at = s.stands.indexOf(p.id); if (at >= 0) s.stands[at] = null; while (s.stands.length <= i) s.stands.push(null); s.stands[i] = p.id; Sim.unshelf(s, 'pot:' + p.id); g.sfx('fit'); g.shore.refresh(); g.shore.puff(STANDS[i][0], g.shore.groundAt(...STANDS[i]) + 1, STANDS[i][1], 8, '#8CA35A'); g.touchSave(); }

  // ------------------------------------------------------------ Dr. Quill
  mark(who: string): 'gold' | 'favor' | null { const s = this.s, q = s.study; if (who === 'pell' && this.orders().some((o) => L.potFor(s, o))) return 'gold'; if (who !== 'quill' || !q) return null; return L.studied(q) >= 3 ? 'gold' : s.flags.studyTold !== q.day ? 'favor' : null; }
  /** true when she had something to say about it */
  async quill(): Promise<boolean> {
    const s = this.s, g = this.g, q = s.study; if (!q) return false; const a = 'the ' + CREATURE[q.id].name.toLowerCase(), say = (t: string, mood?: string): Line => ({ k: 'say', who: 'quill', mood, t: t.replace(/\{a\}/g, a).replace(/\{A\}/g, cap(a)) } as Line);
    if (L.studied(q) >= 3) { const x = L.question(s, (id) => g.text.c(id).habit); if (!x) return false; await g.scene([say(this.pick(STUDY.ready, 'ready') || 'You have looked? Good. Then tell me.')], 'quill'); const i = await g.ui.ask('Dr. Quill', cap(a) + '. Which of these is true of it?', x.opts); const ok = i === x.right; g.sfx(ok ? 'star' : 'back'); await g.scene([say(this.pick(ok ? STUDY.right : STUDY.wrong, 'said') || (ok ? 'Quite so. I was testing you.' : 'Not that one. No matter.'), ok ? 'grin' : 'flat'), ...(ok ? [] : [say(x.opts[x.right])])], 'quill'); const n = L.givePlate(s, ok); g.sfx('fanfare'); g.newLog++; await g.ui.card(`${g.heroOf(q.id, true)}<div class="kind">A plate for the book</div><h2 class="d">${esc(CREATURE[q.id].name)}</h2><p>Plate ${Object.keys(s.plates).length} of ${CREATURES.length}, colored in by hand. She has let you do the eyes.</p><div class="facts"><div class="tag">${ICON.glass}${n}</div></div>`); g.stamp('favor'); g.after(); return true; }
    if (s.flags.studyTold !== q.day) { s.flags.studyTold = q.day; await g.scene([say(this.pick(STUDY.ask, 'ask') || 'I have a question about {a}.'), { k: 'note', t: `She wants three good looks at ${a}: a small one, a large one, and one that never notices you.` } as Line], 'quill'); g.sfx('quest'); g.after(); return true; }
    if (s.flags.studyAgain !== s.day && STUDY.again.length) { s.flags.studyAgain = s.day; await g.scene([say(this.pick(STUDY.again, 'again'))], 'quill'); g.after(); return true; } return false;
  }
  partTag(id: string, part: 'small' | 'large' | 'calm' | null) { const q = this.s.study; if (!part || !q || q.id !== id) return ''; return `<div class="tag g">For Dr. Quill: ${L.studied(q)} of 3</div>`; }

  // ------------------------------------------------------------ postcards
  orders() { return this.s.orders.filter((o) => ORDERS[o.i] && !this.s.mail.includes('order:' + o.i)); }
  glazeWords(k: string) { const [a, b] = k.split('+'); return this.s.glazes[k] ? this.g.text.glaze(k).name : `${this.g.text.ing(a).name.toLowerCase()} and ${this.g.text.ing(b).name.toLowerCase()}`; }
  wants(o: L.Asked) { return `${an(ORDERS[o.i].shape)} in ${this.glazeWords(o.glaze)}`; }
  wanted() { const o = this.orders().find((o) => !L.potFor(this.s, o)); return o ? { name: FROM[ORDERS[o.i].from] ?? 'Somebody', shape: ORDERS[o.i].shape as string, glaze: o.glaze } : null; }
  /** the kinds of post that are not letters */
  async mail(id: string, more: boolean): Promise<boolean> {
    const g = this.g, [k, n] = id.split(':'), o = ORDERS[+n]; if (k !== 'order' && k !== 'reply') return false; if (!o) return true; g.sfx('letter'); const from = FROM[o.from] ?? ''; const a = this.s.orders.find((x) => x.i === +n);
    if (k === 'order' && a) await g.ui.card(`<div class="kind">A postcard from the mainland</div><p class="note" style="font-size:19px">${esc(o.ask)}</p><p class="note">${esc(from)}</p><div class="facts"><div class="tag t">${esc(cap(this.wants(a)))}</div></div><p class="dim" style="font-size:14px">Any time will do. Pell will post it for you.</p>`, [{ t: more ? 'Next' : 'Pin it over the wheel' }]);
    if (k === 'reply') await g.ui.card(`<div class="kind">A postcard from the mainland</div><p class="note" style="font-size:19px">${esc(o.thanks)}</p><p class="note">${esc(from)}</p>`, [{ t: more ? 'Next' : 'Keep it' }]); return true;
  }
  /** what Pell can send today */
  toSend() { const s = this.s; return this.orders().map((o) => ({ o, p: L.potFor(s, o) })).filter((x): x is { o: L.Asked; p: Pot } => !!x.p); }
  async send(o: L.Asked, p: Pot) { const s = this.s, g = this.g, x = ORDERS[o.i]; const n = L.sendOrder(s, o, p); g.sfx('coin'); g.stamp('favor'); await g.ui.card(`<div class="center"><img src="${g.potPic(p)}" alt="" style="height:130px"></div><div class="kind">In the post</div><h2 class="d">${esc(p.name)}</h2><p>To ${esc(FROM[x.from] ?? 'the mainland')}. Pell has written FRAGILE on it four times, once on each side of the bow.</p><div class="facts"><div class="tag">${ICON.glass}${n}</div></div>`); g.after(); }

  // ------------------------------------------------------------ the old street again
  room() {
    const s = this.s, g = this.g, n = L.roomToday(s); if (!n || g.busy) return; const [a, b, c] = ORDINARY[n - 1] ?? ['', '', '']; g.sfx('door'); const set = new Doorway(g, n, [a, b, c], async () => { const r = L.backIn(s, n); g.sfx('star'); if (r.first) g.newLog++; for (const l of r.loot) Sim.take(s, l); const what = (l: Loot) => (l.k === 'glass' ? `<div class="tag">${ICON.glass}${l.n}</div>` : l.k === 'ing' ? `<div class="tag">${esc(g.text.ing(l.id).name)}, ${l.n}</div>` : `<div class="tag g">${esc(g.text.find(l.id).name)}</div>`);
      await g.ui.card(`<div class="kind">${r.first ? 'An ordinary day' : 'Back in the same room'}</div><h2 class="d">${esc(SCENE['door.' + n]?.title ?? 'A room')}</h2><p>${r.first ? `Written down. ${Object.keys(s.rooms).length} of 24 ordinary days.` : 'It has not moved. You look behind things this time.'}</p><div class="facts">${r.loot.map(what).join('')}</div>`, [{ t: 'Up to the light' }]); const f = r.loot.find((l) => l.k === 'find'); if (f) await g.findCard(f.id); g.leaveClose(true); }, true); void g.go(set);
  }

  // ------------------------------------------------------------ dates
  occ() { return L.occToday(this.s); }
  when(o: L.Occ): { at: [number, number]; ok: boolean } { const s = this.s; if (o.night) return { at: o.at, ok: s.clock >= .6 || s.tide === 'night' }; if (o.low && !(s.clock < Sim.LOW_END - .02 && s.tide === 'day')) return { at: [-1.6, -2.4], ok: true }; return { at: o.at, ok: true }; }
  /** who is in today's scene, and so ought to be standing there */
  cast(o: L.Occ) { const sc = this.sceneOf(o); const w = new Set<string>(); const walk = (ls: Line[]) => { for (const l of ls) { if (l.k === 'say') w.add(['dot', 'tuck', 'fen'].includes(l.who) ? 'smalls' : l.who); if (l.k === 'ask') l.opts.forEach((x) => walk(x.then)); } }; if (sc) walk(sc.lines); return [...w]; }
  private sceneOf(o: L.Occ) { return (this.s.occ[o.id] && SCENE['occ2.' + o.id]) || SCENE['occ.' + o.id]; }
  async date(o: L.Occ) { const s = this.s, g = this.g; if (g.busy) return; const sc = this.sceneOf(o), x = OCC_TEXT[o.id], w = this.when(o); const at = new T.Vector3(w.at[0], g.shore.groundAt(...w.at), w.at[1]); if (sc) await g.scene(sc.lines, o.lead, { at }); for (const p of this.cast(o)) Sim.person(s, p).heart += 2; L.keepDate(s, o); g.sfx('fanfare'); g.newLog++; g.stamp('favor'); await g.ui.card(`${g.heroOf(o.keep, true)}<div class="kind">${esc(x?.name ?? '')}, ${Cal.dateOf(s.day).y}</div><h2 class="d">${esc(x?.keep[0] ?? 'Something to keep')}</h2><p>${esc(x?.keep[1] ?? '')}</p>`, [{ t: 'Take it home' }]); g.after(); }
}
void MACHINES;

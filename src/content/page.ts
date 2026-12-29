// What tonight's page of the log says: the day in at most five lines, best thing first. No screen here, so the simulated year can write every page of it.
import { hash } from '../sim/rng'; import * as Cal from '../sim/cal'; import * as P from '../sim/pals'; import { lastSay } from '../sim/sights'; import type { Save } from '../sim/state';
import { CREATURE, low } from './creatures'; import { FAR } from './far'; import { CAKES } from './cake'; import { SIGHT_TEXT } from './sights'; import { OCC_TEXT } from './more'; import { DEEP, INK, oddWords, SCENE, WORDS } from './words'; import { SEA_TEXT } from './sea'; import type { FavorT } from './script';

export function pageLines(s: Save, text: typeof WORDS, wx: Cal.Weather, favs: FavorT[]): string[] {
  const t = s.today, L: string[] = []; { const W = ['ending', 'door', 'occ', 'occ2', 'intro', 'extra', 'doorafter'], rank = (id: string) => { const i = W.indexOf(id.split('.')[0]); return i < 0 ? 4.5 : i; };
  const sc = [...new Set([...(t.told ?? []), ...t.scenes])].filter((id) => INK[id]).sort((a, b) => rank(a) - rank(b)); L.push(...sc.slice(0, s.days === 1 ? 2 : 2).map((id) => INK[id])); } const inked = L.length > 0;
  const kept = t.news.find((n) => n.startsWith('date:'));
  if (kept && !(t.told ?? []).some((q) => q.startsWith('occ') && INK[q])) L.unshift(`Kept ${OCC_TEXT[kept.slice(5)]?.name ?? 'the day'}, with everybody.`);
  const bdn = t.news.find((n) => n.startsWith('birthday:'))?.slice(9);
  const ck = t.news.find((n) => n.startsWith('cake:'))?.slice(5);
  if (ck) L.push(ck === 'keeper' ? "It was my birthday. There was a tent. I had a wish, and I've put it somewhere." : `${text.name(ck)} had a birthday${bdn === ck ? ', and a pot' : ''}. The cake was ${low(CAKES[ck].name).replace(/^the boat/, 'the boat')}. I lit it.`);
  else if (bdn) L.push(`${text.name(bdn)} had a birthday, and a pot, and a paper hat.`);
  const pn = t.news.find((n) => n.startsWith('pal:'));
  if (pn) { const [, id, k] = pn.split(':'), p = s.pals[id];
  if (p) L.push(+k ? P.fillPal(P.FRIEND[id].notes[+k - 1], p.n) : `Gave a name to ${an(low(CREATURE[id].name))}. It is ${p.n}.`); } const cr = [...new Set(t.news.filter((n) => /^[a-zA-Z]+:[124]$/.test(n) && CREATURE[n.split(':')[0]]))]; // 'room:4' and 'number:2' look the same, and are not animals
    const nw = cr.filter((n) => n.endsWith(':1')).map((n) => low(CREATURE[n.split(':')[0]]?.name)).filter(Boolean);
  if (nw.length) L.push(`Met ${nw.length > 1 ? nw.slice(0, -1).map(an).join(', ') + ' and ' + an(nw[nw.length - 1]) : an(nw[0])} for the first time.`);
  const sec = cr.find((n) => n.endsWith(':4'));
  if (sec) L.push(`${CREATURE[sec.split(':')[0]].name}. ${text.c(sec.split(':')[0]).secret}`);
  const hb = cr.find((n) => n.endsWith(':2'));
  if (hb && !sec) L.push(`${CREATURE[hb.split(':')[0]].name}. ${text.c(hb.split(':')[0]).habit}`);
  const sg = t.news.find((n) => n.startsWith('sight:'))?.slice(6), sx = sg && SIGHT_TEXT[sg];
  if (sg && sx) L.push(`${sx.name}. ${sx.say[lastSay(sg, sx.say.length)]}.`);
  const se = t.news.find((n) => n.startsWith('sea:'))?.slice(4);
  if (se && SEA_TEXT[se]) L.push(`${SEA_TEXT[se].name}. ${SEA_TEXT[se].say[s.day % SEA_TEXT[se].say.length]}.`);
  const pc = t.news.find((n) => n.startsWith('piece:'));
  if (pc) L.push(`${text.piece(pc.slice(6))[0]}, for the front room.`); else if (t.news.includes('room')) L.push('Moved the front room about. It is better, or it is different.');
  if (t.news.includes('tew')) L.push('Sent a page across, to be painted.');
  if (t.news.includes('sock')) L.push('There was an orange in the toe.');
  const fr = t.news.find((n) => n.startsWith('far:'));
  if (fr) { const w = FAR[+fr.slice(4)]; if (w) L.push(`Sent a lamp across. ${w.who}, it turns out. ${Object.keys(s.far).length} of ${FAR.length}.`.replace('Nobody, it said, and then: Tolly', 'Tolly').replace('The paw,', 'A paw,')); }
  const nb = t.news.find((n) => n.startsWith('number:'));
  if (nb) L.push(`Number ${nb.slice(7)} came ashore. Hung it on the wall.`);
  const od = t.news.filter((n) => n.startsWith('odd:')).map((n) => n.slice(4).split(':'));
  if (od.length) L.push(`Saw ${an(low(CREATURE[od[0][0]].name))}, ${oddWords(od[0][0], od[0][1], s.day).title}${od[1] ? `, and ${an(low(CREATURE[od[1][0]].name))}, ${oddWords(od[1][0], od[1][1], s.day).title}` : ''}.`);
  const f = t.news.find((n) => n.startsWith('find:'));
  if (f) L.push(`Found: ${low(text.find(f.slice(5)).name)}.`);
  const pt = t.news.find((n) => n.startsWith('part:'));
  if (pt) { const [, m, n] = pt.split(':'); L.push(`The sea sent back ${m === 'tideBell' ? 'part of the bell' : `the ${text.mach(m).parts[+n - 1]?.toLowerCase()} for the ${low(text.mach(m).name)}`}.`); } const d = t.news.find((n) => n.startsWith('door:'));
  if (d && !(t.told ?? []).includes('door.' + d.slice(5))) L.push(`Went into ${SCENE['door.' + d.slice(5)]?.title.toLowerCase() ?? 'a room'}, on the old street.`);
  if (t.news.some((n) => n.startsWith('bottle:'))) L.push('A bottle came in, with a page in it. Read it twice.');
  const tr = t.news.find((n) => n.startsWith('trail:'));
  if (tr && DEEP.TRAILS?.length) L.push(`Walked the old street. ${DEEP.TRAILS[+tr.slice(6)].end}`); else if (t.news.includes('trunk')) L.push('Walked the old street and sent a trunk up on the rope.'); else if (t.news.includes('walk')) L.push('Walked the old street with a lantern. Nobody was in.');
  if (!L.length) { if (t.met.length) { const id = t.best && t.met.includes(t.best) ? t.best : t.met[hash(s.day, 'page') % t.met.length], x = an(low(CREATURE[id].name)), X = x[0].toUpperCase() + x.slice(1);
  const one = [`Watched ${x} until it stopped watching back.`, `Sat with ${x} for a while. Neither of us had anything to add.`, `Found ${x} where there was ${x} last time. Possibly a different one.`, `The best of today was ${x}, doing nothing in particular.`, `${X}, very busy. Did not keep it long.`, `Went to look for something new. Found ${x}, and was quite glad of it.`, `${X} had the place to itself. Left it that way.`, `Told ${x} about the weather. It had heard.`, `${X} again. It has better manners than most.`, `Spent longer than intended on ${x}.`, `${X}. Nothing happened, and it took ages, and it was lovely.`, `Drew ${x} from memory. The memory was better.`]; L.push(one[(s.days * 5 + hash(s.seed, 'pg')) % one.length] + (t.clean >= 4 ? ' Nobody ran.' : '')); } else L.push('A quiet one. Looked at the water.'); } if (t.threw) L.push(`Made a pot. ${s.kiln[s.kiln.length - 1]?.name ?? 'It'} is in the kiln.`);
  const fv = Object.entries(t.favors).find(([, v]) => v === 'done'), ff = fv && favs.find((f) => f.id === fv[0]);
  if (ff && L.length < 3) L.push(`${ff.who === 'smalls' ? 'The Smalls' : text.name(ff.who)} asked for something small. Did it.`);
  if (L.length < 4 && !t.talked.length && !(t.spoke ?? []).length) L.push('Spoke to nobody. Waved at a gull.'); L.push(`${Cal.WX_NAME[wx]}.`); return [...L.slice(0, 4), ...(L.length > 4 ? L.slice(-1) : [])]; function an(x: string) { return (/^[aeiou]/.test(x) ? 'an ' : 'a ') + x; }
  }

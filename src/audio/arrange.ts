// The bandleader: decides who plays what in the next few bars. Pure, seeded, testable.
import type { Rand } from './dsp';
import type { Inst } from './instruments';
import { CALL, Chord, Harm, N, PARTS, TURNS, Tune, bassline, chordAt, chords, fit, line, melody, voicings } from './score';

export type Place = 'shore' | 'village' | 'quay' | 'house' | 'door' | 'title';
export type Mood = 'normal' | 'turn' | 'story' | 'ending';
export type Hour = 'day' | 'dusk' | 'night';
export interface Scene { place: Place; hour: Hour; band: string[]; mood: Mood }
/** t, d in eighths. v: strength 0..1. p: priority, 3 lead, 2 band, 1 accompaniment. */
export interface Ev { t: number; d: number; inst: Inst; m: number; v: number; p: number }
export interface Section { name: string; bars: number; bpm: number; key: number; harm: Harm; cs: Chord[]; ev: Ev[]; lead?: Inst; who: string[]; tune?: Tune }
export interface Memory { step: number; lead?: Inst; fresh?: string; dir: number; turn: number }

/** Dotted quarters a minute, the key as semitones from G, how many busy players at once, and how wet the room is. */
export const PLACE: Record<Place, { bpm: Record<Hour, number>; key: number; room: number; form: string[]; leads: Record<Hour, Inst[]>; budget: number }> = {
  title: { bpm: { day: 55, dusk: 52, night: 49 }, key: 0, room: 1, budget: 1.6, form: ['A', 'A2', 'rest3', 'B', 'A2', 'gap10'], leads: { day: ['kalimba', 'piano', 'nylon'], dusk: ['piano', 'kalimba'], night: ['box', 'piano'] } },
  shore: { bpm: { day: 57, dusk: 52, night: 46 }, key: 0, room: 1.25, budget: 2.4, form: ['in2', 'A', 'gap9', 'B', 'A2', 'gap22', 'A2', 'gap16'], leads: { day: ['nylon', 'bottle', 'kalimba'], dusk: ['piano', 'saw', 'nylon'], night: ['box', 'saw'] } },
  village: { bpm: { day: 66, dusk: 60, night: 53 }, key: 0, room: 0.8, budget: 3.6, form: ['in2', 'A', 'A2', 'B', 'A2+', 'gap14', 'A', 'B', 'A2+', 'gap24'], leads: { day: ['mando', 'nylon'], dusk: ['mando', 'piano'], night: ['nylon', 'box'] } },
  quay: { bpm: { day: 54, dusk: 51, night: 47 }, key: -2, room: 1.15, budget: 3.2, form: ['in3', 'A', 'gap6', 'A2', 'B', 'gap20'], leads: { day: ['bottle', 'nylon'], dusk: ['saw', 'nylon'], night: ['saw', 'box'] } },
  house: { bpm: { day: 52, dusk: 49, night: 45 }, key: -5, room: 0.7, budget: 1.7, form: ['A', 'gap5', 'B', 'A2', 'gap20'], leads: { day: ['piano', 'kalimba'], dusk: ['piano', 'nylon'], night: ['piano', 'box'] } },
  door: { bpm: { day: 36, dusk: 36, night: 34 }, key: -3, room: 2, budget: 0.9, form: ['gap2', 'A~', 'gap5', 'B~', 'gap7'], leads: { day: ['box', 'saw'], dusk: ['box', 'saw'], night: ['saw', 'box'] } },
};
const SOLO: Record<string, Inst> = { pell: 'harmonium', ines: 'accordion', sepple: 'clarinet', bram: 'concertina', june: 'box', smalls: 'whistle', quill: 'pizz' };
const BUSY: Record<string, number> = { wick: 0.2, pell: 0.8, ines: 1, bram: 1, otto: 0.5, hobb: 0.5, june: 0.7, sepple: 1.4, quill: 1.1, smalls: 1.3 };
const ORDER = ['pell', 'wick', 'sepple', 'ines', 'otto', 'june', 'hobb', 'quill', 'bram', 'smalls'];

const pick = <T,>(a: T[], r: Rand) => a[Math.min(a.length - 1, Math.floor(r() * a.length))];
/** Phrases breathe: a rise to bar 6, then home. */
const ARC = [0.86, 0.9, 0.93, 0.84, 0.94, 1.02, 0.96, 0.84];
const ACC = [1, 0.66, 0.8, 0.92, 0.66, 0.8];
const accent = (t: number) => ACC[Math.floor(t + 0.01) % 6] ?? 0.8;
const hole = (t: number) => t % 24 >= 18 && t % 24 < 20.99; // the first beat of bars 4 and 8 belongs to the bell

function flow(inst: Inst, cs: Chord[], bars: number, density: number, v: number, hasBass: boolean, r: Rand, lo = 55, hi = 71): Ev[] {
  const vs = voicings(cs, 3, lo, hi), out: Ev[] = [], mask = density > 0.8 ? [1, 1, 1, 1, 1, 1] : density > 0.5 ? [1, 0, 1, 1, 1, 1] : density > 0.3 ? [1, 0, 1, 1, 0, 1] : [1, 0, 0, 1, 0, 1];
  for (let e = 0; e < bars * 6; e++) {
    const pos = e % 6, bar = Math.floor(e / 6); if (!mask[pos] || hole(e)) continue; if (pos && r() < 0.06) continue; const c = chordAt(cs, e), s = vs[cs.indexOf(c)]; let m = [0, s[0], s[1], s[2], s[1], s[0]][pos];
    if (pos === 0 || (pos === 3 && c.d < 6)) { if (hasBass) { if (density < 0.5) continue; m = s[0]; } else { m = c.bass + 36; if (m < 40) m += 12; } }
    out.push({ t: e, d: pos === 0 ? 3 : 1.7, inst, m, v: v * ARC[bar % 8] * (pos === 0 ? 1 : 0.62 + 0.2 * accent(e)), p: 1 });
  }
  return out;
}
function chick(inst: Inst, cs: Chord[], bars: number, v: number, lo: number, hi: number, n = 3): Ev[] {
  const vs = voicings(cs, n, lo, hi), out: Ev[] = []; for (let b = 0; b < bars; b++) for (const pos of [2, 5]) { const t = b * 6 + pos; if (hole(t)) continue; const c = chordAt(cs, t); vs[cs.indexOf(c)].forEach((m, i) => out.push({ t: t + i * 0.035, d: 0.75, inst, m, v: v * ARC[b % 8] * (pos === 5 ? 0.85 : 1), p: 1 })); } return out;
}
function rolled(inst: Inst, cs: Chord[], v: number, r: Rand, skip: number, lo = 52, hi = 69, low = true): Ev[] {
  const vs = voicings(cs, 3, lo, hi), out: Ev[] = [];
  cs.forEach((c, i) => { if (i && r() < skip) return; const at = hole(c.t) ? c.t + 3 : c.t, d = c.t + c.d - at; if (d < 0.5) return; let b = c.bass + 36; if (b < 40) b += 12; if (low) out.push({ t: at, d: d - 0.2, inst, m: b, v, p: 1 }); vs[i].forEach((m, k) => out.push({ t: at + 0.12 * (k + 1), d: d - 0.35, inst, m, v: v * 0.72, p: 1 })); }); return out;
}
function pad(cs: Chord[], v: number, n: number, lo: number, hi: number, inst: Inst = 'harmonium'): Ev[] { const vs = voicings(cs, n, lo, hi), out: Ev[] = []; cs.forEach((c, i) => vs[i].forEach((m) => { const held = i && vs[i - 1].includes(m) && out.find((e) => e.m === m && Math.abs(e.t + e.d - c.t) < 0.3); if (held && held.d < 12) held.d += c.d; else out.push({ t: c.t, d: c.d + 0.15, inst, m, v, p: 1 }); })); return out; }
const play = (ns: N[], inst: Inst, v: number, p: number, oct = 0, cut = 0.96): Ev[] => ns.map((n) => ({ t: n.t, d: n.d * cut, inst, m: n.m + oct, v: v * ARC[Math.floor(n.t / 6) % 8] * (0.8 + 0.2 * accent(n.t)), p }));

function leadLine(ns: N[], inst: Inst, v: number, r: Rand): Ev[] {
  const oct = inst === 'whistle' ? 12 : inst === 'box' ? 12 : 0, out = play(ns, inst, v, 3, oct, inst === 'saw' ? 1.06 : 0.97);
  for (const e of [...out]) {
    if (inst === 'mando' && e.d > 2.5) { const n = Math.round((e.d - 1) * 2); for (let i = 1; i <= n; i++) out.push({ ...e, t: e.t + i * 0.5, d: 0.6, v: e.v * (0.4 + 0.2 * Math.sin((Math.PI * i) / n)) }); } // tremolo on the long notes
    if ((inst === 'whistle' || inst === 'concertina') && e.d > 1.5 && r() < 0.4) out.push({ ...e, t: e.t - 0.14, d: 0.13, m: e.m + 2, v: e.v * 0.6 }); // a cut
    if (inst === 'pizz' && e.d > 2.5) out.push({ ...e, t: e.t + 1.5, v: e.v * 0.45 });
  }
  return out;
}
function member(who: string, k: Tune, h: Harm, cs: Chord[], tune: N[], v: number, r: Rand, step: number, leadHigh: boolean): Ev[] {
  const part = PARTS[who]?.[k], mine = part ? fit(line(part), h, cs, tune) : [];
  switch (who) {
    case 'pell': return [...play(mine, 'harmonium', v * 0.8, 2, 0, 1.02), ...pad(cs, v * 0.45, 1, 48, 57)];
    case 'wick': return bassline(cs, k, h).map((n) => ({ t: n.t, d: n.d, inst: 'bass' as Inst, m: n.m, v: v * (n.t % 6 === 0 ? 0.95 : 0.7), p: 2 }));
    case 'ines': return play(mine, 'accordion', v * 0.62, 2, 0, 0.94);
    case 'sepple': return play(mine, 'clarinet', v * 0.78, 2, 0, 0.98);
    case 'quill': return play(mine, 'pizz', v * 0.7, 2);
    case 'smalls': { const o = leadHigh ? [] : play(mine, 'whistle', v * 0.62, 2); const claps: [number, number, number][] = [[46, 0, 0.8], [47, 1, 0.7], [48.25, 2, 0.55]]; if (step % 2) for (const [t, i, g] of claps) o.push({ t: t - (t >= 48 ? 0.02 : 0), d: 1, inst: 'clap', m: i + (r() < 0.5 ? 3 : 0), v: v * g, p: 2 }); return o; }
    case 'june': return play(mine, step % 2 ? 'glass' : 'box', v * 0.6, 2, 0, 1.5).map((e) => ({ ...e, t: e.t + 0.08 + r() * 0.12 }));
    case 'bram': { // stabs, and a boast once the tune has finished speaking
      const vs = voicings(cs, 2, 66, 79), o: Ev[] = []; for (let b = 0; b < 7; b++) { if (b === 3) continue; for (const pos of b % 2 ? [2] : [4, 5]) { const c = chordAt(cs, b * 6 + pos); vs[cs.indexOf(c)].forEach((m) => o.push({ t: b * 6 + pos, d: 0.5, inst: 'concertina', m, v: v * 0.6 * (pos === 5 ? 0.8 : 1), p: 2 })); } }
      if (k !== 'B') o.push(...fit(line('_:4 G5:0.5 A5:0.5 B5:1'), h, [{ ...cs[cs.length - 1], t: 0 }], []).map((n) => ({ t: 42 + n.t, d: n.d * 0.8, inst: 'concertina' as Inst, m: n.m, v: v * 0.7, p: 2 }))); return o;
    }
    case 'otto': { const o: Ev[] = []; for (let b = 0; b < 8; b++) { const t = b * 6; if (!hole(t)) o.push({ t, d: 2, inst: 'drum', m: 0, v: v * 0.85, p: 2 }); o.push({ t: t + 3, d: 2, inst: 'drum', m: 1, v: v * 0.5, p: 1 }); if (b % 2 === 0) o.push({ t: t + 5, d: 1, inst: 'drum', m: 2, v: v * 0.32, p: 1 }); if (b % 4 === 1) o.push({ t: t + 4, d: 1, inst: 'stone', m: 0, v: v * 0.6, p: 1 }, { t: t + 5, d: 1, inst: 'stone', m: 2, v: v * 0.75, p: 1 }); if (b === 6) o.push({ t: t + 2, d: 1, inst: 'stone', m: 1, v: v * 0.6, p: 1 }); } return o; }
    default: { const o: Ev[] = []; for (let b = 0; b < 8; b++) { const t = b * 6, h0 = hole(t); if (!h0) o.push({ t, d: 3, inst: 'swish', m: 0, v: v * 0.7, p: 1 }); o.push({ t: t + 3, d: 3, inst: 'swish', m: 1, v: v * 0.55, p: 1 }); if (!h0) o.push({ t: t + 2, d: 1, inst: 'snare', m: 2, v: v * 0.32, p: 1 }); o.push({ t: t + 3, d: 1, inst: 'snare', m: 0, v: v * 0.42, p: 1 }); if (b % 2) o.push({ t: t + 4, d: 1, inst: 'wood', m: 0, v: v * 0.6, p: 1 }, { t: t + 5, d: 1, inst: 'wood', m: 1, v: v * 0.7, p: 1 }); else if (b % 4 === 2) o.push({ t: t + 5, d: 1, inst: 'wood', m: 2, v: v * 0.5, p: 1 }); } return o; }
  }
}

export function formOf(s: Scene): string[] {
  if (s.mood === 'turn') return ['turn']; if (s.mood === 'story') return ['under', 'gap2', 'underB', 'gap3'];
  if (s.mood === 'ending') return ['in2', 'A', 'A2', 'B', 'A2+', 'gap3', 'A', 'B', 'A2+', 'gap6']; return PLACE[s.place].form;
}
export function harmOf(s: Scene): Harm { if (s.mood === 'ending') return 'day'; if (s.place === 'door') return 'night'; if (s.place === 'quay') return s.hour === 'night' ? 'night' : 'quay'; if (s.place === 'house') return s.hour === 'day' ? 'day' : 'dusk'; return s.hour; }

export function section(s: Scene, mem: Memory, r: Rand): Section {
  const f = formOf(s), code = f[mem.step % f.length], pl = PLACE[s.place], harm = harmOf(s), band = ORDER.filter((b) => s.band.includes(b)); let bpm = pl.bpm[s.hour]; if (s.mood === 'ending') bpm = 56; if (s.mood === 'story') bpm = Math.min(bpm, 48); if (s.mood === 'turn') bpm = 45;
  const out: Section = { name: code, bars: 8, bpm, key: s.mood === 'ending' ? 0 : pl.key, harm, cs: [], ev: [], who: [] }; const ev = out.ev; const base = pl.leads[s.hour];

  if (code === 'turn') { // heartbeat, sea and one held note
    out.cs = [{ ...chordAt(chords('day', 'A'), 0), t: 0, d: 48 }];
    for (let b = 0; b < 8; b++) for (const h of [0, 3]) { ev.push({ t: b * 6 + h, d: 2, inst: 'heart', m: 0, v: h ? 0.7 : 0.8, p: 3 }, { t: b * 6 + h + 0.72, d: 2, inst: 'heart', m: 1, v: h ? 0.42 : 0.5, p: 3 }); }
    for (let i = 0; i < 4; i++) { ev.push({ t: i * 12, d: 12.6, inst: 'harmonium', m: 62, v: 0.42, p: 3 }, { t: i * 12, d: 12.6, inst: 'harmonium', m: 50, v: 0.26, p: 2 }); if (i % 2) ev.push({ t: i * 12 + 3, d: 8, inst: 'saw', m: 74, v: 0.14, p: 1 }); }
    return out;
  }
  const g = /^(gap|rest|in)(\d+)$/.exec(code);
  if (g) {
    const n = +g[2]; out.bars = n; const home: Chord = { ...chords(harm, 'A2').slice(-1)[0], t: 0, d: n * 6 }; out.cs = [home];
    const comp: Inst = s.place === 'house' || s.mood === 'story' ? 'piano' : s.place === 'door' ? 'box' : 'nylon';
    if (g[1] === 'in') { ev.push(...flow(comp, [home], n, s.place === 'village' ? 0.6 : 0.35, 0.5, false, r)); for (const e of ev) e.v *= 0.6 + (0.4 * e.t) / (n * 6); return out; }
    if (mem.step % f.length) { const one = { ...home, d: 6 }; ev.push(...rolled(s.place === 'door' ? 'box' : comp, [one], 0.42, r, 0, s.place === 'door' ? 64 : 55, s.place === 'door' ? 81 : 71, s.place !== 'door')); } // let the last chord ring
    if (g[1] === 'rest' || n < 5 || s.mood !== 'normal') return out;
    // one small call somewhere in the quiet, and perhaps an answer: falling while the water leaves, rising when it returns
    const heard: Inst[] = [...base, ...band.map((b) => SOLO[b]).filter(Boolean)]; const a = 3 + Math.floor(r() * Math.max(1, n - 7)); const call = (at: number, kind: keyof typeof CALL, v: number) => { const inst = pick(heard, r); ev.push(...leadLine(fit(line(CALL[kind]), harm, [{ ...home, pcs: [...home.pcs, (home.root + 9) % 12] }], [], true), inst, v, r).map((e) => ({ ...e, t: e.t + at * 6 }))); out.who.push(inst); };
    call(a, mem.dir > 0.3 ? 'rise' : 'fall', 0.36); if (n >= 9 && r() < 0.75) call(a + 3, r() < 0.5 ? 'rise' : 'fall', 0.26); if (n >= 13) call(n - 3, 'wait', 0.24); return out;
  }
  const k = (code.startsWith('under') ? (code === 'underB' ? 'B' : 'A') : code.replace(/[+~]/, '')) as Tune, full = code.endsWith('+'), cs = chords(harm, k); out.cs = cs; out.tune = k;
  if (code.startsWith('under')) { // beneath talk: a chord a bar, now and then one note of the tune
    ev.push(...rolled('piano', cs, 0.3, r, 0.22, 52, 67)); if (band.includes('pell') || s.hour !== 'day') ev.push(...pad(cs, 0.2, 2, 50, 62)); const mel = melody(k, harm); for (let b = 0; b < 8; b += 2) { const ns = mel.filter((n) => Math.floor(n.t / 6) === b && n.d >= 2); if (ns.length && r() < 0.8) ev.push(...play([ns[ns.length - 1]], 'piano', 0.36, 2)); } return out;
  }
  const turns = mem.turn > 1 ? TURNS[k].map((_, i) => i).filter(() => r() < 0.22) : [], tune = melody(k, harm, turns);
  if (code.endsWith('~')) { // the drowned street: a music box with teeth missing
    const lead = base[mem.turn % base.length]; out.lead = lead; ev.push(...leadLine(tune.filter((n) => n.d > 2.5 || r() < 0.68), lead, 0.5, r)); ev.push(...pad(cs.map((c) => ({ ...c })), 0.2, 2, 45, 57)); if (lead !== 'saw') for (const n of tune.filter((q) => q.d >= 5 || (q.d >= 3 && r() < 0.4))) ev.push({ t: n.t + 0.3, d: n.d * 1.2, inst: 'saw', m: n.m, v: 0.26, p: 2 });
    if (band.includes('june')) { ev.push(...member('june', k, harm, cs, tune, 0.45, r, 1, false).filter(() => r() < 0.5)); out.who.push('june'); } if (band.includes('otto')) for (let b = 0; b < 8; b += 2) ev.push({ t: b * 6, d: 3, inst: 'drum', m: 0, v: 0.3, p: 1 }); return out;
  }
  // who has the tune
  const solo = band.filter((b) => SOLO[b] && b !== 'quill'), ending = s.mood === 'ending'; let lead: Inst;
  if (mem.fresh && SOLO[mem.fresh] && band.includes(mem.fresh)) lead = SOLO[mem.fresh];
  else if (s.place === 'title') lead = base[mem.step % f.length === 0 ? 0 : (mem.step % base.length)];
  else { const c: Inst[] = []; const n = Math.max(base.length, solo.length); for (let i = 0; i < n; i++) { c.push(base[i % base.length]); if (solo.length) c.push(SOLO[solo[(i + mem.turn) % solo.length]]); } const seq = c.filter((x) => x !== mem.lead); lead = (seq.length ? seq : c)[(mem.step + mem.turn) % (seq.length || c.length)]; }
  if (full && band.includes('smalls') && lead !== 'whistle' && r() < 0.3) lead = 'whistle'; out.lead = lead; mem.lead = lead;
  const leadV = s.place === 'house' ? 0.68 : s.place === 'title' ? 0.7 : band.length > 2 || ending ? 0.88 : 0.76; ev.push(...leadLine(tune, lead, leadV, r)); if (full && lead !== 'mando' && s.place === 'village') ev.push(...play(tune, 'mando', 0.34, 2)); if (ending && k === 'A2') ev.push(...play(tune, 'piano', 0.4, 2, 12));
  // who plays along
  let budget = full || ending ? (k === 'A' && !full ? 4 : 99) : s.place === 'title' ? (mem.step % f.length === 0 ? 0 : pl.budget) : k === 'A2' ? pl.budget * 1.35 : pl.budget; if (mem.fresh) budget += 0.6;
  const rot = band.length ? (mem.turn * 3 + mem.step) % band.length : 0, queue = [...band.slice(rot), ...band.slice(0, rot)].sort((a, b) => +(b === mem.fresh || b === 'wick') - +(a === mem.fresh || a === 'wick')); const chosen: string[] = [];
  for (const b of queue) { if (SOLO[b] === lead) continue; if (BUSY[b] <= budget) { budget -= BUSY[b]; chosen.push(b); } } out.who = chosen;
  const many = chosen.length > 5, cv = (s.place === 'house' ? 0.46 : 0.56) * (many ? 0.86 : 1), bass = chosen.includes('wick');
  for (const b of chosen) ev.push(...member(b, k, harm, cs, tune, cv, r, mem.step, lead === 'whistle' || lead === 'box'));
  // and what holds it up
  const comp: Inst = lead === 'nylon' ? (s.place === 'house' ? 'piano' : 'nylon') : s.place === 'house' ? 'piano' : 'nylon';
  if (s.place === 'village' && s.hour !== 'night') { ev.push(...flow('nylon', cs, 8, many ? 0.25 : 0.55, 0.42, bass, r)); if (lead !== 'mando' && !(many && chosen.includes('ines'))) ev.push(...chick('mando', cs, 8, k === 'B' ? 0.24 : 0.3, 59, 74, 2)); else if (!chosen.includes('ines')) ev.push(...chick('nylon', cs, 8, 0.24, 57, 69, 2)); }
  else if (s.place === 'title' && mem.step % f.length === 0) ev.push(...flow('nylon', cs, 8, 0.2, 0.4, false, r));
  else if (comp === 'piano') ev.push(...(k === 'B' || lead === 'piano' ? flow('piano', cs, 8, 0.32, 0.34, bass, r, 52, 67) : rolled('piano', cs, 0.36, r, 0.1)));
  else ev.push(...flow('nylon', cs, 8, s.place === 'quay' ? 0.9 : k === 'A' ? 0.4 : 0.6, lead === 'nylon' ? 0.32 : 0.42, bass, r, lead === 'nylon' ? 52 : 55, lead === 'nylon' ? 66 : 71));
  if (!chosen.includes('pell') && (s.place === 'title' ? mem.step % f.length > 1 : ending || (k === 'B' && s.hour !== 'day')) && lead !== 'harmonium') ev.push(...pad(cs, 0.26, 2, 50, 62)); // a breath of reeds that is simply part of the town
  if (ending) for (const t of [18, 42]) ev.push({ t, d: 20, inst: 'bell', m: 55, v: full ? 0.9 : 0.72, p: 3 }); // the hole closes
  return out;
}

/** Eighths to seconds, with the lilt (long, short) and the breath at the ends of phrases. */
export function clock(sec: Section): { at: (t: number) => number; total: number } {
  const e = 60 / sec.bpm / 3, starts = [0]; for (let b = 0; b < sec.bars; b++) { const p = b % 8; starts.push(starts[b] + 6 * e * (!sec.tune ? 1 : p === 3 ? 1.035 : p === 7 ? 1.06 : p === 4 || p === 5 ? 0.985 : 1)); }
  const lilt = [0, 0.05, 0.09, 0, 0.05, 0.08, 0];
  return { total: starts[sec.bars], at: (t) => { const b = Math.min(sec.bars - 1, Math.max(0, Math.floor(t / 6))), x = t - b * 6, i = Math.floor(x), f = x - i, bl = (starts[b + 1] - starts[b]) / 6; const li = i >= 0 && i < 6 ? lilt[i] + (lilt[i + 1] - lilt[i]) * f : 0; return starts[b] + (x + li) * bl; } };
}

import { describe, expect, test } from 'vitest';
import { PLACE, Hour, Mood, Place, Scene, clock, formOf, harmOf, section } from '../src/audio/arrange';
import { hz, loud, peak, rng } from '../src/audio/dsp';
import { FOLEY } from '../src/audio/foley';
import { MIX, Inst } from '../src/audio/instruments';
import { renderKey } from '../src/audio/render';
import { Harm, PARTS, TUNE, TURNS, Tune, chordAt, chords, fit, line, melody, noteName, scaleAt } from '../src/audio/score';
import { SFX, PHRASES } from '../src/audio/sfx';
import { VOICES, speak } from '../src/audio/voice';

const HARMS: Harm[] = ['day', 'dusk', 'night', 'quay'], TUNES: Tune[] = ['A', 'A2', 'B'], ALL = ['pell', 'wick', 'ines', 'sepple', 'bram', 'otto', 'june', 'hobb', 'quill', 'smalls'];
const places = Object.keys(PLACE) as Place[], hours: Hour[] = ['day', 'dusk', 'night'], moods: Mood[] = ['normal', 'turn', 'story', 'ending'];
function every(f: (s: Scene, step: number) => void) { for (const place of places) for (const hour of hours) for (const band of [[], ['pell'], ['wick', 'ines', 'smalls'], ALL]) for (const mood of moods) { const s = { place, hour, band, mood }; formOf(s).forEach((_, i) => f(s, i)); } }

describe('score', () => {
  test('every tune and part is eight whole bars', () => { for (const k of TUNES) { const n = line(TUNE[k]); expect(Math.max(...n.map((x) => x.t + x.d))).toBe(48); for (const p of Object.values(PARTS)) if (p[k]) line(p[k]!); for (const [, v] of TURNS[k]) line(v); } });
  test('the downbeat of bars 4 and 8 is empty in the tune', () => { for (const k of TUNES) for (const n of melody(k, 'day')) for (const h of k === 'B' ? [42] : [18, 42]) expect(n.t < h + 3 && n.t + n.d > h).toBe(false); });
  test('tune notes belong to the scale of the moment', () => { for (const h of HARMS) for (const k of TUNES) { const cs = chords(h, k); for (const n of melody(k, h)) expect(scaleAt(h, chordAt(cs, n.t)), `${h} ${k} ${noteName(n.m)} at ${n.t}`).toContain(n.m % 12); } });
  test('no part holds a semitone against the tune', () => {
    for (const h of HARMS) for (const k of TUNES) { const t = melody(k, h), cs = chords(h, k); for (const [who, p] of Object.entries(PARTS)) if (p[k]) for (const n of fit(line(p[k]!), h, cs, t)) for (const q of t) { const ov = Math.min(n.t + n.d, q.t + q.d) - Math.max(n.t, q.t), iv = Math.abs(n.m - q.m); if (ov >= 1 && (iv === 1 || iv === 13)) throw new Error(`${who} ${h} ${k} ${noteName(n.m)} against ${noteName(q.m)} at ${n.t}`); } }
  });
});
describe('arrangement', () => {
  test('every state gives playable events inside its section', () => { every((s, i) => { const x = section(s, { step: i, dir: -1, turn: 2 }, rng(i + 3)), c = clock(x); expect(c.total).toBeGreaterThan(2); for (const e of x.ev) { expect(e.t).toBeGreaterThan(-0.5); expect(e.t).toBeLessThan(x.bars * 6 + 1); expect(e.d).toBeGreaterThan(0); expect(e.v).toBeGreaterThan(0); expect(e.v).toBeLessThanOrEqual(1); if (MIX[e.inst].pitched) { expect(e.m).toBeGreaterThan(30); expect(e.m).toBeLessThan(108); } } }); }, 30000);
  test('the bell only rings in the ending', () => { every((s, i) => { const x = section(s, { step: i, dir: 0, turn: 0 }, rng(9)); const b = x.ev.filter((e) => e.inst === 'bell'); if (s.mood !== 'ending') expect(b.length).toBe(0); else if (x.tune) expect(b.map((e) => e.t)).toEqual([18, 42]); }); });
  test('the band keeps out of the hole where the bell was', () => { every((s, i) => { const x = section(s, { step: i, dir: 0, turn: 1 }, rng(4)); if (!x.tune || s.mood !== 'normal') return; const inHole = x.ev.filter((e) => x.tune !== 'B' && (Math.abs(e.t - 18) < 0.01 || Math.abs(e.t - 42) < 0.01) && !['bass', 'harmonium', 'accordion'].includes(e.inst)); expect(inHole.map((e) => `${s.place} ${e.inst} ${e.t}`)).toEqual([]); }); });
  test('each neighbor is heard within two rounds of the village', () => { const names: Record<string, Inst[]> = { pell: ['harmonium'], wick: ['bass'], ines: ['accordion'], sepple: ['clarinet'], bram: ['concertina'], otto: ['drum'], june: ['box', 'glass'], hobb: ['wood'], quill: ['pizz'], smalls: ['whistle', 'clap'] }; const s: Scene = { place: 'village', hour: 'day', band: ALL, mood: 'normal' }, heard = new Set<string>(), m = { step: 0, dir: 0, turn: 0 }, r = rng(1); for (let i = 0; i < formOf(s).length; i++) { section(s, m, r).ev.forEach((e) => heard.add(e.inst)); m.step++; } for (const [w, is] of Object.entries(names)) expect(is.some((x) => heard.has(x)), w).toBe(true); });
  test('someone who just joined takes the tune', () => { expect(section({ place: 'village', hour: 'day', band: ['pell', 'sepple'], mood: 'normal' }, { step: 1, dir: 0, turn: 0, fresh: 'sepple' }, rng(2)).lead).toBe('clarinet'); });
  test('every harmony is used', () => { const u = new Set<string>(); every((s) => u.add(harmOf(s))); expect([...u].sort()).toEqual([...HARMS].sort()); });
});
describe('sound', () => {
  test('every effect exists and its first take is clean', () => { for (const n of SFX) expect(n in FOLEY || n in PHRASES || ['bell', 'star', 'note', 'meet', 'record', 'fanfare', 'quest', 'heart'].includes(n), n).toBe(true); for (const n of Object.keys(FOLEY)) { const r = renderKey(`s/${n}/0`, 24000), x = r.ch[0]; let s = 0, bad = 0; for (const v of x) { s += v; if (!Number.isFinite(v)) bad++; } expect(bad, n).toBe(0); expect(peak(x), n).toBeLessThanOrEqual(0.951); expect(peak(x), n).toBeGreaterThan(0.01); expect(Math.abs(s / x.length), n).toBeLessThan(0.002); expect(Math.abs(x[x.length - 1]), n).toBeLessThan(0.01); } });
  test('a sustained note loops without a seam', () => { for (const i of ['harmonium', 'accordion', 'concertina', 'clarinet', 'whistle', 'saw', 'bottle']) { const r = renderKey(`i/${i}/69`, 32000), x = r.ch[0], a = Math.round(r.loop![0] * r.sr), b = Math.round(r.loop![1] * r.sr); for (let k = 0; k < 3; k++) expect(Math.abs(x[b + k] - x[a + k]), i).toBeLessThan(0.002); } });
  test('strings are in tune', () => { for (const [i, m] of [['nylon', 60], ['mando', 72], ['bass', 42], ['pizz', 69]] as [string, number][]) { const r = renderKey(`i/${i}/${m}`, 32000), x = r.ch[0].subarray(Math.round(0.08 * r.sr), Math.round(0.4 * r.sr)); let best = 0, cents = 0; for (let c = -40; c <= 40; c += 2) { const w = (2 * Math.PI * hz(m + c / 100)) / r.sr; let re = 0, im = 0; for (let k = 0; k < x.length; k++) { const h = 0.5 - 0.5 * Math.cos((2 * Math.PI * k) / x.length); re += x[k] * h * Math.cos(w * k); im += x[k] * h * Math.sin(w * k); } const p = re * re + im * im; if (p > best) { best = p; cents = c; } } expect(Math.abs(cents), `${i} ${cents} cents`).toBeLessThanOrEqual(8); } });
  test('notes leave the bench equally loud', () => { for (const k of ['nylon/60', 'piano/60', 'box/78', 'clarinet/60']) { const r = renderKey('i/' + k, 32000); expect(Math.abs(loud(r.ch[0], r.sr, 0.12) + 20), k).toBeLessThan(2); } });
  test('speech lasts about as long as its text', () => { expect(Object.keys(VOICES).length).toBeGreaterThan(12); for (const t of ["Hold this. No, by the edges. It's registered.", '...', 'Yes.', 'I could row that blind! ...I would rather not get wet, if it is all the same.']) { const s = speak(t, 32); expect(s.total).toBeGreaterThan((t.length / 32) * 0.95); expect(s.total).toBeLessThan((t.length / 32) * 1.6 + 0.5); for (const q of s.syl) expect(q.t + q.d).toBeLessThanOrEqual(s.total + 0.01); } });
});

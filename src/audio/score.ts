// The tune, its harmonies and the band's own lines. Pure data and pure functions, checked by tests/audio.test.ts.
//
// "Slackwater", a barcarolle in 6/8. The first three bars let the water out, one falling sigh at a time.
// The downbeat of bar 4, and again of bar 8, is left empty: that is where the tide bell used to ring.
// Nobody mentions it. In the ending the bell comes back and the hole closes.
export type Tune = 'A' | 'A2' | 'B';
export type Harm = 'day' | 'dusk' | 'night' | 'quay';
/** t and d in eighths from the start of the section (a bar is 6). */
export interface N { t: number; d: number; m: number }
export interface Chord { t: number; d: number; name: string; root: number; bass: number; pcs: number[]; core: number[] }

const PC: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export function midi(s: string): number { const m = /^([A-G])([#b]?)(-?\d)$/.exec(s); if (!m) throw new Error('note ' + s); return PC[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (+m[3] + 1); }
const NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
export const noteName = (m: number) => NAMES[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1);
/** "B4:2 D5:1 | _:3 G4:3": note and length in eighths, underscore rests, "+" sounds two notes together. */
export function line(src: string): N[] {
  const out: N[] = []; let t = 0;
  src.split('|').forEach((bar, i) => { const t0 = t; for (const tok of bar.trim().split(/\s+/)) { const [p, l] = tok.split(':'); const d = +l; if (!(d > 0)) throw new Error('length ' + tok); if (p !== '_') for (const q of p.split('+')) out.push({ t, d, m: midi(q) }); t += d; } if (Math.abs(t - t0 - 6) > 1e-6) throw new Error(`bar ${i + 1} has ${t - t0} eighths: ${bar}`); });
  return out;
}
export const TUNE: Record<Tune, string> = {
  A: 'B4:2 D5:1 G4:3 | A4:2 D5:1 F#4:3 | G4:2 B4:1 E4:3 | _:3 D4:1 E4:1 G4:1 | B4:2 D5:1 E5:3 | D5:2 B4:1 G4:2 A4:1 | B4:2 A4:1 E4:2 F#4:1 | _:3 G4:3',
  A2: 'B4:2 D5:1 G4:3 | A4:2 D5:1 F#4:2 A4:1 | G4:2 B4:1 E5:3 | _:3 D5:1 B4:1 G4:1 | A4:2 B4:1 C5:2 E5:1 | D5:2 B4:1 G4:3 | A4:2 G4:1 E4:2 F#4:1 | _:3 G4:3',
  B: 'E5:5 D5:1 | B4:6 | C5:5 B4:1 | G4:6 | A4:2 B4:1 C5:2 D5:1 | E5:2 G5:1 F#5:2 D5:1 | B4:5 A4:1 | _:3 A4:3',
};
/** Small changes a player might make the second time round. [bar, notes] */
export const TURNS: Record<Tune, [number, string][]> = {
  A: [[1, 'A4:2 D5:1 F#4:1 E4:1 F#4:1'], [4, 'B4:1 C5:1 D5:1 E5:3'], [5, 'D5:1 C5:1 B4:1 G4:2 A4:1'], [0, 'B4:2 D5:1 G4:2 F#4:1'], [2, 'G4:2 B4:1 E4:2 F#4:1']],
  A2: [[0, 'B4:2 D5:1 G4:1 A4:1 G4:1'], [2, 'G4:1 A4:1 B4:1 E5:3'], [4, 'A4:2 B4:1 C5:1 D5:1 E5:1'], [5, 'D5:2 B4:1 G4:2 B4:1']],
  B: [[0, 'E5:3 E5:2 D5:1'], [2, 'C5:3 C5:2 B4:1'], [6, 'B4:3 B4:2 A4:1']],
};
/** The call, falling as the water leaves or rising as it returns. Used alone in the gaps and by the reward sounds. */
export const CALL = { fall: 'B4:2 D5:1 G4:3', rise: 'B4:2 D5:1 E5:3', wait: '_:3 D4:1 E4:1 G4:1', home: 'B4:2 A4:1 E4:2 F#4:1 | _:3 G4:3' };

const HARM: Record<Harm, Record<Tune, string>> = {
  day: { A: 'G | D/F# | Em7 | Cadd9 | G/B | Cmaj7 | Am7 D7 | G', A2: 'G | D/F# | Em7 | Cadd9 | Am7 | G/D | C D9 | G', B: 'Cmaj7 | Bm7 | Am7 | Em7 | Am7 | C D/C | G/B A7/C# | Dsus4 D7' },
  dusk: { A: 'Cmaj9 | Bm7 | Am9 | F69 | Em7 | Am9 | D9sus D13 | Gmaj9', A2: 'Cmaj9 | Bm7 | Am9 | F69 | Am9 | G/B | C6 D13 | G69', B: 'Am9 | G/B | Cmaj7 | Em9 | Fmaj7 | C/E D/F# | G Em7 | D9sus D7' },
  night: { A: 'Em7 | Bm7/D | Cmaj7 | Am7 | Em/G | Am9 | F#m7b5 B7sus | Em', A2: 'Em7 | Bm7/D | Cmaj7 | Am7 | F#m7b5 | Em/G | Am7 B7sus | Em', B: 'Cmaj7 | G/B | Am7 | Em | F#m7b5 | C D | Em Em/D | B7sus' },
  quay: { A: 'G | Dm7/F | C/E | Cadd9 | G/B | F69 | Am7 F | G', A2: 'G | Dm7/F | C/E | Cadd9 | Fmaj7 | G/B | F69 F | G', B: 'C | G/B | Fmaj7 | C/E | Fmaj7 | C Dm/F | G F/A | Dm7' },
};
const QUAL: Record<string, [number[], number[]]> = { // [all usable notes, the ones that say which chord it is]
  '': [[0, 4, 7], [0, 4, 7]], m: [[0, 3, 7], [0, 3, 7]], '7': [[0, 4, 7, 10], [4, 10, 0]], m7: [[0, 3, 7, 10], [3, 10, 7]], maj7: [[0, 4, 7, 11], [4, 7, 11]], add9: [[0, 2, 4, 7], [4, 7, 2]], '6': [[0, 4, 7, 9], [4, 9, 7]], '69': [[0, 2, 4, 7, 9], [4, 9, 2]],
  maj9: [[0, 2, 4, 7, 11], [4, 11, 7]], m9: [[0, 2, 3, 7, 10], [3, 10, 7]], '9': [[0, 2, 4, 7, 10], [4, 10, 2]], '13': [[0, 2, 4, 7, 9, 10], [4, 10, 9]], sus4: [[0, 5, 7], [0, 5, 7]], '7sus': [[0, 5, 7, 10], [5, 10, 7]], '9sus': [[0, 2, 5, 7, 10], [5, 10, 2]], m7b5: [[0, 3, 6, 10], [3, 6, 10]],
};
export function chordOf(name: string, t: number, d: number): Chord {
  const m = /^([A-G]#?)(m7b5|maj9|maj7|m9|m7|add9|69|9sus|7sus|sus4|13|9|7|6|m|)(?:\/([A-G]#?))?$/.exec(name); if (!m) throw new Error('chord ' + name);
  const pc = (s: string) => midi(s + '4') % 12, r = pc(m[1]), q = QUAL[m[2]]; return { t, d, name, root: r, bass: m[3] ? pc(m[3]) : r, pcs: q[0].map((x) => (x + r) % 12), core: q[1].map((x) => (x + r) % 12) };
}
export function chords(h: Harm, k: Tune): Chord[] { const o: Chord[] = []; HARM[h][k].split('|').forEach((b, i) => { const c = b.trim().split(/\s+/), d = 6 / c.length; c.forEach((x, j) => o.push(chordOf(x, i * 6 + j * d, d))); }); return o; }
export const chordAt = (cs: Chord[], t: number): Chord => { let c = cs[0]; for (const x of cs) if (x.t <= t + 1e-6) c = x; return c; };
/** Seven notes that go with a harmony, bent to hold the chord of the moment. */
export function scaleAt(h: Harm, c: Chord): number[] { const s = h === 'quay' ? [0, 2, 4, 5, 7, 9, 11] : [0, 2, 4, 6, 7, 9, 11]; for (const p of c.pcs) if (!s.includes(p)) { const i = s.indexOf([1, 3, 6, 8, 10].includes(p) ? p - 1 : p + 1); if (i >= 0) s[i] = p; } // a natural displaces its sharp, a sharp displaces its natural
  return s; }

/** The melody as this harmony sings it: on the quay the F sharps go natural, which is what gives it salt. */
export function melody(k: Tune, h: Harm, turns: number[] = []): N[] {
  const bars = TUNE[k].split('|'); for (const i of turns) { const v = TURNS[k][i]; if (v) bars[v[0]] = v[1]; }
  return line(bars.join('|')).map((n) => (h === 'quay' && n.m % 12 === 6 ? { ...n, m: n.m - 1 } : n));
}

/** What each neighbor plays under or over the tune, written against the day harmony. */
export const PARTS: Record<string, Partial<Record<Tune, string>>> = {
  pell: { // an inner voice that hardly moves, and says so
    A: 'B3:3 D4:3 | D4:6 | B3:3 D4:3 | _:1 E4:5 | D4:6 | E4:3 C4:3 | C4:6 | _:1 B3:5', A2: 'D4:6 | D4:3 A3:3 | B3:6 | _:1 E4:3 D4:2 | E4:3 C4:3 | D4:3 B3:3 | C4:6 | _:1 B3:5', B: 'G3:3 E4:3 | D4:6 | E4:3 C4:3 | B3:6 | C4:6 | E4:3 D4:3 | D4:3 E4:3 | _:1 D4:5' },
  sepple: { // low, theatrical, always moving the other way
    A: '_:3 D4:1 B3:1 G3:1 | A3:5 F#3:1 | G3:3 B3:2 D4:1 | _:2 G3:1 C4:3 | D4:3 G4:2 B3:1 | E4:3 C4:1 E4:1 G4:1 | C4:3 A3:3 | _:2 B3:1 D4:1 G4:1 B4:1', A2: 'G4:3 D4:1 B3:1 G3:1 | F#4:5 D4:1 | E4:3 B3:3 | _:2 E4:1 G4:3 | E4:3 A3:1 C4:1 E4:1 | D4:3 B3:3 | E4:3 C4:3 | _:2 B3:1 D4:3', B: 'G3:3 C4:1 E4:1 G4:1 | F#4:5 D4:1 | E4:3 C4:3 | B3:3 E4:1 D4:1 B3:1 | C4:6 | G4:3 A4:3 | G4:3 E4:3 | _:2 G4:1 F#4:3' },
  quill: { // plucked footnotes in the places where the tune holds still
    A: '_:3 B4:1 D5:1 B4:1 | _:3 A4:1 D5:1 F#5:1 | _:3 G4:1 B4:1 D5:1 | _:6 | _:3 G4:1 B4:1 D5:1 | _:5 E5:1 | _:2 C5:1 _:2 D5:1 | _:4 D5:0.5 E5:0.5 D5:1', A2: '_:3 D5:1 B4:1 D5:1 | _:5 D5:1 | _:3 G4:1 B4:1 G4:1 | _:6 | _:2 E4:1 _:2 G4:1 | _:3 B4:1 D5:1 G5:1 | _:2 E4:1 _:3 | _:4 B4:0.5 C5:0.5 D5:1', B: '_:2 G4:1 C5:1 B4:1 G4:1 | _:1 F#4:1 A4:1 D5:1 F#5:1 D5:1 | _:2 E4:1 A4:1 G4:1 E4:1 | _:1 B4:1 D5:1 E5:1 D5:1 B4:1 | _:6 | _:6 | _:2 D5:1 E5:1 G5:1 E5:1 | _:2 D4:1 G4:1 A4:1 C5:1' },
  smalls: { // a whistle over the top, one clause each
    A: '_:6 | _:3 D5:1 E5:1 F#5:1 | G5:3 _:3 | _:6 | _:3 G5:2 F#5:1 | E5:3 _:3 | _:6 | _:3 D5:1 G5:1 B5:1', A2: '_:3 B5:1 A5:1 G5:1 | F#5:5 E5:1 | B5:3 G5:3 | _:3 G5:1 A5:1 B5:1 | C6:5 B5:1 | B5:3 D6:3 | C6:3 A5:3 | _:3 G5:1 B5:1 D6:1', B: 'G5:6 | F#5:5 D5:1 | E5:6 | _:3 G5:1 B5:1 D6:1 | C6:6 | C6:3 A5:3 | G5:5 E5:1 | _:3 F#5:3' },
  june: { // light on water: high, late, in no hurry
    A: '_:4 B5:1 D6:1 | _:5 A5:1 | _:4 G5:1 B5:1 | _:2 E6:4 | _:4 D6:1 B5:1 | _:2 E6:1 _:3 | _:5 A5:1 | _:2 D6:1 _:1 B5:1 G6:1', A2: '_:5 D6:1 | _:2 F#5:1 _:3 | _:4 B5:1 G5:1 | _:2 E6:2 D6:2 | _:5 C6:1 | _:4 D6:1 G5:1 | _:2 E6:1 _:3 | _:2 G5:1 B5:1 D6:1 G6:1', B: '_:2 E6:1 B5:1 G5:2 | _:3 F#6:3 | _:2 E6:1 C6:1 G5:2 | _:3 D6:3 | _:5 E6:1 | _:3 D6:3 | _:2 B5:1 D6:3 | _:2 G5:1 A5:1 D6:2' },
  ines: { // generous: fills every plate, and the holes with it
    A: '_:6 | _:3 F#4+A4:3 | _:6 | _:2 E4+G4:1 E4+G4:3 | _:6 | _:3 C5:1 B4:1 A4:1 | G4+C5:3 F#4+C5:3 | _:2 G4+B4:1 B4+D5:3', A2: '_:3 G4+B4:3 | _:6 | _:3 G4+B4:3 | _:2 E4+G4:1 E4+C5:3 | _:6 | _:3 G4+B4:3 | E4+G4:3 F#4+A4:3 | _:2 G4+B4:1 D4+B4:3', B: 'E4+G4:6 | F#4+A4:6 | E4+G4:6 | D4+G4:3 E4+G4:3 | E4+G4:6 | G4+C5:3 A4+D5:3 | G4+D5:3 G4+E5:3 | _:2 G4+A4:1 F#4+C5:3' },
};
const pc = (m: number) => ((m % 12) + 12) % 12;
/** Fit a line to another harmony: long or strong notes move to the nearest chord note, passing notes to the scale, and nothing rubs a semitone against the tune. */
export function fit(ns: N[], h: Harm, cs: Chord[], tune: N[], snapAll = false): N[] {
  let mates: number[] = [], when = -1;
  return ns.map((n) => {
    const c = chordAt(cs, n.t), end = chordAt(cs, n.t + n.d - 0.01), strong = snapAll || n.d >= 2 || n.t % 3 === 0; let set = strong ? c.pcs : scaleAt(h, c); if (strong && end !== c) { const both = c.pcs.filter((p) => scaleAt(h, end).includes(p)); if (both.length) set = both; }
    const heard = tune.filter((q) => q.t < n.t + n.d - 0.01 && q.t + q.d > n.t + 0.01); const rub = (m: number) => heard.some((q) => { const i = Math.abs(q.m - m) % 12; return Math.min(n.t + n.d, q.t + q.d) - Math.max(n.t, q.t) >= 1 && (i === 1 || i === 11); }); // short grace against a held note is the only rub allowed
    if (Math.abs(n.t - when) > 1e-6) { mates = []; when = n.t; } let best = n.m, cost = 99; for (let k = -5; k <= 5; k++) { const m = n.m + k; if (!set.includes(pc(m))) continue; const w = Math.abs(k) + (rub(m) ? 6 : 0) + mates.reduce((a, q) => a + [9, 9, 2][Math.min(2, Math.abs(q - m))] * +(Math.abs(q - m) < 3), 0) + (k > 0 ? 0.1 : 0); if (w < cost) { cost = w; best = m; } }
    mates.push(best); return { ...n, m: best };
  });
}
/** Close chord shapes in a register, each moving as little as possible from the last. */
export function voicings(cs: Chord[], n: number, lo: number, hi: number): number[][] {
  let prev: number[] | null = null; const mid = (lo + hi) / 2;
  return cs.map((c) => {
    const pool: number[] = []; for (let m = lo; m <= hi; m++) if (c.pcs.includes(pc(m))) pool.push(m); let best: number[] = [], cost = 1e9;
    const go = (i: number, cur: number[]) => {
      if (cur.length === n) { let w = 0; for (let k = 1; k < n; k++) { const g = cur[k] - cur[k - 1]; if (g < 2) w += 14; else if (g === 2) w += 2.5; else if (g > 9) w += 3; } const pcs = new Set(cur.map(pc)); c.core.slice(0, n).forEach((p, k) => { if (!pcs.has(p)) w += k < 2 ? 7 : 2; }); w += (n - pcs.size) * 4; w += prev ? cur.reduce((s, m, k) => s + Math.abs(m - prev![k]), 0) * 0.9 : 0; w += Math.abs(cur.reduce((s, m) => s + m, 0) / n - mid) * 0.35; if (w < cost) { cost = w; best = cur.slice(); } return; }
      for (let k = i; k < pool.length; k++) { cur.push(pool[k]); go(k + 1, cur); cur.pop(); }
    };
    go(0, []); prev = best; return best;
  });
}
/** Wick's bass: root, fifth, and a step that leads to the next bar. */
export function bassline(cs: Chord[], k: Tune, h: Harm, lo = 35, busy = 1): N[] {
  const out: N[] = []; const low = (p: number, near: number) => { let b = p + 24; while (b < lo) b += 12; const o = [b, b + 12].filter((x) => x <= lo + 16); return o.reduce((a, x) => (Math.abs(x - near) < Math.abs(a - near) ? x : a)); }; let last = lo + 9;
  cs.forEach((c, i) => {
    const r = low(c.bass, last), nx = cs[i + 1], hole = c.t % 24 === 18; const fifth = c.pcs.includes((c.root + 7) % 12) ? (c.root + 7) % 12 : (c.root + 6) % 12; const f = low(fifth === c.bass ? c.root : fifth, r - 3);
    if (c.d < 6) { out.push({ t: c.t, d: 2.6, m: r }); last = r; return; }
    out.push({ t: c.t, d: hole ? 5 : busy ? 2.7 : 5.4, m: r }); last = r; if (hole || !busy) return;
    const to = nx ? low(nx.bass, r) : 0, sc = scaleAt(h, c); let step = 0; if (nx && Math.abs(to - r) > 2) for (const s of [to - 2, to - 1, to + 1, to + 2]) if (sc.includes(pc(s)) && Math.abs(s - r) <= 7) { step = s; break; }
    out.push({ t: c.t + 3, d: step && i % 2 ? 1.8 : 2.7, m: f }); last = f; if (step && i % 2) { out.push({ t: c.t + 5, d: 0.9, m: step }); last = step; }
  });
  void k; return out;
}

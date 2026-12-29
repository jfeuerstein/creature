import { expect, it } from 'vitest'; import { newSave, wake, type Save } from '../src/sim/state'; import { cakeToday, eatCake, isMine, setMine, cakeCount, CAKE_WHO, CAKE_N } from '../src/sim/party'; import { CAKES, WAITED, YOURS } from '../src/content/cake'; import { BIRTHDAYS } from '../src/content/days';
const fresh = () => { const d = new Date(2026, 11, 28, 12), s = newSave(d, 5); wake(s, d); return s; };
const at = (s: Save, day: number, days = 20) => { s.day = day; s.days = days; return s; };
const on = (w: string, d: number) => (day: number) => (day === d ? w : null);
it('every birthday has a cake, and no line runs over', () => {
  expect(Object.keys(CAKES).sort()).toEqual(Object.keys(BIRTHDAYS).sort()); expect(CAKE_WHO.length).toBe(CAKE_N);
  for (const c of [...Object.values(CAKES), { ...YOURS, oops: undefined }]) for (const t of [c.first[1], c.lit[1], c.after[1], c.note, ...(c.oops ?? [])]) expect(t.length, t).toBeLessThanOrEqual(112);
  for (const [, t] of WAITED) expect(t.length, t).toBeLessThanOrEqual(112);
});
it('a cake waits two days, and is only eaten once', () => {
  const s = fresh(); const pell = on('pell', 370);
  expect(cakeToday(at(s, 369), pell)).toBeNull(); expect(cakeToday(at(s, 370), pell)).toEqual({ who: 'pell', late: 0 }); expect(cakeToday(at(s, 372), pell)).toEqual({ who: 'pell', late: 2 }); expect(cakeToday(at(s, 373), pell)).toBeNull();
  expect(cakeToday(at(s, 370, 1), pell)).toBeNull(); at(s, 371); eatCake(s, 'pell'); expect(cakeToday(s, pell)).toBeNull(); expect(cakeCount(s)).toBe(1);
});
it('yours comes round every year, and on the 28th if there is no 29th', () => {
  const s = fresh(); setMine(s, 2, 29); s.flags.form = 362; expect(isMine(s, 365 + 58)).toBe(true); expect(isMine(s, 730 + 59)).toBe(true); expect(isMine(s, 730 + 58)).toBe(false);
  setMine(s, 1, 6); expect(cakeToday(at(s, 370), () => null)?.who).toBe('keeper'); eatCake(s, 'keeper'); expect(cakeToday(s, () => null)).toBeNull(); expect(cakeToday(at(s, 735), () => null)?.who).toBe('keeper');
});

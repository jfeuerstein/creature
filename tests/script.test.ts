import { test, expect } from 'vitest';
import fs from 'node:fs';
import { parseStory, merge } from '../src/content/script';
const dir = 'src/content/story/';
const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith('.txt')) : [];
test('story files parse cleanly', () => {
  const s = merge(files.map((f) => parseStory(fs.readFileSync(dir + f, 'utf8'), f)));
  const by: Record<string, number> = {}; s.scenes.forEach((x) => (by[x.who] = (by[x.who] ?? 0) + 1)); const bb: Record<string, number> = {}; s.barks.forEach((x) => (bb[x.who] = (bb[x.who] ?? 0) + 1));
  console.log('scenes', by, 'barks', bb, 'favors', s.favors.length);
  const ids = s.scenes.map((x) => x.id); expect(ids.filter((x, i) => ids.indexOf(x) !== i)).toEqual([]);
  expect(s.errors).toEqual([]);
});
test('parser reads choices', () => {
  const s = parseStory('== pell.1 | A\npell [smile]: Hi\n? Well?\n> Yes\n  pell: Good\n> No\n  pell: Fine\n<\npell: Bye\n! give stamp\n~ pell | after 6 rain | Wet.\n% pell.f1 | pot cup | Need | Thanks');
  expect(s.errors).toEqual([]); expect(s.scenes[0].lines.length).toBe(4); expect(s.barks[0].tags).toEqual(['after 6', 'rain']);
});

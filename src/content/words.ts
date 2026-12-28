// One place to ask for words. Falls back to something plain when a line is missing.
import { CREATURE } from './creatures'; import { Rng } from '../sim/rng'; import { parseStory, merge, type Story } from './script';
const mod = Object.values(import.meta.glob('./text.ts', { eager: true }))[0] as any ?? {}; const raw = import.meta.glob('./story/*.txt', { eager: true, query: '?raw', import: 'default' }) as Record<string, string>;
export const STORY: Story = merge(Object.entries(raw).map(([k, v]) => parseStory(v, k)));
export const SCENE = Object.fromEntries(STORY.scenes.map((s) => [s.id, s]));
export const NAMES: Record<string, string> = { pell: 'Pell', wick: 'Wick', ines: 'Ines', sepple: 'Mr. Sepple', bram: 'Bram', otto: 'Otto', june: 'June', hobb: 'Hobb', quill: 'Dr. Quill', dot: 'Dot', tuck: 'Tuck', fen: 'Fen', smalls: 'the Smalls', marguerite: 'Marguerite' };
const FALL: Record<string, string[]> = { clean: ['It never knew you were there.'], startled: ['It flinched.'], gone: ['Gone.'], quiet: ['The pool has gone quiet.'], record: ['The biggest yet.'], again: ['You have met before.'] };
const r = new Rng(Date.now() & 0xffff); const recent: string[] = []; function pick(a: string[]) { const b = a.filter((x) => !recent.includes(x)); const x = r.pick(b.length ? b : a); recent.push(x); if (recent.length > 24) recent.shift(); return x; }
export const WORDS = {
  name: (w: string) => NAMES[w] ?? w, c: (id: string) => mod.CREATURE_TEXT?.[id] ?? { sign: CREATURE[id]?.name ?? id, meet: '', home: '', habit: '', secret: '', quill: '', hint: '' }, sign: (id: string) => (mod.CREATURE_TEXT?.[id]?.sign ?? CREATURE[id]?.name ?? '') as string,
  find: (id: string) => mod.FIND_TEXT?.[id] ?? { name: id.replace(/([A-Z])/g, ' $1').toLowerCase(), note: '', for: '', gift: '' }, glaze: (k: string) => mod.GLAZE_TEXT?.[k] ?? { name: k.replace('+', ' and '), note: '' }, ing: (k: string) => mod.INGREDIENT_TEXT?.[k] ?? { name: k, note: '' }, mach: (k: string) => mod.MACHINE_TEXT?.[k] ?? { name: k.replace(/([A-Z])/g, ' $1').toLowerCase(), found: '', parts: ['First part', 'Second part', 'Third part', 'Fourth part', 'Fifth part'], done: '', does: '' }, machine(k: string) { return this.mach(k).name as string; },
  react: (k: string) => pick(mod.REACT?.[k] ?? FALL[k] ?? ['...']), potName: () => pick(mod.POT_NAMES ?? ['A Bit Left']), wick: (tag: string) => pick(mod.WICK_LOG?.[tag] ?? ['Water out. Water in.']), loading: () => pick(mod.LOADING ?? ['The sea is on its way out.']), joke: (i: number) => (mod.BUNDLE ?? ['A knot that used to be a rope.'])[i % (mod.BUNDLE?.length ?? 1)] as string, kiln: () => pick(mod.KILN ?? ['Still warm.']),
};
export type Words = typeof WORDS;

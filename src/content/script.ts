// Parser for the story files. Format: docs/WRITING.md
export type Mood = 'smile' | 'flat' | 'o' | 'grin' | 'shut';
export type Line =
  | { k: 'say'; who: string; mood?: Mood; t: string }
  | { k: 'note'; t: string }
  | { k: 'ask'; t: string; opts: { t: string; then: Line[] }[] }
  | { k: 'do'; what: string; arg: string };
export interface Scene { id: string; who: string; n: number; title: string; needs: string[]; lines: Line[] }
export interface Bark { who: string; tags: string[]; t: string }
export interface FavorT { id: string; who: string; kind: string; arg: string; ask: string; thanks: string; /** the second time and after */ ask2?: string; thanks2?: string }
export interface Story { scenes: Scene[]; barks: Bark[]; favors: FavorT[]; errors: string[] }
export const PEOPLE = ['pell', 'wick', 'ines', 'sepple', 'bram', 'otto', 'june', 'hobb', 'quill', 'dot', 'tuck', 'fen', 'smalls', 'marguerite'];
const MOODS = ['smile', 'flat', 'o', 'grin', 'shut'];
/** small physical things a person can do in a scene; see src/render/puppet.ts and the end of src/scenes/shore.ts act() */
export const ACTS = ['hop', 'wave', 'spin', 'bow', 'duck', 'shake', 'nod', 'shiver', 'startle', 'droop', 'laugh', 'point', 'peer', 'stretch', 'turn', 'lift', 'sit', 'near', 'back', 'leave', 'into', 'out', 'carry', 'strike', 'pull', 'wings', 'rest'];
/** what the camera can turn to for a line */
export const PLACES = ['cafe', 'board', 'light', 'boat', 'sea', 'steps', 'post', 'workshop', 'study', 'home', 'bench', 'jetty', 'sky', 'street'];
const MAX = 125;

export function parseStory(src: string, file = ''): Story {
  const out: Story = { scenes: [], barks: [], favors: [], errors: [] }; let sc: Scene | null = null; let ask: Extract<Line, { k: 'ask' }> | null = null; let opt: Line[] | null = null;
  const err = (n: number, m: string) => out.errors.push(`${file}:${n + 1} ${m}`);
  src.split('\n').forEach((raw, n) => {
    const l = raw.trim(); if (!l || l.startsWith('//')) return;
    if (l.startsWith('== ')) {
      const m = /^== ([a-z0-9]+)\.(\w+)\s*\|\s*(.+)$/i.exec(l); if (!m) return err(n, 'bad scene header'); if (ask) err(n, 'choice before this scene was not closed with <');
      sc = { id: `${m[1]}.${m[2]}`, who: m[1], n: parseInt(m[2]) || 0, title: m[3], needs: [], lines: [] }; ask = opt = null; out.scenes.push(sc); return;
    }
    if (l.startsWith('~ ')) { const p = l.slice(2).split('|').map((x) => x.trim()); if (p.length < 3) return err(n, 'bark needs who | tags | text'); if (!PEOPLE.includes(p[0])) err(n, 'unknown person ' + p[0]); const t = p.slice(2).join('|'); if (t.length > MAX) err(n, `line is ${t.length} characters, limit ${MAX}`); const tags: string[] = []; const w = p[1].split(/\s+/); for (let i = 0; i < w.length; i++) if (w[i] === 'after' || w[i] === 'before') tags.push(w[i] + ' ' + w[++i]); else tags.push(w[i]); out.barks.push({ who: p[0], tags, t }); return; }
    if (l.startsWith('% ')) { const p = l.slice(2).split('|').map((x) => x.trim()); if (p.length !== 4 && p.length !== 6) return err(n, 'favor needs id | kind | ask | thanks, and perhaps ask again | thanks again'); const [kind, ...a] = p[1].split(/\s+/); out.favors.push({ id: p[0], who: p[0].split('.')[0], kind, arg: a.join(' '), ask: p[2], thanks: p[3], ask2: p[4], thanks2: p[5] }); return; }
    if (!sc) return err(n, 'text outside a scene: ' + l.slice(0, 40));
    if (l.startsWith('@ ')) { sc.needs.push(l.slice(2).trim()); return; }
    const put = (x: Line) => (opt ?? sc!.lines).push(x);
    if (l.startsWith('?')) { if (ask) return err(n, 'choices cannot be nested'); ask = { k: 'ask', t: l.slice(1).trim(), opts: [] }; opt = null; sc.lines.push(ask); return; }
    if (l.startsWith('>')) { if (!ask) { ask = { k: 'ask', t: '', opts: [] }; sc.lines.push(ask); } opt = []; const t = l.slice(1).trim(); if (t.length > 46) err(n, `choice is ${t.length} characters, limit 46`); ask.opts.push({ t, then: opt }); return; }
    if (l === '<') { if (!ask) return err(n, '< without a choice'); if (ask.opts.length < 2) err(n, 'a choice needs two options'); ask = opt = null; return; }
    if (l.startsWith('! ')) { const [w, ...a] = l.slice(2).split(/\s+/); if (w === 'act') { if (a[0] !== 'keeper' && !PEOPLE.includes(a[0])) err(n, 'unknown actor ' + a[0]); if (!ACTS.includes(a[1])) err(n, 'unknown act ' + a[1]); } if (w === 'look' && !PLACES.includes(a[0])) err(n, 'unknown place ' + a[0]); if (w === 'rope' && !a.every((x) => PEOPLE.includes(x))) err(n, 'a rope needs two people'); if ((w === 'prop' || w === 'drop' || w === 'behind' || w === 'hold') && a[1] !== 'keeper' && !PEOPLE.includes(a[1])) err(n, `${w} needs a model and a person`); put({ k: 'do', what: w, arg: a.join(' ') }); return; }
    const m = /^([a-z]+)\s*(?:\[(\w+)\])?\s*:\s*(.+)$/.exec(l); if (!m) return err(n, 'cannot read: ' + l.slice(0, 50));
    if (m[3].length > MAX) err(n, `line is ${m[3].length} characters, limit ${MAX}`);
    if (m[1] === 'note') return put({ k: 'note', t: m[3] });
    if (!PEOPLE.includes(m[1])) return err(n, 'unknown speaker ' + m[1]); if (m[2] && !MOODS.includes(m[2])) err(n, 'unknown mood ' + m[2]);
    put({ k: 'say', who: m[1], mood: m[2] as Mood | undefined, t: m[3] });
  });
  if (ask) out.errors.push(file + ': last choice not closed with <');
  return out;
}
export function merge(all: Story[]): Story { return { scenes: all.flatMap((s) => s.scenes), barks: all.flatMap((s) => s.barks), favors: all.flatMap((s) => s.favors), errors: all.flatMap((s) => s.errors) }; }

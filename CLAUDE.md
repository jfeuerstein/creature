# Working on Slackwater

A portrait life sim in TypeScript and three.js. Read [docs/DESIGN.md](docs/DESIGN.md) for what it is, [docs/DECISIONS.md](docs/DECISIONS.md) for calls already made, [docs/WRITING.md](docs/WRITING.md) before writing any line a character says.

## Commands

| | |
| --- | --- |
| `npm run dev` | dev server on 5173; `/viewer.html?pack=c1&a=shoreCrab` shows a model |
| `npm run check` | types |
| `npm test` | rules, a simulated year for three kinds of player, script checks, sound |
| `npm run build` | release in `dist/`, with the offline worker |
| `node tools/offline.mjs` | opens the build, cuts the network, opens it again |
| `tools/draft.sh` | stable copy on 5180 for playing while files change |
| `tools/open.sh 7001 fresh` | a phone you can hold from a terminal; see [tools/PLAYING.md](tools/PLAYING.md) |
| `tools/monkeys.sh 40 "- 1" "d30 2"` | random players looking for crashes |
| `node tools/play.mjs PORT js "$(cat tools/walks.js)"` | walks to everything on the shore and lists what it could not reach |
| `SAVES=1 npx vitest run tests/year.test.ts -t saves` | sample saves from day 3 to day 350 in `.shots/saves` |
| `npx vitest run tests/year.test.ts --silent=false` | the same year, with its table printed even when an agent runs it |
| `tools/blender.sh art/village.py` | sculpt a pack; writes `public/models/<pack>.glb` |

## Shape of the code

- `src/sim/` is the rules: pure, seeded, no screen. `plan.ts` decides a day (animals, bundles, fish), `state.ts` holds the save and everything that changes it, `cal.ts` tides, seasons, the eight looks of a year and weather, `usual.ts` what keeps an ordinary day from being the last one (dishes, history lines, the long shadow), `late.ts` the second half of the year (slips, lodgers, the window), `long.ts` dates and the big events, `ways.ts` walking round things, `party.ts` birthdays and whose cake is out, `gull.ts` who gets which half of a heap, `far.ts` the lamps across the bay and Miss Tew, `rest.ts` what the log still lacks.
- `src/content/` is what exists: animals, goods, map, your own face (`face.ts`), and the story in `story/*.txt` (its little language is explained in WRITING.md and parsed by `script.ts`); `words.ts` gathers what the writers' files export (`daily.ts`, `late.ts`, `ink.ts`), with plain words to fall back on; `page.ts` writes the diary from the day's news, `cake.ts` holds the birthday words.
- `src/scenes/` is what you touch: `shore.ts` the walkable world, `director.ts` who stands where and what gets out of the way while people talk, `close.ts` and `meet.ts` the close-ups, `under.ts` the walk along the bottom, `lodge.ts` the rooms with somebody in them, `window.ts` the stained glass, `sights.ts` the things that happen once, `dress.ts` what the keeper wears, `quay.ts` fishing and rowing, `tideline.ts` the four things that wash in, `gull.ts` the bird, `sand.ts` four ways of digging, `far.ts` the other side of the bay, `cake.ts` birthdays, `wheel.ts` pottery, `house.ts`, `doorway.ts`.
- `src/render/` is the look: `clay.ts` patches every material with thumbprints, soft light and water; `puppet.ts` moves everything at 12 poses a second; `chalk.ts` writes the tide board; `paint.ts` turns a photograph into oils.
- `src/game.ts` joins them; `long.ts` and `later.ts` do the same for the big days and for the second half of the year. `src/feel.ts` holds every number that decides how touch feels.

## Rules

- Simulation stays separate from rendering, and random choices come from `Rng`, never `Math.random`, in `src/sim/`.
- Nothing punishes a missed day. No streaks, no timers to pay past, no currency for money.
- Any change to rates or rewards: run `npm test` and read the table the year simulation prints.
- Look at pictures of what you changed before calling it done. Close-ups must be finishable by `auto` in the play tool.
- Models: Blender metres x 10 = game units, facing -Y, base at z 0, moving parts as child nodes named `<asset>.<part>`; variants start with `_` families such as `mouth_smile` ([docs/ART.md](docs/ART.md)).
- No files from other games, no downloaded art, music or fonts beyond the two in `package.json`.

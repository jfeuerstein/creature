# Art guide: how every model in Slackwater is made

Everything is hand-sculpted-looking clay, built by Blender scripts in `art/` with the kit in `art/clay.py`, and drawn in the game by the clay shader in `src/render/clay.ts` (it adds thumbprints, soft wax light and gloss; never model fingerprints or bake textures).

**Worked example:** `art/player.py`. Read it and `art/clay.py` first.

## Loop

```bash
tools/blender.sh art/yourfile.py                      # builds, prints size and triangles, packs public/models/<pack>.glb (a few seconds)
# a dev server is already running on port 5173 (if not: npx vite --port 5173 &)
node tools/shot.mjs "viewer.html?pack=people&a=pell&zoom=1.4&pitch=.25" .shots/pell.png 1500 520     # four sides of one model
node tools/shot.mjs "viewer.html?pack=people&cols=5" .shots/people.png 1500 1000                      # contact sheet of the whole pack
```
`&show=mouth_o,eyes_shut` swaps replacement parts. **Open every picture you take and be hard on it.** The bar is a frame from an Aardman or Laika film: clear silhouette, appealing face, chunky confident shapes. A stranger should name the animal or object at thumbnail size. Rework anything that is a blob, looks assembled from primitives, floats, or intersects badly.

## Rules

- Sculpt in metres: **0.17 is the player's height**. Export multiplies by 10, so sizes below in *units* are Blender metres x 10. Base on z = 0, centred on the origin, **facing -Y**.
- One script can define helpers and several packs. Call `export('pack', [Asset(...), ...])`. Asset ids are camelCase exactly as listed. Part names use letters and digits; an underscore means a replacement family (`eyes_open`, `eyes_shut`), of which the game shows one at a time.
- `Asset(name, {'body': (None, [...]), 'head': ((pivot), [...])}, tris=N, parents={'handR':'armR'})`. Pivots sit at the real joint. The game rotates and moves these parts in code: no armatures, no animation.
- Chunky and simplified, slightly too big heads, eyes and hands. Nothing thinner than about 0.0022 m on people and 0.0016 m on small things (thin parts vanish on a phone). No straight machine edges, no perfect symmetry, no repeated identical copies side by side: vary them with a seeded `random`.
- Use two to five clay colours per model plus an accent. Saturated enough to read at small size, warm overall. Palette: sand `#E2BE8C`, cream `#EBDCC0`, rust `#B4532F`, brick `#C65D3C`, teal `#3E7E78`, navy `#2F4858`, moss `#7E8F4A`, mustard `#E3B34A`, pink `#E58F86`, lilac `#9A86B0`, rock `#7C7F86`, dark rock `#565E68`, wood `#8A6A4A`, dark wood `#5A3520`, ink `#2F2924`. Animals keep their true colours, turned up a little.
- Materials: `clay(hex, gloss)`: 0 dry, .3 damp, .6 glazed, .9+ beads and eyes. `glow(hex, power)`: windows, lamps, lures. `glass(hex)`: tanks, jellyfish bells, bubbles.
- Eyes sell the character. Black glazed beads with a tiny white highlight ball, or white balls with big pupils. Everything with a face gets `eyes_open` and `eyes_shut`.
- Fonts and lettering: none in models.
- Do not edit `art/clay.py`, `src/` or other people's files. If the kit cannot do something you need, write a helper in your own file.
- Triangle budgets are upper limits. The kit splits the budget between pieces by area; many tiny pieces waste it.

## The packs

| Pack | What is in it | Script |
| --- | --- | --- |
| player, people, newcomers, faces | You and the neighbors, with their mouths, brows and hands; `faces` is hair, whiskers and glasses | `art/<pack>.py` |
| c1, c2, c3, odds | 72 animals and eight left out of the Book; `odds` is what they wear or carry on odd days | `creatures1` to `creatures3`, `odds` |
| ground, shore, tideline, hands | Stones, weed, sand, the pools, the harbor; what washes in; the hands and tools in close-ups | `art/<pack>.py` |
| village, machines, works, works2, site | Houses, the seven machines, everything in Hobb’s order book, his building sites | `art/<pack>.py` |
| house, home1, home2 | The Tide House, and what goes in the front room | `art/<pack>.py` |
| sets, sets2, covers, deep | Backdrops for close-ups, one to a zone, and the sea floor | `art/<pack>.py` |
| rooms, rooms2, oldtown | Rooms on the old street, and the street itself | `art/<pack>.py` |
| finds, wear, wardrobe | What the sea brings, hats, scarves and coats | `art/<pack>.py` |
| sights, seasons, year, year2, cakes | Things that happen once, dressing for the seasons and the twelve dates, birthday cakes and the tent | `art/<pack>.py` |
| window, far | The lighthouse window, and the houses across the bay | `art/<pack>.py` |

A part's geometry is modeled where it stands in the finished thing, and its pivot is given beside it. Passing geometry around the origin and a pivot as well moves the part twice, and it disappears inside its neighbor.

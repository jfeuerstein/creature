# Writing guide: voices, story and script format

Read `docs/DESIGN.md` first (the sections on the visit, the village and the drowned street). This file is what writers build from.

## Tone

Dry, warm, observant, a little salty. People here are kind and evasive. Jokes come from character, never from winking at the player. Sadness is said in few words and usually about an object. Think of a good children's book that adults keep. No quips at the end of every line, no "adventurer", no pep talk, no modern slang, no therapy language, no lists of three adjectives, no line that explains the feeling it just showed. Nobody says "cozy", "journey" or "magical". American spelling.

**Lengths:** a line of dialogue is at most 110 characters, and most are under 70. A scene is 7 to 16 lines. Leave room for silence: `...` alone is a line. The player is the new keeper of the Tide House and never speaks in quotes; choices are short and in first person.

## Voices

| Who | How they talk |
| --- | --- |
| **Pell** she, hermit crab, postmistress, lives in a chipped teapot | Brisk, precise, proud. Counts things. Postal rules for everything. Changes the subject to parcels when it gets close |
| **Wick** he, very old lobster, lighthouse and tide log | Slow, exact, gives times and heights. Trails off when it matters. Calls the player "keeper" |
| **Ines** she, anemone, café on the rock | Generous, bossy, feeds you mid-sentence. Never admits the café has moved |
| **Mr. Sepple** he, cuttlefish, tailor | Theatrical, formal, says "Quite well, thank you" too fast. His skin gives him away, and stage notes mention its color |
| **Bram** he, oystercatcher, ferryman who hates wet feet | Boasts, haggles, complains about water. Goes short and plain when ashamed |
| **Otto** he, lugworm, stonemason, only at low water | Few words. Talks about stone when he means people. Gentle |
| **June** she, moon jelly, lamplighter, only at high water | Drifts between thoughts, notices light, asks odd questions, sudden clear remarks |
| **Hobb** they, limpet, carpenter, back on one spot by dark | Practical, deadpan, measures everything in "steps from my mark" |
| **Dr. Quill** she, sea urchin, naturalist, wears what she picks up | Grand, footnotes herself, corrects others, terrified of being corrected |
| **The Smalls** they, young shannies: Dot (bold), Tuck (literal), Fen (dreamy) | Share sentences, one clause each. Interrupt. Fen says the true thing by accident |
| **Marguerite** she, cormorant, Wednesday market boat | Worldly, blunt, fond. Prices everything, including feelings |

## What really happened (nobody tells it straight until late)

Twelve years ago the village stood on Lower Street, below today's harbor wall. A tide bell hung at the end of it, and Wick rang it from the lighthouse line whenever the tide turned. One night the sea went out too far and came back wrong. **Everybody lived.** The street did not.

The bell never rang, because it was not there. Bram had taken it down that afternoon to polish it as a surprise: it was Wick's twentieth year as keeper, and the whole village was in on a party with a banner, a cake and twenty candles. Bram was on his way back with it when the cart axle broke. Wick pulled the line, heard nothing, and ran door to door instead. Afterward he tore the page out of the log, because it said *bell missing, B. seen with cart*. He has let everyone think the bell was simply too late. **Bram thinks it is his fault. Wick thinks it is his, for not checking. Neither knows the other knows.** Everyone else has a small private shame about that night, and each is smaller and kinder than they believe.

Now Wick bangs a saucepan lid when the tide turns. Ask why there is no bell and people change the subject.

### The 24 doorways

One is uncovered at each lowest tide, in this order. Each is a small room with a few things in it. The player clears sand, looks, and takes or leaves one thing.

| # | Room | What is there | What it means |
| --- | --- | --- | --- |
| 1 | A hallway | Ten coat hooks, ten coats' worth of rust, one small boot | A street was here. The boot is Fen's |
| 2 | A long table | Dinner laid for ten and never eaten | They left mid-meal, together |
| 3 | The post room | A letter to "Whoever is last out" | Pell wrote it. Unopened |
| 4 | A tailor's window | A festive coat, one sleeve missing | Mr. Sepple was sewing for a party |
| 5 | A bedroom | Three tiny beds, one made | Dot always makes hers |
| 6 | The street clock | Stopped at eight minutes to midnight | Wick's log says the tide turned at eleven |
| 7 | A workshop | A worn ring on the floor, a chest of letters | Hobb's old mark. The letters are Pell's, kept safe for her |
| 8 | A fitting room | A mirror under a sheet, a recipe book | Ines's book, in Sepple's shop. He was learning to cook for her |
| 9 | The café kitchen | A pan still on the stove, a stone chisel | Otto ate here every night, alone, at closing |
| 10 | A study | A suitcase packed before the flood | Quill was about to run away from her own book |
| 11 | A storeroom | Seven shells and pots, each a little larger | Pell used to move house gladly |
| 12 | The boathouse | A pair of dry boots by the door | Bram was not out in his boat that night |
| 13 | The stair foot | A door off its hinges, hand marks in the clay | Someone held it up while everyone passed. It was Otto |
| 14 | The stair turn | A lamp, burned to the end | June lit the way, and talked all night to a voice at the door below |
| 15 | A nursery shelf | A rag boat | Quill carried out her suitcase and left Dot's toy. She has never said so |
| 16 | An archway | A splash of every color on the wall | Sepple's skin was the light they followed. He has dressed over it since |
| 17 | The café step | A rope tied to a table leg | Ines would not leave until everyone had been counted |
| 18 | The bell post | An empty bracket, an old coat | Wick was here. So he knew the bell was gone |
| 19 | A shed | A polish tin and rags | Somebody was cleaning brass |
| 20 | A schoolroom | A banner: 20 YEARS, WICK | It was a party for him |
| 21 | A pantry | A cake with twenty candles, never lit | Everyone knew except Wick |
| 22 | The hill road | A handcart with a broken axle | Bram was bringing it back |
| 23 | A mantelpiece | A note: "Back by eleven. Don't tell Wick. B." | He nearly made it |
| 24 | The end of the street | The bell | It is dented, green and whole |

**Ending.** The bell is rebuilt (machine 12). Bram says it standing in the water. Wick takes the folded page from inside his hatband: he has carried it for twelve years to protect Bram. For each of the 24 doorways the player chooses: bring it up the hill, or leave it to the sea as a reef. The page goes back in the log. Wick hands over the pen. The bell rings when the tide turns, and Otto and June are both there to hear it.

## Script format

Plain text files in `src/content/story/`. One file per person or topic. The parser is `src/content/script.ts`; run `npx vitest run tests/script.test.ts` to check your files.

```
== pell.3 | Room for one more            scene id | title (shown in the log afterward)
@ needs pot                              optional conditions, see below
note: Pell has a parcel on her head. It is not for her.
pell [smile]: Hold this. No, by the edges. It's registered.
pell [shut]: ...
? Is that a crack in the spout?          a choice: optional prompt, then options
> It lets the light in.
  pell [grin]: It does. I've always said so. Since this morning.
> You could fix it.
  pell [flat]: With what? I'd have to get out.
<                                        end of the choice
pell: Off you go. The post doesn't walk itself. Well. It does. I walk it.
! give stamp                             optional effect
```

- Moods in brackets pick the face: `smile flat o grin shut` (shut = eyes closed). No bracket keeps the last one.
- `note:` is quiet narration, for what is seen or done. Use it sparingly, at most three in a scene.
- Conditions: `@ needs pot`, `@ needs creature:<id>`, `@ needs find:<id>`, `@ door 6` (doorway 6 has been opened), `@ low` or `@ high` (tide), `@ season winter`, `@ machine 6`, `@ after hobb 5` (Hobb's fifth scene is done), `@ day 60` (days played), `@ weekday monday`, `@ flag <name>`. A scene also waits for its place in the order.
- Effects: `! give <item>`, `! moves <who>`, `! flag <name>`.
- Stage directions, so that things are shown and not only told. They run just before the line that follows them.
  - `! act <who> <what>`: `hop` (one jump for joy), `wave`, `spin`, `bow`, `duck` (down and up again), `shake` (no), `nod`, `shiver`, `startle` (jumps back), `droop`, `laugh`, `point`, `peer` (leans in to look), `stretch`, `turn` (turns their back, then round again), `lift` (holds something up), `sit`, `near` (a step toward you), `back` (a step away), `leave` (walks out of the picture and stays out), `into` (climbs into the last thing brought on), `out` (climbs out again), `strike` (hits something with one arm), `pull` (hauls on a rope), `wings` (holds both arms or wings out until `rest`, the next act or the end), and `carry` with a second name (`! act keeper carry bram`: up on the head, across, and down on the other side). People stay where a scene put them. `keeper` is the player.
  - `! prop <model> <who> [scale]` puts a model down beside somebody for this scene; `! drop` lets it fall from above, and `! behind` stands it at their back. Models are the names in `public/models`, and `puddle`.
  - `! hold <model> <who> [scale]` puts something in their hands, held out where it can be seen, until the scene ends or `! hold none <who>`; the pack `hands` was made for this. `! rope <who> <who>` strings a rope between two people.
  - `! look <place>` turns the camera to a place for the next line, then comes back to whoever speaks: `cafe board light boat sea steps post workshop study home bench jetty sky street`.
  - If a line says that something is there, or that somebody does something, the picture has to show it: with a place, a thing, an act, or by changing the line.

### Daily lines (barks)

```
~ pell | any | The 9:15 was late. I am the 9:15.
~ pell | rain | Parcels are waterproof. Recipients vary.
~ pell | after 6 | ...                    only after scene 6
~ pell | pot | ...                        she owns a pot you made
```
Tags: `any`, `rain fog storm clear wind`, `spring summer autumn winter`, `low high`, `morning`, `spring-tide` (very low tide today), `market` (Wednesday), `music` (Friday), `after N`, `before N`, `pot`, `new` (you caught something new today), `away` (you were gone three days or more: glad, never scolding). Combine with a space: `after 6 rain`.

### Animals doing something (`src/content/oddtext.ts`)
One tag for the card, one title, and lines of one or two sentences that notice something. The animal is `{it}`; `a {it}` becomes `an` when it has to. A line written for one animal (`shoreCrab:cup`) is always used before a general one, once. Hints (`soon`) are heard on the shore before the animal is found, and never say what it is.

### Seen from the boat, and house numbers (`src/content/sea.ts`, `src/content/plates.ts`)
Three short lines while you keep still, in order, then a card. The lines say what is there; the card says the thing nobody would think of. A plate gets one or two sentences about the house and its people that the doorway has not told yet, and contradicts nothing in the table above.

### Favors

```
% ines.f1 | pot bowl | Soup is ready and I have nothing to put it in. | Look at that. It holds soup and everything.
```
`% id | kind detail | the ask | the thanks`. Kinds: `pot <bowl|cup|jar|vase|bottle|dish>`, `find <any|sea|street|far|id>`, `creature <zone 1-7|Q|id>` (show them one), `deliver <who>` (carry a parcel), `fish <any|id>`, `lift 3` (three clean meetings today), `glass 10`, `glaze <id>`, `weed`, `look <place>` (go and check something).

# Model lists

Exact ids. Sizes in game units (Blender metres x 10; the player is 1.9 tall).

## Creatures

Shown large, close to the camera, on wet rock or sand, seen from above at about 50 degrees and also in tanks from the side. Longest side **1.2 to 1.6 units** for every species (the game scales them), base on z = 0, facing -Y. 1,500 to 3,500 triangles, the better ones at the top. These 72 animals are what the player collects for a year: each must be recognizable as its real species, beautiful, and a bit of a character. Real anatomy first, then charm: a tilted brow, a sulky mouth, one claw bigger than the other. Look up the real animal from memory in detail (pattern, colour, posture) before sculpting. Packs: `c1` (rows 1 to 24), `c2` (25 to 48), `c3` (49 to 72).

Movable parts by kind: **crab**: legsL, legsR, clawL, clawR, eyes_*; **fish**: tail, finL, finR (and finD if it has a showy back fin), jaw if it gapes, eyes_*; **snail**: shell (the shell alone), foot (the soft body, so it can peek out), feel (feelers); **star**: arm1..armN, each pivoting at the disc; **worm**: seg1..seg4 body sections in a chain; **slug**: gill or cerata as one part, feel; **jelly**: bell, arms (hanging part); **other**: whatever moves. Anything with eyes gets `eyes_open` and `eyes_shut`.

| # | id | animal | kind | touch | the sign players read |
| --- | --- | --- | --- | --- | --- |
| 1 | `seaSlater` | Sea slater (Ligia oceanica) | other | coax | Legs at the edge of the lantern light |
| 2 | `roughPeriwinkle` | Rough periwinkle (Littorina saxatilis) | snail | lift | Dots in the cracks of the wall |
| 3 | `sandHopper` | Sand hopper (Talitrus saltator) | other | dig | The wrack line is popping |
| 4 | `bristletail` | Bristletail (Petrobius maritimus) | other | coax | A silver flick on dry stone |
| 5 | `acornBarnacle` | Acorn barnacle (Semibalanus balanoides) | other | coax | A click as the wall dries |
| 6 | `razorClam` | Razor clam (Ensis magnus) | other | dig | A keyhole dent in the sand |
| 7 | `commonCockle` | Common cockle (Cerastoderma edule) | other | dig | Two small holes, side by side |
| 8 | `brownShrimp` | Brown shrimp (Crangon crangon) | other | sweep | A puff of sand in the run |
| 9 | `maskedCrab` | Masked crab (Corystes cassivelaunus) | crab | dig | Two feelers like a drinking straw |
| 10 | `lesserWeever` | Lesser weever (Echiichthys vipera) | fish | follow | A small black fin in the sand |
| 11 | `sandGoby` | Sand goby (Pomatoschistus minutus) | fish | lift | A shell that has been tidied |
| 12 | `youngFlounder` | Young flounder (Platichthys flesus) | fish | follow | A patch of sand that blinks |
| 13 | `seaMouse` | Sea mouse (Aphrodita aculeata) | other | follow | A bristly cushion after a storm |
| 14 | `glassPrawn` | Glass prawn (Palaemon elegans) | other | sweep | Legs with nothing attached |
| 15 | `flatTopshell` | Flat topshell (Steromphala umbilicalis) | snail | lift | Stripes on a wet stone |
| 16 | `dogWhelk` | Dog whelk (Nucella lapillus) | snail | lift | A mussel with a neat round hole |
| 17 | `seaSpider` | Sea spider (Pycnogonum litorale) | other | coax | A stitch of thread that walks |
| 18 | `cushionStar` | Cushion star (Asterina gibbosa) | star | lift | A pincushion under a stone |
| 19 | `shoreCrab` | Shore crab (Carcinus maenas) | crab | lift | A stone that settles |
| 20 | `rockGoby` | Rock goby (Gobius paganellus) | fish | coax | A fish that sits up |
| 21 | `wormPipefish` | Worm pipefish (Nerophis lumbriciformis) | fish | sweep | Weed that swims upstream |
| 22 | `peaCrab` | Pea crab (Pinnotheres pisum) | crab | coax | A mussel that rattles |
| 23 | `commonStarfish` | Common starfish (Asterias rubens) | star | lift | A mussel hunched over |
| 24 | `brittleStar` | Brittle star (Ophiothrix fragilis) | star | lift | Thin arms from every crack |
| 25 | `porcelainCrab` | Porcelain crab (Porcellana platycheles) | crab | lift | A flat stone with a hairy edge |
| 26 | `scaleWorm` | Scale worm (Harmothoe impar) | other | lift | A row of roof tiles |
| 27 | `butterfish` | Butterfish (Pholis gunnellus) | fish | lift | A stone with a wet tail |
| 28 | `chiton` | Chiton (Lepidochitona cinerea) | snail | lift | A fossil that grips |
| 29 | `seaHare` | Sea hare (Aplysia punctata) | slug | follow | Purple ink in the weed |
| 30 | `seaStickleback` | Sea stickleback (Spinachia spinachia) | fish | coax | A nest tied up with thread |
| 31 | `velvetSwimmingCrab` | Velvet swimming crab (Necora puber) | crab | coax | Red eyes under a ledge |
| 32 | `squatLobster` | Squat lobster (Galathea squamifera) | crab | coax | Something leaves backwards |
| 33 | `longSpinedSeaScorpion` | Long-spined sea scorpion (Taurulus bubalis) | fish | lift | A stone that gapes |
| 34 | `lumpsucker` | Lumpsucker (Cyclopterus lumpus) | fish | coax | A round thing refusing to leave |
| 35 | `seaLemon` | Sea lemon (Doris pseudoargus) | slug | lift | Half a lemon on the rock |
| 36 | `graySeaSlug` | Gray sea slug (Aeolidia papillosa) | slug | follow | An anemone missing its tips |
| 37 | `cowrie` | Cowrie (Trivia monacha) | snail | lift | A pink bean on a sea squirt |
| 38 | `starSeaSquirt` | Star sea squirt (Botryllus schlosseri) | other | lift | Flowers painted on a stone |
| 39 | `stalkedJellyfish` | Stalked jellyfish (Calvadosia campanulata) | jelly | coax | A tiny goblet on red weed |
| 40 | `blueRayedLimpet` | Blue-rayed limpet (Patella pellucida) | snail | lift | A spark of blue on the kelp |
| 41 | `edibleCrab` | Edible crab (Cancer pagurus) | crab | lift | A pie crust under the ledge |
| 42 | `spiderCrab` | Spider crab (Maja brachydactyla) | crab | follow | A bush that walks |
| 43 | `curledOctopus` | Curled octopus (Eledone cirrhosa) | other | coax | Empty shells outside a door |
| 44 | `ballanWrasse` | Ballan wrasse (Labrus bergylta) | fish | sweep | Pecking sounds on the rock |
| 45 | `congerEel` | Conger eel (Conger conger) | fish | coax | A door in the rock that breathes |
| 46 | `seahorse` | Short-snouted seahorse (Hippocampus hippocampus) | fish | coax | Weed with a curl that holds on |
| 47 | `commonSunstar` | Common sunstar (Crossaster papposus) | star | lift | A dozen arms in the kelp |
| 48 | `queenScallop` | Queen scallop (Aequipecten opercularis) | other | sweep | A clap in the dark |
| 49 | `lightBulbSeaSquirt` | Light-bulb sea squirt (Clavelina lepadiformis) | other | lift | A row of tiny lamps |
| 50 | `catshark` | Small-spotted catshark (Scyliorhinus canicula) | fish | coax | A purse tied to the kelp |
| 51 | `thornbackRay` | Thornback ray (Raja clavata) | fish | follow | A kite asleep under sand |
| 52 | `johnDory` | John Dory (Zeus faber) | fish | sweep | A plate that turns and is gone |
| 53 | `deadMansFingers` | Dead man's fingers (Alcyonium digitatum) | other | coax | A hand at the window |
| 54 | `cupCoral` | Cup coral (Caryophyllia smithii) | other | lift | A small crown on a doorstep |
| 55 | `anglerfish` | Anglerfish (Lophius piscatorius) | fish | coax | A ragged mat with a lure |
| 56 | `cottonSpinner` | Cotton spinner (Holothuria forskali) | other | lift | A dark loaf on the step |
| 57 | `redGurnard` | Red gurnard (Chelidonichthys cuculus) | fish | follow | Footsteps, but a fish |
| 58 | `whiting` | Whiting (Merlangius merlangus) | fish | line | A small pull, then nothing |
| 59 | `sandSmelt` | Sand smelt (Atherina presbyter) | fish | line | A silver stripe under the lamp |
| 60 | `grayMullet` | Gray mullet (Chelon labrosus) | fish | line | Lips at the surface |
| 61 | `mackerel` | Mackerel (Scomber scombrus) | fish | line | The whole surface shivers |
| 62 | `seaBass` | Sea bass (Dicentrarchus labrax) | fish | line | A swirl by the lamp post |
| 63 | `garfish` | Garfish (Belone belone) | fish | line | A needle on top of the water |
| 64 | `sandEel` | Sand eel (Ammodytes tobianus) | fish | line | A silver knot under the lamp |
| 65 | `commonSquid` | Common squid (Loligo forbesii) | other | line | A red blush under the lamp |
| 66 | `seaTrout` | Sea trout (Salmo trutta) | fish | line | A leap in the rain |
| 67 | `harborPorpoise` | Harbor porpoise (Phocoena phocoena) | fish | follow | A breath in the fog |
| 68 | `compassJellyfish` | Compass jellyfish (Chrysaora hysoscella) | jelly | sweep | Brown lines like a compass |
| 69 | `byTheWindSailor` | By-the-wind sailor (Velella velella) | jelly | sweep | A fleet of tiny blue sails |
| 70 | `combJelly` | Comb jelly (Pleurobrachia pileus) | jelly | sweep | Rainbows rowing in rows |
| 71 | `seaSparkle` | Sea sparkle (Noctiluca scintillans) | jelly | sweep | The oars light up |
| 72 | `baskingShark` | Basking shark (Cetorhinus maximus) | fish | follow | A shadow longer than the boat |

`seaSparkle` is a glowing swirl of tiny lights in a blob of dark resin water. `harborPorpoise` and `baskingShark` are whole animals, seen from the boat. `starSeaSquirt`, `acornBarnacle`, `deadMansFingers`, `cupCoral` and `lightBulbSeaSquirt` sit on a small lump of rock; their moving part is `polyp1..n` or `feet` (barnacle).

## People: pack `people`

5,000 to 8,000 triangles each. These are the actors: they carry the whole story, in close-up, for a year. Every one has `body`, `head` (if the animal has one; otherwise the face sits on the body), `eyes_open`, `eyes_shut`, `mouth_smile`, `mouth_flat`, `mouth_o`, `mouth_grin`, `armL`, `armR` (or the animal's equivalent under the same names: claws, wings, tentacles), plus the extras listed. Pell's first sculpt is in `art/reference/pell_original.py` and `.shots/pell_final.png`: match its charm.

| id | who | height | must have | extra parts |
| --- | --- | --- | --- | --- |
| `pell` | Hermit crab postmistress living in a chipped cream teapot with a blue band, spout as chimney, lid as roof; postal cap, mail satchel with letters | 1.5 | worried, proud eyebrows; big claw and small claw | `lid`, `legsL`, `legsR`, `parcel` (held on top, hidden by default as `held_parcel`), `pot` (the teapot alone, so the game can hide it) |
| `wick` | Very old barnacled lobster, lighthouse keeper: yellow oilskin sou'wester and coat, white whisker feelers, brass spectacles, a saucepan lid and wooden spoon | 2.2 | stooped, enormous gentle claws, one smaller where it regrew | `feelL`, `feelR`, `held_lid`, `held_spoon`, `tail` |
| `ines` | Beadlet anemone, café owner: deep red column with a gingham apron, crown of thick waving tentacles as hair, tray of cups | 1.6 | round generous face, headscarf knot | `hair1`..`hair8`, `held_tray` |
| `sepple` | Cuttlefish tailor: long elegant face with eight short arms as a beard, frilled fin like a cape, loud patterned coat, tape measure round the neck, pincushion on an arm | 2.0 | W-shaped pupils, arched brows, tiny bow tie | `beard1`..`beard6`, `frill`, `coat` (separate so it can come off, plain apron underneath) |
| `bram` | Oystercatcher ferryman: black and white, long orange-red bill, pink legs held high, navy captain's cap, rope over a shoulder, rubber boots hung round his neck, never worn | 2.1 | red eye with a ring, puffed chest | `bill` (lower half, opens) in place of mouths, `legL`, `legR`, wings as arms |
| `otto` | Lugworm stonemason: stout segmented rust-brown body rising out of a sand hole, feathery red gills like a scarf, leather apron, dust goggles pushed up, chisel and mallet | 1.7 | shy small eyes, soft smile | `mound` (his sand hole), `held_mallet`, `held_chisel` |
| `june` | Moon jelly lamplighter: translucent bell with four violet rings like a hat brim, soft face under the bell, long ribbon arms, a lamplighter's pole with a small flame | 1.9, floats 0.4 above the ground | dreamy half-lidded eyes; use `glass` for the bell and clay for face and rings | `bell`, `rib1`..`rib6`, `held_pole` |
| `hobb` | Limpet carpenter: big ridged cone shell as a hat and house, face and stubby arms peeking out below, pencil behind a tentacle ear, tool belt, folding rule | 1.3 | deadpan heavy lids, barnacle on the shell | `shell` (lifts when surprised), `held_rule`, `held_hammer` |
| `quill` | Purple sea urchin naturalist: round, all over soft blunt spines, wearing whatever she has picked up: a scrap of net as a shawl, a bottle-cap hat, a shell brooch; pince-nez; notebook | 1.5 | imperious small face, chin up | `spines` (outer ring that can bristle), `held_book` |
| `dot` | Young shanny, bold: striped jersey, chin up, red bandana | 0.95 | big head, wide mouth, fins on hips | `tail` |
| `tuck` | Young shanny, literal: too-large sou'wester, round glasses | 0.9 | stout, puzzled | `tail` |
| `fen` | Young shanny, dreamy: knitted hat with a bobble, one boot missing, holds a rag boat | 0.85 | looking slightly up | `tail`, `held_boat` |
| `marguerite` | Cormorant market trader: glossy green-black, hooked bill, shawl, coin pouch, sun-faded straw hat, wings held out to dry | 2.4 | emerald eye, knowing look | `bill`, wings as `armL`, `armR` spread wide |
| `gullPost` | A plain herring gull, decor only | 0.9 | cross | `armL`, `armR`, `head` |

## Village: pack `village`

Buildings 3,500 to 7,000 triangles, props 200 to 1,200. Windows and lamps use `glow`. All seen from the front and above (camera pitch about 45 degrees), so roofs matter as much as fronts. Seaside village shapes: leaning, patched, thumb-pressed slate roofs, crooked chimneys, ropes, lobster floats, flower boxes. See `docs/concept/scene-1.jpg` and `scene-3.jpg` for the target look.

| id | what | size |
| --- | --- | --- |
| `tideHouse` | The player's home and museum: whitewashed cottage with a round tank window, loft, blue door, tide gauge board, kiln chimney at the side. Parts `door`, and `up1`..`up6` for the six upgrades growing visibly on it: loft dormer, tank room with a big glass window, second kiln chimney, roof garden, glass lantern room on top, slipway with a small boat | 5 wide, 5.5 tall |
| `lighthouse` | White and rust stripes, balcony, leaning slightly, keeper's hut at the foot. Parts `lamp` (rotating head with glow) | 3.4 wide, 11 tall |
| `cafe` | Ines's café on its own barnacled rock with wheels of driftwood rollers peeking out underneath, striped awning, two tables, steaming urn | 4.5 wide, 3.4 tall |
| `postOffice` | Small red-doored hut with pigeonholes, bell counter, letterbox, stacked parcels, a perch | 3 wide, 3.2 tall |
| `tailor` | Narrow tall shop with a bay window, dress form, scissors sign, curtain | 2.8 wide, 4.4 tall |
| `workshop` | Hobb's open-fronted carpentry shed, planks, sawhorse, round worn ring on the threshold | 3.6 wide, 3 tall |
| `study` | Dr. Quill's round tower made of stacked shells, telescope, books in the window | 2.6 wide, 4.6 tall |
| `quarryHut` | Otto's: a stone igloo with half-carved stones, sits on the beach edge | 2.6 wide, 1.8 tall |
| `smallsBoat` | The Smalls' home: upturned boat hull with a door, stovepipe, washing line, bucket swing | 3.6 wide, 2.2 tall |
| `houseA` `houseB` `houseC` `houseD` | Background cottages in four colours (pink, mustard, pale blue, cream), different roofs | 2.5 to 3.2 wide, 3 to 4 tall |
| `marketBoat` | Marguerite's: broad green boat with a striped canopy, crates, hanging scales, lanterns | 5 long |
| `postBoat` | Small blue mail boat with a red pennant and sacks | 3.5 long |
| `lampPost` | Crooked iron lamp with a round glow. Part `lamp` | 2.8 tall |
| `tideBoard` | Chalkboard easel with a little roof, blank slate | 1.7 tall |
| `noticeBoard` `bench` `signpost` `postbox` `barrel` `crates` `lobsterPot` `netRack` `washingLine` `flowerBox` `flowerPot` `gardenBed` `buoys` `anchor` `wheelbarrow` `kettleStand` `birdBath` `ladder` `ropeCoil` | Street props | as they should be |
| `bunting` | A sagging line of eight flags, 4 long | |
| `creel` | The player's own pot for overnight catches, with a bright float. Part `lid` | 1.1 |
| `pineA` `pineB` `gorse` `bushA` `bushB` `grassA` `grassB` `thrift` | Wind-bent trees, yellow gorse, bushes, tussocks, pink sea thrift | 3.5, 3, 1, .9, .8, .5, .4, .3 tall |
| `hillA` `hillB` `hillC` | Rolling backdrop hills, pressed clay, dry-stone wall lines and tiny sheep blobs | 30 wide, 6 to 9 tall, 3 deep |
| `cloudA` `cloudB` `cloudC` | Cotton-wool clouds, bright cream | 5 to 8 wide |

## Shore: pack `shore`

Seen from above, repeated many times by the game (instanced), so silhouettes must vary and triangle counts stay low.

| id | what | size, triangles |
| --- | --- | --- |
| `rockA`..`rockF` | Weathered rocks, warm grey with a pale barnacle cap and dark wet foot | .8 to 2.6 wide, 250 each |
| `boulderA` `boulderB` `boulderC` | Big rounded outcrops with ledges and limpet dots | 3.5 to 5 wide, 700 each |
| `poolA` `poolB` `poolC` `poolD` | A ring of rocks round a rock pool, open in the middle, sandy lip on one side. The game puts water at z = 0.12 inside | inner radius 1.1 to 1.5, 1,200 each |
| `stoneA`..`stoneH` | Liftable stones: rounded slabs, each different (slate, banded, barnacled, weed-topped, pink granite, chalk, holed, mossy). Top and underside both sculpted: paler underneath with worm tubes | 1.6 to 2.2 wide, .5 to .8 tall, 450 each |
| `mussels` `barnacles` `limpets` | Clusters to stick on rock | 1 wide, 350 |
| `wrackA` `wrackB` | Brown bladder wrack clumps with bubbles | 1.2, 450 |
| `lettuce` `dulse` `coralline` `thongweed` | Green sea lettuce, red dulse, pink coralline tufts, long green straps | .6 to 1.4, 300 |
| `kelpA` `kelpB` | Tall kelp with holdfast, stem and broad straps; parts `blade1`..`blade5` pivoting at the top of the stem | 4 tall, 900 |
| `anemoneRed` `anemoneGreen` `anemonePink` | Open anemones; parts `tent` (all tentacles as one) | .7, 700 |
| `anemoneShut` | A closed one, like a jam sweet | .4, 150 |
| `wrackLine` | A low tangled strip of dried weed and shells along the tide line | 4 long, 700 |
| `bundle` | A mound of washed-up weed the player pulls apart: `body` is the last nest, `l1`..`l6` are six separate layers (weed straps, a net scrap, a plank, dry wrack, rope, foam), pivot at the edge | 2 wide, 2,400 |
| `driftA` `driftB` `driftC` | Driftwood | 1 to 3, 250 |
| `shellA`..`shellF` `seaglassA`..`seaglassE` | Loose shells and smooth sea glass (glossy clay in green, white, amber, blue, pink) | .25 to .4, 80 |
| `wormCast` `sandMound` `keyhole` `dimple` | Lugworm coil, a smooth mound, a razor clam's keyhole dent, two holes side by side | .3 to .8, 150 |
| `wreckRibs` | Ribs of an old boat standing out of the sand | 6 wide, 2.5 tall, 1,200 |
| `groyne` | Row of worn wooden posts | 4 long, 500 |
| `wallSeg` | Harbor wall section of big irregular stones, cream mortar, green tide stain toward the bottom | 4 wide, 3 tall, .9 deep, 900 |
| `wallSteps` | Stone steps down the wall, facing -Y, 3 wide, dropping 3 | 900 |
| `jettySeg` | Wooden jetty section, planks along the top at z = 0, legs down to -5 | 3 wide, 4 long (along Y), 900 |
| `streetTile` | Cobbled street slab, soft irregular setts | 4 x 4, 700 |
| `archA` `archB` `archC` | Drowned doorways: leaning barnacled stone door frames with a stub of wall, half sunk. Part `door` (swollen timber door on its hinge) | 2.4 wide, 3 tall, 1,300 |
| `drownedWall` `drownedLamp` `drownedCart` `drownedWell` | Remains of the old street, weedy | 700 each |
| `caveMouth` | Arched black opening in rock | 5 wide, 3.5 tall, 1,200 |
| `bubble` | Glass bead | .2, 40 |
| `silt` | A soft puff of sand, cotton-like | .5, 80 |
| `net` | The player's hand net seen close, handle toward +Y. Parts `bag` | 2 wide, 700 |
| `spade` `bucket` `lantern` `rod` `float` `hook` | Tools seen close | 700 |
| `handL` `handR` | The keeper's mitten hand, close-up, teal cuff, cream mitten: `handR` palm down, fingers slightly curled, thumb a separate part `thumb` | 1.2 long, 700 |

## Close sets: pack `sets`

Small film sets the camera leans into. The floor is where the action is; walls frame it. The camera looks from -Y, 50 degrees down, in portrait, so what matters is 7 wide by 11 deep, and the back (+Y) may rise. 4,000 to 7,000 triangles each. They must be beautiful: this is where the player spends most of the time. See `docs/concept/scene-2.jpg`.

| id | what |
| --- | --- |
| `basinA` `basinB` `basinC` | Inside of a rock pool: sandy floor (nearly flat, z between 0 and .25, clear working area 6 x 7) with ripples, ledges and coloured encrusting growth round the rim, rim about 2 high at the back, .8 at the sides, open low toward the camera. A pale chalk and pink one, B dark slate with orange sponge, C green weed-lined |
| `crevice` | A rock face at the back with one dark burrow mouth 1.4 wide at floor level in the middle, a sand apron in front 6 x 6, side ledges |
| `channel` | A surge gully: smooth floor 4.5 wide, 12 long, running left to right across the view, rock walls front (low) and back (high) with weed |
| `sandflat` | Ribbed wet sand 12 x 14 with soft ridges, a few shells and coils at the edges, a shine of water at the back |
| `kelpfloor` | Dark rock floor under kelp, holdfasts round the edge |
| `streetfloor` | Drowned cobbles with a doorstep and fallen slates, weed round the edge |
| `quayside` | View down from the jetty edge: plank edge along the bottom, two weedy piles going down, old rope and ladder; empty in the middle where the water is (floor at z = -4) |

## Finds: pack `finds`

36 washed-up objects, 200 to 900 triangles, about .8 units, each worn by the sea and instantly nameable. Small jewels: the player keeps them on shelves for a year.
Sea: `hagStone` `seaBean` `ammonite` `belemnite` `amber` `jet` `seaCoal` `heartUrchin` `eggBall` `goosePlank` `driftHorse` `stopper`. Street: `pipeStem` `chinaArm` `brassKey` `slate` `thimble` `spectacles` `cup` `shopWeight` `shoeSole` `spoon` `inkwell` `clapper`. Far: `messageBottle` `glassFloat` `cargoTag` `rubberDuck` `porthole` `foreignCoin` `marble` `compassLid` `playingPiece` `stencil` `sailorButton` `postcardTin`.

## Doorway rooms: pack `rooms`

`roomShell`: a drowned cottage room as a cutaway, 5 wide, 4 deep, 3.4 tall: back wall with a window hole and a beam, two side walls cut away toward the camera, sandy floor, barnacles and weed at the base, damp plaster in faded colour. 4,000 triangles. Then a kit of furniture and objects, all sea-worn but legible, 300 to 1,200 triangles each: `coatHooks` (ten hooks, rusty coats' remains) `smallBoot` `longTable` (laid for ten) `letterSealed` `dressForm` (festive coat, one sleeve) `threeBeds` (one made) `streetClock` (hands at 11:52) `ringFloor` (worn ring) `letterChest` (part `lid`) `mirrorSheet` `recipeBook` `oldStove` (pan on it) `chisel` `desk` `suitcase` `sevenShells` `dryBoots` `brokenDoor` (hand marks in the clay) `burntLamp` `ragBoat` `colorSplash` (a wall piece splashed with every colour) `ropeTable` `bellBracket` (post, empty bracket, old coat) `polishTin` `rags` `banner` (painted cloth, stripes, no letters) `cake` (twenty candles) `brokenCart` `mantel` (with a folded note) `oldBell` (big, green, dented, half in sand; part `bell`). Also `stool` `chair` `shelfOld` `crateOld` `candle` `bookPile` `rug`.

## Tide House: pack `house`

The inside of the player's home, seen like a doll's house from the front, camera slightly above. 5,000 to 8,000 triangles for `homeRoom`, others 300 to 1,800.
`homeRoom`: 11 wide, 7 deep, 7 tall: plank floor, thumb-pressed plaster walls in warm cream with teal wainscot, beams, a big round window at the back (glow), stairs up to a loft on the left, open front and top. Leave the floor clear.
`wheel` (potter's wheel with a tray and stool; parts `disc` that spins, `pedal`), `kiln` (squat brick bottle kiln; parts `door` on a hinge, `fire` glow inside), `kilnB`, `tank` (glass tank 2 wide, 1.3 deep, 1.3 tall on a stand, sand and a pebble inside, use `glass` for the walls, no lid), `tankTall`, `shelfWide` (three boards, 4 wide, 3 tall, empty), `shelfSmall`, `workbench` (vice, tools), `logDesk` (slanted, with the big open book as part `book`), `bed`, `armchair`, `rugRound`, `stove`, `lampTable` (glow), `pictureFrame`, `plantPot`, `clayLump`, `clayBag`, `drapes`, and eight glaze jars with coloured contents: `jarWrack` `jarCopper` `jarShell` `jarRust` `jarCoal` `jarGlass` `jarSlate` `jarSalt`.

## Machines: pack `machines`

Twelve big machines found broken on the shore. Each asset has `body` (the wreck that is always there, clearly incomplete) and `p1`..`p5` (the five parts in the order they are fitted, each one obvious in place and also handsome lying alone), plus `mov` where something turns or swings when it works. Together they must look whole, proud and brightly repainted. 3,000 to 5,000 triangles each.
`rowBoat` (keel, thwart, oars, rudder, coat of paint) 3.6 long · `handCart` (wheels, axle, bed, handles, bell) 2.2 · `shipLantern` (glass, burner, cage, hook, glow) 1.8 · `weatherVane` (pole, arrow, fish figure, letters as four shapes, cups) 3 · `divingBell` (dome, window, hose, weights, seat) 2.8 · `harmonium` (case, keys, bellows, reeds, stool) 2.4 · `cafeStove` (door, pipe, hob, kettle, fire) 2.4 · `printPress` (frame, screw, bed, roller, type tray) 2.6 · `copperBath` (tub, taps, pipe, feet, plug and chain) 2.6 · `harborClock` (face, hands, pendulum, case, chime) 3.4 · `orrery` (sun, earth, moon, gears, crank) 2.6 · `tideBell` (post, bracket, bell, clapper, rope) 3.6.

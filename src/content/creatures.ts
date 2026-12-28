// The 72 creatures in Dr. Quill's book, and the eight she left out. One row each: id|name|latin|zone|seasons|needs|rarity|touch|size in mm|nerves|bait
// zones: 1 wall foot, 2 ribbed sand, 3 upper pools, 4 mussel beds, 5 weed flats, 6 kelp edge, 7 old street, Q quay, B open water
// seasons: P spring S summer A autumn W winter. needs: dark, storm, rain. rarity: c common, u uncommon, r rare. nerves: 0 calm to 1 jumpy
export type Verb = 'lift' | 'coax' | 'dig' | 'follow' | 'sweep' | 'line';
export interface Creature { id: string; n: number; name: string; latin: string; zone: string; seasons: string; need: string; rarity: 'c' | 'u' | 'r'; verb: Verb; min: number; max: number; nerves: number; bait: string[]; left: boolean }
const T = `
seaSlater|Sea slater|Ligia oceanica|1|PSAW|dark|c|coax|20-30|.7|
roughPeriwinkle|Rough periwinkle|Littorina saxatilis|1|PSAW||c|lift|4-16|.1|
sandHopper|Sand hopper|Talitrus saltator|1|PSA|dark|c|dig|10-20|.8|
bristletail|Bristletail|Petrobius maritimus|1|PS||c|coax|10-17|.9|
acornBarnacle|Acorn barnacle|Semibalanus balanoides|1|PSAW||c|coax|5-15|.5|
razorClam|Razor clam|Ensis magnus|2|PSAW||u|dig|90-200|.8|
commonCockle|Common cockle|Cerastoderma edule|2|PSAW||c|dig|20-50|.3|
brownShrimp|Brown shrimp|Crangon crangon|2|PSAW||c|sweep|30-85|.6|
maskedCrab|Masked crab|Corystes cassivelaunus|2|PS||u|dig|20-40|.5|
lesserWeever|Lesser weever|Echiichthys vipera|2|S||u|follow|70-150|.6|
sandGoby|Sand goby|Pomatoschistus minutus|2|PSAW||c|lift|40-95|.6|
youngFlounder|Young flounder|Platichthys flesus|2|PSW||c|follow|40-120|.7|
seaMouse|Sea mouse|Aphrodita aculeata|2|WA|storm|r|follow|80-180|.2|
glassPrawn|Glass prawn|Palaemon elegans|3|PSAW||c|sweep|25-63|.5|
flatTopshell|Flat topshell|Steromphala umbilicalis|3|PSAW||c|lift|10-22|.1|
dogWhelk|Dog whelk|Nucella lapillus|3|PSAW||c|lift|18-42|.1|
seaSpider|Sea spider|Pycnogonum litorale|3|P||r|coax|8-18|.3|
cushionStar|Cushion star|Asterina gibbosa|3|PSAW||c|lift|15-50|.1|
shoreCrab|Shore crab|Carcinus maenas|3|PSAW||c|lift|20-90|.7|
rockGoby|Rock goby|Gobius paganellus|3|PSAW||c|coax|50-120|.7|
wormPipefish|Worm pipefish|Nerophis lumbriciformis|3|PSA||u|sweep|70-170|.3|
peaCrab|Pea crab|Pinnotheres pisum|4|A||r|coax|6-14|.8|
commonStarfish|Common starfish|Asterias rubens|4|PSAW||c|lift|60-300|.1|
brittleStar|Brittle star|Ophiothrix fragilis|4|PSAW||c|coax|40-120|.6|
porcelainCrab|Porcelain crab|Porcellana platycheles|4|PSAW||c|lift|8-15|.5|
scaleWorm|Scale worm|Harmothoe impar|4|PSAW||u|lift|12-25|.5|
butterfish|Butterfish|Pholis gunnellus|4|W||u|lift|90-250|.9|
chiton|Chiton|Lepidochitona cinerea|4|PSAW||c|lift|10-24|.1|
seaHare|Sea hare|Aplysia punctata|5|PS||u|follow|60-200|.3|
seaStickleback|Sea stickleback|Spinachia spinachia|5|P||u|coax|80-190|.6|
velvetSwimmingCrab|Velvet swimming crab|Necora puber|5|SAW||c|coax|40-90|.8|
squatLobster|Squat lobster|Galathea squamifera|5|WA||u|coax|25-65|.9|
longSpinedSeaScorpion|Long-spined sea scorpion|Taurulus bubalis|5|W||u|lift|70-170|.4|
lumpsucker|Lumpsucker|Cyclopterus lumpus|5|W||r|coax|80-500|.2|
seaLemon|Sea lemon|Doris pseudoargus|5|PS||u|lift|50-120|.1|
graySeaSlug|Gray sea slug|Aeolidia papillosa|5|WP||r|follow|40-120|.2|
cowrie|Cowrie|Trivia monacha|5|WP||r|lift|8-15|.4|
starSeaSquirt|Star sea squirt|Botryllus schlosseri|5|S||c|lift|20-100|.1|
stalkedJellyfish|Stalked jellyfish|Calvadosia campanulata|5|PS||r|coax|15-50|.4|
blueRayedLimpet|Blue-rayed limpet|Patella pellucida|6|WA||u|lift|6-20|.2|
edibleCrab|Edible crab|Cancer pagurus|6|A||c|lift|60-240|.4|
spiderCrab|Spider crab|Maja brachydactyla|6|PS||u|follow|80-200|.3|
curledOctopus|Curled octopus|Eledone cirrhosa|6|WP||r|coax|150-500|.8|
ballanWrasse|Ballan wrasse|Labrus bergylta|6|S||u|sweep|180-500|.6|
congerEel|Conger eel|Conger conger|6|WA|dark|u|coax|400-2000|.7|
seahorse|Short-snouted seahorse|Hippocampus hippocampus|6|S||r|coax|60-150|.5|
commonSunstar|Common sunstar|Crossaster papposus|6|W||u|lift|80-300|.2|
queenScallop|Queen scallop|Aequipecten opercularis|6|W||u|sweep|40-90|.7|
lightBulbSeaSquirt|Light-bulb sea squirt|Clavelina lepadiformis|6|PS||u|lift|10-20|.1|
catshark|Small-spotted catshark|Scyliorhinus canicula|6|W||r|coax|300-750|.4|
thornbackRay|Thornback ray|Raja clavata|7|PS||u|follow|300-900|.5|
johnDory|John Dory|Zeus faber|7|A||r|sweep|200-500|.8|
deadMansFingers|Dead man's fingers|Alcyonium digitatum|7|WA||u|coax|60-200|.4|
cupCoral|Cup coral|Caryophyllia smithii|7|W||r|lift|10-30|.2|
anglerfish|Anglerfish|Lophius piscatorius|7|W||r|coax|400-1500|.3|
cottonSpinner|Cotton spinner|Holothuria forskali|7|A||u|lift|100-250|.2|
redGurnard|Red gurnard|Chelidonichthys cuculus|7|A||u|follow|180-400|.5|
whiting|Whiting|Merlangius merlangus|Q|WA||c|line|200-500|.4|mussel worm
sandSmelt|Sand smelt|Atherina presbyter|Q|WP||c|line|80-200|.3|bread worm
grayMullet|Gray mullet|Chelon labrosus|Q|S||c|line|250-700|.6|bread
mackerel|Mackerel|Scomber scombrus|Q|S||c|line|200-450|.8|feather
seaBass|Sea bass|Dicentrarchus labrax|Q|SA||u|line|300-900|.8|worm feather
garfish|Garfish|Belone belone|Q|P||u|line|350-800|.7|feather
sandEel|Sand eel|Ammodytes tobianus|Q|PS||c|line|80-200|.3|bread feather
commonSquid|Common squid|Loligo forbesii|Q|WA|dark|u|line|150-600|.6|feather
seaTrout|Sea trout|Salmo trutta|Q|PA|rain|r|line|300-900|.9|worm
harborPorpoise|Harbor porpoise|Phocoena phocoena|B|WA||r|follow|1200-1900|.5|
compassJellyfish|Compass jellyfish|Chrysaora hysoscella|B|S||u|sweep|80-300|.2|
byTheWindSailor|By-the-wind sailor|Velella velella|B|PS|storm|u|sweep|20-80|.2|
combJelly|Comb jelly|Pleurobrachia pileus|B|PS||c|sweep|10-30|.2|
seaSparkle|Sea sparkle|Noctiluca scintillans|B|SA|dark|u|sweep|1-2|.1|
baskingShark|Basking shark|Cetorhinus maximus|B|S||r|follow|3000-9500|.3|
`;
/** too ordinary to draw, Dr. Quill says. Everybody knows a limpet. */
const T2 = `
hermitCrab|Hermit crab|Pagurus bernhardus|3|PSAW||c|coax|15-35|.6|
beadletAnemone|Beadlet anemone|Actinia equina|1|PSAW||c|coax|20-50|.3|
commonLimpet|Common limpet|Patella vulgata|1|PSAW||c|lift|20-60|.1|
lugworm|Lugworm|Arenicola marina|2|PSAW||c|dig|100-200|.6|
sandMason|Sand mason|Lanice conchilega|2|PSAW||c|follow|80-160|.5|
fiveBeardedRockling|Five-bearded rockling|Ciliata mustela|3|PSAW||c|lift|80-200|.7|
codling|Codling|Gadus morhua|Q|WA||c|line|180-450|.5|worm mussel
dab|Dab|Limanda limanda|Q|PAW||c|line|120-300|.4|worm bread
`; const BOOK_N = T.trim().split('\n').length;
export const CREATURES: Creature[] = (T.trim() + '\n' + T2.trim()).split('\n').map((l, n) => {
  const [id, name, latin, zone, seasons, need, rarity, verb, mm, nerves, bait] = l.split('|'); const [min, max] = mm.split('-').map(Number);
  return { id, n, name, latin, zone, seasons, need, rarity: rarity as Creature['rarity'], verb: verb as Verb, min, max, nerves: +nerves, bait: bait ? bait.split(' ') : [], left: n >= BOOK_N };
});
/** the ones with a plate in the book */
export const BOOK = CREATURES.filter((c) => !c.left), LEFT = CREATURES.filter((c) => c.left);
export const CREATURE: Record<string, Creature> = Object.fromEntries(CREATURES.map((c) => [c.id, c]));

/** a name inside a sentence: small letters, except where it is somebody's name */
export const low = (n = '') => n.split(' ').map((w) => (/^(John|Dory|Hobb|Bram|Ines|Wick|Pell|Otto|June|Sepple|Quill|Marguerite|Fen|Dot|Tuck|Smalls?|Dr|Mr|Christmas|January|February|March|April|May|July|August|September|October|November|December)\b/.test(w) ? w : w.toLowerCase())).join(' ');

/** how each one takes to being met, once found: see scenes/meet.ts */
export type Kind = 'run' | 'open' | 'pull' | 'shy' | 'hide' | 'swim';
const LIST: Record<Kind, string> = {
  run: 'seaSlater sandHopper bristletail shoreCrab velvetSwimmingCrab maskedCrab porcelainCrab squatLobster edibleCrab peaCrab butterfish',
  open: 'acornBarnacle starSeaSquirt stalkedJellyfish lightBulbSeaSquirt cupCoral deadMansFingers queenScallop beadletAnemone sandMason',
  pull: 'razorClam commonCockle lumpsucker blueRayedLimpet chiton congerEel commonLimpet lugworm',
  shy: 'roughPeriwinkle flatTopshell dogWhelk seaSpider cushionStar commonStarfish brittleStar scaleWorm seaHare seaLemon graySeaSlug cowrie spiderCrab commonSunstar cottonSpinner seaMouse hermitCrab',
  hide: 'sandGoby rockGoby lesserWeever youngFlounder longSpinedSeaScorpion curledOctopus thornbackRay redGurnard anglerfish seaStickleback fiveBeardedRockling',
  swim: '',
};
const KIND: Record<string, Kind> = {}; for (const k of Object.keys(LIST) as Kind[]) for (const id of LIST[k].split(' ')) if (id) KIND[id] = k;
export const kindOf = (id: string): Kind => KIND[id] ?? 'swim';

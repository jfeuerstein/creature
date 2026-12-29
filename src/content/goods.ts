// Finds, ingredients, glazes, machines, house upgrades, street projects and shop goods. Words for them live in text.ts
export const FINDS = {
  sea: ['hagStone', 'seaBean', 'ammonite', 'belemnite', 'amber', 'jet', 'seaCoal', 'heartUrchin', 'eggBall', 'goosePlank', 'driftHorse', 'stopper'],
  street: ['pipeStem', 'chinaArm', 'brassKey', 'slate', 'thimble', 'spectacles', 'cup', 'shopWeight', 'shoeSole', 'spoon', 'inkwell', 'clapper'],
  far: ['messageBottle', 'glassFloat', 'cargoTag', 'rubberDuck', 'porthole', 'foreignCoin', 'marble', 'compassLid', 'playingPiece', 'stencil', 'sailorButton', 'postcardTin'],
};
export const ALL_FINDS = [...FINDS.sea, ...FINDS.street, ...FINDS.far];
export const ING = ['ash', 'copper', 'shell', 'rust', 'coal', 'glass', 'slate', 'salt'] as const; export type Ing = (typeof ING)[number];
/** day in the log from which each ingredient can turn up */
export const ING_DAY: Record<Ing, number> = { ash: 1, copper: 1, shell: 3, rust: 9, coal: 24, glass: 50, slate: 90, salt: 140 };
export const glazeKey = (a: Ing, b: Ing) => (ING.indexOf(a) < ING.indexOf(b) ? `${a}+${b}` : `${b}+${a}`);
export const GLAZES = ING.flatMap((a, i) => ING.slice(i + 1).map((b) => `${a}+${b}`));
/** base colour, second colour, gloss, pattern */
export const GLAZE_LOOK: Record<string, [string, string, number, 'drip' | 'speck' | 'crackle' | 'band' | 'bloom' | 'mist']> = {
  'ash+copper': ['#5E8F6E', '#2F5B4C', .6, 'drip'], 'ash+shell': ['#EDE3CE', '#C9B48C', .45, 'speck'], 'ash+rust': ['#B8763F', '#5B3320', .55, 'drip'], 'ash+coal': ['#4B4A46', '#A99C80', .4, 'mist'], 'ash+glass': ['#9DBE8B', '#E2E6C4', .8, 'drip'], 'ash+slate': ['#7C8A86', '#C8C2A6', .4, 'band'], 'ash+salt': ['#D9CDB0', '#8F7A52', .7, 'crackle'],
  'copper+shell': ['#7FC4B4', '#EAF1E2', .7, 'crackle'], 'copper+rust': ['#2F7F7A', '#B4532F', .65, 'drip'], 'copper+coal': ['#1F4B4E', '#3FA08F', .75, 'bloom'], 'copper+glass': ['#49B7B0', '#BFEDE2', .95, 'drip'], 'copper+slate': ['#4A7480', '#27454F', .5, 'band'], 'copper+salt': ['#3E9A8B', '#D98B5F', .8, 'bloom'],
  'shell+rust': ['#F0D9BE', '#C46A3E', .5, 'speck'], 'shell+coal': ['#E9E4D8', '#3A3837', .55, 'speck'], 'shell+glass': ['#F4EFE2', '#A9D8D0', .95, 'mist'], 'shell+slate': ['#D7DAD5', '#7D8C96', .5, 'crackle'], 'shell+salt': ['#FFF6E6', '#F0C9B0', .85, 'mist'],
  'rust+coal': ['#3A2520', '#9C3F22', .6, 'bloom'], 'rust+glass': ['#D98A3A', '#7A2E1A', .95, 'drip'], 'rust+slate': ['#8C5A48', '#4C5660', .45, 'band'], 'rust+salt': ['#C65D3C', '#F2C27A', .75, 'bloom'],
  'coal+glass': ['#23262E', '#5E7FA0', .98, 'mist'], 'coal+slate': ['#33383D', '#5D6B73', .3, 'band'], 'coal+salt': ['#1E2230', '#E8E3D2', .85, 'speck'],
  'glass+slate': ['#7FA8B8', '#DDEBEA', .9, 'band'], 'glass+salt': ['#B9E2DE', '#F4D9E2', 1, 'bloom'], 'slate+salt': ['#56647A', '#D9DDF0', .8, 'crackle'],
};
export const MACHINES = ['rowBoat', 'handCart', 'shipLantern', 'divingBell', 'weatherVane', 'harmonium', 'cafeStove', 'printPress', 'copperBath', 'harborClock', 'orrery', 'tideBell'] as const; export type Machine = (typeof MACHINES)[number];
export const MACHINE_AT: Record<Machine, [number, number, number]> = { rowBoat: [7.0, 1.9, 1.9], handCart: [1.7, -14.3, .5], shipLantern: [6.8, -1.6, 0], weatherVane: [12.9, -11.9, -.2], divingBell: [12.7, -3.2, -.3], harmonium: [-9.4, -21.7, .3], cafeStove: [11.3, -8.2, -.5], printPress: [5.2, -14.2, -.3], copperBath: [-12.4, -2.2, .4], harborClock: [5.3, -1.6, 0], orrery: [2.0, -21.5, 0], tideBell: [-6.9, -1.6, 0] };
export interface Upgrade { id: string; name: string; note: string; glass: number; days: number }
export const UPGRADES: Upgrade[] = [
  { id: 'loft', name: 'Loft shelves', note: 'A dormer, and room for twelve more things: along the beam, and over the bed.', glass: 220, days: 3 },
  { id: 'tankroom', name: 'Tank room', note: 'Four more tanks behind a big window on the street.', glass: 650, days: 5 },
  { id: 'kiln2', name: 'Second kiln', note: 'Two pots a night instead of one.', glass: 1300, days: 14 },
  { id: 'terrace', name: 'Roof garden', note: 'Beds for your planters. Visitors linger.', glass: 1500, days: 24 },
  { id: 'lantern', name: 'Lantern room', note: 'Four dark tanks, and a lamp over the shore that brings more out after dark.', glass: 2600, days: 45 },
  { id: 'slipway', name: 'Slipway', note: 'A second trip each tide, and far enough out for the big things.', glass: 3600, days: 75 },
];
export interface Project { id: string; name: string; glass: number; days: number }
/** Small works for the street. Each is visible the next morning. */
export const PROJECTS: Project[] = [
  { id: 'lamps', name: 'Lamps along the wall', glass: 60, days: 1 }, { id: 'kettle', name: 'A kettle by the bench', glass: 90, days: 2 }, { id: 'boxes', name: 'Flower boxes', glass: 140, days: 4 }, { id: 'bunting', name: 'Bunting across the street', glass: 200, days: 6 },
  { id: 'garden', name: 'Kitchen gardens', glass: 320, days: 12 }, { id: 'trees', name: 'Wind-bent pines', glass: 450, days: 20 }, { id: 'jettylamps', name: 'Lamps for the jetty', glass: 600, days: 30 }, { id: 'buoys', name: 'Painted floats along the jetty', glass: 900, days: 45 }, { id: 'birdbath', name: 'A bath for the gulls', glass: 1200, days: 62 }, { id: 'lights', name: 'Lights on every roof', glass: 2000, days: 90 },
];
/** a big job is paid for a part at a time, and as much of it goes up as has been paid for */
export const partsOf = (glass: number) => (glass < 300 ? 1 : glass < 1400 ? 3 : 4);
export const BAITS = { worm: { name: 'Lugworm cast', cost: 0 }, mussel: { name: 'Mussel', cost: 2 }, bread: { name: 'Café bread', cost: 2 }, feather: { name: 'Feather lure', cost: 3 } } as const; export type Bait = keyof typeof BAITS;

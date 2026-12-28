// Hobb's order book: things for the street that glass can buy all year. Three pages a week, each spot shows one of the things you own for it.
export interface Pad { id: string; name: string; x: number; z: number; rot: number; r: number; at: string[] }
/** a spot, and the three things that can stand on it; r is how much of the ground it takes (0: you can walk through) */
export const PADS: Pad[] = [
  { id: 'green', name: 'The green', x: -3.1, z: -14.7, rot: 0, r: .95, at: ['fountain', 'sundial', 'maypole'] },
  { id: 'gate', name: 'The way up', x: .4, z: -11.4, rot: 0, r: 0, at: ['roseArch', 'jawArch', 'lanternArch'] },
  { id: 'seat', name: 'Where the café was', x: 10.6, z: -5.3, rot: -.15, r: .9, at: ['swingSeat', 'driftTable', 'barrelSeats'] },
  { id: 'wall', name: 'The harbor wall', x: -8.6, z: -1.75, rot: 0, r: .6, at: ['flagMast', 'figurehead', 'barometer'] },
  { id: 'jetty', name: 'The jetty', x: 8.25, z: 17.5, rot: 1.2, r: 0, at: ['fishChair', 'potTree', 'lampPerch'] },
  { id: 'orchard', name: 'Behind the Smalls', x: -12.0, z: -11.2, rot: .5, r: .9, at: ['beehives', 'henhouse', 'appleTree'] },
  { id: 'play', name: "By Hobb's yard", x: -12.2, z: -14.8, rot: .5, r: 1, at: ['slide', 'seesaw', 'sandBoat'] },
  { id: 'scholar', name: 'By the library', x: -6.0, z: -16.2, rot: .2, r: .8, at: ['armillary', 'shellCairn', 'bigLens'] },
  { id: 'lane', name: 'The lane', x: 9.0, z: -14.9, rot: -.3, r: .8, at: ['bookBox', 'chessTable', 'pianoPlanter'] },
  { id: 'lookout', name: 'The lookout', x: 12.6, z: -15.6, rot: -.4, r: .8, at: ['telescope', 'windHarp', 'kiteMast'] },
  { id: 'meadow', name: 'The meadow', x: -4.9, z: -21.8, rot: .2, r: 1, at: ['swingTree', 'windPump', 'scarecrow'] },
  { id: 'hill', name: 'The top of the hill', x: 8.7, z: -23.9, rot: -.2, r: 1, at: ['stoneRing', 'glasshouse', 'dovecote'] },
];
/** glass for each thing; the dearer ones come later in the year */
export const WORK_GLASS: Record<string, number> = {
  sundial: 310, maypole: 540, fountain: 1160, roseArch: 270, jawArch: 510, lanternArch: 710, barrelSeats: 200, driftTable: 440, swingSeat: 650, flagMast: 260, barometer: 410, figurehead: 780, fishChair: 190, lampPerch: 370, potTree: 480,
  henhouse: 410, beehives: 490, appleTree: 610, seesaw: 310, sandBoat: 460, slide: 710, shellCairn: 240, bigLens: 560, armillary: 950, bookBox: 260, chessTable: 440, pianoPlanter: 820, telescope: 510, windHarp: 650, kiteMast: 750,
  scarecrow: 220, swingTree: 600, windPump: 1050, stoneRing: 580, dovecote: 680, glasshouse: 1290,
};
/** six stands along the street, each for one of your own pots with something growing in it */
export const STANDS: [number, number][] = [[-5.3, -5.9], [-3.3, -6.2], [1.35, -6.4], [5.1, -5.9], [-6.6, -13.9], [1.6, -16.0]]; export const STAND_GLASS = [90, 180, 300, 420, 540, 680];
/** roofs: the clays each is pressed from (see art/village.py), how close a color must be to count, and three others Hobb can mix */
export const PAINTS: Record<string, { from: string[]; tol?: number; low?: number }> = {
  tideHouse: { from: ['#66788A', '#5A6B7C', '#74879A', '#6B7284', '#7F8C93'], low: 1.2 }, postOffice: { from: ['#3F5468', '#4A6076', '#36495C', '#54697C'], low: 1.5 }, workshop: { from: ['#9A9184', '#8A8274', '#A89C88', '#7E7568'], low: 1.55, tol: .994 }, study: { from: ['#B7829A', '#8A5A6E'], low: 2.95, tol: .98 }, cafe: { from: ['#4F8F88', '#3E7E78', '#64A39A', '#4A8680', '#2E5F5A'], low: 1.75 }, lighthouse: { from: ['#B4532F', '#C65D3C'] },
}; export const PAINT_GLASS = [280, 460, 680];
export const PAINT_HEX: Record<string, [string, string, string]> = { tideHouse: ['#C65D3C', '#7E8F4A', '#E3B34A'], postOffice: ['#3E7E78', '#C65D3C', '#D9A441'], workshop: ['#9A4B3A', '#4F7A5E', '#C79A4B'], study: ['#3F6E8C', '#6E7F45', '#7A5578'], cafe: ['#E3B34A', '#C65D3C', '#7A5578'], lighthouse: ['#2F6F8E', '#3E7E58', '#2F2924'] };

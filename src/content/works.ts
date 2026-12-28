// Hobb's order book: things for the street that glass can buy all year. Three pages a week, each spot shows one of the things you own for it.
export interface Pad { id: string; name: string; x: number; z: number; rot: number; r: number; at: string[] }
/** a spot, and the three things that can stand on it; r is how much of the ground it takes (0: you can walk through) */
export const PADS: Pad[] = [
  { id: 'green', name: 'The green', x: 3.2, z: -12.2, rot: 0, r: .95, at: ['fountain', 'sundial', 'maypole'] },
  { id: 'gate', name: 'The way up', x: .75, z: -11.3, rot: 0, r: 0, at: ['roseArch', 'jawArch', 'lanternArch'] },
  { id: 'seat', name: 'Where the café was', x: 9.3, z: -4.4, rot: -.15, r: .9, at: ['swingSeat', 'driftTable', 'barrelSeats'] },
  { id: 'wall', name: 'The harbor wall', x: 10.0, z: -1.9, rot: 0, r: .6, at: ['flagMast', 'figurehead', 'barometer'] },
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
  sundial: 180, maypole: 320, fountain: 680, roseArch: 160, jawArch: 300, lanternArch: 420, barrelSeats: 120, driftTable: 260, swingSeat: 380, flagMast: 150, barometer: 240, figurehead: 460, fishChair: 110, lampPerch: 220, potTree: 280,
  henhouse: 240, beehives: 290, appleTree: 360, seesaw: 180, sandBoat: 270, slide: 420, shellCairn: 140, bigLens: 330, armillary: 560, bookBox: 150, chessTable: 260, pianoPlanter: 480, telescope: 300, windHarp: 380, kiteMast: 440,
  scarecrow: 130, swingTree: 350, windPump: 620, stoneRing: 340, dovecote: 400, glasshouse: 760,
};
/** six stands along the street, each for one of your own pots with something growing in it */
export const STANDS: [number, number][] = [[-5.3, -5.9], [-3.3, -6.2], [1.35, -6.4], [5.1, -5.9], [-6.6, -13.9], [1.6, -16.0]]; export const STAND_GLASS = [90, 130, 180, 240, 300, 380];
/** roofs: which color is there now, and three others Hobb can mix */
export const PAINTS: Record<string, { from: string[]; to: [string, string, string] }> = {
  tideHouse: { from: [], to: ['', '', ''] }, postOffice: { from: [], to: ['', '', ''] }, workshop: { from: [], to: ['', '', ''] }, study: { from: [], to: ['', '', ''] }, cafe: { from: [], to: ['', '', ''] }, lighthouse: { from: [], to: ['', '', ''] },
}; export const PAINT_GLASS = [210, 290, 390];

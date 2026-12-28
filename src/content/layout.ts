// Where everything stands. x to the right, z toward the sea.
export type Place = [asset: string, x: number, z: number, rot?: number, scale?: number, dy?: number];
export const BUILDINGS: Place[] = [
  ['tideHouse', -7.6, -8.9, .06], ['postOffice', -1.9, -8.6, .02], ['workshop', -9.4, -17.4, .16], ['study', -3.4, -18.6, .1], ['lighthouse', 10.6, -19.0, -.12], ['smallsBoat', -12.4, -5.0, .5],
  ['houseA', 2.6, -17.6, -.05], ['houseB', 6.2, -18.8, -.16], ['houseC', -8.4, -26.2, .16], ['houseD', -1.4, -27.0, .02], ['houseB', 4.6, -26.8, -.12, .95], ['houseA', 10.2, -27.2, -.2, .95], ['houseD', -13.8, -22.4, .3, .95], ['houseC', 14.4, -24, -.3, .95],
];
export const LATER: Record<string, Place> = { cafe: ['cafe', 7.4, -4.6, -.12], tailor: ['tailor', 3.0, -9.0, -.04], quarryHut: ['quarryHut', -10.6, 2.6, .5] };
export const PROPS: Place[] = [
  ['tideBoard', .9, -1.9, .1], ['noticeBoard', -4.4, -6.6, .12], ['signpost', 2.0, -5.6, -.3], ['postbox', .3, -7.2, -.1], ['barrel', 4.8, -2.0], ['barrel', 5.4, -1.6, 1, .9], ['crates', 6.6, -1.8, .3], ['lobsterPot', 11.4, -2.2, .5], ['lobsterPot', 11.9, -1.5, 1.4, .9], ['netRack', -9.4, -2.2, .1], ['washingLine', -12.2, -8.6, .3], ['wheelbarrow', -6.2, -15.4, .7], ['ladder', -11.6, -16.6, .3], ['ropeCoil', 7.7, -.9], ['anchor', 13.4, -4.4, -.5], ['buoys', 13.0, -1.6, .2], ['flowerPot', -5.0, -7.0], ['flowerPot', -.2, -6.9, 1, .9],
  ['bushA', -4.8, -11.6], ['bushB', .6, -11.8, 1], ['bushA', 5.4, -12.4, 2, .9], ['gorse', -11.6, -12.8], ['gorse', 7.6, -13.2, 1, 1.1], ['gorse', -.6, -21.8, 2], ['bushB', 8.0, -22.8, .5], ['pineA', -15.6, -14.4, .4], ['pineB', 15.8, -13.0, -.4], ['bushA', -15.2, -9.2, 1, 1.2], ['bushB', 15.4, -8.0, 1, 1.2], ['gorse', 17.0, -17.0, 0, 1.2], ['gorse', -17.6, -18.0, 0, 1.2],
];
export const TREES: Place[] = [['pineA', -6.4, -22.0, .5], ['pineB', 6.8, -22.6, 1.7], ['pineA', 13.4, -15.4, 2.6, .9], ['pineB', -13.0, -27.4, .9]];
export const LAMPS: [number, number][] = [[-4.6, -2.3], [3.6, -5.4], [-1.0, -12.8], [8.2, -2.4]];
export const JLAMPS: [number, number][] = [[10.5, 6], [10.5, 14], [10.5, 23]];
/** Other places each neighbor drifts to in the course of a tide. The first is their usual spot in STAND. */
export const STROLL: Record<string, [number, number, number][]> = {
  pell: [[2.4, -3.6, -.2], [-3.0, -4.4, .3]], wick: [[-2.6, -1.3, 0], [4.4, -3.4, .4]], ines: [[3.9, -2.9, -.2], [6.2, -2.8, .1]], hobb: [[-6.0, -13.0, .4], [-5.8, -10.2, .1]], quill: [[.6, -13.8, .3], [-1.2, -11.4, 0]], otto: [[-5.6, 4.6, .3], [-8.6, 5.4, .2]], sepple: [[1.6, -11.2, -.1], [4.9, -9.6, .2]], smalls: [[-6.4, -2.4, .3], [-.8, -3.2, 0], [-8.2, -4.4, .5]],
};
export const STAND: Record<string, [number, number, number]> = { // where people wait: x, z, facing
  pell: [-.4, -5.9, .1], wick: [1.9, -1.9, -.2], bram: [8.4, 22.4, -1.2], ines: [5.2, -3.4, -.3], hobb: [-8.0, -14.2, .3], smalls: [-10.4, -3.0, .5], quill: [-2.2, -15.2, .1], otto: [-7.6, 3.2, .5], sepple: [3.2, -6.0, -.1], june: [-3.6, -3.4, .4], marguerite: [8.4, 10.8, -1.4],
};
/** The first tide: Wick and Pell come down to the sand to find you. */
export const FIRST: Record<string, [number, number, number]> = { wick: [-.7, 5.0, -.7], pell: [-4.3, 4.6, .9] };
/** Where everybody stands on the last night: Bram down on the steps, the rest along the wall above him. */
export const PARTY: Record<string, [number, number, number]> = { bram: [-2.5, 1.5, .3], wick: [-1.5, -.9, -.5], pell: [-5.0, -1.5, .5], ines: [.3, -1.6, -.5], hobb: [-6.6, -1.3, .6], otto: [1.9, -1.1, -.7], june: [-3.7, -3.2, .2], sepple: [-1.2, -3.0, -.1], quill: [1.4, -3.4, -.4], smalls: [-5.6, -3.3, .4] };
/** What comes up the hill after the ending, by doorway: the thing that mattered in that room. */
export const KEPT: string[] = ['', 'smallBoot', 'longTable', 'letterSealed', 'dressForm', 'threeBeds', 'streetClock', 'letterChest', 'recipeBook', 'chisel', 'suitcase', 'sevenShells', 'dryBoots', 'brokenDoor', 'burntLamp', 'ragBoat', 'colorSplash', 'ropeTable', 'bellBracket', 'polishTin', 'banner', 'cake', 'brokenCart', 'mantel', 'oldBell'];

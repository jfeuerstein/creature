// The front room: what can stand, lie and hang in it. One thing for each place, and a wardrobe of alternatives that comes up from the sea, off the barge and out of friends' attics.
export type Slot = 'wall' | 'panel' | 'rug' | 'chair' | 'lamp' | 'corner' | 'curtain' | 'hang' | 'sill';
/** what a piece is about; enough of one kind out at once, and people notice */
export type Air = 'harbor' | 'kitchen' | 'deep' | 'garden' | 'night' | 'old';
export interface Piece { id: string; slot: Slot; air: Air; /** barge: Marguerite sells it. deep: it lies in the old street. a neighbor's name: a gift. start: always yours */ from: string; glass?: number }
export const SLOTS: Slot[] = ['wall', 'panel', 'rug', 'chair', 'lamp', 'corner', 'curtain', 'hang', 'sill'];
export const SLOT_NAME: Record<Slot, string> = { wall: 'Walls', panel: 'Boards', rug: 'Rug', chair: 'Chair', lamp: 'Lamp', corner: 'Corner', curtain: 'Curtains', hang: 'From the beam', sill: 'Window sill' };
/** a wall: what color, what second color, and how it is laid on */
export type Pat = 'plain' | 'stripe' | 'spot' | 'check' | 'wave' | 'leaf' | 'star' | 'brick';
export const WALLS: Record<string, [string, string, Pat]> = {
  wallPlaster: ['#F0D3A2', '#F0D3A2', 'plain'], wallSky: ['#A9CBD0', '#A9CBD0', 'plain'], wallRose: ['#E3A79A', '#EFC4B4', 'stripe'], wallMint: ['#BFD3AE', '#E9E2C4', 'stripe'], wallBuoys: ['#EFE0BE', '#C65D3C', 'spot'], wallSwell: ['#8FB9BD', '#DCE8DC', 'wave'],
  wallFern: ['#E8DDB8', '#7E8F4A', 'leaf'], wallTiles: ['#EDE4CC', '#6E9AA8', 'check'], wallMustard: ['#E0AE4C', '#EBC576', 'spot'], wallNight: ['#33506B', '#F2D98A', 'star'], wallPlum: ['#8A5E78', '#A67C92', 'stripe'], wallBrick: ['#C0674A', '#D9BE93', 'brick'],
};
export const PANELS: Record<string, string> = { panelTeal: '#3F827B', panelRust: '#B4553A', panelCream: '#E6D6B2', panelMust: '#CF9A3C', panelPlum: '#6E4A64', panelSage: '#7E8F62', panelSlate: '#4F6478', panelOak: '#9A6A40' };
const P = (slot: Slot, l: string): Piece[] => l.trim().split('\n').map((r) => { const [id, air, from, glass] = r.trim().split('|'); return { id, slot, air: air as Air, from, ...(glass ? { glass: +glass } : {}) }; });
export const PIECES: Piece[] = [
  ...P('wall', `wallPlaster|kitchen|start
    wallSky|harbor|barge|60
    wallRose|old|deep
    wallMint|garden|barge|90
    wallBuoys|harbor|bram
    wallSwell|deep|barge|160
    wallFern|garden|quill
    wallTiles|kitchen|ines
    wallMustard|kitchen|barge|120
    wallNight|night|wick
    wallPlum|old|barge|240
    wallBrick|old|hobb`),
  ...P('panel', `panelTeal|harbor|start
    panelRust|kitchen|barge|50
    panelCream|kitchen|barge|50
    panelMust|garden|barge|80
    panelPlum|old|barge|110
    panelSage|garden|barge|80
    panelSlate|night|barge|110
    panelOak|old|hobb`),
  ...P('rug', `rugRound|kitchen|start
    rugWave|deep|barge|140
    rugFish|harbor|bram
    rugStar|deep|deep
    rugRope|harbor|barge|90
    rugCheck|kitchen|ines
    rugSail|harbor|deep
    rugMoon|night|barge|260
    rugMeadow|garden|smalls`),
  ...P('chair', `armchair|kitchen|start
    chairBoat|harbor|bram
    chairClam|deep|deep
    chairRock|kitchen|barge|220
    chairBarrel|harbor|barge|150
    chairWing|old|deep
    chairDeck|garden|barge|180
    chairCrab|old|barge|420
    chairBooks|night|quill`),
  ...P('lamp', `lampTable|kitchen|start
    lampLight|harbor|wick
    lampJelly|deep|barge|300
    lampAngler|deep|deep
    lampBottle|old|barge|70
    lampFloat|harbor|deep
    lampShell|garden|barge|190
    lampShip|night|deep`),
  ...P('corner', `plantPot|garden|start
    cornClock|old|deep
    cornGlobe|night|june
    cornWheel|harbor|barge|280
    cornHorse|deep|smalls
    cornFigure|harbor|deep
    cornCello|old|deep
    cornFern|garden|barge|130
    cornGram|kitchen|ines`),
  ...P('curtain', `curtRed|kitchen|barge|80
    curtNet|harbor|barge|100
    curtGing|kitchen|barge|120
    curtWeed|deep|barge|160
    curtStar|night|barge|230
    curtLace|old|sepple`),
  ...P('hang', `hangFish|deep|barge|110
    hangGlass|deep|pell
    hangHerb|garden|barge|90
    hangWhale|night|smalls
    hangLantern|night|barge|210
    hangPans|kitchen|deep
    hangGulls|harbor|deep`),
  ...P('sill', `sillShip|harbor|deep
    sillCactus|garden|barge|60
    sillGull|harbor|pell
    sillRadio|old|deep
    sillClock|night|otto
    sillShells|deep|barge|70
    sillHour|old|deep
    sillGlass|night|wick`),
];
export const PIECE: Record<string, Piece> = Object.fromEntries(PIECES.map((p) => [p.id, p]));
/** what is there before anybody has changed anything */
export const PLAIN: Partial<Record<Slot, string>> = { wall: 'wallPlaster', panel: 'panelTeal', rug: 'rugRound', chair: 'armchair', lamp: 'lampTable', corner: 'plantPot' };

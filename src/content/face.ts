// The keeper's own face: what can be chosen at the mirror. The clay is baked in one color each (art/player.py, art/faces.py) and tinted by scenes/dress.ts.
/** skin, then nose and ears, then cheeks */
export const SKINS: Record<string, [name: string, string, string, string]> = {
  milk: ['Milk', '#F3D3BA', '#E6A98F', '#EE9F8E'], shell: ['Shell', '#EDC3A2', '#E0A081', '#EA9680'], sand: ['Sand', '#E8B48C', '#DE9474', '#EA8F78'], honey: ['Honey', '#D79E68', '#C67F4E', '#D97D5C'],
  toffee: ['Toffee', '#B97A4B', '#A2623A', '#BD6246'], cedar: ['Cedar', '#94593A', '#7E472D', '#9C4B36'], cocoa: ['Cocoa', '#6E402B', '#5B3222', '#7E3B2D'], peat: ['Peat', '#4B2B20', '#3E2219', '#5E2B22'],
  moss: ['Moss', '#93A868', '#77904F', '#B0A35A'], tide: ['Tide', '#7FB0B8', '#5F97A2', '#8E9CC0'], heather: ['Heather', '#B094C2', '#9778AF', '#C983B0'], slip: ['Slip', '#D9D4C8', '#BFB8AA', '#D8A99C'],
};
export const DYES: Record<string, [name: string, string]> = {
  chestnut: ['Chestnut', '#5A3520'], black: ['Coal', '#26211F'], coffee: ['Coffee', '#3E281C'], hazel: ['Hazel', '#8A5B34'], straw: ['Straw', '#D9A94F'], flax: ['Flax', '#EBCF92'], copper: ['Copper', '#B8542A'], fox: ['Fox', '#8E3420'],
  pewter: ['Pewter', '#8B8A86'], salt: ['Salt', '#ECE6DA'], sea: ['Sea', '#2F7F7A'], rose: ['Rose', '#D98096'], plum: ['Plum', '#6C3F63'], lime: ['Lichen', '#A7B04A'], sky: ['Sky', '#6FA6C4'], lamp: ['Lamplight', '#EE9A3A'],
};
/** `mop` is the hair the keeper came with */
export const HAIR: [id: string, name: string][] = [['mop', 'Mop'], ['hairShort', 'Short'], ['hairBob', 'Bob'], ['hairLong', 'Long'], ['hairCurls', 'Curls'], ['hairAfro', 'Cloud'], ['hairBun', 'Bun'], ['hairPlaits', 'Plaits'], ['hairBald', 'Mostly gone']];
/** things on a face: one of each kind at a time */
export const FACE: [id: string, name: string, kind: string][] = [['faceGlasses', 'Round', 'eyes'], ['faceSquare', 'Square', 'eyes'], ['facePatch', 'Patch', 'eyes'], ['faceMoustache', 'Moustache', 'lip'], ['faceWalrus', 'Walrus', 'lip'], ['faceBeard', 'Beard', 'chin'], ['faceGoatee', 'Goatee', 'chin'], ['faceBrows', 'Brows', 'brow'], ['faceFreckles', 'Freckles', 'skin'], ['facePlaster', 'Plaster', 'nose'], ['faceSpots', 'Paint', 'cheek'], ['faceEarrings', 'Earrings', 'ear']];
export interface Look { hat: string; neck: string; coat: string; skin?: string; hair?: string; dye?: string; face?: string }
export const faceOf = (o: Look) => (o.face ? o.face.split(',') : []);
/** put one on, take it off, and never two of a kind */
export const swapFace = (o: Look, id: string) => { const k = FACE.find((f) => f[0] === id)?.[2], l = faceOf(o); return (l.includes(id) ? l.filter((x) => x !== id) : [...l.filter((x) => FACE.find((f) => f[0] === x)?.[2] !== k), id]).join(','); };
/** what is said, once, when the keeper comes out of the house with another head on */
export const FACED: Record<string, string[]> = {
  pell: ["Is that still you? Say yes. I'll amend the form.", "Three people have looked like you this week, and I've delivered to all of them.", "I'd know that walk. I don't know the rest of it."],
  wick: ['There is something different, keeper. Do not tell me. I will compare it with yesterday.', 'I have you down as somebody else, from ten past seven. I will put a line through it.', 'It is the same keeper. I looked at the boots.'],
  bram: ["You've had something done. Suits you. Whatever it was.", "I nearly charged you the visitor's fare.", "Had mine like that, once. The wind did it. I said I'd meant to."],
  ines: ["Turn round. And again. Yes. You look like somebody who's about to have a second bun.", "Who did that? You did? Sit down. It's lovely. It's a bit wet.", "There's my keeper. I had to look twice, so you'll get two."],
  hobb: ["That's new. It's level, I'll give you that.", "You've had a refit. Same number of steps, though. I heard you coming.", 'I liked it before. I like it now. It would save time if I said so in advance.'],
  sepple: ['No. Say nothing. I am going round you once, slowly. ...Yes.', "I didn't see who did it, and I am not going to ask, and I'll be thinking of nothing else.", 'A different person entirely. And in the same coat. How brave.'],
  otto: ['New face. Good clay.', 'Took a bit off, there. Right place to take it.', "It'll weather. That's when it gets good."],
  june: ["I knew you by your lamp. Then I saw the rest. It's kind, all that.", 'Do you have to tell the mirror first, or does it find out with everybody else?', "You've moved your face about. The light goes round it another way now."],
  quill: ['You have moulted. Early, for the time of year. See my chapter on it, which is not finished.', 'A new form! I shall name it after... no. No, it is you. Good morning.', "I'd have said a separate species. I am glad I only said it to you."],
  smalls: ["WHO'S THAT. Oh. It's you. We knew. We said we knew.", "Do it again. We weren't looking.", "Fen wants one. It doesn't matter which bit."],
  marguerite: ["Hm. I'd have asked double for that, in the south.", "I had a face like that for a winter. I got a very good price for it.", "You did that for yourself, or for somebody? Either's allowed."],
};

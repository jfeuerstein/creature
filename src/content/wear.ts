// What the keeper can wear. It comes off a peg rail by the empty plot, one or two new things a day, each with a slip in a very fine hand.
// The hand is Mr. Sepple's, who sends a box ahead of himself and cannot see color ("I'm told it is yellow"). Nobody says so until he arrives.
export type Slot = 'hat' | 'neck' | 'coat';
export interface Wear { id: string; slot: Slot; name: string; glass: number; day: number; seas?: string; slip: string; who: string; say: string; deed?: string }
const W = (slot: Slot) => (id: string, name: string, glass: number, day: number, slip: string, who: string, say: string, o: { seas?: string; deed?: string } = {}): Wear => ({ id, slot, name, glass, day, slip, who, say, ...o });
const hat = W('hat'), neck = W('neck'), coat = W('coat');
export const WEAR: Wear[] = [
  hat('woolHat', 'Your wool hat', 0, 0, 'You arrived in this. I make no comment.', '', ''),
  hat('paperBoat', 'Paper boat', 20, 2, "Yesterday's news. Do not get it wet. Do not, therefore, go outdoors.", 'bram', "Finest vessel in the harbor. What does she carry? One head?"),
  hat('teaCosy', 'Tea cosy', 40, 2, "Two holes. For one's ears, or for the steam.", 'pell', "That's a cosy. That's for a teapot. Do you know where I live? ...Turn round. Is it warm?"),
  hat('stocking', 'Stocking cap', 50, 2, 'Too long, on purpose. One ought to arrive a little after oneself.', 'dot', "It's got an end! Tuck, hold the end. We're taking the keeper for a walk."),
  hat('souwester', "Sou'wester", 45, 3, 'For weather, and for being seen in it. I am told it is yellow.', 'wick', 'Ah. A sensible hat. One is no longer the only one.'),
  hat('bucketHat', 'Bucket', 30, 4, 'It was a bucket when it left. I have decided to call it finished.', 'bram', "There's a hole in that. I'd know. I've rowed in it."),
  hat('strawHat', 'Straw hat', 55, 3, 'Not for wind. In this town, for about an hour in July.', 'pell', "I'll be bringing that back to you by Thursday. From wherever it's got to.", { seas: 'PS' }),
  hat('earFlaps', 'Hat with flaps', 75, 3, 'For those who would prefer not to have heard.', 'wick', 'I said, eleven minutes to low water. Eleven. ...No matter. It suits you.', { seas: 'WA' }),
  hat('hollyHat', 'Holly hat', 50, 2, 'I am told it is green and red. I had taken them for the same one.', 'pell', "You look like the top of something. We've had eleven puddings through this week, so I'd know.", { seas: 'W' }),
  hat('saucepan', 'Saucepan', 35, 5, 'Not mine. It was in with the hats, and nobody has asked for it.', 'ines', "That's my milk pan. I've been warming milk in a jug since Monday. No, keep it on. It might rain."),
  hat('captainCap', "Captain's cap", 80, 5, 'Confers no authority. People will stand up straighter regardless.', 'bram', "Do I salute? I've saluted now. That's done. We'll say no more about it."),
  hat('limpetHat', 'Limpet', 70, 6, 'It grips. Do not stand still for long, or it will consider the matter closed.', 'hobb', "That's my uncle's house. No. It isn't. It's very like it, though."),
  hat('nightcap', 'Nightcap', 55, 7, 'For bed, or for letting people know where you would rather be.', 'june', "I put the lamps on so that people can go in. You've come out to check."),
  hat('potHat', 'Flower pot', 60, 8, 'Water it on Sundays. Do not look down quickly.', 'june', 'Somebody is growing out of you. Do they know?', { seas: 'PSA' }),
  hat('whelkHat', 'Whelk', 75, 9, 'It points upward, which is more than can be said for most of us.', 'ines', "You look like something I'd do with vinegar. Come in out of the wind."),
  hat('kelpWig', 'Kelp', 65, 10, 'I am told it takes ten years off. It does not say off whom.', 'quill', 'Keep still, please. I am nearly certain that you are Laminaria.'),
  hat('thriftCrown', 'Crown of thrift', 45, 12, 'These grow on the wall for nothing. The arranging is extra.', 'otto', "That's off my wall. It never got to go anywhere, before. Take it about a bit.", { seas: 'PS' }),
  hat('turnipHat', 'Turnip', 65, 6, 'It has a face. It came with the face. I only hemmed it.', 'tuck', "That's a turnip. It's looking at Fen.", { seas: 'A' }),
  hat('lampHat', 'Lamp on a strap', 120, 14, 'So as to have both hands. One will want both hands.', 'wick', 'I saw you from the lighthouse. I have you down as a small vessel, heading north.'),
  hat('starBeret', 'Beret, with star', 85, 16, 'The star was not in the design. It sat down, and I respect that.', 'quill', 'It is traveling, you know. You are, to it, a hill.'),
  hat('cakeHat', 'Cake', 90, 20, 'Not cake. Please tell the gulls.', 'ines', "Who made that? It's sunk in the middle. I'd never. ...Is it lemon?"),
  // these cannot be bought. They turn up on the rail with your name on the slip
  hat('crabHat', 'Crab, knitted', 0, 0, 'No charge. Six kinds of crab in your log, I hear. This makes seven.', 'pell', "Is that meant to be me? The claws are wrong. ...Is it, though?", { deed: 'Meet six kinds of crab' }),
  hat('jellyHat', 'Jelly', 0, 0, 'No charge. Somebody you carried down to the water has relations.', 'june', "You carried my cousin. Everybody's my cousin. But you carried that one.", { deed: 'Carry somebody home to the sea' }),
  hat('gullHat', 'Gull', 0, 0, 'No charge. It was in the box when I opened it, and it will not leave.', 'bram', "Don't look up. Don't. That's one of the Harrisons.", { deed: 'See eight small things that happen once' }),
  hat('urchinHat', 'Urchin', 0, 0, 'No charge. Forty animals. One should look like somebody who knows them.', 'quill', 'That is my good side. Turn round. ...No. That is also my good side.', { deed: 'Meet forty animals' }),
  hat('divingHelmet', 'Diving helmet', 0, 0, 'No charge. Hobb had one left over. Breathe out through the small door.', 'hobb', "Nineteen rivets. Should be twenty. You'll find out where, if it rains.", { deed: 'Mend the diving bell' }),
  hat('lighthouseHat', 'Lighthouse', 0, 0, 'No charge. Fourteen pages signed. Somebody up the hill has been counting.', 'wick', "It's eleven feet too short, and the stripes go the wrong way. I'm very touched.", { deed: 'Sign fourteen pages' }),

  neck('scarf', 'Your scarf', 0, 0, 'Slightly longer on the left. So are you.', '', ''),
  neck('kerchief', 'Spotted kerchief', 30, 2, 'I am told the spots are white. I had only been told that there were spots.', 'bram', 'I had one of those. It blew off. I waved it goodbye with my other one.'),
  neck('scarfStripe', 'Striped scarf', 35, 2, 'Two ends, for company.', 'fen', "It's got a left one and a right one. I don't think they've met."),
  neck('bowTie', 'Bow tie', 30, 3, 'For occasions. Wear it, and there will be one.', 'pell', "Where are you going? Nowhere? Dressed like that? I'll walk with you as far as the postbox."),
  neck('whistle', 'Whistle', 25, 4, 'To be blown in emergencies. I would define those narrowly.', 'wick', 'Might I ask you not to? I would have to write it down.'),
  neck('beads', 'Beads', 55, 6, 'Whelk, glass, whelk, glass, whelk. I lost count, and so shall you.', 'marguerite', "Eleven for the glass. Nothing for the whelks. The string's good, though."),
  neck('medal', 'Medal', 40, 8, 'For services. I have left the services blank.', 'hobb', "What's it for? It doesn't say. Might be for wearing it. You're doing that well."),
  neck('kelpBoa', 'Kelp boa', 45, 9, 'Worn by the best people, while damp.', 'ines', "That's dripping on my floor, that is. You look wonderful. Stand on the mat."),
  neck('ruff', 'Ruff', 70, 12, "One cannot see one's shoes in it. One's shoes are none of one's business.", 'sepple', 'I wear mine to keep my face in. ...What is yours for?'),

  coat('teal', 'Your coat', 0, 0, "Somebody else's, originally. It has forgiven you.", '', ''),
  coat('mustard', 'Mustard coat', 60, 3, 'I am told it is mustard. I had only been told that it was loud.', 'ines', 'There you are. I could see you from the stove. I could see you through the wall.'),
  coat('brick', 'Brick coat', 60, 2, 'I am told it is the red of a postbox. I shall take their word.', 'tuck', "You're the same color as the postbox. Somebody's going to put a letter in you."),
  coat('moss', 'Moss coat', 60, 4, 'For standing in front of moss.', 'otto', 'You went behind that rock just now, and I lost you. Well made, that.'),
  coat('navy', 'Navy coat', 70, 5, 'Hides ink. I speak from experience.', 'bram', "Same as my cap. We look like a crew. Don't tell anybody which of us is the crew."),
  coat('cream', 'Cream coat', 65, 6, 'It will not stay this way. Nor shall we.', 'pell', "Cream. In this town. I'll give it till noon."),
  coat('pink', 'Anemone coat', 65, 9, 'I am told that it is a warm one. The coat is also quite warm.', 'ines', "Look at us. We match. Hold your arms up. No, higher. That's how it's done."),
  coat('lilac', 'Lilac coat', 75, 13, 'I am told I am often this color. I had to ask what it was called.', 'june', "That's the color it goes just before I start work. You're early."),
  coat('ink', 'Black coat', 80, 11, 'The only one I was sure of.', 'marguerite', "Black. Good. I've never once had to explain mine."),
  coat('breton', 'Striped coat', 90, 7, 'Fourteen stripes. Please do not make it a competition.', 'bram', "Sailor, are you? How many stripes is that? They'll have told you fourteen."),
  coat('spots', 'Spotted coat', 90, 10, 'Each one was placed. None of them was easy.', 'dot', "How many spots? Stand still. Tuck's counting. He does the back as well."),
  coat('checks', 'Checked coat', 100, 15, 'I matched it at the seams. Nobody will notice. I tell you only so that somebody knows.', 'hobb', "Those squares meet up at the seams. All of them. I've been round you twice."),
  coat('bespoke', "Mr. Sepple's coat", 0, 0, "Cut for the bucket. One pocket inside, for what you'd rather not show people.", '', '', { deed: 'Be measured by a tailor' }),
];
export const WEARS = Object.fromEntries(WEAR.map((w) => [w.id, w])) as Record<string, Wear>;
export const FIRST_WEAR = { hat: 'woolHat', neck: 'scarf', coat: 'teal' };
/** [cloth, second color, pattern] */
export const COATS: Record<string, [string, string?, ('stripe' | 'spot' | 'check' | 'hem')?]> = {
  teal: ['#3E7E78'], mustard: ['#DDA63A'], brick: ['#C04A34'], moss: ['#74833F'], navy: ['#2F4A66'], cream: ['#E9DCC2'], pink: ['#E08A88'], lilac: ['#9C86B6'], ink: ['#35323A'],
  breton: ['#EADFC8', '#2F4A66', 'stripe'], spots: ['#C65D3C', '#F1E4CB', 'spot'], checks: ['#6F7F3E', '#D9A441', 'check'], bespoke: ['#3C6E96', '#E3B34A', 'hem'],
};
export const RAIL = { first: ['A crate came off the post boat with HATS on the lid, and nothing else. No name.', 'Ines has put up a rail for them. There is a biscuit tin for the glass.'], name: 'The hat rail' };
/** what each of them says the first time they come and sit on the bench beside you */
export const SIT: Record<string, string> = {
  pell: "I've got four minutes. I've put you down as a delivery.", wick: 'I used to sit here with the pan lid on my knee, waiting to be needed.', ines: "Shove up. I've brought you a bun. Half a bun. It was a bun when I set out.", sepple: "One sits. One looks at it. I'm told it's mostly gray. How restful for everybody.", bram: 'I could look at that all day. From here. From exactly here.',
  june: "You're not waiting for anything. I can tell. It's a different shape.", hobb: "Forty-one steps. I'll stop till I've counted them again.", quill: 'That is a herring gull. That is another. I shall stop now. ...That is a third.', smalls: "We're being quiet. This is us being quiet. Fen's breathing loud.",
};

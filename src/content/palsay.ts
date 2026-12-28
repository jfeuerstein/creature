// What neighbors say about an animal that you have given a name to. {n} is the name.
export const PAL_SAY: Record<string, string[]> = {
  wick: ['I had {n} in the beam last night. We did not speak.', '{n} was four minutes late this morning. I have written to ask why.'],
  bram: ["That {n} of yours. I taught it everything it knows. It has forgotten, that's all.", 'I said "Morning" to {n}. Not a word. Manners! Mind you, you never said anything either.'],
  june: ['Does {n} know that it is called {n}? I could tell it.', 'I drew {n}. I ran out of page. Do you want to see the first half?'],
  ines: ['Is {n} eating? You tell {n} to come by. You tell it to bring a plate.', 'I dreamed about {n}. It was running the café. It was doing all right, too.'],
  pell: ["Nothing has come for {n}. I didn't expect it to. I looked, though.", 'Somebody has signed "{n}" in the visitors\' book. It isn\'t your writing. It\'s a bit wet.'],
  hobb: ['{n}. Good fit, that. Names mostly want planing.', "Made {n} a stool. It hasn't sat."],
  otto: ['{n}. ... Nice, that.', 'Told {n} about the wall. ... Good listener.'],
  sepple: ['I have cut a very small waistcoat. It is for nobody in particular. What does {n} take in the chest?', 'I bowed to {n} this morning. It may have been a stone. One does not like to ask.'],
  quill: ['One does not name a specimen. ... And how is {n}?', 'I have begun a page for {n}. It is not scientific. Kindly do not mention it to anybody.'],
  dot: ["{n} is in our gang. It hasn't been told.", "We met {n}. We told it who we are. There's three of us, so it took a while."],
  tuck: ['Is {n} bigger than me?', 'Could {n} get to Port Lorne? On its own? Has it?'],
  fen: ['We saluted {n}.', "We kept {n} a place. It didn't come. We kept it anyway."],
  marguerite: ["Does {n} want a hat? I've a thimble. I've two thimbles.", 'I could get you forty for {n}. ... I am only telling you what I could get.'],
};
/** how you would describe the mark to somebody else */
export const MARK_TEXT: Record<string, string> = { barnacle: 'with a barnacle on it', limpet: 'with a limpet on its back', weed: 'with a tuft of green weed', thread: 'with a loop of red wool', button: 'with a button stuck to it', glass: 'with a chip of sea glass', dab: 'with a dab of yellow paint', shell: 'with a small shell stuck on', feather: "with a gull's feather", coral: 'with a pink crust of coral' };

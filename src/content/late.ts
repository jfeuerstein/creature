// Words for the second half of the year: Dr. Quill's slips and the Appendix they fill, who moves into the old street and what they do there,
// and the lighthouse window. The rules: src/sim/late.ts. The ways an animal can be: odd.ts and oddtext.ts. Tone: docs/WRITING.md
// {a} is the animal in small letters with "the" ("the shore crab"), so it never starts a sentence. {A} is the same with a capital.
// {w} is the way it was seen ("with eggs"). {x} is what was left in a room ("the blue bowl", "the thimble").
// Any of this may be heard in any season, on any day from the second month on, so nothing here leans on a story having been told.
import type { Odd } from './odd';

/** Once a week Dr. Quill holds out three slips. The player takes one, finds it, and it goes into the Appendix. */
export const SLIP: {
  /** she holds out the three */ offer: string[];
  /** ask: what the slip in her hand wants. where: a plain hint. w: goes after "the shore crab " */ way: Record<Odd, { ask: string; where: string; w: string }>;
  /** what she says to the choice */ take: string[];
  /** it is handed in */ found: string[];
  /** printed in the Appendix, under the picture */ page: string[];
  /** said instead of `found` when there are this many */ marks: Record<1 | 5 | 10 | 20 | 30 | 40, string>;
} = {
  offer: [
    'One of these is of no interest. I have forgotten which.',
    "Choose. It's quite scientific. One shuts one's eyes.",
    "There were four. One has adhered to me, and I can't see where.",
    'My book has them all standing still. I hear that they don\'t.',
    'Three things that I have never seen. Footnote: keep your voice down.',
    "Take any of them. I have no preference. ... It's only that you're looking at the wrong one.",
    'The big book took up most of my life. These take up most of a Tuesday.',
    "I could go and look myself, of course. But then who'd be in, if anybody called?",
    "I've written them rather small. You'll have to come and stand here.",
    'A month ago I was perfectly happy, not knowing any of these.',
    'Mind how you take it. The middle one has grown attached to me.',
    "I've been up since four, wondering. It's much worse than knowing. Do take one.",
  ],
  way: {
    eggs: { ask: 'I should like {a} with its eggs. I drew the parent, and never asked after the family.', where: "Spring or summer, for most. If it only comes in winter, then winter. It'll be nervous, so go very gently.", w: 'with eggs' },
    moult: { ask: 'I want {a} on the day it climbs out of its old shell. I have only ever got there the day after.', where: "Any season. It's soft, and it knows it. Move as if you were carrying soup.", w: 'just out of its shell' },
    white: { ask: 'A child wrote to tell me that {a} can be white all over. I wrote back that it could not.', where: 'Any season. It can be seen for miles, and it knows it. Go slowly.', w: 'white all over' },
    gold: { ask: "They say that {a} comes in gold. If it's only the sunset, I'd rather know.", where: "Any season, and any light. Stand between it and the sun. If it's still gold, then it's gold.", w: 'gold all over' },
    blue: { ask: 'Is there such a thing as {a} in blue? My first edition says no. It says it with an exclamation mark.', where: "Any season, and it's no shyer than the others. Look for the one that you'd take for a bit of china.", w: 'blue all over' },
    half: { ask: "It's said that {a} can be one color on the left and another on the right. I'd like it from the front.", where: "Any season. A steady hand, and get well round to the front. From either side it only looks ordinary.", w: 'in two halves' },
    grown: { ask: 'Fetch me {a} with a garden on its back. I want to know who does the weeding.', where: "Any season. It's in no hurry at all. You can take your time over it.", w: 'with a garden on its back' },
    rider: { ask: 'I hear that {a} has been giving somebody a lift. I want to know if it was asked.', where: "Any season. It has company on its mind, and won't take much notice of you.", w: 'giving somebody a lift' },
    pair: { ask: "I've drawn {a} by itself. They're all by themselves, on every plate. See if there's ever two.", where: "Any season. Go gently. If you frighten the one, you've frightened both.", w: 'with company' },
    young: { ask: "I'd like {a} with all its young. Count them twice. There's always one behind another one.", where: "Summer or autumn, for most. Quiet hands. It's counting them too.", w: 'with its young' },
    cup: { ask: 'Somebody tells me that {a} has set up house in a thing that we threw out. I should like to see the house.', where: "Any season. It's at home, so it won't bolt. Look for something that oughtn't to be on a beach.", w: 'keeping house' },
    holding: { ask: 'They say that {a} will hold out a thing it has found. I stood there for a week with my hand out.', where: "Any season. Come in slowly, and keep still at the end. It's making up its mind about you.", w: 'holding something out' },
    asleep: { ask: "I'd like {a} asleep. If it wakes, you're to say it was the wind.", where: "Autumn or winter, for most. It's a sound sleeper. An ordinary hand will do.", w: 'fast asleep' },
    regrow: { ask: "When {a} loses an arm, it grows another. I'd like to see it half done. I've only drawn it finished.", where: "Any season, and it won't mind you. Count the arms. One will be a good deal newer than the rest.", w: 'growing an arm back' },
    claw: { ask: "I'm told of {a} with one claw as big as all the rest of it. How does it get through doors?", where: 'Any season. The claw goes up first. Keep your hands low and slow, and let it come down again.', w: 'with one enormous claw' },
    lit: { ask: "I'm assured that {a} lights up. I had one in a drawer for eleven years, and it never said.", where: "After dark, in any season. By day you'd only think that it looked pleased.", w: 'glowing in the dark' },
    hat: { ask: 'Somebody has seen {a} in a hat. Of all of these, it is the only one that I believed at once.', where: 'Any season. It will hold quite still for you. One does, in a hat.', w: 'in a hat' },
  },
  take: [
    "That one! I mean, if you like. It's all one to me.",
    "Good. I'll keep the other two company.",
    "I'll keep the page open. I've put a stone on it.",
    "There's no hurry. I've only ruled the lines, and sharpened everything, and put the lamp out ready.",
    "If it isn't there, say so. People so often tell me what I'd like.",
    "You'll want a pencil. That one's mine. You'll have to come back with it.",
    "Don't say who sent you. It may have read my book.",
    'Ah. I had a feeling about that one. Footnote: I had it about all three.',
  ],
  found: [
    "So that's {a}, {w}. I had it quite differently in my head, and not nearly so well.",
    'You saw {a} {w}, and it let you? I must have been standing wrong, all this time.',
    "All those years in the field, and never once {a} {w}. I may have been in the wrong field.",
    "I'll put {a} up in the window, {w}. It's for the light. People may stop and look, if they must.",
    "There's a word for {a} {w}. It's \"oh.\" I'll do the Latin after tea.",
    'I have said in print that nobody will ever see {a} {w}. I must write to them. To both of them.',
    'You found {a} {w}! Sit down. There\'s tea. I made some yesterday as well, in case.',
    "That is {a} {w}, and no mistake. I looked for one. I'm rather good at them.",
    "I'd have gone straight up to {a} {w}, and measured it, and come home.",
    'Everybody who comes to this house will be shown {a} {w}. You\'re first. Stand there.',
    "I'm so pleased about {a} {w} that something has dropped off me. Is it yours?",
    'Say it once more. "I saw {a}, {w}." Thank you. It\'s a nice thing to hear in a room.',
    "And what did {a} do then? Not for the page. The page is full. I'd only like to know.",
    'I saw you on the hill, and I thought: {a}, I expect. ... Not {w}? Give it here. Give it here!',
  ],
  page: [
    'Seen: {a} {w}. It did not look up. The author has decided not to take it personally.',
    'It was long held that {a} is never found {w}. It was held by the author, with both hands.',
    'The first edition has nothing to say about {a} {w}. The first edition was written indoors.',
    'Here is {a} {w}, for no reason that the author can find. She looked for one until dark, and then she only looked.',
    'The keeper saw {a} {w}. The author saw the keeper, running up the hill to say so.',
    'That {a} may be met {w} is now beyond doubt. The author had a good deal of doubt, and does not miss it.',
    'Length, as before. Latin, as before. And yet: {a}, {w}.',
    'The author has drawn {a} eleven times, and thought that it was finished. See above, {w}.',
    'One may know {a} for thirty years before one is introduced. When it came to it, it was {w}.',
    'The main work calls {a} common. Look at it {w}, and then say "common" aloud, if you can.',
    'Clearly somebody has seen {a} {w} before now, and did not like to tell the author.',
    'Of {a} {w}, the author can add only that it was raining, and that somebody came all the same to tell her.',
    'The picture shows {a} {w}. It cannot show how quiet everybody was.',
    'Is {a} happy, {w}? The question is not scientific. That is why it is in small type.',
  ],
  marks: {
    1: "That's page one. I've numbered it in ink. One doesn't, unless one means there to be a two.",
    5: "Five. I've had to make a contents page. It has five things on it. I've read it several times.",
    10: "Ten! I stood it next to the big book, to see. It doesn't fall over now.",
    20: "Twenty. Somebody came to ask if it was finished. A person. At the door. I said no, so they'd come again.",
    30: "Thirty. I take it to bed. I know how every page comes out, and I still go on to the next one.",
    40: "Forty. I've crossed out \"Appendix.\" This is the book. The big one can be the appendix.",
  },
};

/** The rooms of the old street, the second time you stand in them. */
export const HOMES: {
  /** 1 to 24: what you think, standing there with something in your hands */ leave: Record<number, string>;
  /** you set it down */ put: string[];
  /** you came back, and nobody yet */ nobody: string[];
  /** neighbors, when this many are lived in */ said: { n: number; who: string; t: string }[];
} = {
  leave: {
    1: 'Ten hooks, and all of them too high for whoever might be coming. You look for somewhere low.',
    2: 'Ten places, all laid. Nobody ever said what you do about an eleventh. You use the floor.',
    3: "There's a pigeonhole for everybody who used to live here. You wonder where the next one's post would go.",
    4: 'It was a window for looking into. Somebody small could look out of it.',
    5: "The beds are too small for you, and too big for whoever's coming. What you've brought is about right.",
    6: "It's eight minutes to midnight. It always is. Nobody could say that you'd come at a bad time.",
    7: 'The ring in the floor is exactly as wide as Hobb. You walk round it. There\'s plenty of floor.',
    8: "There's a sheet over the mirror. Behind it, somebody else is standing with something in their hands.",
    9: "One place is laid already, napkin and all. You'd only be bringing the customer.",
    10: 'The brass plate still says DR. QUILL. Whoever comes will have to put up with getting her post.',
    11: "One space on the shelf has been kept dusted. It's about the right size. It's somebody's, so you look lower down.",
    12: 'Everything in here is as far from the water as it will go. It could do with somebody who likes the wet.',
    13: "The door's on the floor, with two hands in it. Nobody who comes in will have to knock.",
    14: "The chair is halfway up, and so are you. It's a good place to put a thing down.",
    15: "Everything in here has been chewed. You look over what you've brought, for corners.",
    16: "There's a shape on the wall with its arms held out. You'd think that it was offering to take what you're carrying.",
    17: "There's a hollow in the step, where people sat. What you've brought would fit it nicely. So would you.",
    18: "The coat on the nail still has its pencil. If anybody comes, they can put down what time they got in.",
    19: "The bolt's on the inside. Somebody who liked to be left alone could do very well here.",
    20: "There's a sum on the wall that nobody has answered. You look at what's in your hands. One.",
    21: "Everything in here is being kept for something. You find a bit of floor that isn't.",
    22: "It's only a road. But people stopped here, to get their breath. Somebody might stop longer.",
    23: "The chair is still turned to the mantel. You find the place on the rug where the warm would be.",
    24: "After this there's only sand. Somebody would take it for the view.",
  },
  put: [
    'You set {x} down. The room seems to budge up for it.',
    "You put {x} down, and go out on your toes. There's nobody asleep in it yet.",
    "You put {x} near the way in. Somebody shy would want to see who's coming.",
    'You let go of {x}. It looks smaller in here, and more certain of itself.',
    'You press {x} into the sand until it stops rocking. That will have to do for furniture.',
    'You put {x} against the wall, and then a hand\'s width out from it. People like to have a way round.',
    'You leave {x}. You get as far as the door, and come back, and move it an inch.',
    "It's only {x}, on a floor. You stand there for rather longer than that takes.",
    'You put {x} down the right way up. Then you wonder which way up they will be.',
    "You put {x} down. A little sand comes in round it, and after that it's been there for years.",
  ],
  nobody: [
    "Nobody yet. There's a shell beside it that wasn't there before. Somebody may be keeping the place.",
    "Nobody. But it isn't quite where you put it. It's a thumb's width to the left, and it looks better.",
    "Nobody's in. There are small tracks in the sand, up to it, once all the way round, and off again.",
    "Nobody yet. But the sand's been cleared from the front of it, about as far as a short arm would reach.",
    'Still to let. Something has been by and licked one side of it clean, and left the other to see what you say.',
    "Nobody. All the same, you say sorry at the door, and wait a moment before you go in.",
  ],
  said: [
    { n: 1, who: 'bram', t: 'Moved in? Down there? In the wet? ... On purpose?' },
    { n: 1, who: 'sepple', t: "I'm told that somebody has taken rooms on the old street. What are they wearing?" },
    { n: 1, who: 'smalls', t: "Do they know about the loose step? Somebody ought to tell them about the step." },
    { n: 3, who: 'pell', t: "Three households. That's a round. I couldn't walk it. I've worked out how long it would take me, though." },
    { n: 3, who: 'wick', t: 'Three. I have begun a page for them. It is a short page. I have left room under it.' },
    { n: 3, who: 'june', t: "Three of them, and not one lamp. They must all know where everything is." },
    { n: 6, who: 'ines', t: "Six! And nobody's told them what time supper is, I suppose. You tell them. There's plenty." },
    { n: 6, who: 'otto', t: 'Six in. ... Walls all right?' },
    { n: 6, who: 'bram', t: "Six is when somebody borrows something. That's how you can tell it's a street." },
    { n: 10, who: 'hobb', t: "Ten of them now, is it? That's a hook each." },
    { n: 10, who: 'quill', t: "I'm making a directory. Ten names. Not one of them can read. My publisher says that's usual." },
    { n: 10, who: 'smalls', t: "Ten's enough for hide-and-seek. Except the ones that are stuck on. They'd have to count." },
    { n: 15, who: 'marguerite', t: "Fifteen? I've put in at harbors with less. Do they want onions?" },
    { n: 15, who: 'sepple', t: "Fifteen at home! There was a bay window, halfway along. ... Has anybody done anything with it?" },
    { n: 15, who: 'june', t: 'I came along the wall last night, and I found that I was going on tiptoe. You do, past people\'s houses.' },
    { n: 20, who: 'bram', t: "I row slower over that bit now. You don't go splashing about on top of people's roofs." },
    { n: 20, who: 'pell', t: "Twenty addresses. I had a stamp for that street. It's at the back of the drawer now, with the string." },
    { n: 20, who: 'ines', t: "Twenty's a lot of mouths. What's left of the soup, I tip over the wall, that side. It isn't waste." },
    { n: 24, who: 'wick', t: 'That is every house. There is a column for remarks. I have had the pen over it since breakfast.' },
    { n: 24, who: 'hobb', t: "All twenty-four. And hardly a door between them that shuts. Nobody's sent for me." },
    { n: 24, who: 'smalls', t: "If you lie on the wall you can hear them all being in. It sounds the same as the sea does." },
  ],
};

/** Who moves in. in: the first sight of them, and what has become of the thing you left. later: three more calls. card: for the list of the street. */
export const TENANT: Record<string, { in: string; later: [string, string, string]; card: string }> = {
  rockGoby: {
    in: 'A rock goby has {x}. It leans out on its elbows and looks you over. You ought to have made an appointment.',
    later: ["It has moved all the small stones to one side. It looks at the stones, and then at you. You say that they're very good.", 'It has found a second place to lean. It shows you the one, and then the other.', 'You sit down. It sits down. Neither of you has any news.'],
    card: 'always leaning on something' },
  sandGoby: {
    in: "You can't see anybody. Then a bit of the sand beside {x} blinks.",
    later: ["It has heaped sand over its own roof, and gone in underneath. You'd say that nobody had lived there for years.", 'It sweeps with its tail. Most of it goes out. Some of it comes back and is swept again.', "You stand still for so long that it comes and sits on your boot. You're late home."],
    card: 'the bit of floor that blinks' },
  butterfish: {
    in: 'Something brown has gone twice round {x} and is resting its chin on its own back. It has spots, like a row of buttons.',
    later: ['You hold out a hand to say good evening. It goes between every finger you have, and back.', 'Everything it likes has a shine on it. You can see where it goes of an evening.', "It's curled up tight, with no ends. You wait. One of the coils turns out to have an eye in it."],
    card: 'impossible to shake hands with' },
  shoreCrab: {
    in: "A shore crab is standing in front of {x} with both arms out, as if you'd come to take it back.",
    later: ["It has dug a ditch across the front. You step over it. It looks at the ditch, and then at your legs.", 'It rushes at you, and sees who it is, and goes off sideways as if it had been going there anyway.', "It only puts up the one claw. From a shore crab, that's a wave."],
    card: 'puts one claw up for friends' },
  velvetSwimmingCrab: {
    in: "Two red eyes, and then two fists. A velvet crab has got {x}, and would like to see you try.",
    later: ["It's had words with the wall. There's a chip out of the wall.", 'It puts its fists up. You put yours up. It seems to have been wanting that all week.', "It's asleep, with its fists up. You go round by the edge."],
    card: 'fists up, even asleep' },
  porcelainCrab: {
    in: 'You have to lie on the floor to see who it is. A crab as flat as a coin has hold of {x}, with everything.',
    later: ["It has combed its supper out of the water, and swept up after it, and never once let go.", "It has one large claw, and one very small new one. It doesn't say what happened.", 'It lets go with one leg, to see what that would be like. Then it puts the leg back.'],
    card: 'has not let go yet' },
  hermitCrab: {
    in: "A hermit crab has been all round {x}, and felt inside. It's sitting on top now. It hasn't given up its old place yet.",
    later: ["You've come in while it's half out of its shell. You both look at the wall until that's over.", "It's wearing something different. It turns round slowly, all the way, and waits.", 'It has put the old shell out by the door, with the good side showing. Somebody will be glad of that.'],
    card: 'still looking at other places' },
  squatLobster: {
    in: 'Something goes backward behind {x}, very fast. After a bit a feeler comes out, and then the rest, as if it had just got in.',
    later: ['It keeps its back to the wall. That way it only has the front to worry about.', "It has swept up every crumb in the place, and eaten them, and now it's sweeping again.", 'You come in, and it goes back. But only an inch.'],
    card: 'only ever leaves backward' },
  edibleCrab: {
    in: "There's a pie on the floor, next to {x}. You bend down to see what's in it, and it looks at you.",
    later: ["It has dug a dent just the shape of itself. It's sitting in that, up to the crust.", "It's older than the paint. It may be older than you. It doesn't bring it up.", "It shuffles over in its dent. It can't be to make room for you. Still, there's room."],
    card: 'sits in its own dent' },
  spiderCrab: {
    in: "There's a heap of weed on {x}, with long thin legs. It's holding one more bit of weed, and wondering where.",
    later: ["It has tried something red behind the left eye. It stands so that you'll see the left.", "It's wearing a button that you lost last week, and a feather that you didn't.", 'It has taken everything off, and is starting again. You ought to have knocked.'],
    card: 'still deciding what to wear' },
  peaCrab: {
    in: 'You think that nobody has come. Then a crab the size of a pea walks out from {x}, and looks up at you, and goes on looking up.',
    later: ['It has the whole room to itself, and it lives in one corner.', 'It used to lodge with a mussel. It still goes very quiet after nine.', "It's a bit rounder. You hadn't thought that there was anywhere on it left to be round."],
    card: 'a great deal of spare room' },
  curledOctopus: {
    in: "There's an eye looking at you over {x}. You look away, to be polite. When you look back there's an arm as well.",
    later: ['It had crab last night. It has washed up, and put the plates outside.', "It has gone the same color as the wall, all but one arm, which has gone the color of you.", "It feels its way up your sleeve, a sucker at a time. It gets as far as the elbow, and goes back to tell the others."],
    card: 'washes up, and says nothing' },
  congerEel: {
    in: "There's a long gray face next to {x}, with its chin on the floor. The rest goes back into the dark for some way.",
    later: ['It moves over for you. It takes some time for the news to get to the tail.', "It opens its mouth, and shuts it. It does that all day. It isn't going to say anything.", "You tell it how things have been. It doesn't give you any advice."],
    card: 'chin on the step, most nights' },
  lumpsucker: {
    in: "A lumpsucker has stuck itself to {x}. You give it a small tug, to see. No.",
    later: ["It's exactly where it was. That's one thing seen to, then.", 'It lets go, goes once round like a ball that was badly thrown, and sticks itself back on.', 'It has turned bright red. You tell it that it looks very well.'],
    card: 'will not be moved' },
  seahorse: {
    in: 'A seahorse has put its tail round {x}, and is standing up very straight, like the knob at the end of a banister.',
    later: ["The fin on its back is going like a clock. It's crossing the room. It has done an inch.", 'Its head goes down, and comes up. You find that you have bowed back.', "It has hold of your bootlace. You'll have to stay until it thinks of something else."],
    card: 'holds on to the furniture' },
  wormPipefish: {
    in: "There's a bit of brown weed by {x}, standing on end. You're about to clear it up when it looks at you.",
    later: ["You can't find it. You say so, out loud, and one bit of weed looks pleased.", 'It has found a crack in the wall, and is lying along it, being the crack.', 'You pick a bit of weed up off the floor. It gets down again and goes back to where it was.'],
    card: 'not that weed, the other one' },
  seaStickleback: {
    in: "A long thin fish is tying weed round {x}, with a thread of its own. It doesn't stop because you've come in.",
    later: ["It has mended something that wasn't torn.", "There was a thread hanging off your cuff. There isn't now. It's a very neat stitch.", "It's finished. It goes all round, looking for what's wrong. It pulls one bit out, and puts it back in."],
    card: 'only one more stitch' },
  fiveBeardedRockling: {
    in: 'Five whiskers come round the side of {x} and feel about. Behind them is a fish that looks as if it had lost its glasses.',
    later: ['It goes over the floor with its whiskers, the whole floor, and then the same again, in case.', "There's a fringe down its back that never stops going. The rest of it is perfectly calm.", "It puts all five whiskers on the back of your hand. That'll be you, then."],
    card: 'finds everything by feel' },
  longSpinedSeaScorpion: {
    in: "There's a stone next to {x} that you don't remember. It yawns.",
    later: ["It's being a different stone today, a bit farther to the left.", 'You put your hand on it to get up. Neither of you moves, and neither of you mentions it.', "You're sure that you dropped a crumb just there. There's no crumb. The stone is looking straight ahead."],
    card: 'the stone on the left' },
  commonStarfish: {
    in: 'A starfish has got one arm over {x}, and is bringing up the others in turn.',
    later: ["It was on the left. Now it's on the right. That's been its week.", 'It turns up the tip of one arm. It keeps its eyes there. You hold the lantern up to your face, to help.', "It has come across the whole floor to where you usually stand. You don't like to go too soon."],
    card: 'halfway across the room' },
  cushionStar: {
    in: 'A cushion star has settled on {x}. The place looks better for it already.',
    later: ['It has moved about as far as a cushion needs to.', "There's a clean patch on the floor, with five points. That was dinner.", "You straighten it. When you look again it's crooked. It was better crooked."],
    card: 'about the size of a biscuit' },
  brittleStar: {
    in: 'Five thin arms have hold of {x}. Each of them has its own idea of where to take it.',
    later: ['All the arms went to see who was at the door. The middle had to come too.', "It has four arms, and a very short one. It doesn't say where it's been.", 'It holds up one arm, and then the next, like somebody trying on gloves.'],
    card: 'run by a committee of five' },
  commonSunstar: {
    in: 'There are arms all the way round {x}, like the sun on an inn sign. You make it twelve. Then eleven. Then twelve.',
    later: ["It's quicker than you'd think. You looked at the lantern, and now it's by your boot.", "It gets the place very much to itself. No other star ever calls. You haven't asked it why.", "It has lain down in the middle. There isn't a part of the room that it isn't pointing at."],
    card: 'twelve arms, at the last count' },
  beadletAnemone: {
    in: "Somebody has dropped jam on {x}. You come a bit closer, and it opens.",
    later: ["It was shut when you came in, and now it's open. You must be all right.", "You put one finger near it, and it takes hold. It isn't strong. It's only very sure.", "It's an inch nearer the door than it was. You know better than to say so."],
    card: 'shut, unless it is you' },
  roughPeriwinkle: {
    in: "There's a periwinkle at the very top of {x}. It must have set out the minute you'd gone.",
    later: ["It has gone up the wall. It's as high as the wall goes, and it's looking for some more wall.", "It has shut its door, and glued down the edge. That's enough weather for one day.", "It's on your sleeve. You never felt it come. You put it down, and it starts again from the bottom."],
    card: 'as high up as it goes' },
  dogWhelk: {
    in: "A whelk is sitting on {x} with its foot spread out, like somebody who has let out a button.",
    later: ["It has started on a mussel. It'll be a day or two. You look at something else.", "It's still on the mussel.", "It has finished. There's a round hole, as neat as a buttonhole. It says nothing about pudding."],
    card: 'still on the same mussel' },
  flatTopshell: {
    in: "A topshell has been over one side of {x} already. You can tell which. It's the clean one.",
    later: ['It has got as far as the crack. It always stops at the crack, and has a rest.', 'It leaves zigzags. You follow them all the way round the room, and at the end is somebody small, working.', "It's doing the bit that you're standing on. You lift one foot, and then the other."],
    card: 'one side, and then the other' },
  cowrie: {
    in: "There's a pink button on {x}. You go to pick it up, and it puts its coat on.",
    later: ["It has been polishing. It only does itself, but it does that very well.", "It's halfway across the floor in its spotted coat. You don't ask where it's going in that.", "The coat's off, and the door's shut, and there's just the shine. You turn the lantern down."],
    card: 'polishes nobody but itself' },
  chiton: {
    in: 'There are eight small plates across {x}, close together. You try to remember if they came with it.',
    later: ['The light moves, and the chiton moves. It has found a darker bit. You move the light.', 'You touch it with one finger, and it clamps down. You say sorry. It thinks about that until you go.', "There's a thin bare track from here to the wall, and another one coming back. It's been out."],
    card: 'goes out when nobody is looking' },
  glassPrawn: {
    in: 'You could swear that {x} had eyes. Then it moves, and it was a prawn. You had been looking straight through it.',
    later: ['It has been right in front of you since you came in. It was too polite to mention it.', 'It goes over your thumb with four small hands, very quick, as if you had been sent in to be cleaned.', "You hold up the lantern. There's the light, and a thin line round the light. That's all it is."],
    card: 'there, if you look twice' },
  cottonSpinner: {
    in: 'Somebody has left a loaf by {x}, for luck. You look round for the salt. The loaf moves up a bit.',
    later: ["It has mopped as far as here. The floor's clean behind it. In front of it, there's you.", "There's a bit of white thread on the floor. Somebody has annoyed it. You go round.", 'It has got to the far wall. It stays there for some time, facing it. Then it thinks of turning.'],
    card: 'mops the floor lying down' },
  seaHare: {
    in: "Something soft and red is leaning on {x}, eating something else soft and red. Only one of them has ears.",
    later: ["It's brown today. So is what it's having.", "You came in too fast. There's purple on your boots, and it isn't sorry.", 'It points both ears at your pocket. You did have a sandwich in there, this morning.'],
    card: 'goes with whatever it is eating' },
  queenScallop: {
    in: "There's a scallop next to {x}, open a crack. All along the crack are eyes, like people waiting for a curtain to go up.",
    later: ['You cough, and it claps itself right across the room. It lands facing the wall, and stays like that.', "It claps twice when you come in. You've never been sure what you did.", 'It shuts when you get up to go. You sit down again, and it opens.'],
    card: 'claps when you come in' },
  scaleWorm: {
    in: 'Something flat has got in under {x}, and has brought its own roof.',
    later: ["It's under the next thing along. It will take anything, so long as it's one worm high.", "There's a scale on the floor, shining a little. You leave it there. It does for a night-light.", "It comes out, and sees you, and lies flat. You get down on the floor as well. That's better."],
    card: 'anywhere one worm high' },
};

/** The old window of the lighthouse: sea glass, 24 panes, and an animal in each. After dark they go over the hill. */
export const WINDOW: {
  /** what each neighbor would like to see up there (ids: creatures.ts), how they let it slip, and what they say once it is */ want: Record<string, { c: string; ask: string; thanks: string }>;
  /** Hobb, fitting a pane */ hobb: string[];
  /** where the shape is going tonight. {A} is "The octopus" */ night: string[];
  /** when this many panes are in */ marks: Record<1 | 4 | 8 | 12 | 16 | 20 | 24, { who: string; t: string }>;
} = {
  want: {
    pell: { c: 'hermitCrab',
      ask: "I won't have a hermit crab up there, with its back to the whole street. It isn't decent. ... How big would it be?",
      thanks: "It went right over the post office, and it never had to duck. I don't know one of us who hasn't had to duck." },
    wick: { c: 'commonStarfish',
      ask: 'Something with a plain outline, I should say. Five points. One need not be close to a thing like that, to know it.',
      thanks: '"Starfish, 9:14." I put that in myself. Nobody had to tell me.' },
    ines: { c: 'glassPrawn',
      ask: "If I had my way it'd be a prawn. One of the glass ones. You can see if they've eaten.",
      thanks: "Right across my wall, it went, with a good supper in it. I looked." },
    bram: { c: 'seaSlater',
      ask: "Fourteen feet, a sea slater has. Fourteen! And lives by the sea, and won't put one of them in it. Now, that's an animal.",
      thanks: 'All fourteen. Right over the harbor, from one side to the other, and as dry as a bone.' },
    otto: { c: 'lightBulbSeaSquirt',
      ask: "There's a thing grows on the rock. Looks like a row of little lamps. ... It wouldn't be for me.",
      thanks: 'It came along my wall. The whole row. Nobody had to go round and light them.' },
    june: { c: 'lugworm',
      ask: "You know the little hills on the sand? There's somebody under every one. I only ever get to see the hills.",
      thanks: "So that's who it is. It came over so slowly. It had frills. I didn't know there'd be frills." },
    hobb: { c: 'chiton',
      ask: "Chiton's got eight plates and seven hinges, and it rolls up. I'd like to see that big enough to get a rule on.",
      thanks: 'Seven hinges. No gaps. I stopped up till it came round again, in case I was wrong about the gaps.' },
    quill: { c: 'acornBarnacle',
      ask: 'A barnacle lies on its back, glued to the floor, and waves its feet all day. Footnote: nobody could wave back, at that size.',
      thanks: "Somebody in the street waved at it. I was at my window, just behind. ... They may have meant me." },
    sepple: { c: 'velvetSwimmingCrab',
      ask: "The velvet crab. Velvet, my dear, and red eyes, and both arms in the air! I'd love to know how one carries that off.",
      thanks: "It came across my ceiling with its arms up. I put mine up. All of them. I'm told one can see in." },
    smalls: { c: 'compassJellyfish',
      ask: "Put a compass one. It's a jellyfish. Then if anybody's out there, and they don't know which way, they'll know.",
      thanks: "It hasn't got a needle. It just goes round. So we stood on the wall and shouted which way it was." },
    marguerite: { c: 'commonLimpet',
      ask: "A limpet goes out for its supper, and walks home to the same ring in the same rock. What's that worth? No, I'm asking.",
      thanks: "I saw it from well outside Cold Harbor. A limpet, on a cloud. I said, that's them. And I put the kettle on." },
  },
  hobb: [
    "Hold that. Not there. There. ... You've got warm hands. Lead likes that.",
    "It's a hair too wide. Nobody would see it from the hill. I'd see it.",
    'This bit was a bottle. This was a bottle. This was somebody\'s bathroom.',
    "You don't cut glass. You scratch it, to show it where, and then you leave it to think.",
    "Smell that. Good putty, that.",
    "Don't fill a gap. Make a piece that wanted to be there.",
    "I've drawn it back to front. It has to go out through the glass and land the right way round.",
    "That'll hold. I've hung off it.",
    "Get the legs right, and people will believe the rest.",
    "It doesn't look like much on the bench. It wasn't made to be looked at on a bench.",
    'You carry it. I\'ll say "mind the step" as far as the corner. After that, mind the step.',
    "You can see that window from my mark, if you lean. I lean. Get it in straight.",
  ],
  night: [
    '{A} is going over the post office. It slows down for the chimney.',
    '{A} comes in at Dr. Quill\'s window, goes along all the books, and leaves by the door.',
    '{A} is out over the harbor. Bram has moved his boat across, to give it room.',
    "{A} goes across your own kitchen wall, over the kettle. You stand back for it.",
    '{A} is coming down the lane. Somebody small is running along underneath, keeping up.',
    '{A} slides down the wall of the café, over four plates and a teapot. Ines tells it to mind the butter.',
    "{A} crosses Mr. Sepple's blind. Behind it somebody holds up a pair of arms, and then another pair, and then another.",
    '{A} is over the water, as big as a field. A gull was going that way, and thinks better of it.',
    '{A} goes in at one end of the street and out at the other. All the way along, curtains move.',
    "{A} goes over June's lamps. Each of them burns low as it passes, like somebody taking off a hat.",
    '{A} is on the wall of the workshop. Hobb has come out as far as the step, to see if it\'s level.',
    '{A} stops on top of the hill for as long as it takes to trim a lamp. Then it goes on.',
    '{A} passes over the bench. There are two people on it. They both lift their feet.',
    '{A} bends in the middle, going over the harbor wall, and comes out straight on the other side.',
    "{A} comes up the hill to where you are, and goes over you. It doesn't weigh anything.",
    '{A} goes across a ceiling, two doors down. You can hear somebody telling it good night.',
    "{A} crosses the tide board. For as long as that takes, it's the forecast.",
    '{A} is out past the wall, over the old street. It goes slower there.',
    "{A} gets to the edge of the roofs, where there's nothing to land on, and goes off up the sky.",
    '{A} comes round for the third time. Nobody has gone in yet.',
    '{A} goes along the jetty. Under the boards, a row of small fish turns round to look.',
    '{A} lies down along the side of the ferry. By morning, Bram will have had it painted there on purpose.',
    "{A} goes in at the Smalls' window. The whispering stops. Then it starts again, much louder.",
    '{A} looks in on Pell. Her light goes on. You hear a pencil. Her light goes off.',
  ],
  marks: {
    1: { who: 'hobb', t: "That's one in. Twenty-three out. It looks like a tooth." },
    4: { who: 'bram', t: "One of them came straight at me, over the harbor, the size of a barn. I gave way. You do, to a barn." },
    8: { who: 'sepple', t: "Eight! I'm told that they're all different colors. I'd have known. People's voices go up." },
    12: { who: 'pell', t: "Half. Exactly half. One more, and people will tell you that it's nearly done. People don't count." },
    16: { who: 'quill', t: 'I went out to check the outlines. Sixteen, all correct. It took two hours. People kept talking to me.' },
    20: { who: 'june', t: "I leave the lamps on that side until last now. They asked me. They like to watch." },
    24: { who: 'marguerite', t: "I pass six lights to get here. Five of them tell you to keep off." },
  },
};

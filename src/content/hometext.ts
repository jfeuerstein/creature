// Words for the front room: what each piece is like to own, who gave it, and what people say when they find it moved. The pieces: home.ts. Tone: docs/WRITING.md
// Every name is one thing, not several, and never starts with a person, so that "the " + the name in small letters can go anywhere in a sentence.
// Pieces from the old street say whose they were, a little, and never anything that a doorway has not told yet.

/** [name, note]. Name at most 24 characters, note at most 110 */
export const PIECE_TEXT: Record<string, [string, string]> = {
  // ---- walls
  wallPlaster: ['Plain plaster', 'It was here when you came. So was the thumbprint by the door.'],
  wallSky: ['Sky blue wash', "It's the blue of one particular Tuesday in May. Marguerite charged you extra for the Tuesday."],
  wallRose: ['Rose stripe paper', 'Four rolls in a tin, never hung. The label says ROSE, in a very fine hand, and then, "I am told."'],
  wallMint: ['Mint stripe paper', 'Everybody who comes in says "mint," and then looks at you, in case you have some.'],
  wallBuoys: ['Buoy paper', 'Bram did the spots himself. They mark a safe channel from the door to the chair.'],
  wallSwell: ['Rolling sea paper', 'It goes up and down, all the way round the room. After a big supper, look at the stove.'],
  wallFern: ['Fern paper', "Dr. Quill has checked every frond. One is wrong. She's waiting to see if you will say so."],
  wallTiles: ['Blue and white tile', 'It wipes down. Ines has told you that it wipes down. She has been round to see if you have.'],
  wallMustard: ['Mustard spot paper', "The sun comes in at about four, and can't find where the window stops."],
  wallNight: ['Night sky paper', 'Every star is where it was at ten past nine, on a night that Wick liked. The date is on the back.'],
  wallPlum: ['Plum stripe paper', 'It makes people lower their voices. Bram managed it for a minute and a half.'],
  wallBrick: ['Red brick', "People pat it, going by. Nobody ever patted the plaster."],

  // ---- boards
  panelTeal: ['Teal paneling', 'Somebody had some boat paint over. In wet weather it beads, and looks as if it might set off.'],
  panelRust: ['Rust paneling', 'You chose it because it hides boot marks. That was going to be the whole of the reason.'],
  panelCream: ['Cream paneling', 'It shows everything. You have begun taking your boots off at the door, and so has Wick.'],
  panelMust: ['Yellow paneling', 'Marguerite called it butter, and Ines called it mustard. You have it down as lunch.'],
  panelPlum: ['Plum paneling', "You've caught yourself wanting a decanter. You wouldn't know what to put in it."],
  panelSage: ['Sage paneling', "You did the last board on a wet day, and it dried a different green. It's your favorite board."],
  panelSlate: ['Slate paneling', 'In the evening the dark comes up as far as your knees, and stops there, like a sensible tide.'],
  panelOak: ['Oak paneling', "There's a knot shaped like a limpet. Hobb put that board behind the chair, and said nothing."],

  // ---- rugs
  rugRound: ['Round rug', 'The last keeper left it. It is worn on the side toward the window.'],
  rugWave: ['Wave rug', "There's a wrinkle in it. You can chase it from one side to the other, and never out."],
  rugFish: ['Fish rug', "Both its eyes are on the one side. Wherever you sit, that turns out to be the side you're on."],
  rugStar: ['Star rug', 'It lay by the nursery stove. Seventeen points: one for everybody, and some over for visitors.'],
  rugRope: ['Rope rug', 'Sixty feet of good rope, lying down. It must make a change from pulling.'],
  rugCheck: ['Checked rug', 'You keep to the edge of it, crossing the room, so as not to tread on supper.'],
  rugSail: ['Sail rug', "Bram's, from before he settled on oars. When the wind gets up outside, one corner still tries."],
  rugMoon: ['Moon rug', "You meant to keep your boots off it. So far there are four footprints. It's catching on."],
  rugMeadow: ['Meadow rug', "There's a snail crossing it, made of wool. Fen asks you how it's getting on."],

  // ---- chairs
  armchair: ['Armchair', "It came with the house. It was somebody else's shape, and lately it's been yours."],
  chairBoat: ['Boat chair', 'Half a boat, standing up. According to Bram, it is the half that never went in.'],
  chairClam: ['Clam chair', "Dr. Quill's. Of all the chairs she ever sat in, it was the only one that let go of her."],
  chairRock: ['Rocking chair', "It goes on for a while after you've got up. You have started saying good night to it."],
  chairBarrel: ['Barrel chair', 'It still has its tap. Everybody who sits in it tries the tap. Nobody says what they were hoping for.'],
  chairWing: ['Wing chair', 'Wick waited in it for his bread. One of the wings has gone soft. He says that he was never once asleep.'],
  chairDeck: ['Deck chair', 'You have put it up seven times. On three of them, it was a chair.'],
  chairCrab: ['Crab chair', "It has its arms out before you've shut the door. You have never been so plainly expected."],
  chairBooks: ['Chair of books', 'Now and then somebody asks to borrow one. You get up, and decide which corner you can do without.'],

  // ---- lamps
  lampTable: ['Table lamp', "It gives enough light to read by, so long as it's a good book."],
  lampLight: ['Lighthouse lamp', 'In clear weather it can be seen for eleven feet. Wick has put it on the chart.'],
  lampJelly: ['Jellyfish lamp', 'June said good evening to it, and waited rather a long time for an answer.'],
  lampAngler: ['Anglerfish lamp', 'Everybody on the old street was given this once, and passed it on. It has got as far as you.'],
  lampBottle: ['Barrel of candles', 'The wax has run, and stopped, and run again. You could count up your long evenings by it.'],
  lampFloat: ['Glass float lamp', 'It stood in the boathouse, to show Bram where the water was, so that he could stand elsewhere.'],
  lampShell: ['Shell lamp', 'You hold it to your ear. It sounds like a lamp.'],
  lampShip: ["Ship's lamp", 'It stood in the shed that people borrowed. Nobody was asked what for. They were asked to trim it.'],

  // ---- the corner
  plantPot: ['Potted plant', "Nobody has been able to tell you what it is. It's had three new leaves on the strength of it."],
  cornClock: ['Tall clock', 'From the café. Ines kept it ten minutes slow, and nobody ever told her that they knew.'],
  cornGlobe: ['Globe', 'June says that the people round the back are upside down, and being very good about it.'],
  cornWheel: ["Ship's wheel", "You give it a bit to the left, going past. So far, the house hasn't remarked on it."],
  cornHorse: ['Rocking seahorse', 'It takes three, if one of them is mostly holding on. It was tested for a week before you got it.'],
  cornFigure: ['Figurehead', 'It stood outside the boathouse. Wick always raised his hat to it. He thinks that it was shy.'],
  cornCello: ['Cello', "Mr. Sepple's. He could hold it, bow it, turn the page and wave, and still have four arms over."],
  cornFern: ['Fern in a boot', 'It likes damp, and a corner, and not to be asked how it is. Otto comes in to stand next to it.'],
  cornGram: ['Gramophone', "There's one record. Ines doesn't see why you'd want another, when that one's got a back."],

  // ---- curtains
  curtRed: ['Red curtain', "When it's drawn, you feel that something is about to start. It's generally the kettle."],
  curtNet: ['Net curtain', 'It keeps nothing out. It did catch a moth once, and you threw it back for being undersized.'],
  curtGing: ['Gingham curtain', 'You keep looking behind it, in case somebody has put a pie on the sill to cool.'],
  curtWeed: ['Kelp curtain', "It goes limp when there's rain coming. It has been right more often than the barometer."],
  curtStar: ['Star curtain', 'You draw it last thing. Then there are more of them on this side.'],
  curtLace: ['Lace curtain', '"So that one may look out," says Mr. Sepple, "without its being anybody\'s business."'],

  // ---- from the beam
  hangFish: ['Fish mobile', 'When the door opens they all swim round to see who it is. Then they go back to it.'],
  hangGlass: ['Sea glass chime', 'One piece from every round that Pell has done this year. She walks in step with it.'],
  hangHerb: ['Bunch of herbs', 'You walk into it most mornings, and then you smell of soup until dinner.'],
  hangWhale: ['Hanging whale', "It's life size, Tuck says, for one that is a long way off."],
  hangLantern: ['Bunch of lanterns', "Three peaches would give about as much light. You've got used to finding things by it."],
  hangPans: ['Rack of pans', "Ines's second-best ones. She came to see them. She looked for a lid, and didn't say which."],
  hangGulls: ['Gull mobile', "It hung over the desks in the schoolroom. On a windy day, nobody ever got to the end of a sum."],

  // ---- the window sill
  sillShip: ['Ship in a bottle', "Bram's. He has always held that this is how a boat ought to be kept."],
  sillCactus: ['Cactus', 'It wants a spoonful of water twice a year. Bram comes in specially, to admire it.'],
  sillGull: ['China gull', 'It has its eyes shut, and is very pleased about something. The real ones come to the window, to ask.'],
  sillRadio: ['Wireless', 'It stood in the post room, for the queue. It gets one station now. It goes in, and then it goes out.'],
  sillClock: ['Alarm clock', 'There\'s a sock in it somewhere, so it goes "fup." You wake up anyway, to hear if it did.'],
  sillShells: ['Jar of shells', 'All empty. You checked. Then Pell came by and checked, and was a long time over the third.'],
  sillHour: ['Hourglass', "Dr. Quill kept it for visitors. It runs four minutes. She'd turn it over again when they weren't looking."],
  sillGlass: ['Spyglass', "Wick has marked a place on the sill for it. From there you can see whether his lamp's lit. It is."],
};

/** what they say when they hand it over. At most 130 */
export const GIFT_LINE: Record<string, string> = {
  wallBuoys: "I was going to sell you this. Then I thought, no. If I give it to them, they'll have to look at it and think of me.",
  wallFern: "Polypodium, and accurate. Footnote: it was for my own wall. But I've seen it, and there's only me. It ought to be looked at.",
  wallTiles: "It wipes down. That's all I'm saying. I've seen how you do an egg.",
  wallNight: 'It is only the one night, keeper. I went through all of them, and that was the one I would have again.',
  wallBrick: "It's not holding anything up. I've told it that. If you hear a sort of grunt, it's still trying.",
  panelOak: "Started it as a door. It kept coming out as a wall. You don't argue with oak.",
  rugFish: "Actual size! He fought me for an hour, and then he had a look round your place, and said he'd stop.",
  rugCheck: "That's a patch, there. It was gravy. I'm only telling you so you'll know that it's a proper one.",
  rugMeadow: "It's for when it's raining, and you want to be outside. We've been outside on it all morning. It works.",
  chairBoat: "Driest boat I ever had. It took a saw. Sit, sit. She's never once rocked.",
  chairBooks: "I've read them all, and one of them twice. They may as well hold somebody up. Don't lean to the left. That's poetry.",
  lampLight: "It is to scale, keeper. I put the stairs in. You can't see them. But I would have known.",
  cornGlobe: "I put my finger on us, and it covered everybody. So I've been keeping it off. You can have a go.",
  cornHorse: "He goes as far as the window, if there's enough of you. We're not giving him away. We're giving him a house.",
  cornGram: "I could hear how quiet it was at yours, right from my stove. Wind it till it pulls, love, and then leave it be.",
  curtLace: "One may see out, and nobody may see in. It took a month. I'm told it's white. I had been so hoping that it was.",
  hangGlass: "It'll clink when I'm on your step. That gives you four seconds to look as if you weren't waiting.",
  hangWhale: "We made him from memory. We've never seen one. So it didn't take long.",
  sillGull: "One gull, china. No address on it. It's been on the counter since March, smiling at me. You're good with gulls.",
  sillClock: "It was loud. I had a word. There's a sock in there now.",
  sillGlass: 'My second-best glass. Do not look at the neighbors with it, keeper. ... You may look at me. I shall be the one waving.',
};

/** standing in the front room, looking at something that has changed. {x} is "the fish rug". Any one of the Smalls may be saying theirs, so none of those has a name in it */
export const REMARKS: Record<string, string[]> = {
  pell: [
    'What would it cost to post {x}? I know you\'re not. I can\'t help it. I\'m doing the string in my head.',
    "I saw {x} through the letterbox. I wasn't looking. I was the right height.",
    "You've moved things. I used to know this room with my eyes shut. I've just said good morning to a bucket.",
    "I like {x}. I'm not saying that I'd want to carry it up a hill.",
    "There's space in here. You could turn right round, if you were somebody who did that. I only mention it.",
    "That'll have to go on your card. \"Tide House. Blue door. Has {x}.\"",
  ],
  wick: [
    'There is something different in here, keeper. No. Let me find it.',
    'Is that {x}? I took it for Bram. I have been quite civil to it.',
    'The last keeper changed nothing in four years. I put it down to contentment. I believe now that it was the soup.',
    'I had got used to it as it was. I expect that by Thursday I shall have got used to {x}.',
    'You will want to learn where everything stands, in the dark. I say so as somebody who has met a good many chairs.',
    'I entered {x} in the small log. It was a quiet day, and I was glad to have it.',
  ],
  ines: [
    "I like {x}. It makes you look fed.",
    "I'd have had {x} a foot to the left. Never mind. You'll come down one morning, and it will be.",
    "You've been shifting furniture on an empty stomach. I can tell by the way it's stood.",
    "It's lovely. It's all lovely. Now, where in here does a person put down a plate?",
    "Who gave you a hand with {x}? Nobody? You've only to bang on something, love. We're all in.",
    "I had one just the same. I had it for years. ... No, yours is nicer. Mine had me sat in front of it.",
  ],
  sepple: [
    'Do look at my face, and then tell me what I think of {x}. I should so like to know.',
    'What color is {x}? ... Both of them? At once? And they get on?',
    'I should take it in a little, at the sides. Forgive me. I say that of everything. I said it of the harbor.',
    'One feels that {x} was made for somebody who stands up straighter. Give it a week. So will you.',
    "I'm told that I came in matching the last one. You must allow me a moment.",
    "I shan't touch it. I shall only say that there's a thread. There. Now there isn't.",
  ],
  bram: [
    "I could've got you {x} for half. It'd have been half of it.",
    "Is it dry? That's all I ask of a room. ... It's dry. No further questions.",
    "I had one the very same as {x}. Bigger. The man who bought it wept.",
    "What'll you take for {x}? Don't sell it! I only like to ask. It's how I say hello.",
    "I'm not saying a word about it. I'm going to stand here, not saying a word about it, till you ask me.",
    "I know a fellow who'd give you nine for {x}. It's me. I've got four.",
  ],
  otto: [
    'Something wrong with the old one? ... No. Good. Shouldn\'t like it to think so.',
    "I'd have put nothing there. But I like nothing. It's not for everybody.",
    'Let {x} be, for a week. Don\'t stare. Things settle.',
    "I'll not touch it. My hands are all wall.",
    "Floor doesn't mind. I asked it, coming in.",
    'That was a good gap. ... No, no. That\'s a good thing to have in it.',
  ],
  june: [
    "There was a bit of nothing just there. I was fond of it. Where's it gone?",
    "I nearly didn't know which house this was. Then I saw you in it.",
    'The light has to go round {x} now. It used to go straight across, and out.',
    "I'll give the lamp outside a drop extra, so that {x} has somebody to look at.",
    'What does {x} do, when you go out? I\'d want to know, if it was mine.',
    "Everything's got a shadow except the shadows. I was going to say something about your room. It was near that.",
  ],
  hobb: [
    "Is it level? Don't tell me. It's nearly level. I can live with that. I can't, but I can go home.",
    "I had a look round the back of {x}. That's where they tell you the truth.",
    "You shifted {x} by yourself. I heard you. Fourteen bumps, and a word. Fetch me, next time.",
    "I'd not have done it like that. I'd not have thought of it, either. That's two different things.",
    "It was four steps across, this room. It still is. It's just more of a walk.",
    "I've brought three screws. I don't know what they're for yet. Don't hurry me.",
  ],
  quill: [
    'I must not go any nearer to {x}. It would come home with me, and we should both have to pretend.',
    "You've made a mistake. It is just there, by the window. ... No. That's the harbor. As you were.",
    'I have identified {x}. Footnote: you told me what it was.',
    'I move something at home now and then, so that a caller would have something to say. Yours is very well moved.',
    "There's a crab that puts things on until nobody can see it. I make no comparison. Footnote: I make one.",
    "It is correct. I can't put it any higher than that, and I seldom go so high.",
  ],
  smalls: [
    "It's different. We've been all the way round. One of us went round the other way, to check.",
    "Can {x} be ours for a minute? We don't want to take it. We just want it to be.",
    "Does it do anything? ... It's all right if it doesn't. We don't, mostly.",
    "Where's the other one gone? We'd told it things.",
    "We're not allowed to touch {x}. Nobody's said so. You can tell from looking.",
    "If you ever get tired of {x}, we've got just the place for it. We've got the place. It's got nothing in it.",
  ],
};

/** already in your front room when you come home. At most 120 */
export const VISIT: Record<string, string[]> = {
  pell: [
    "One postmistress, this way up, not to be bent. I've delivered myself. You sign there.",
    "Nobody was in. I can't leave a parcel with nobody. So I've stopped here with it, till there was somebody.",
    "I'm not resting. I'm timing how long you take to come to the door. It's bad. It's forty minutes.",
    "I let myself in, to put your letters straight. There was one letter. It's extremely straight.",
    "I've been here four minutes. You needn't mention it to the hill.",
  ],
  wick: [
    "Is that you, keeper? ... Good. I have said all this once already, to your coat.",
    'I came in to see to your clock. You have no trouble with your clock. I have been listening to it.',
    'I was passing, and I found that I was early for something. It seems to have been this.',
    'I came to ask you what day it is. I know what day it is. But one has to come in with something.',
    'One sees the light quite well from here. I had only ever had it from the other end.',
  ],
  ines: [
    "There you are. I let myself in. There was nothing on your stove. I could feel it from the road.",
    "Don't you look in that pan. It's not ready. It's not yours, either. I brought it with me.",
    "I've counted your spoons, and you've got one of mine. No, you keep it. I like to know where they all are.",
    "I've shut for ten minutes. I've never shut for ten minutes. Say something, love, before I go back and open.",
    "I only sat down to see if it was a good chair to eat in. It is. That was your supper. I'll do you another.",
  ],
  sepple: [
    "Quite well, thank you! It's your house. I do beg your pardon. How are you?",
    "I was sewing a button on your other coat. It hadn't come off. One could see that it was thinking about it.",
    "A customer asked how I was, and waited for the answer. I left by the back. May I stand here?",
    "I'm told that people go pink in here. I thought that I'd come and see. ... Have I?",
    "Your glass has nothing over it. We've been in here for some time, back to back, and both very civil.",
  ],
  bram: [
    "I'm testing your chair. It's a long test. A good part of it's done with the eyes shut.",
    "I've been guarding the place. Nobody came. That's how you can tell it's working.",
    "A fellow asked me whose house this was, and it just came out. If he's still there, you're my lodger.",
    "Has it stopped raining? It hadn't started? Well, you'll be glad that somebody was ready for it.",
    "Your window was dark. I only came in to see to that. Then I thought, somebody ought to be sat by it.",
  ],
  otto: [
    'Door was open. So I shut it. Then I was on this side.',
    "Didn't sit down. Didn't like to ask the chair.",
    "There's sand on your floor. That's me. I'd sweep it, but it's only just got here.",
    "Came to see what you can see from in here. It's my wall. You never said.",
    'Had a listen to your chimney. Nice voice. It\'s glad of the company, evenings.',
  ],
  june: [
    'I meant to knock. It goes knock, and then the rest of it.',
    "I've been being indoors. It's mostly sides. When does it turn?",
    "You weren't here, so I kept your place for you. I don't think I did it right. I kept coming up off the chair.",
    "There was a moth, and I came in to see how it ended. He's gone. I think that this was the end.",
    "Your lamp was on, and nobody was using it. I've been using it. I left you most of it.",
  ],
  hobb: [
    "Your door's stopped sticking. I came to find out why. It's been bothering me.",
    "Twenty-two steps. I was only ever going to do the twenty-two. Then there was a chair at twenty-six.",
    "Anybody could walk in here. I did. I'd have a word with whoever fitted that lock. It was me.",
    "I'm seeing to this floorboard. It needs sitting on. It might take till supper.",
    "Nobody sent for me. I'd run out of list.",
  ],
  quill: [
    "This is not a call. I brushed past your doormat, and we came in together.",
    "I knocked, and there was no answer. I have come in to tell you that there was no answer.",
    "I have been here for half an hour, and I've corrected nothing. I should like that noted. It has been agony.",
    "Is this your teaspoon? I've come to bring it back. You needn't be in any hurry to take it.",
    'At home I am always in. It occurred to me that one could be in somewhere else. Footnote: it is very nice.',
  ],
  smalls: [
    "Halt. Is this your house? ... That's right. It is. You can come in.",
    "We came to see if you were in, and you weren't, so we've been in for you.",
    "We're hiding. You weren't looking for us, so it's gone very well.",
    "We've been being you. We sat in the chair and we looked at the sea and we said, \"Hm.\" One of us was very good.",
    "There's a crab in your bed. It isn't ours. It was ours up to when it got in.",
  ],
};

/** four or more pieces of one kind are out at once, and the room gets a name. line and say: at most 130 */
export const AIR_TEXT: Record<'harbor' | 'kitchen' | 'deep' | 'garden' | 'night' | 'old', { name: string; line: string; who: string; say: string }> = {
  harbor: { name: 'The Dry Dock', line: "There's enough harbor in here now that you could charge dues. You have started looking for the tide on the baseboard.",
    who: 'bram', say: "Now, this is how they should have done it out there. All the rope, all the boats, and not a drop in it." },
  kitchen: { name: 'Nearly Ready', line: "Nothing is cooking. People come in, breathe through their noses, and ask how long it's going to be.",
    who: 'ines', say: "There's not a thing I can teach this room. I could sit down in here. I don't sit down. You never heard me say that." },
  deep: { name: 'High Water, Indoors', line: 'It has gone a bit green in here, and everything leans the same way. You breathe out, to see if there are bubbles.',
    who: 'june', say: "Oh. You've got it to come in, and stay. I've asked it and asked it." },
  garden: { name: 'Neither In nor Out', line: 'People come in, and keep their hats on. This morning somebody put up an umbrella, to be on the safe side.',
    who: 'smalls', say: "We couldn't tell if we were coming in or going out. So we've wiped our feet both ways." },
  night: { name: 'The Small Hours', line: "It's about two in the morning in here, whatever they say outside. You find that you're putting cups down quietly.",
    who: 'wick', say: 'I have sat up with a good many nights, keeper. I never had one with a chair in it.' },
  old: { name: 'Number Twenty-Five', line: "It looks like a room that people have been coming into for years. You nearly tell yourself to wipe your feet.",
    who: 'pell', say: "I hung my cap up on the left, just now, without looking. The hook was on the left, in the other place. ... Leave it. It's a cap." },
};

/** right after changing something. At most 90 */
export const SHOW_LINES: string[] = [
  'You step back to look at it. You step back a bit more. That is the stove.',
  'You go out, and come in again, to take it by surprise.',
  'A little to the left. No. It was right the first time.',
  'It will be a week before you stop turning round to see who that is.',
  'It looks as if it has always been there, and is wondering about you.',
  'The other one goes up to the attic. You tell it that it is not for long.',
  "You sit and look at it until the tea's cold. It was worth the tea.",
  'You move it an inch. You move it back. It looks a great deal better.',
];

/** hanging one of your own photographs. At most 90 */
export const FRAME_LINES: string[] = [
  "It's a little crooked. So was the day.",
  'You remember what was just outside the edge of it.',
  'One nail, and one thumb. The thumb will get over it.',
  'It looks smaller than it was. They do.',
  'You were there. It says so on the wall.',
  "Somebody's going to ask who took it. You practice not minding.",
];

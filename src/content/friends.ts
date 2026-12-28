// Known by name: one animal of a kind you know well, which turns out to be the same one every time. Five chapters each, weeks apart. Tone: docs/WRITING.md
// {n} is the name the player gave it. Always "it", never he or she. Every chapter can be told with the animal in front of you, in any season it is found in.
// Two of them die, in the fifth chapter: flatTopshell and sandGoby. What you are looking at by then is somebody else, wearing the same mark, and the words say so.
// Some know each other, by their marks: acornBarnacle and dogWhelk, commonCockle and commonStarfish, glassPrawn and rockGoby, shoreCrab and velvetSwimmingCrab.

/** a small thing on its back or shell, always there, so that you know it */
export type Mark = 'barnacle' | 'limpet' | 'weed' | 'thread' | 'button' | 'glass' | 'dab' | 'shell' | 'feather' | 'coral';
/** seen: how you know. names: three to choose from. parts: what has happened since. notes: the line the log keeps for each */
export interface Friend { id: string; mark: Mark; seen: string; names: [string, string, string]; parts: [string, string, string, string, string]; notes: [string, string, string, string, string] }

export const FRIENDS: Friend[] = [
  // ---- 1 wall foot
  {
    id: 'seaSlater', mark: 'glass',
    seen: 'Something winks green on the wall. It is a chip of sea glass, on the back of a sea slater, and it has winked at you before.',
    names: ['Night Shift', 'Fourteen', 'Olive'],
    parts: [
      'When the lantern comes round, the others run. {n} stops, and looks at you, and waits for you to get on with whatever it is that you do.',
      'Wick has logged a green light on the harbor wall, four nights running. You tell him that it is {n}. He says that it ought to be showing a red one as well.',
      'Somebody put up a notice on the harbor wall. {n} has eaten the paste off the back, and the notice has come down. It said NO CLIMBING.',
      '{n} has a pouch underneath, and there is something in it. It takes the corners more slowly, and it has given up the bit along the edge.',
      'There are nineteen small ones out on the wall, going in all directions. Bram says that he taught them to walk. {n} is standing in a crack, and would like to know who taught them to run.',
    ],
    notes: ['{n} does not run. The others have stopped asking why.', '{n}: one green light, going north.', '{n} cannot read. It can climb.', 'Held the lantern lower for {n}.', 'Nineteen. {n} has fourteen feet, and is off all of them.'],
  },
  {
    id: 'roughPeriwinkle', mark: 'feather',
    seen: 'There is a gull\'s feather stuck to that periwinkle. It is four times as long as the periwinkle. There cannot be two like that.',
    names: ['Weathercock', 'Admiral', 'Small Plume'],
    parts: [
      'When the wind goes round, the feather swings round, and {n} goes round underneath it. Nobody seems to have asked it.',
      'Wick has begun to ask you which way {n} is facing. West, you tell him. He looks up at the sky, and then he writes it down.',
      'There was a gale, and afterward you went along the wall and looked into all the cracks. {n} was in, with the door shut. The feather had been out in it all night by itself.',
      'A gull came down on the wall, and took hold of the feather. {n} took hold of the wall. The gull pulled for some time, and then it seemed to remember that it had others.',
      'There are nine finished snails in the crack beside {n}, and each of them is as big as a grain of sand. One has got hold of a wisp of down, from somewhere. It is facing west.',
    ],
    notes: ['{n} faces into the wind. It is that or lie down.', 'Wind west, by {n}.', 'The feather wants combing. {n} does not.', '{n} one, gull nothing.', 'Wind west, by {n} and family.'],
  },
  {
    id: 'sandHopper', mark: 'thread',
    seen: 'One of the sand hoppers has a loop of red wool on. You saw that last week, going up, and coming down, and going up.',
    names: ['Popcorn', 'High Hopes', 'Jack'],
    parts: [
      '{n} goes up as high as the top of your boot, and has no idea where it will come down. It is always somewhere. It goes up again.',
      '{n} finds the sea by the moon. You had brought a lantern, so there were two moons, and it set off for yours. You put it out, and waited, and it turned round.',
      'There was a plug of sand in the top of a burrow, and a bit of red wool shut in it, like a coat in a door. {n} was at home.',
      'You were in bed before your pocket moved. You put your boots on, and took {n} all the way back down in your nightshirt, with the lantern off.',
      'The other night there was no moon. {n} sat up on the dry sand, and did not know which way the sea was. You went and stood at the edge of the water with the lantern lit, and it came.',
    ],
    notes: ['{n} went up. {n} came down. Elsewhere.', 'One moon is enough for {n}.', 'Did not like to knock. {n} had its coat shut in the door.', 'Look in pockets for {n}, before stairs.', 'Stood in for the moon. {n} did not remark on it.'],
  },
  {
    id: 'acornBarnacle', mark: 'dab',
    seen: 'That barnacle has a dab of yellow boat paint on its roof. It is exactly where it was last time. It is glued there.',
    names: ['Fixture', 'Old Reliable', 'Upstairs'],
    parts: [
      'You tell {n} that you will see it tomorrow. There is nobody else on the whole shore that you can say that to, and be sure.',
      'There is a dog whelk on the wall, a foot away, with a limpet on its back, and it eats barnacles. {n} has opened its roof, and is waving its supper in, and has not said anything.',
      'The whelk with the limpet is four inches from {n}, and you stand there for some time with your hand out. It has to eat as well. You put the hand in your pocket.',
      'The whelk has gone by, and the barnacle on the left of {n} is only walls now, with the sky in it. {n} puts out its feet, and waves, the same as yesterday. You find that you have waved back.',
      'Somebody as big as a pinhead came in on the tide, and walked all over the wall, looking at it. Then it glued itself down next to {n}, for good. You say that you will see them both tomorrow.',
    ],
    notes: ['Called on {n}. It was in.', 'Twelve inches. Did not mention it to {n}.', 'Went back twice in the night, to look at {n}.', '{n} is still up. Took off your hat to next door.', '{n} has somebody on the left again.'],
  },

  // ---- 2 ribbed sand
  {
    id: 'razorClam', mark: 'weed',
    seen: 'Up comes a razor clam with a tuft of green weed on top, like parsley. You have dug up that parsley before.',
    names: ['Parsley', 'The Elevator', 'Slim'],
    parts: [
      '{n} came up, and there you were, and it went down again. It was as if one of you had opened the wrong door.',
      'You came down in your socks. {n} let you get to within three steps. Then the left sock squelched, and there was only a hole in the sand, and some parsley going into it.',
      'Otto can feel {n} through the ground. He says that it comes up, and has a look, and goes down again, all night. He says that he has known people like that.',
      'A man came along the beach with a bucket and a box of salt. You walked up and down beside {n} in your heaviest boots, stamping, until he had gone home.',
      'You had your boots on, and your mind on something else, and you had forgotten to be quiet. {n} was standing by the way like a gatepost, with its weed quite dry. It let you go by.',
    ],
    notes: ['Met {n}, twice, for about a second.', '{n} has nothing against the right sock.', '{n} only wants to know. So do most people.', '{n} went down as far as it goes. Good.', '{n} knows the boots. It must be the boots.'],
  },
  {
    id: 'commonCockle', mark: 'barnacle',
    seen: 'You know that barnacle. It sits on one side of the cockle, like a flower in a buttonhole, and you have dug it up three times.',
    names: ['Buttonhole', 'Clementine', 'Quite Shut'],
    parts: [
      'You say hello to {n}, and it shuts. You wait, and it goes on being shut. You have been to parties like this.',
      '{n} has moved. It was here, and now it is there, an inch and a half to the left. You look round for somebody to tell.',
      'There is a new pale line round the edge of {n}, as wide as a thread. It has grown. You say that it is very becoming, and the barnacle takes it personally.',
      'A starfish came over the sand, the one with the little snail shell on its back, and put one arm on {n}. And {n} jumped. It went up like a cork, and came down on the other side of your boot.',
      'You had told everybody about the jump, and they all came down to see, and {n} was shut. They were very kind about it. When they had gone it opened, by about a hair, and squirted you in the eye.',
    ],
    notes: ['{n} was in. It did not say so.', 'An inch and a half! In a week! {n}!', 'Bigger by one thread, {n}. Told Hobb. Hobb nodded.', '{n} jumped. You know what you saw.', 'Left eye, {n}. Fair enough.'],
  },
  {
    id: 'brownShrimp', mark: 'button',
    seen: 'There is a coat button on the sand. It has eyes, and a brown shrimp underneath. You have met a button like that before.',
    names: ['Nearly Sand', 'Duffel', 'Toggle'],
    parts: [
      '{n} has gone exactly the color of the sand, down to the speckles. Then there is the button. {n} seems to feel that it is all going very well.',
      'The sand was paler today, and so was {n}. The button was not. You walked past, and said out loud that it was a pity there was nobody about.',
      'There is an empty shrimp on the sand, as clear as a candy wrapper. {n} had stepped out of it, new and soft, and got away under the sand. Then it came back for the button.',
      'A gull came along the run and ate everything that moved, and one or two things that had only thought about it. It looked at {n}. It saw a button, and walked round it.',
      'Mr. Sepple dropped thirty buttons off the harbor wall, and you went along the sand and found them all. Then one of them got down off your mitten, and it was {n}. You told him twenty-nine.',
    ],
    notes: ['{n} was hard to see. You said so twice.', 'Nobody about. {n} was very good.', '{n} travels light, and with one button.', 'A close thing for {n}. It never blinked. It has no lids.', 'Twenty-nine, and {n}. Gave Mr. Sepple one of yours.'],
  },
  {
    id: 'sandGoby', mark: 'thread',
    seen: 'Out from under the shell comes a sand goby with a loop of red wool round it, like a scarf. It had that on last time.',
    names: ['Housekeeper', 'Monsieur', 'Tidy'],
    parts: [
      '{n} has a cockle shell for a roof. It has heaped sand all over it, so that nobody would ever know that there was a house there. Then it has gone and stood in front.',
      'Somebody came to see the house. She went in, and turned round once, and came out, and went to look at the one next door. {n} has moved one grain of sand from the left side to the right.',
      'She came back, and the ceiling is covered in eggs. {n} fans them all day and all night, and has got so thin that the wool goes round it twice.',
      'They hatched, and went off on the tide all together, each no longer than an eyelash. {n} swept the floor. It is still out in front, in case one of them has left something behind.',
      '{n} had its one year, which is all that they get, and was busy for the whole of it. The roof is still up. Out from under it comes a goby as long as a match, in the red wool, which goes round three times.',
    ],
    notes: ['You are not to have noticed the house, {n}.', 'There is nothing wrong with the house, {n}.', 'Took {n} its dinner. It ate with its back to you.', '{n} has left the door as it was.', '{n}\'s house is being looked after. It suits them.'],
  },
  {
    id: 'youngFlounder', mark: 'dab',
    seen: 'The sand blinks. It has a dab of yellow boat paint on it, and so did the bit of sand that blinked at you last week.',
    names: ['Doormat', 'Flat Rate', 'Postcard'],
    parts: [
      'You tell Dr. Quill that you have met a flounder with a dab on its back, and she says that a dab is another fish altogether. She looks at you for some time. {n} did not laugh, either.',
      'The dab is the same size that it always was. It is the fish that has got bigger round it. {n} used to be as long as your thumb, and now it is as long as your hand.',
      'You followed {n} right along to where the river comes out over the sand. It had its nose in the fresh water, and it was very still, like somebody reading a notice about trains.',
      '{n} was gone for nineteen days. It has come back brown, and bigger, with some grass on it. It smells of cows.',
      '{n} lives up the river now, past the second bridge. It comes down on the big tides, and lies just where you are going to put your boot, and you very nearly put it there. Then it goes home.',
    ],
    notes: ['{n}: one fish. It has been checked.', 'You must stop calling {n} "little."', 'It goes a long way up, that river, {n}. You asked.', 'Did not ask {n} about the grass.', '{n} came all that way to be nearly stood on.'],
  },

  // ---- 3 upper pools
  {
    id: 'glassPrawn', mark: 'glass',
    seen: 'You can see straight through the prawn, and not through the chip of sea glass on its back. It must be the same one.',
    names: ['The Barber', 'Second Opinion', 'Windowpane'],
    parts: [
      '{n} went over your left hand, nail by nail, and stopped to look at anything interesting. Then it waited, with its feelers out, for the right.',
      'Somebody was there before you. It was the goby with the button, propped against the side with its mouth open, and {n} was standing in the mouth. Nobody got up.',
      'The goby with the button was waiting, and behind it there was a blenny, and behind the blenny there was a very small flounder. {n} looked along the line, and washed its hands.',
      '{n} has changed its shell, and will not be seeing anybody until it has set. The old one is out in front, like a card on a door. The goby with the button is reading it.',
      'There are two of them at it now, and {n} does the heads, and the new one does the tails. You took your mittens off, and sat down at the end of the line. You were fourth.',
    ],
    notes: ['{n} found some clay that you had missed.', 'Did not interrupt {n}. It had a mouthful.', 'Three before noon at {n}\'s. No appointments.', '{n} is closed. There is a line outside all the same.', 'An hour at {n}\'s. You feel lighter.'],
  },
  {
    id: 'flatTopshell', mark: 'coral',
    seen: 'There is a pink crust on the point of that topshell, like the icing on a bun. You saw that icing last week, a foot to the left.',
    names: ['Iced Bun', 'Marzipan', 'No Hurry'],
    parts: [
      '{n} is at the left-hand end of the stone, licking it clean. At the rate that it goes, it will have done the whole of it in about four months. You say that you will look in.',
      '{n} has got as far as the middle, and the half of the stone behind it is as clean as a plate. It has not missed a bit. It has not once looked up.',
      'The pink has rubbed thin at the point of {n}, and there is silver underneath, the way there is with old spoons. It must have been doing this for a long time before you came.',
      '{n} has got to the right-hand end of the stone, and stopped there, in the shade, where it is wet. It is not licking anything. You put down your bucket, and stay for a bit.',
      'A shell with pink icing on it goes past your boot at a run, and {n} never ran in its life. You look in, and a very small hermit crab looks out. You tell it whose that was.',
    ],
    notes: ['{n} is starting from the left.', '{n} is halfway. Did not like to interrupt.', '{n} was silver all along.', '{n} did the whole stone.', '{n}\'s house is taken. It is going to see the world.'],
  },
  {
    id: 'dogWhelk', mark: 'limpet',
    seen: 'That dog whelk has a limpet on its back. You have only ever met one whelk with a limpet on, and here it is again.',
    names: ['Slow Burglar', 'Piggyback', 'Duke'],
    parts: [
      '{n} has sat down on a mussel, and got to work. You ask how long it will be. It is the sort of job where they suck their teeth.',
      'The mussels have tied {n} down. They did it a thread at a time, all night, without a word to anybody. It had come to eat them, so you can see both points of view.',
      '{n} had been tied down for eleven days, and you cut one thread. It was only one. Then you looked at the mussels, and said that it had been like that when you got here.',
      '{n} has gone up to live among the barnacles, who have no rope. It went right round the one with the yellow paint on, and sat down next door. There is no accounting for it.',
      '{n} has gone into a crack with a dozen others, from all over the rock, and they are putting up eggs on the one wall, like people hanging pictures. The limpet had not been told. It is sitting through it.',
    ],
    notes: ['{n} says Thursday. They always say Thursday.', '{n} is not speaking to its dinner.', 'It was frayed. {n} will say the same.', '{n} must not care for yellow.', '{n} has company. So has the limpet, now.'],
  },
  {
    id: 'cushionStar', mark: 'glass',
    seen: 'That cushion star has a chip of sea glass right in the middle, like a brooch. You would know that brooch anywhere.',
    names: ['Countess', 'Biscuit', 'Fivepence'],
    parts: [
      'You dropped a crumb, and {n} has sat down on it. You finished the rest of the bun in two minutes. {n} has put the whole afternoon aside.',
      'There are nine of them under the stone today, in a row, and {n} is on the end. You put the stone back, and wait, and have another look. They have all moved, and {n} is on the end.',
      'They all start out as fathers, and {n} has been one for years. It has got to be the biggest on the stone. You have a feeling that it is thinking something over.',
      '{n} has laid a patch of orange eggs on the stone, and is looking the other way. It used to be the father. It will know what the other one is going to say.',
      'There are sixty new stars under the stone, each as big as a freckle. {n} has not moved since you last looked. There is nowhere to put an arm down.',
    ],
    notes: ['One crumb, since noon, {n}.', '{n} likes to have the wall on one side.', 'Said nothing. {n} will make up its own mind.', '{n} has both sides of the family.', 'Sixty, and {n}. Put the stone back very, very slowly.'],
  },
  {
    id: 'shoreCrab', mark: 'feather',
    seen: 'That shore crab has a gull\'s feather on its back. You remember the crab. You had wondered, at the time, about the gull.',
    names: ['Bonaparte', 'Second Round', 'Percy'],
    parts: [
      'Both claws go up, and {n} looks you over, and then one of them comes down, to lean on. You have been doing this for so long that it has turned into a chat.',
      '{n} has come into a boot. It is standing in the top of it, with a claw on each side, like somebody on a balcony. You are not asked up.',
      'There are red eyes in the boot, and they belong to the velvet crab with the barnacle on its back. {n} is under a stone across the way, where it can see the door. The feather is bent.',
      '{n} has got the boot back, as far as the laces, and the velvet crab has the toe, where there is a hole. Each of them seems to think that the other one is only visiting.',
      'You looked into the boot. {n} was at the top, and the velvet crab was down in the toe, and they were both asleep. You put it back just as it was, and did up the laces, against the draft.',
    ],
    notes: ['A draw, with {n}. It is generally a draw.', '{n} has gone up in the world, by nine inches.', 'Did not take sides. Took {n} a winkle.', 'One boot, {n}, two front doors.', 'Nobody won, {n}. Do not tell either of them.'],
  },
  {
    id: 'rockGoby', mark: 'button',
    seen: 'That rock goby has a coat button on it, like the brass plate by a door. You have been to this address before.',
    names: ['The Landlord', 'Bishop', 'Elbows'],
    parts: [
      '{n} leans on its fins, and waits to hear what you want. You only came to say hello, so you say it. {n} goes on waiting, in case there is anything else.',
      '{n} has been to the prawn with the sea glass, to have its teeth done. It has come home with its mouth open, and is showing the wall.',
      'There is somebody with whiskers in the back of {n}\'s crevice, and a prawn in the side. They came in out of a big sea, and it has not put them out. It has only moved its fins in.',
      'There are six in there now. {n} is outside, leaning on its own front step, like somebody who has come out for a breath of air and cannot get back in.',
      '{n} has taken the crack next door, which is smaller, and has no back room. It had it all to itself for one night. There is a shrimp in the side.',
    ],
    notes: ['Hello, {n}. No, that was all.', 'Very clean, {n}. Very clean indeed.', 'Nobody has brought up the rent with {n}.', '{n} says that it likes the air.', '{n} left the door open. It always will.'],
  },
  {
    id: 'wormPipefish', mark: 'weed',
    seen: 'It is being a piece of brown weed, the same as last week. It has a tuft of green weed on its head, the same as last week.',
    names: ['Understudy', 'Long Story', 'Ribbon'],
    parts: [
      'The weed leans left, and {n} leans left, and the weed leans right, and so does {n}. It was half a second late, once. You could see that it minded.',
      'You told a piece of weed how good it was. It was only weed. {n} was the piece next to it, and has never looked so pleased.',
      '{n} has a double row of eggs stuck along its front. The other one put them there, and has gone off, a good deal lighter. {n} is being weed as hard as it can.',
      'They have hatched. Each one was as thin as a hair, and they all swam straight up to the light. {n} stayed where it was, and was weed, until the last of them was out of sight.',
      'The sea has pulled all the weed off that rock, and {n} is still there, on the bare stone, leaning left with nobody. You carry an armful over from the next one. In it goes, and you have lost it.',
    ],
    notes: ['{n} was weed today. The second half was very strong.', 'Clapped for all of it, in case any of it was {n}.', '{n} is weed, with dependents.', '{n} waved. It may have been the current.', 'Could not find {n}. Went home very happy.'],
  },

  // ---- 4 mussel beds
  {
    id: 'commonStarfish', mark: 'shell',
    seen: 'There is a tiny snail shell right in the middle of that starfish, like a doorbell. You have wanted to ring it before.',
    names: ['Doorbell', 'Five Ways', 'Reginald'],
    parts: [
      '{n} has picked out a mussel, and wrapped itself round it, and begun to pull. The mussel has begun to stay shut. You leave them to it.',
      'It is the same mussel. {n} had got it open by about the thickness of a page. Then you came along, and it put up one arm to see who it was, and lost its place.',
      '{n} has been down to the sand to try a cockle. You do not know what happened. It came back a good deal faster than it went, and it is holding on to something.',
      '{n} has four arms, and there were five on Monday. It has gone and sat down by the mussel, with the short side in. Neither of them is pulling.',
      'The new arm is no bigger than a grain of rice. {n} put it on the mussel, before any of the others, and pulled, and the mussel held. You would have said that they were both glad.',
    ],
    notes: ['{n} is at it. So is the mussel.', 'Do not call on {n} at mealtimes.', 'Nobody is to say "cockle" to {n}.', 'Four, {n}. The mussel was very decent about it.', '{n} and the mussel: no change, thank goodness.'],
  },
  {
    id: 'brittleStar', mark: 'feather',
    seen: 'You count six arms on that brittle star. The sixth is a gull\'s feather. You got it wrong last time, too.',
    names: ['Committee', 'Fidget', 'All Elbows'],
    parts: [
      '{n} is coming out to see you. Four of the arms are for it. The fifth has hold of something at the back, and is not going to be talked round.',
      '{n} is down to three arms. It left the other two with somebody, and got away while they were being looked at. It is putting its weight on the feather.',
      'There are two new arms, as thin as thread, and they want to do everything. {n} set off for the left. One of them had already gone right, and waved.',
      'You count the arms on {n}, and get six. You are halfway home before you work it out. You go all the way back, to say how pleased you are.',
      'There are hundreds of them low down on the shore, in a heap, arm over arm, each one holding on to the next so that nobody is washed away. You would never have found {n}. But there is a feather sticking out.',
    ],
    notes: ['{n}: four for, one against.', 'Three and a feather, {n}. It is not one to dwell on it.', '{n} has yet to meet its own left side.', 'Six! {n} is all here, and then some.', '{n} has hold of somebody. Somebody has hold of {n}.'],
  },
  {
    id: 'porcelainCrab', mark: 'coral',
    seen: 'There is a pink crust on that porcelain crab, like a map of somewhere small. You have looked at that map before.',
    names: ['Hold Tight', 'Saucer', 'Old China'],
    parts: [
      'You turned the stone over to look at {n}, and you turned it back, four times, and {n} never let go. It must think that this is a thing that the world does.',
      'There has been a big sea. The stone is eleven steps from where it was, and so is {n}. It does not seem to know that it has been anywhere.',
      'Otto had that stone in his wall, and level, before he looked underneath. He has carried it all the way down again, and put it back the same way round. {n} did not let go.',
      'There is another one under the stone, holding on at the far end, just as far from {n} as it can get. They both go on holding on. It is not a thing that one can rush.',
      'You lifted the stone, as you do. For once {n} was not holding on to it. It had hold of the other one.',
    ],
    notes: ['{n} is still attached.', 'Eleven steps, {n}! It was looking at the stone.', 'There is a gap in Otto\'s wall, the shape of {n}\'s stone.', 'Four inches. {n} has not brought it up.', 'Put the stone down as if {n} were asleep.'],
  },
  {
    id: 'scaleWorm', mark: 'dab',
    seen: 'Thirty small roof tiles walk out from under the stone. One of them has a dab of yellow boat paint on it, and it did last time.',
    names: ['Terrace', 'Number Thirty', 'Semidetached'],
    parts: [
      '{n} lies flat, with every tile down, until it thinks that you have gone. Then one tile goes up, at the back, and sees you, and goes down again.',
      'Hobb wanted to know what holds {n}\'s roof on, and you said that every tile has a peg, and laps over the one behind it. They put down their pencil. "Who did it?" they said.',
      'Something got hold of {n} in the night, and came away with eleven tiles and no worm. You can see straight in. It has kept the yellow one.',
      'There are eleven new tiles coming, very small and very clean. Until they meet, {n} is keeping well under. You have put a flat stone over the worst of it.',
      '{n}\'s roof is on, and you cannot tell the new tiles from the old. You went up to tell Hobb, who has made a box, with thirty small tiles for a lid, in pine. One of them is yellow.',
    ],
    notes: ['{n} had the blinds down.', 'Could not say who built {n}. Hobb is still waiting.', 'Eleven off {n}. The yellow one held.', '{n} is having the roof done.', '{n} has been copied. Did not say where the idea came from.'],
  },
  {
    id: 'chiton', mark: 'weed',
    seen: 'Eight plates, and a tuft of green weed growing on the fourth one. There cannot be two chitons with the same garden.',
    names: ['Not Today', 'Slate', 'Previous Tenant'],
    parts: [
      'You turned the stone over, and {n} set off at once for the dark side. It was still setting off when you had to go home.',
      '{n} came loose, and rolled itself up, and rolled off your mitten, and hit a winkle. You have put it back, and said sorry to the winkle. It is staying rolled up until it hears more.',
      'There is a clean path on the stone, just as wide as {n}. It goes out, and round, and back to the same corner. It must have a walk that it does in the evenings.',
      'You turned the stone over, and {n} set off. It got about halfway, and stopped. It may have forgotten what it was leaving for.',
      'You turned the stone over, and {n} stayed where it was, out in the light, with its weed just moving. You looked at it for as long as you liked. Then you gave it back its dark.',
    ],
    notes: ['{n} left. It is leaving still.', '{n}, rolled up, is about one pea.', '{n}: once round the stone, no dog.', 'Half a goodbye from {n}.', 'So that is what {n} looks like.'],
  },

  // ---- 5 weed flats
  {
    id: 'velvetSwimmingCrab', mark: 'barnacle',
    seen: 'Red eyes, two raised claws, and a barnacle on its back. You remember the claws. You remember the barnacle, because it was waving.',
    names: ['Welcome', 'Crosspatch', 'The Colonel'],
    parts: [
      '{n} has both claws out, to tell you to go away. The barnacle on its back has its feet out, and is waving you in. You stay where you are, which seems fair to both.',
      'Somebody has lost a hand mirror, and it is under the ledge. {n} has found the crab in it. They have had their claws up since the tide went out, and neither of them has given an inch.',
      '{n} has had words with the shore crab with the feather, and it was about a boot. You did not see who won. They both walked off sideways, as if they had.',
      'A conger came along the ledge, with a head as big as your boot, and everybody went in, and {n} went out. The conger looked at it for some time, and thought of somewhere that it had to be.',
      '{n} has both claws up, the same as ever. Then you see that there is another one tucked in behind it, just out of its shell, and as soft as dough. So this is what all the practice was for.',
    ],
    notes: ['The barnacle says that {n} is in to visitors.', 'Very evenly matched, {n}.', 'Heard {n}\'s side of it. There was a good deal.', '{n}, three inches. Conger, six feet. Conger left.', 'Went the long way round, for {n}.'],
  },

  // ---- 6 kelp edge: spring and summer only, and it is away in between
  {
    id: 'spiderCrab', mark: 'button',
    seen: 'That bush has a coat button on it. The last bush that walked past you here had the same button, in the same place.',
    names: ['Haberdasher', 'Sunday Best', 'Hedge'],
    parts: [
      '{n} stops when you stop. It snips off a bit of weed, and holds it up against itself, and puts it down again. It was not right with the button.',
      'Mr. Sepple asked what {n} had on, and you said weed, and a bit of sponge, and the button, low down on the left. He had to lean on the wall. "Low," he said.',
      '{n} went in with a heap of others, and has come out of its shell. It is bare and pink, and a size bigger. It went back to the old one, and took the button off, and put it on.',
      '{n} has been away, down where it is deep. It has come back with something white and frilled on one shoulder, that does not grow here. It keeps turning round so that you can see it.',
      'Three bushes were standing at the edge of the kelp. One had a bit of china on it, and one had a bottle top, and one had half a clothespin, all low down on the left. {n} walked by, and did not look.',
    ],
    notes: ['{n} was not ready to be seen. You looked at the harbor.', 'Mr. Sepple would like {n}\'s address.', 'New {n}, same button.', '{n} has been somewhere, and is waiting to be asked.', '{n} looked. It looked as soon as they had gone.'],
  },

  // ---- 7 old street: autumn and winter only
  {
    id: 'deadMansFingers', mark: 'thread',
    seen: 'There is a loop of red wool round one of those fingers. It was on the same finger last time, as if to remember something.',
    names: ['Mittens', 'Remind Me', 'Left Hand'],
    parts: [
      'You ask {n} what the wool is to remind it of. After a minute or so it opens, all over, in small white stars. It may not have been that.',
      '{n} has shut, and gone brown, and there is weed on it, and it looks like something left out on a step. You have read that they do this. You went home, and read it again.',
      '{n} has taken its whole skin off, like a glove, weed and all, and is clean and orange underneath. The wool is still on. You have thought about it, and you do not see how.',
      'You put your own finger through the loop, next to {n}\'s, and kept it still. It was very cold. After a while {n} opened, right up against you, and went on with its supper.',
      'You came all the way down here to tell {n} something, and now you cannot think what it was. It holds up the finger with the wool on. It cannot think, either.',
    ],
    notes: ['It was not the milk, {n}. You checked.', 'Sat with {n}. It was shut. It was no trouble.', '{n} is as good as new, and none the wiser.', 'Held hands with {n}, by about one finger.', 'Tell {n}: you remembered. It was only hello.'],
  },
];

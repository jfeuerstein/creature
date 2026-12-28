// The keeper's pen. After some letters you may write back: three things to put, pick one, and it goes out with the tide.
// The next letter from that hand answers what was really written. Tone and voices: docs/WRITING.md. The letters: story/letters.txt and story/letters2.txt.
// A swapped line must read well in the whole letter, beside any other line that an earlier choice has swapped. No line is swapped by two replies.
// A postcard is signed like the letter that was answered, so it has no name on it here.
// If nobody wrote, the letter keeps the line it has in the .txt file. Some of those lines take an answer for granted; new wording for them is at the end of this file.

export interface Reply {
  /** what the pen offers, each what the keeper writes, first person, up to 70 characters */
  say: [string, string, string];
  /** in a later letter from the same hand: which note line (counting from 0) is swapped, and the three versions of it, in the order of say */
  then: { letter: string; line: number; to: [string, string, string] }[];
  /** a small thing enclosed with the later letter for one of the choices (0 to 2), in words, up to 60 characters */
  enclosed?: { letter: string; choice: 0 | 1 | 2; what: string };
}

export const REPLIES: Record<string, Reply> = {
  // ---------------------------------------------------------------- M. Tarrant, Far Stack Light
  // What adds up: whose the button is, what you told her about the gull, the eighteenth thing, and what the M is for.
  'letter.1': {
    say: ["Keep it. Nobody's short of one, and you're owed a button by now.", "The button's mine. I hadn't noticed that it was gone.", 'What can you see from there? I only know this end of the water.'],
    then: [
      { letter: 'letter.4', line: 0, to: ["You wrote back! I hadn't allowed for that. I've had to ask the relief boat for more stamps.", "You wrote back, and it's your button! I hadn't allowed for either. I've asked the relief boat for stamps.", "You wrote back! And you asked me something, so now I have to write again. I've sent for more stamps."] },
      { letter: 'letter.4', line: 1, to: ["I've never been owed a button. It's red. I have sewn it on, and I look like a robin.", "It's red. I'd already sewn it on, and I look like a robin. I've put in one of mine. Now we're each one wrong.", "You don't say about the button, so I've kept it. It's red. I have sewn it on, and I look like a robin."] },
      { letter: 'letter.4', line: 2, to: ["I wore it to look out of the window. There's water, and a line, and then all the rest of it. Sundays, a ship.", "There isn't much red here. There's water, and then a line, and then all the rest of it. Sundays, a ship.", "I went up and checked. There's water, and then a line, and then all the rest of it. Sundays, a ship."] },
      { letter: 'letter.4', line: 3, to: ["Nobody has seen it on me but the gull. We aren't close.", "I asked the gull if I looked odd. We aren't close.", "There's nobody else in it, to speak of. There's a gull. We aren't close."] },
      { letter: 'letter.129', line: 1, to: ["They've a place up on the gallery, where it's warm. It's string, mostly, and the red button that I was owed.", "They've a place up on the gallery, where it's warm. It's string, mostly. Your red button's in it.", "They've a place up on the gallery. It's string, mostly. My red button's in it. You never did say about that."] },
    ],
    enclosed: { letter: 'letter.4', choice: 1, what: 'a plain black button, with the thread still in it' },
  },
  'letter.4': {
    say: ['Leave it a crust, and look at the wall while it eats.', "I'd let the gull be. It knows where you are.", "There's a gull here that I'm not close to. Is it the same one?"],
    then: [{ letter: 'letter.31', line: 3, to: ['The gull has started coming in when it rains. It has its crust, and I look at the wall.', "I've gone on letting the gull be. It has started coming in when it rains.", "The gull has started coming in when it rains. So if yours is out in the wet, it isn't the same one."] }],
  },
  'letter.8': {
    say: ["It did. I didn't say anything, and now I wish that I had.", 'I missed it. What did it say back?', 'I heard it breathe. I thought that it was the house.'],
    then: [{ letter: 'letter.16', line: 1, to: ["The one where you wish that you'd spoken is better first. Then all the rest are you, speaking.", '"What did it say back?" is better last. Then I turn down the lamp, and lie there thinking of answers.', 'The one where you thought that it was the house is better at night. I read it to the house.'] }],
  },
  'letter.12': {
    say: ['Write them all out for him. Number them.', 'What was the first one?', 'I can think of an eighteenth. I look out for your letters.'],
    then: [{ letter: 'letter.113', line: 2, to: ['I gave him all seventeen, by number. It took until dusk, and then it was time to go and do one of them.', 'I told him all seventeen, from two in the morning on. It took until dusk, and it was time to go and do one.', 'I told him all seventeen, and then yours. He underlined yours. By then it was dusk, and time to go and do one.'] }],
  },
  'letter.16': {
    say: ["We have a saucepan lid. It's a very good lid.", 'I asked about that, too. I was given a bun.', "It's been mild here, with some wind later on."],
    then: [],
  },
  'letter.31': {
    say: ['What is the M for?', "Sign it the old way. I'll go on reading it the old way.", "You're still who I get my letters from."],
    then: [
      { letter: 'letter.40', line: 4, to: ['Maud (you did ask)', 'Maud. I know. I wanted to see how it looked.', 'Maud, who you get your letters from'] },
      { letter: 'letter.118', line: 3, to: ["You know what the M is for. Now I know what the rest is for. I can sign this one.", "You said that you'd go on reading it the old way. You needn't be kind anymore. I know how to sign this one.", "You'd have had your letters either way. I do know that. But I know how to sign this one."] },
    ],
  },
  'letter.34': {
    say: ['I did know. I thought that you must, up there.', "I didn't know. I'm going down to try it tonight.", "Write your name in it. It's gone before you've finished."],
    then: [{ letter: 'letter.40', line: 1, to: ["But you'd thought that I knew about the water. So I wondered what else I'd missed, and I worked it out again.", "But you went down to yours, and I went down to mine, and I've worked it out again on the back of your letter.", "But I've been down there, writing my name, and afterward I worked it out again on the back of your letter."] }],
  },
  'letter.40': {
    say: ["I'll be there. I'll be the one not saying anything.", "I'll put a lamp on the bottom step. You won't see it. It'll be on.", "Don't let it start until I've found my boots."],
    then: [{ letter: 'letter.84', line: 1, to: ['I heard you not saying anything, that night. The gull stood on the step with its back to us both.', "I couldn't see your lamp, that night. I looked at it anyway. The gull stood with its back to us both.", "I'd swear that the water waited, that night, for your boots. The gull stood with its back to us both."] }],
    enclosed: { letter: 'letter.84', choice: 1, what: 'one match, for the lamp on the bottom step' },
  },
  'letter.84': {
    say: ["It came. It sat on my gate, and didn't complain once.", 'Nine came, and they all looked like that. I was civil to all nine.', "Not yet. I've put a saucer out."],
    then: [{ letter: 'letter.104', line: 2, to: ["I've washed the saucer. It's back on the shelf. If it's on your gate, you needn't send it home.", "I've washed the saucer. It's back on the shelf. If nine come, go on being civil. One may be mine.", "I've washed the saucer. It's back on the shelf. You might leave yours out."] }],
  },
  'letter.88': {
    say: ['Fold it the way that it wants to go, and tie it there.', 'I asked our ferryman. He told me about his own, for an hour.', 'Not a thing. How is the cardigan?'],
    then: [{ letter: 'letter.94', line: 1, to: ['I said that the gull had. I put it in his hat, and tied the wing how it wanted to go. He held very still.', 'I said that the gull had. He held it in his hat while I did the splint. I told them both about your ferryman.', "I said that the gull had. He held it in his hat while I did the splint. The cardigan's past saving."] }],
  },
  'letter.99': {
    say: ["I'd leave the door how it is.", "I'd mention that there's always butter.", "I'd say it once, and not loudly."],
    then: [{ letter: 'letter.104', line: 1, to: ["The stone was still against the door. It didn't look round. I'd have thought less of it.", "It had its butter first. It didn't look round. I'd have thought less of it.", "I'd said it by then, so it knew. It didn't look round. I'd have thought less of it."] }],
  },
  'letter.109': {
    say: ["They're names. The one shouting is ours.", 'It means hold on.', "It's what you shout when you would rather be at home."],
    then: [],
  },

  // ---------------------------------------------------------------- Farthing & Crumb, Everything by Post
  // Whatever you write, they answer something next to it. They choose the canoe in every case.
  'letter.2': {
    say: ["I haven't a camel. I know a crab. Would that do?", "There is no Mr. House. It's only what the house is called.", "The camel's out just now. I'll ask when it comes in."],
    then: [
      { letter: 'letter.5', line: 0, to: ['Dear Mr. House. We have thought about the crab. The saddle would fit thirty of him, if they could agree.', 'Dear Mr. House. Thank you for writing to say that there is no Mr. House. We are sorry for your loss.', "Dear Mr. House. We are sorry to hear that your camel is out. It happens more often than you'd think."] },
      { letter: 'letter.5', line: 1, to: ['We could do you a camel as well. He is secondhand, and quiet, and has been told all about the crab.', 'We could do you a camel, for company. He is secondhand, and quiet, and has been told all about you.', 'We could do you one to be going on with. He is secondhand, and quiet, and has been told all about you.'] },
      { letter: 'letter.39', line: 1, to: ["We have been through the books. It was only ever a crab. We don't believe that you are a Mr. House.", 'We have been through the books. You did say that there was no Mr. House. We thought it was the grief.', "We have been through the books. There was never a camel to be out. We don't believe that you are a Mr. House."] },
    ],
  },
  'letter.5': {
    say: ["A cup, please. I've only the one.", 'A cloud, if you have one in gray.', 'A cake. I know some people who would help.'],
    then: [{ letter: 'letter.9', line: 0, to: ['Dear Mr. House. The saucer is alone in the world. We went along the shelf, and have chosen you the canoe.', 'Dear Mr. House. The cloud left while we were finding the string. We have chosen you the canoe.', "Dear Mr. House. There isn't a cake. We don't wish to discuss it. We have chosen you the canoe."] }],
    enclosed: { letter: 'letter.9', choice: 2, what: 'a cake tin, empty, and extremely clean' },
  },
  'letter.13': {
    say: ["I enclose nothing. I'll have to owe you the half.", 'Could I have a little longer?', "I've put in a shell. It's all I had on me."],
    then: [{ letter: 'letter.18', line: 1, to: ['You have also never once bought anything. You do owe us half of nothing. We have had it framed.', 'You have also never once bought anything. But you did ask for longer. Nobody has ever wanted longer with us.', 'You have also never once bought anything. But you sent the shell, and people come in now, to hear the safe.'] }],
    enclosed: { letter: 'letter.18', choice: 0, what: 'a very small frame, with half of nothing in it' },
  },
  'letter.35': {
    say: ["Ask him yourself. He's only across the room.", "I'll ask him, if you'll tell him that you like it.", 'Hum it back, and see what he does.'],
    then: [{ letter: 'letter.39', line: 0, to: ['Dear Mr. House. Mr. Farthing crossed the room. It was a waltz. We are speaking, and both sorry about the hat.', 'Dear Mr. House. Mr. Farthing has said that he liked it. It was a waltz. We are both sorry about the hat.', 'Dear Mr. House. One of us hummed, and then the other one did. It was a waltz. We are both sorry about the hat.'] }],
    enclosed: { letter: 'letter.39', choice: 2, what: 'four bars of a waltz, on the back of a bill' },
  },
  'letter.79': {
    say: ['"Keeper" will do. It\'s what people shout.', "Leave it as it is. I've got used to not being him.", "You choose. I'd like to see what you think I am."],
    then: [{ letter: 'letter.121', line: 3, to: ["That was the last thing we had down to you. We've kept your page in. The kettle's sold. You may be Keeper now.", "That was the last thing we had down to you. We've kept your page in. Mr. House sends his best. He isn't you.", 'That was the last thing we had down to you. The word we were both too shy to say, that time, was "Regular."'] }],
  },

  // ---------------------------------------------------------------- H. Padgett, Lengths
  'letter.42': {
    say: ["Along it when the tide's in. Round it when it's out.", "Come in and have some tea. It'll have moved by then.", "Round it. There's a very good corner, and people miss it."],
    then: [{ letter: 'letter.57', line: 0, to: ["You say that it depends on the tide. The Board hadn't mentioned a tide.", "You meant the sea. I've watched it now. It had moved by the second cup. The Board hadn't mentioned a tide.", "I found a very good corner. I went back at four, and it was under water. The Board hadn't mentioned a tide."] }],
  },
  'letter.57': {
    say: ["The one that I'm standing on.", "The big one. It's only been lent.", 'Both. Then I put "about."'],
    then: [{ letter: 'letter.106', line: 3, to: ["I make it a mile and a half so far. I only count the one that I'm standing on.", 'I make it a mile and a half so far. I waited for the big one.', 'I make it about a mile and a half so far.'] }],
  },
  'letter.91': {
    say: ['From here. Come back, and knock this time.', 'From where you lost count. It was going well up to then.', 'Put down a stone, and start from that. Any stone will do.'],
    then: [{ letter: 'letter.100', line: 1, to: ["I have seven. A cart's, a boot's, a piece of string's, a periwinkle's. They all start from your front step.", "I have seven. A cart's, a boot's, a piece of string's, a periwinkle's. They all start from my sandwiches.", "I have seven. A cart's, a boot's, a piece of string's, a periwinkle's. They all start from the one stone."] }],
  },

  // ---------------------------------------------------------------- Cora Vane, Harbottle & Daughter, Bells
  'letter.48': {
    say: ["It's been windy here. Is it windy with you?", "It isn't lost. It's only underneath.", "I don't know. They all go quiet, and ask me if I've eaten."],
    then: [{ letter: 'letter.63', line: 0, to: ['Thank you for yours. I asked how you lose a street, and you told me about the wind. You were kind about it.', 'Thank you for yours. I asked how you lose a street, and you say it\'s only underneath. That was kind of you.', "Thank you for yours. I asked how you lose a street, and they asked if you'd eaten. That was kind of somebody."] }],
    enclosed: { letter: 'letter.63', choice: 2, what: 'a cheese sandwich, rather flat, in blotting paper' },
  },
  'letter.63': {
    say: ["It goes clang. It's a saucepan lid, but it's a good one.", "I've never heard it. I've only heard people not mention it.", "Very quiet. You'd hardly know that it was there."],
    then: [{ letter: 'letter.73', line: 0, to: ["I asked you about a bell, and you've told me about a saucepan. I'm new here, but I do know a saucepan.", "I asked how your bell sounds, and you've never heard it. I'm new here, but I do know that that isn't usual.", "I asked how your bell sounds, and you said quiet. I'm new here, but I do know that that isn't usual."] }],
  },
  'letter.97': {
    say: ['Not yet. Look on the back first.', 'Do it in pencil.', 'Give her another biscuit, and wait.'],
    then: [{ letter: 'letter.108', line: 0, to: ["I didn't rule it. You'd meant the back of the page. I see that now. There's one more entry on it.", "I began it in pencil, and the point went through. So I looked on the other side, and there's one more entry.", "I didn't rule it. Nance got crumbs on the page. I turned it over, to shake it, and there's one more entry."] }],
    enclosed: { letter: 'letter.108', choice: 2, what: 'half a biscuit, marked "Evidence"' },
  },

  // ---------------------------------------------------------------- The one before you
  // What adds up: the bucket and the sandbar (letter.110), the color of the wall, a quarter past four (letter.123).
  'letter.3': {
    say: ['I told her about the soup. She went and closed a form.', "I've tried the bucket every way round. Which is the good side?", "The sandbar's moved since you wrote. I thought you'd like to know."],
    then: [{ letter: 'letter.110', line: 3, to: ["I've got myself a bucket. Which side was the good side? I may have put it on my form. Would she look?", "I've got myself a bucket. You asked for the good side, and I said, stop trying. I've been trying all week.", "I've got myself a bucket. Which was the good side? And which way did that sandbar go? You can tell me now."] }],
  },
  'letter.36': {
    say: ["I've copied out the whole week for you, off the board.", "It's going out now, while I write this. It's just off the steps.", 'You know what time it is. You walked down to it.'],
    then: [{ letter: 'letter.123', line: 3, to: ["I've taken your week down. I don't go to the bottom of my street now. I thought you might be wondering.", "I don't go to the bottom of my street now. When it goes out, I'm there. I thought you might be wondering.", "I don't go to the bottom of my street now. At a quarter past four I'm busy. I thought you might be wondering."] }],
  },
  'letter.81': {
    say: ['Green at the top, then brown, then nearly black.', 'Like the inside of a teapot.', "I rubbed the envelope on it. It's that."],
    then: [{ letter: 'letter.110', line: 1, to: ["Twice a day I let it all out, boat or no boat. Green, then brown, then nearly black. Then it smells right.", "Twice a day I let it all out, boat or no boat. It's the third teapot, all the way down. It smells right, too.", "Twice a day I let it all out, boat or no boat. I held your envelope to the wall, and couldn't find the edges."] }],
  },
  'letter.110': {
    say: ["It's the side with the dent. It fits against your leg.", "I found it, as you said I would. I'm not telling you.", 'I turn it round every day. It seemed only fair.'],
    then: [{ letter: 'letter.123', line: 0, to: ["Dear next one. A girl on a barge asked why I hit my bucket on the dent. I said, it means the water's turned.", "Dear next one. It was the left. A girl on a barge asked why I hit my bucket. I said, the water's turned.", "Dear next one. I hit a new side of the bucket daily. A girl on a barge asked why. I said, the water's turned."] }],
  },

  // ---------------------------------------------------------------- Mrs. Grice, Bella Vista
  'letter.53': {
    say: ["I'm nobody's cousin. I only live by the sea.", "Have you thought of asking her? It's only a road.", "I don't know, but now I'd like to."],
    then: [{ letter: 'letter.75', line: 0, to: ["Dear Madam. You write that you're nobody's cousin. That is exactly what a Tolley would say.", "Dear Madam. You write that it's only a road. That is exactly what a Tolley would say.", "Dear Madam. You write that you'd like to know as well. That is exactly what a Tolley would say."] }],
  },
  'letter.89': {
    say: ['Her tray back, I should think.', 'Somebody to have breakfast with.', 'How were they?'],
    then: [{ letter: 'letter.112', line: 2, to: ["There's one breakfast now, at two and a half minutes past eight, off one tray. Mr. Umber comes to it twice.", "There's one breakfast, at two and a half minutes past eight. Nine cross words so far. I've enjoyed them all.", "There's one breakfast now, at two and a half minutes past eight. Don't burn that letter. She'd like to see it."] }],
  },

  // ---------------------------------------------------------------- one or two each
  'letter.7': {
    say: ['The lid was on time. It was the tide that was late.', "I've told the one who hits it. He has stood up straighter since.", "What time is supper? I'll wave."],
    then: [],
  },
  'letter.11': {
    say: ['I was leaning a bit myself, that day.', 'I could make you a straight one.', 'Thank you. They go off on a boat, and I never hear.'],
    then: [{ letter: 'letter.72', line: 0, to: ["It's me again, with the leaning pot. I hope that you're straighter now. I've come to the end of the string.", "It's me again. No, still not a straight one, thank you. I've come to the end of the string.", "It's me again. You said that you never hear, so I'm telling you. I've come to the end of the string."] }],
  },
  'letter.15': {
    say: ["He's eating. He writes it down first, and then he has it.", 'I told it. It came up as far as my boots, and thought about it.', 'He still puts "Ordinary." On Tuesday he put "Very."'],
    then: [{ letter: 'letter.102', line: 2, to: ['See that he has his supper before you start. And keep it short. I told him that, blast it, and I was right.', 'Keep it short, whatever it does to your boots. I told him that, blast it, and I was right.', 'Keep it short, and go easy on "Very." I told him that, blast it, and I was right.'] }],
  },
  'letter.19': {
    say: ['The egg was gone when I got here. It must have been wanted.', 'It does mean come in. You were doing it perfectly.', "There's still a bed. You could try the second night."],
    then: [{ letter: 'letter.130', line: 3, to: ["I still think of the egg. I've left things in a good many places, and that's the only one that was wanted.", "I go in at the same time every evening now. I'm getting very good at it. Did anybody have the egg?", "I did unpack, in the end. The bag's still by the door. I like to walk round it. Did anybody have the egg?"] }],
  },
  'letter.20': {
    say: ['Keeper.', 'In.', "It's hard to do in one word. I've used four sheets."],
    then: [
      { letter: 'letter.74', line: 0, to: ['Sir or madam. "Keeper" has six letters in it. I had measured for four. I have had to move the coast.', 'Sir or madam. I have looked again, and that is all of it. "In." It is the shortest answer that we have had.', 'Sir or madam. I had room on the map for one word. I asked you for one word. You have sent me four sides.'] },
      { letter: 'letter.74', line: 1, to: ["I read it out to the office. Miss Pruett, in Estuaries, has asked what it is you keep. We have made a list.", 'I read it out to the office. Miss Pruett, in Estuaries, said, "Oh, good," and got up and put the kettle on.', 'I read them out to the office. Miss Pruett, in Estuaries, has asked if there is any more about the urchin.'] },
      { letter: 'letter.74', line: 2, to: ['It now says, "Not vacant. Keeper." It looks a good deal warmer.', 'It now says, "Not vacant. In." I very nearly knocked.', 'I\'ve put "Damp." It fits, and I gather that nobody would dispute it.'] },
    ],
    enclosed: { letter: 'letter.74', choice: 0, what: 'a thin strip of coast, cut off with scissors' },
  },
  'letter.23': {
    say: ["There's always a bit more, and it has to budge up.", "It's round. Ask Mrs. Brill to do it for you with an orange.", 'It does it here, too. I walk at it every day.'],
    then: [{ letter: 'letter.29', line: 0, to: ["They let me steer! By myself, with Mrs. Brill behind me! I went right at the line. There's LOADS of room now.", 'They let me steer! By myself, with Mrs. Brill behind me! I kept the onion in my pocket, to see where we were.', 'They let me steer! By myself, with Mrs. Brill behind me! I went at the line, but not fast, to be fair to you.'] }],
    enclosed: { letter: 'letter.29', choice: 1, what: 'a bit of onion skin, with a cross on it, and "US"' },
  },
  'letter.44': {
    say: ["Knock, another time. I'd like to be told that it's late.", 'I found it in the morning. The whole mat smelled of lamps.', 'What does my window look like, from out there?'],
    then: [],
  },
  'letter.58': {
    say: ['My feet are up on a box while I write this. Thank you for asking.', "How are you, though? You didn't say.", "I'm not him. I only mind his post. But he'd be glad that you asked."],
    then: [],
  },
};

/** a postcard that comes two or three days later when the person does not write again soon: up to 120 characters each, by letter id and choice */
export const BACK: Record<string, [string, string, string]> = {
  // M. Tarrant
  'letter.4': ['I left a crust, and looked at the wall. When I turned round there was no crust, and no gull. I call that manners.', "I've let it be for three days. It has let me be, as well. It comes and does it on the railing, where I can see.", "I asked it where it goes in the afternoons. It looked straight out to sea. I'd say that you've got your answer."],
  'letter.8': ["It's all right. I expect that you had your mouth open. I've told it that you meant to.", 'Nothing. It looked at my feet. I had one slipper on. I believe that it has told the others.', "I've had that the other way round. I lay there and thought, what a big one, and it was the stove."],
  'letter.12': ["I've numbered them, but I haven't sent them. They're up by the kettle, where I can see how busy I've been.", "Going up at two in the morning, to see that it's still lit. It always is. I say good night to it, and it goes round.", "I've put it on the list. I had to start a new sheet. It says eighteen at the top, and then there's a lot of room."],
  'letter.16': ['I got a lid down, and hit it, to see. I was halfway indoors before I remembered that it was me.', "I asked about a wreck once, in another harbor, and they gave me a fruitcake. It's how you know that you're close.", "You as well, then. It's all right. I know fog when I'm in it."],
  'letter.31': ["Nobody has asked me that since the form. I'll tell you. I'd like to try it out in the kitchen first.", "Then I will, for now. I tried it on the back of a seed packet, to see if I still could. It still goes uphill at the T.", "I read that standing up, and then I read it sitting down. It's a better post than the last one. There are no stairs."],
  'letter.34': ["I'm glad that you didn't say. I'd have said, \"How interesting,\" and stayed in bed.", "I went down again myself, at about the time that you'd be there. I didn't do anything. I only thought I'd be in it, too.", 'I tried it. I got as far as the A, and the M had gone. So I went back and did the M. I was there for some time.'],
  'letter.84': ["Then it was somebody else's. ... No. It'll have been saving it up. I had the lot when it got in.", "I've nine on my rail this morning. None of them is mine. They seem to have been given to understand something.", "What sort of a rim has yours got? It won't mind. I'd just like to know what it's looking at."],
  'letter.88': ["I asked it which way it wants to go, and it bit me. I'll have to wait until there's somebody here to hold it.", "I read it that, about the hour, and it shut its eyes. It's the first sleep that it's had since Tuesday. Do thank him.", 'It has made a nest of it. My sister knitted that. I never liked it, and now I find that I want it back.'],
  'letter.99': ["I've put a stone against the door, to keep it like that. I wouldn't want the wind to give it the wrong idea.", 'I told it. It looked at the butter, and then at the door, and then at the butter. I left the room.', 'I said it to the kettle, with my back turned. The feet stopped. Then they went on again.'],
  'letter.109': ['Then tell the two of them that they carry very well. I had a gale in both ears, and I got every word.', 'I thought that it must. I was shouting it back.', "Is that what it is? I've been doing it for twenty years, and I never had the words."],
  // Farthing & Crumb
  'letter.5': ['One cup. We have found a saucer, and we have asked it. We will go on looking.', "One cloud, gray. There's one over the yard. Mr. Crumb has gone up the ladder, with a bag.", 'One cake. It is wrapped and ready. Mr. Crumb is sitting up with it tonight, to see that it comes to no harm.'],
  'letter.13': ['Nothing received, with thanks. We have counted it twice. There is no hurry about the half. We have put out a chair.', 'Take as long as you like. Mr. Farthing meant to be firm about it, and he got as far as "Dear."', 'Your shell is in the safe. When it is quiet, we can hear the sea in there. We have both moved our desks.'],
  'letter.35': ["It's eleven feet. I've measured it. Today I sharpened a pencil on his side of the room, which is a start.", "I never said that I liked it. I've been through my letter, and it isn't in there anywhere. How did you know?", "I did the first four notes, not looking at him. He dropped a ledger. I'm waiting to see if it comes round again."],
  'letter.79': ['We looked under K, and there was a kettle there already. You will have to be Not Mr. House until it sells.', "Mr. House has written to say that he isn't you, either. It's the friendliest letter that we have ever had from him.", "We each wrote one down, and changed papers. They were the same. We're too shy to say. It's Not Mr. House, for now."],
  // H. Padgett
  'letter.42': ["How do you mean, when it's out? I've been through the Board's instructions, and there isn't an out.", "That's very kind. But how do you mean, moved? It's a wall. I have it down here as a wall.", "I'll look out for it. The form has only got miles on it. I've put a small c in the margin, for corner."],
  'letter.57': ["I've tried that. It came to eleven inches. It's the only figure that I've ever been sure of.", 'I signed for the big one. It was under water by then, so nobody could say that I was wrong.', 'I\'ve tried "about" on the Board. They have written to ask, about what?'],
  'letter.91': ["I came on Thursday, and I did knock. You were out. I measured your step. It's seven inches. I went away quite happy.", "I've been back to where I lost count. My sandwiches were still there. So it has been a success already.", "I've put one down, and had my lunch on it, so that I'll know it again."],
  // Cora Vane
  'letter.48': ["Not in here. It's so quiet that I can hear the ledger. I've shut it, and opened it again, and it still says sixty years.", 'Underneath what? I turned your letter over, in case it went on.', "And had you? I only ask because I've been here for nine days, and nobody has asked me."],
  'letter.63': ["Is that with the pan, or without it? There's a box.", "I've put, \"Fault: not mentioned.\" There wasn't a column for it, so I've ruled one.", 'Mr. Harbottle says that when a bell goes quiet, somebody has generally put it down. Then he went to see to his beans.'],
  'letter.97': ['The back of what? I\'ve looked on the back of the ruler. It says, "C. Vane, temporary." I\'d forgotten that I put that.', "I've sharpened one. I've laid it on the page, to see how it looks. It looks like somebody who's just gone out.", 'She had three, and said that they were stale, and were there any more. I think that we may be getting somewhere.'],
  // the one before you
  'letter.3': ["So that's me closed. I thought that I'd mind it more. What did she do with the form? No. I expect it's filed.", "Stop trying. It comes on a day when you're thinking about something else, and you get home, and your leg's dry.", "Has it? Don't tell me which way. I'd like to have it to wonder about, on the way to work."],
  'letter.36': ["Thank you. I've pinned it up by the front door. They think it's trains.", "I read that on the stairs, and I had to sit down where I was. Just off the steps. I know which one's wet.", "I was going to write back and say, what nonsense. It was a quarter past four, and I had my coat on."],
  'letter.81': ["I'd had the green at the bottom. No wonder it wouldn't come.", "We've four teapots at work. It's the third one. I make the tea now. They think that I'm being helpful.", "It's on the mantelpiece, against the clock. I'm asked who it's from. I say, it isn't the letter, it's the envelope."],
  'letter.110': ["I'd forgotten the dent! That was me. I dropped it down the steps, my first week. I've been out and dropped this one.", 'No. Quite right. I would not have told you, either. ... Is it the left?', 'Four years, and that never crossed my mind. I should think that bucket was glad to see you.'],
  // Mrs. Grice
  'letter.53': ["Everybody is somebody's cousin. It's how they get in. I shall write again when I have thought of a way round you.", 'It is thirty-one feet, with carts in it. I have not crossed it since the business of the awning. I should need a hat.', 'Then you know how it is. One lies there with the window shut, and it comes in just the same.'],
  'letter.89': ["Then she shall have it, washed. And I don't send back an empty tray. I wasn't brought up by Tolleys.", 'I have had my breakfast standing up for twenty-six years, and there has never been a cross word.', 'They were very good. I have told nobody else. Kindly burn this.'],
  // one or two each
  'letter.7': ['The committee accepts this, and has written to the tide. It has not replied, but it was very prompt on Thursday.', 'We are glad to hear it. We stand up for it, too. Mrs. Ormerod does it with a ladle.', 'We saw you! Or else it was a post. The committee has voted, and it was you.'],
  'letter.11': ["I knew it. I said to my husband, that's somebody who was looking out of a window.", "No, thank you. We've had straight ones. I couldn't tell you what became of them.", "Then I'll say. It had new string on Tuesday. It's on the sill, next to the clock, and it can see the road."],
  'letter.15': ["What's he eating? If it's buns, that isn't eating, that's holding a bun. See to it.", "That's it all over. I had eight years of that. Tell it that I'm not impressed, and then write and tell me what it did.", '"VERY"? What in blazes happened? Don\'t say that it was nothing. I know what he\'s like with a "very."'],
  'letter.19': ["I'm so glad. It was a brown one. I've told my sister, and we had the good cups out.", 'Nobody has ever said that to me. I have put your letter in the drawer, with my certificate for swimming.', "That is very kind of you. I've got as far as the bag. It's packed, and by the door. I walk round it."],
  'letter.20': ['One word was asked for, and one word has come. This has not happened before. People have been in from other floors.', 'Is that the whole of it, or did the rest fall out? I have been through the envelope twice.', 'It has arrived. If anybody asks, I am away from my desk. I am not. I am on the second sheet.'],
  'letter.23': ["That's what I said! I said it's BUDGING! The cook says it isn't, but he's never even gone and looked.", "She hadn't got an orange. She did it with an onion. I cried, but that was the onion.", "Don't you get there first. I mean it. You've got to wait for me."],
  'letter.44': ["I did knock, just now. I did it on the post, so as not to wake you. It's late. It's very late. There.", "That'll be Gerald. He gets into everything. If it coughs, that isn't the letter.", "Like an eye that's shut. When you turn over, it goes a bit less dark. I don't know how you do that."],
  'letter.58': ["Good. Leave them there until you've finished reading this. That's it. You can get up now.", "Nobody's asked me that since the baby came. I'm all right. I'm third tallest. The baby's just loud.", 'I know. Your writing\'s too small. I didn\'t say, because you were being nice. Is he well, though?'],
};

/** what Pell says when handed an outgoing letter, up to 90 characters. She never reads them. (She has read them.) */
export const PELL_POST: string[] = [
  "I don't read them. I weigh them. This one's heavier at the end.",
  "There's no \"e\" in \"truly.\" I only mention it. I haven't looked.",
  "Are you sure about the ending? ... The end of the envelope. It isn't stuck down.",
  "Rule four. What's in it is between you and them. Rule five. I'm in between.",
  "Out with the tide. You needn't stand there watching. It knows the way.",
  "You've put the stamp on straight. That's half of it. The other half's none of my business.",
  'The ink was wet, so I blew on it. I had to see where to blow.',
  "They'll be pleased. ... With post, I mean. People are. In a general way.",
  "Who's it to? No, I can see who it's to. That's the side that I'm allowed.",
  "I held it up to the light, to check the stamp. It's a very kind stamp.",
  'If they ask me what you said, I shall say that I don\'t know. I\'ve practiced.',
  "Short. Good. Some people go over the page. I can tell from the fold.",
  "It wasn't sealed. Well, it was. But I could see that it hadn't been sealed for long.",
  "I've put it at the top of the bag. It'll like to see where it's going.",
  "That's a very firm dot, on the last line. I felt it through the paper.",
  "I've carried letters that I've thought about for years. From the outside.",
  "No, I don't wonder. I've thirty others in here that I'm not wondering about.",
  "You might have asked after the knee. If there's a knee. I wouldn't know.",
  'Give it a few days before you go and stand at the gate. It puts me off my stride.',
  "You've crossed something out. I'd have left it in. I expect. Whatever it was.",
  'Hm? No, I was looking for the address. It turned out to be on the front.',
  "It's a letter, not a loaf. You can let go of it.",
  "One stamp. It'd carry twice that. I'm only saying, you had room.",
  'Going, going, posted. That\'s it. You can\'t have it back. I\'d have said, if it was wrong.',
];

/** what stands written on the envelope while the ink dries, up to 60 characters. Any of them suits any letter. */
export const ENVELOPE: string[] = [
  'By sea. Mind the corners.',
  'If it is damp, it was damp when it left.',
  'To be opened sitting down.',
  'Please forward. If there is no forward, try left.',
  'Contents: one letter. The sand is extra.',
  'Not urgent. But today, if you are passing.',
  'Do not bend. It has been bent.',
  'The smudge is mine.',
  'If undelivered, read it to whoever is there.',
  'From the Tide House. The blue door.',
  'This way up, as far as anybody knows.',
  'Stamp paid for. The postmistress watched.',
];

// ---------------------------------------------------------------- when nobody wrote back
// Lines in the .txt files that take an answer for granted, and wording for them that is true either way. With a reply, the lines above are used instead.
// letter.4   title: A robin
//        0   I thought that I'd write again. I hadn't allowed for that. I've had to ask the relief boat for more stamps.
//        1   Nobody has come for the button, so I've kept it. It's red. I have sewn it on, and I look like a robin.
//        2   I never said what's here. There's water, and then a line, and then all the rest of it. Sundays, a ship.
//        3   There's nobody else, to speak of. There's a gull. We aren't close.
// letter.5   0   Dear Mr. House. No camel has come. We are very sorry. It happens more often than you'd think.
// letter.16  0   Fog, eleven days. I've read everything I have here, in order, and then I read it in the other order.
//            1   The almanac is better backward. You get Christmas first.
//            3   Nobody ever mentions yours. I asked the relief boat about it, and they told me about the weather.
// letter.40  1   But I've been standing at the bottom of my steps, and I worked it out again on the back of my hand.
// letter.57  0   I'm told that it depends on the tide. The Board hadn't mentioned a tide.
// letter.58  0   Dear Father Christmas, care of the Tide House. I got an answer. I haven't shown anyone. They'd ask what I wanted.
//            1   It says that you're well. It didn't say about your feet. I think you should sit down more, with a job like that.
// letter.63  0   I haven't heard from you, and I quite see why. It can't be easy, being asked how you lose a street.
// letter.73  0   I asked about a bell, and your postmistress wrote back about a saucepan. I'm new here, but I do know a saucepan.
// letter.74  0   Sir or madam. I had room on the map for one word. I asked the cormorant for one word. She has sold me four sides.
// letter.75  0   Dear Madam. I have had no answer from you. That is exactly what a Tolley would say.

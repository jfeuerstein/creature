// Birthdays, and the small dates that nobody rings a bell for. The twelve big ones are YEAR in sim/long.ts, and none of these is on one of them.
// Months are 1 to 12. Every line has to be true on any day of the story, first year or fifth, so nothing here leans on a scene or gives one away.
export interface Birthday { m: number; d: number; morning: string; eve: { who: string; t: string }; hello: [string, string]; given: string; none: string; others: { who: string; t: string }[] }

export const BIRTHDAYS: Record<string, Birthday> = {
  pell: {
    m: 1, d: 6, morning: "It is Pell's birthday. It came second class",
    eve: { who: 'ines', t: "Pell's birthday tomorrow. She'll say she wants nothing. She's told me so three times." },
    hello: [
      "One card. It's from me. I post it every year, to see that the service is working.",
      '"Many happy returns," they all say. Returns are a separate form. Nobody\'s filled one in.',
    ],
    given: "Right. Who's it to? ... It wants a name on it, or it can't go anywhere. ... Oh. Oh, I see. It isn't going anywhere.",
    none: "Yesterday? I got right to the bottom of the parcels. There's a floor. I'd forgotten.",
    others: [
      { who: 'wick', t: 'It is Miss Pell\'s birthday. She asked me to log it as "some post." I have put both.' },
      { who: 'smalls', t: 'We sang her the song. All of it. She said it was overweight, and let it go anyway.' },
    ],
  },
  wick: {
    m: 11, d: 24, morning: "It is Wick's birthday. He has it as ordinary",
    eve: { who: 'pell', t: "It's Wick's birthday tomorrow. He won't say so. He'll give you the height of the tide." },
    hello: [
      '"Two gulls. One egg. One year older." I have put them in order of importance, keeper.',
      'A lobster does not get old, keeper. He gets a larger hat.',
    ],
    given: 'One pot, received from the keeper of the Tide House. ... I generally write "Ordinary" after that. ... Not today, I think.',
    none: 'Yesterday was entirely ordinary, keeper. With a second egg.',
    others: [
      { who: 'ines', t: "I've put a pastry hat on Wick's pie. He'll eat round it. He's got last year's in a drawer." },
      { who: 'bram', t: "I sang up at Wick's window. Not loud. You don't want to put a fellow off his log." },
    ],
  },
  ines: {
    m: 3, d: 8, morning: "It is Ines's birthday. You will be fed",
    eve: { who: 'wick', t: "It is Ines's birthday tomorrow. She will deny it, with a ladle." },
    hello: [
      "My birthday? So it is. Sit down. What'll you have?",
      'They wanted to cook for me. I let them get as far as the onion.',
    ],
    given: "That'll do for the sugar. ... Not for the café? For me? ... Well. I'll have to think what I like.",
    none: 'Every bowl came back scraped on my birthday. What more would I want? Sit down.',
    others: [
      { who: 'sepple', t: "I've hemmed a tea towel for Ines. One tea towel. It took me a week." },
      { who: 'quill', t: 'I wished Ines a happy birthday, and got soup. Footnote: I have wished it three times.' },
    ],
  },
  sepple: {
    m: 7, d: 3, morning: "It is Mr. Sepple's birthday. He is pink",
    eve: { who: 'smalls', t: "It's Mr. Sepple's birthday tomorrow. There's a special color. You have to be quick." },
    hello: [
      "One doesn't count, my dear. One lets out the waist and says nothing.",
      'Several people have wished me joy, and then looked at my face. What is it doing?',
    ],
    given: "Don't tell me the color. Let me. ... Smooth. Then a wobble, and then somebody took a breath. ... Oh, it suits me.",
    none: "Such a restful birthday. I was one color from noon until supper, I'm told.",
    others: [
      { who: 'bram', t: "Went and shook Sepple by the hand. Then the next one. It's most of a morning, done right." },
      { who: 'otto', t: 'Sent Sepple a flat stone. For his cloth. So it stays.' },
    ],
  },
  quill: {
    m: 5, d: 18, morning: "It is Dr. Quill's birthday. See footnote",
    eve: { who: 'pell', t: "Dr. Quill's birthday tomorrow. I've written her card. I've had the spelling looked at." },
    hello: [
      "I don't keep birthdays. Footnote: I have put out a second cup.",
      'My age is written in rings, on my jaw. Footnote: nobody is to look.',
    ],
    given: 'Things arrive on me. Spoons. Hats. One is polite about it. ... But you brought this. On purpose. ... I have no footnote.',
    none: 'I spent my birthday with the best company on this coast. Footnote: a whelk.',
    others: [
      { who: 'smalls', t: "We gave Dr. Quill a bow. You don't have to tie it on. You just throw it." },
      { who: 'sepple', t: "I gave Dr. Quill a hatpin. It's in there somewhere. One wishes her joy of finding it." },
    ],
  },
  bram: {
    m: 8, d: 27, morning: "It is Bram's birthday. He has mentioned it",
    eve: { who: 'hobb', t: "Bram's birthday tomorrow. He's told me. He's told me what I'm giving him." },
    hello: [
      "I don't want a fuss. I've written down where everybody's to stand.",
      "Another year, and never once wet. Well. Not what I'd call wet.",
    ],
    given: "How much? ... No, go on. How much? ... Nothing? You can't say nothing. I've nowhere to go from there. ... Thanks.",
    none: 'My birthday? Packed. Standing room only. I stood, mostly.',
    others: [
      { who: 'ines', t: "I've done Bram a cake the size of a boat. He's asked me if it's dry." },
      { who: 'smalls', t: "Bram told us how old he is. He told us all different. We're adding it up." },
    ],
  },
  june: {
    m: 4, d: 24, morning: "It is June's birthday. No, not in June",
    eve: { who: 'smalls', t: 'It\'s June\'s birthday tomorrow. We said, but it\'s April. She said, "Is it?"' },
    hello: [
      'I started a few times. This is the one that took.',
      "Do you go up a year all at once? I've only done my edges.",
    ],
    given: "Oh. It's got an inside. You can see straight through mine. ... I'm going to keep something in here, and not tell anybody.",
    none: 'I had my birthday with the lamps. Gerald went first. It went on quite late.',
    others: [
      { who: 'pell', t: "June gave me three dates of birth. I've taken the one with the least water on it." },
      { who: 'wick', t: 'I sent the light round once more for June. It is as near as I can get to a card.' },
    ],
  },
  hobb: {
    m: 2, d: 23, morning: "It is Hobb's birthday. It came out level",
    eve: { who: 'sepple', t: "It's Hobb's birthday tomorrow. One makes no fuss. One stands nearby, holding something." },
    hello: [
      'I mark it on the door frame every year. Same height as last year. Good.',
      'Desmond remembered. I could tell. He stayed exactly where he was.',
    ],
    given: "Flat underneath. Out by an eighth, just here. ... That's your thumb, that is. ... Right. I'll make the shelf out by an eighth.",
    none: "Quiet one, my birthday. Made a stool. It doesn't rock. That's me suited.",
    others: [
      { who: 'bram', t: 'I was going to sing for Hobb. They gave me six nails to hold. In my beak.' },
      { who: 'pell', t: 'I took Hobb a card. Sixteen steps. They said, "Seventeen." So I went back and did it again.' },
    ],
  },
  otto: {
    m: 1, d: 23, morning: "It is Otto's birthday, at low water only",
    eve: { who: 'hobb', t: "Otto's birthday tomorrow. It was on the form for the house. He'd rubbed it out." },
    hello: [
      'Who told you? I only told the wall.',
      'Had a think about it. Then there was a stone wanted moving, so I did that.',
    ],
    given: "Hold on. Let me get the sand off my hands. ... No. More than that. ... Right. I'm ready now. Give it here.",
    none: 'Good one, yesterday. Long ebb. Nine stones in, and nobody stood on me.',
    others: [
      { who: 'smalls', t: 'We wrote HAPPY BIRTHDAY in the sand for Otto. He came up through the B.' },
      { who: 'ines', t: "There's a plate out on the wall for Otto. Two helpings. He'll say thank you to the wall." },
    ],
  },
  smalls: {
    m: 6, d: 9, morning: "It is the Smalls' birthday. You may hear it",
    eve: { who: 'ines', t: "The Smalls' birthday tomorrow. I've made the cake round. Last year there was a corner." },
    hello: [
      "It's Dot's first. Then you have to wait nine minutes, and then it's ours.",
      "We're having one wish between us, so it's quite a big one. It might need a boat.",
    ],
    given: "You can't share a pot. You'd each get a bit of hole. ... So we'll just all have all of it.",
    none: 'We had soup with a candle in it. It went out, and it was still the best soup.',
    others: [
      { who: 'wick', t: "One shout at nine, and another at nine minutes past. It is the Smalls' birthday." },
      { who: 'pell', t: "A card each for the Smalls. I handed them over all at once. There'd have been words." },
    ],
  },
  // She is only here on Wednesdays, and so is this: October 13 is one in 2027. In other years it belongs on the first Wednesday from then.
  // Her "none" is written to be heard a week later.
  marguerite: {
    m: 10, d: 13, morning: 'Marguerite has brought a birthday with her',
    eve: { who: 'ines', t: "Marguerite's birthday tomorrow. She moves it to a Wednesday. That's her day here, see." },
    hello: [
      "Forty harbors, forty birthdays. I do well for buns. This is the real one. Keep it quiet.",
      "Don't wish me many. Wish me dry.",
    ],
    given: "I'd get nine for this. ... Twelve, in Port Lorne. ... No, not there, that's the stock. Under my seat. Where it's dry.",
    none: 'My birthday? Three umbrellas sold, and a free bun. I came out ahead.',
    others: [
      { who: 'bram', t: "I let Marguerite win, for her birthday. She says she'd won anyway. We're going over it." },
      { who: 'sepple', t: "I made Marguerite a cape. It doesn't do up. She'd only stand there holding it open." },
    ],
  },
};

/** Days with a name and no occasion. One line each, and only from people who have turned up. The moving ones sit on a fixed date. */
export const SMALL: { m: number; d: number; morning: string; say: { who: string; t: string }[] }[] = [
  // Pancakes. The date wanders, so nobody says which day of the week it is.
  { m: 2, d: 9, morning: "There's batter on the wind. Somebody has started early", say: [
    { who: 'ines', t: "Last of the eggs, last of the butter, so it's pancakes. Plate out. Higher." },
    { who: 'smalls', t: "We tossed one, and it didn't come down. We're waiting. It might be tomorrow." },
    { who: 'bram', t: "I've tossed one clean over the café. Nobody's to go round the back." },
    { who: 'hobb', t: "Eight inches across, and dead flat. I ate it. I could've used that." },
  ] },
  // Everybody knows what day it is. Nobody is going to be the one to say.
  { m: 2, d: 14, morning: 'Several people are out early, not carrying anything', say: [
    { who: 'pell', t: "Eleven cards, and not a signature between them. I know the handwriting. I'll say no more." },
    { who: 'ines', t: "Somebody's left a flower in my ladle. I've had to stir with the other one." },
    { who: 'sepple', t: "I went out early, for the air. I saw nobody. What color is that? No, don't say." },
    { who: 'wick', t: 'There was a snowdrop on my stair, keeper. No name. I have entered it under weather.' },
    { who: 'otto', t: "Shell on my wall this morning. Set down careful. The tide doesn't do careful." },
  ] },
  { m: 2, d: 29, morning: 'There is an extra day. Nobody knows who left it', say: [
    { who: 'wick', t: 'The almanac owed us four quarters of a day, keeper. I have checked the change.' },
    { who: 'hobb', t: 'Spare day. You should always cut one over.' },
    { who: 'pell', t: "There's no pigeonhole for today. I've propped it up on the end." },
    { who: 'smalls', t: "It's an extra one, so it doesn't count, so we've had cake for breakfast." },
  ] },
  { m: 3, d: 28, morning: 'The clocks went forward in the night. The sea did not', say: [
    { who: 'wick', t: 'The sea does not change its clocks, keeper. I have set mine to agree with the sea.' },
    { who: 'ines', t: "It's gone seven, or it's gone eight. It's porridge either way." },
    { who: 'bram', t: "Somebody's had an hour off me. I was asleep. That's how they get you." },
    { who: 'pell', t: "An hour's gone missing, and they all come to me. I've given them the form." },
  ] },
  { m: 4, d: 1, morning: 'It is the first of April. Look in both boots', say: [
    { who: 'smalls', t: "There's a whale behind you. ... There isn't. ... There was, though, till you looked." },
    { who: 'pell', t: "Some of this morning's parcels were giggling. I charged them by weight." },
    { who: 'wick', t: 'I was told that the sea had been stolen. I went and looked. One does not like to assume.' },
    { who: 'quill', t: 'I was brought a new species. Footnote: it was a sock, with eyes. I have given it a page.' },
    { who: 'bram', t: "Nobody's caught me yet. What's that on my back? No, don't tell me. Is it wet?" },
  ] },
  { m: 5, d: 1, morning: "It's the first of May. There is a flower in your keyhole", say: [
    { who: 'smalls', t: "You wash your face in the dew, and then you're beautiful. We've done it. We're waiting." },
    { who: 'ines', t: "It's May, love. You can take one layer off. One. I'm watching." },
    { who: 'sepple', t: "The Smalls wanted ribbon, to go round a pole. I asked for the pole's waist." },
    { who: 'quill', t: 'I was up at dawn, to hear the birds. Footnote: I was what they were shouting about.' },
  ] },
  { m: 6, d: 24, morning: 'Midsummer morning. The sun got up before anybody', say: [
    { who: 'june', t: 'It was only dark for about one lamp. I let Thursday have it.' },
    { who: 'wick', t: 'The days turn back from here, keeper. I would not mention it to the Smalls.' },
    { who: 'smalls', t: 'If you stay up all night, you see the fairies. We saw Bram, in a nightcap.' },
    { who: 'ines', t: "Everybody's been up since five, and wants breakfast twice. So I've made it twice." },
    { who: 'otto', t: "Wall's still warm from yesterday. Never got round to cooling down." },
  ] },
  { m: 7, d: 15, morning: "If it rains today, it'll rain for forty days. So they say", say: [
    { who: 'wick', t: 'I have looked up the forty days, keeper. It has happened once. I had left a window open.' },
    { who: 'bram', t: 'Forty days? Who agreed to that? I never signed anything.' },
    { who: 'pell', t: "I've forty days of oilcloth put by. If it stays dry, everybody gets a tablecloth." },
    { who: 'ines', t: "It can rain or it can not. I've forty dinners to do either way." },
  ] },
  { m: 9, d: 6, morning: 'First day of school. Some hats go by, very slowly', say: [
    { who: 'smalls', t: "We learned everything. We've got to go back tomorrow, for the rest." },
    { who: 'sepple', t: "I let every hem down an inch. They'll want another by Thursday. I've left the thread in." },
    { who: 'pell', t: 'The Smalls have written out their address. It goes on as far as "The World." I can\'t fault it.' },
    { who: 'ines', t: "I packed them a lunch. They'd finished it by the corner. I've run after them with another." },
    { who: 'bram', t: 'I never went. I picked it all up on the water. Near the water.' },
  ] },
  { m: 10, d: 3, morning: 'The wind has been in an orchard. You can smell which way', say: [
    { who: 'ines', t: "Apples. Everybody gets two. One's to eat, and one's to forget in a pocket." },
    { who: 'hobb', t: 'I keep mine an inch apart. If they touch, they talk.' },
    { who: 'smalls', t: "You get it out of the bucket with no hands. We're fish. It wasn't fair on anybody." },
    { who: 'pell', t: "Somebody's posted an apple. Stamp straight on the skin. It's the right stamp. Off it goes." },
    { who: 'otto', t: 'Good shape, an apple. No use in a wall.' },
  ] },
  { m: 10, d: 25, morning: 'The clocks went back in the night. You have an hour over', say: [
    { who: 'wick', t: 'They have returned the hour, keeper. It is the same one. I had marked it.' },
    { who: 'bram', t: "They sent my hour back. It's been used." },
    { who: 'ines', t: "There was an hour extra today. It's gone in the stew." },
    { who: 'june', t: "It gets dark at a different o'clock now. It doesn't know. I haven't told it." },
    { who: 'smalls', t: 'We stayed up to see the hour happen twice. We were asleep for both.' },
  ] },
  // A fire on the sand, for burning up the bits. The solemn one is in December.
  { m: 11, d: 5, morning: 'The heap of wood on the beach is taller than it was', say: [
    { who: 'hobb', t: "That heap's nine foot, and leaning. I've shored it up. They're only going to burn it." },
    { who: 'wick', t: 'I have had to signal to three ships that we are not on fire, keeper. We are only having one.' },
    { who: 'ines', t: "There's potatoes in the bottom of it. Take a stick, and don't come back with a stone." },
    { who: 'bram', t: "Lovely thing, a fire. It's the exact opposite of what's next to it." },
    { who: 'june', t: "Some of the sparks were trying to be stars. I didn't like to say. They were doing so well." },
  ] },
  { m: 12, d: 1, morning: 'First of December. The year has got its slippers on', say: [
    { who: 'pell', t: 'First of the month, and everybody has remembered that they have an aunt.' },
    { who: 'smalls', t: "It's twenty-four sleeps. We tried to do two last night, to get ahead." },
    { who: 'ines', t: "The puddings are made. Nobody's to look at them till the twenty-fifth. I'll know." },
    { who: 'wick', t: 'I have gone over to the winter ink, keeper. The other sort freezes at the sevens.' },
    { who: 'marguerite', t: "First of December. Everything's gone up by one. That isn't greed. That's tinsel." },
  ] },
  { m: 12, d: 24, morning: "It's the twenty-fourth. Everybody's curtains are shut", say: [
    { who: 'smalls', t: "We left Father Christmas a bun. Then it was half a bun. Now it's a note." },
    { who: 'wick', t: 'I have had to warn shipping, keeper. One sleigh, from the north, showing no lights.' },
    { who: 'pell', t: "Last post is at noon. I say so every year. I'll be going round again at nine." },
    { who: 'ines', t: "Out of my kitchen. No, come in, hold this. Don't look at it. Now get out." },
    { who: 'sepple', t: "I can't stop. If anybody asks, I'm making curtains." },
    { who: 'june', t: 'I did the lamps early. Gerald wanted to see who comes.' },
  ] },
  { m: 12, d: 25, morning: 'It is Christmas. Somebody is singing, and somebody is Bram', say: [
    { who: 'ines', t: "Happy Christmas, love. They're all the chair by the stove today. I've moved the stove." },
    { who: 'pell', t: "No post today. I've sat down. I've been sitting down for nearly a minute." },
    { who: 'wick', t: 'Not one sail, keeper. Everybody has got where they were going.' },
    { who: 'hobb', t: "Somebody's knitted me socks. Two. I've put the other one on Desmond." },
    { who: 'smalls', t: "We got an orange each. We're not eating them. We're having them." },
    { who: 'quill', t: 'I have a card from everybody. Footnote: they show from the street. I went out and looked.' },
  ] },
  { m: 12, d: 26, morning: 'The day after. There is pie, and then there is more pie', say: [
    { who: 'ines', t: "It's yesterday's, and it's better. You eat it standing up. That's the rule today." },
    { who: 'hobb', t: "Four toys in for mending already. That's how you know they were liked." },
    { who: 'pell', t: "They've started on the thank-yous. You can tell by how short they are." },
    { who: 'bram', t: "I'm having a sit. Nobody's to float anything." },
    { who: 'otto', t: 'Quiet. Hear that? ... Nor me.' },
    { who: 'sepple', t: 'Seven waistcoats in, to be let out. Nobody is to blame. It was the pudding.' },
  ] },
  // A save that begins on December 28 has this as its fourth day. Mr. Sepple's is for the years after that: he turns up on the eighteenth.
  { m: 12, d: 31, morning: "New Year's Eve. You are down to the heel of the year", say: [
    { who: 'pell', t: "Post it today and it gets there next year. I've had two people ask for their money back." },
    { who: 'wick', t: "I have one line left in this year's book, keeper. I have been saving it since October." },
    { who: 'ines', t: "I don't send a year off hungry. It can't eat, so you'll have to. Sit down, love." },
    { who: 'bram', t: 'I ferried the old year out, last time. It never tipped.' },
    { who: 'hobb', t: "There's a new one coming in tonight. I've oiled the door." },
    { who: 'sepple', t: "I sew on every loose button tonight. One doesn't take an old thread into a new year." },
  ] },
];

# Calls made along the way

Why things are the way they are, newest first. The design doc says what the game is; this says where the build chose differently, or had to choose at all.

- **A second book for the second half of the year** (`src/sim/late.ts`). By July a daily player has met most of what lives here, and a list with 40 gaps in it is not a reason to come back. Dr. Quill offers three slips of paper: pick one animal doing one thing, go and see it, and it becomes a page. You choose what the week is about.
- **The old street gets lived in again.** Opening 24 doors was the whole story and then the rooms stood empty. Leave a pot in one and somebody from the sea moves in; who depends on the pot. They are called on, and they put something out for you.
- **The lighthouse window is what glass is for.** Late in the year players had thousands and nothing to want. Each pane costs more than the last, holds an animal you choose, and goes over the hill as light every night afterward. The last one is June.
- **A year has eight looks, not four** (`Cal.half`). Animals keep the real solstices, because that is when they arrive; trees, porches and lamps change every six weeks, so a player never looks at one village for a quarter of a year.
- **Breakfast is a choice.** Food used to be one button with one effect. Now there are three dishes a day out of twenty, each good for a different sort of day.
- **One fish each tide is a good deal longer than the others**, and only takes the bait it likes. Fishing had become a thing to finish. What you lack can be had from the tin on the post, for glass.
- **An animal you know is met as somebody you know**: how much it has grown, how long it has been, that it once got away from you. A fish you have had many times goes back with one line and no card.
- **Neighbors ask twice in different words**, and not for the same kind of thing twice in a day. The second asking remembers the first.
- **The diary writes about people first.** It listed what you caught, and read like a receipt. Every scene now has one line in the keeper's own hand.
- **Something held in the hand is held** (`! hold`). A list, seven cards, a pencil: they were words in the narration, and the picture showed empty claws.
- **A known neighbor's birthday is a pot and a paper hat**, on a real date, said the night before.
- **Animals can be known by name.** Meet one well enough and it turns up again by itself, with its own habits, and is never kept.
- **The street under the water can be walked** (`src/scenes/under.ts`) once the diving bell works: the same twelve doors, from outside, on a day when nobody else could get there.
- **A bed and a touch for each sort of ground.** The close-ups shared one set and one gesture in too many places.

- **The same crab is not the same twice** (`src/content/odd.ts`, `src/render/odd.ts`). A player had met most of the animals they were going to meet that month by week five, and the shore started to repeat. Seventeen things can be going on with an animal (carrying eggs, just out of its old shell, half blue, asleep, living in a teacup), 320 pairs in all, each with its own line. They sit on the rules of the close-up instead of replacing them, they pay a little, and the log keeps an album per animal. They are never needed for the Book.
- **Rowing out is for looking** (`src/scenes/voyage.ts`, `src/sim/sea.ts`). The boat used to be fishing with a different camera. Now one trip in three or so has something out there once: a few strokes, and then you keep still and it goes on. The first trip is always the village, seen whole and lit, because that is the moment the five pieces of a boat were for. Finishing the boat offers it on the spot.
- **A house number comes ashore before its door does.** There were up to three weeks between one doorway and the next with nothing to say that another was coming. The number, one line about who polished it, and the number of days left do that. They hang on the harbor wall in order.
- **The second low water of the day opens for everybody by the end of the third week.** It was behind a machine most players finish in the third month, and nobody was told about it.
- **Weed heaps are dressed, not modeled**: dye, stretch and two to four things sticking out, from the day's seed. Three heaps in a row looked copied.
- **Photographs are taken at the best moment, not at the end.** A whale's tail is up for two seconds.
- **The month is laid out in pictures** on the first of the next, and the year at the end of it, from the photographs the player took.

- **Something small is always for sale** (`src/sim/wear.ts`). Players had 278 glass and nothing to spend it on by day six, because everything in the game was a building. One hat and one other thing hang on a rail each day, from day two. They change nothing but how you look, and what people say to you.
- **Six hats cannot be bought.** They turn up on the rail after something you did, with your name on the slip. A shop where everything has a price stops being looked at.
- **The hats are Mr. Sepple's**, sent ahead of him in a crate with no name. He is color-blind and his slips say so ("I am told it is yellow") sixteen days before anybody meets him.
- **Something happens once** (`src/scenes/sights.ts`). By the second week a visit held only animals, and animals run out. Twenty-four small events each have a touch used nowhere else, are seen once, and are hinted at the night before.
- **Eight common animals are not in the Book**, because Dr. Quill left them out for being common. They are collected all the same, in her margins, and do not count toward the 365. Four of them are kin to a neighbor, which breaks the rule below on purpose: she is embarrassed about it.
- **People act their scenes out.** Every scene has directions (`! act`, `! prop`), so that a crab stuck in a bucket is a crab in a bucket and not a sentence about one.
- **The camera is a director, not a follower**: it frames whoever speaks, keeps the two of them on screen, and hides what stands in the way.
- **A favor is asked at the end of a neighbor's story, not on the next visit.** In the first weeks everybody has a story to tell, and the favors behind them were never heard.
- **Sitting on the bench does nothing, properly.** The keeper sits down, and once a day somebody comes and sits there too.
- **Weather is allowed into the close-ups.** It used to stop at the edge of the pool.

- **A birthday is a thing you do, not a line somebody says** (`src/scenes/cake.ts`, `src/sim/party.ts`). Judges reached Pell's birthday in the second week and found a crown and a sentence. It is the first date most players meet, so it got a tent, a cake and a song. The camera is close while you light, and pulls back when they sing, so that everybody turns out to be there.
- **The keeper's birthday asks for a day and a month, and never the year.** It is kept in the save, on the phone, and leaving it blank costs nothing.
- **You can always walk home.** `openWays` in `src/scenes/shore.ts` narrows whatever stands in a passage until there is a way through, and `tools/walks.js` walks to everything on the map from six places. The birthday tent has poles but no walls: you push in under the cloth.
- **Doors on the old street answer when you knock**, even when nobody has got that far. A door that does nothing reads as a bug.
- **Late glass has somewhere to go.** A daily player had thousands left by the last month. Lamps across the bay go up by twenty each time, one a night, and Miss Tew's paintings have no last one.
- **One large thing begins at a time.** Three of the late systems could open on the same morning, and each spoiled the others.
- **Seven full pages is seven whenever they come.** The page gifts count days, not days in a row.
- **The gull gets a share.** With two things in every heap and one for her, a heap holds a choice, and what she carries off comes back.
- **The tideline is four kinds of thing, each opened its own way** (`src/scenes/tideline.ts`). Judges liked what was in the weed heaps and were tired of pulling at them by the third day. A crate wants patience, a barrel wants rhythm, a net wants circles. What a day gives in total did not change; `heaps()` in `plan.ts` only decides what it is packed in.
- **The old street has houses, not doors.** It is where 24 stories and the end of the year happen, and it used to be doorways standing about on sand. Now there are cobbles, floors and a kettle still on the range (`art/oldtown.py`). Every door and pool must stay reachable on foot, so walls stop short where a pool is near.
- **What the text says is there is there.** The tide board shows this week's waters and a line for how tall you are, because Wick says he drew them. When a line and a picture disagree, one of them is a bug.
- **You choose a face on page one, and can change it at any mirror** (`src/content/face.ts`, `src/ui/wear.ts`). Colors no person has are on the same row as the ones people do.
- **Arranging the street shows the change on the street**, with the camera there, because choosing a color from a list was choosing blind.
- **After a talk closes, taps are ignored for under half a second** (`hush1` in `src/ui/ui.ts`). The button that talks to a neighbor sits where the last line was tapped away, and one tap too many started the talk again.
- **People wear what happened to them** (`src/scenes/wear.ts`). A story that ends in a sentence is forgotten; Pell carrying the player's own pot around for the rest of the year is not.
- **Two of the twelve dates are played, the others are attended.** Lighting candles and shouting at tubs were already in the writing. The rest are short, and a forced game in each would have made a chore of the calendar.
- **The order book offers three pieces a week, not a catalog.** With everything on sale from the start, players bought the cheapest and stopped looking.
- **A locked thing, a thing you are saving for and a thing you can buy look different** on the works sheet. In the first version all three were gray.
- **A season's animals arrive over its last seven weeks before it starts**, one at a time (`LEAD` in `src/sim/plan.ts`), so late winter is not empty and the first of March is not a flood.
- **Memory is given back when a scene closes** (`sweep` in `src/render/models.ts`). iPhones reload a page that grows too large, and that would cost a player their place.
- **A weekday condition on a scene gives up after nine days**, so somebody who only plays at weekends is never stuck behind a Monday.
- **The game opens on a stone, not on a speech.** The first version had seven lines of dialog before the first touch. Now a new player lifts a stone and meets a crab, and only then does anybody talk.
- **The thing you found stands on its card and turns.** The first cards covered the animal you had just met. The picture is drawn from the model, ten poses a second.
- **Neighbors drift between two to four spots** in a tide and stop when you come near. Standing still all day made the street look like a shop window.
- **The last night is staged on the steps**, and the door-by-door choice is one page of things to chalk, not 24 questions. What you chalk stands in the village afterward; what you leave grows anemones on the old street.
- **Finds and machine parts are rationed by date, not only by luck** (`findsBy`, `partsBy` in `src/sim/plan.ts`), and two quiet days are always followed by something. Pure chance left stretches with nothing new in them.
- **A visit has its own clock** instead of the real tide's. Real low water moves through the night and would lock out anybody with a job. Tide strength, moon, season and weekday are real.
- **WebGL2, not WebGPU.** It runs on every iPhone that can install the game, and the clay look does not need more.
- **No vibration.** Safari does not offer it to web apps. Weight has to come from motion, shadow and sound.
- **Backup code in Settings.** iPhones keep a Home Screen app's storage apart from Safari's and can clear it, so the save can be copied out as text.
- **Sea glass is the only money** and nothing you can buy makes the animals easier to find. Upgrades change how many things you can keep and how far a visit reaches.

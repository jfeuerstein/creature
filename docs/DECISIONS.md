# Calls made along the way

Why things are the way they are, newest first. The design doc says what the game is; this says where the build chose differently, or had to choose at all.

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

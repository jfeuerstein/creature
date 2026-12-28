# Calls made along the way

Why things are the way they are, newest first. The design doc says what the game is; this says where the build chose differently, or had to choose at all.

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
- **The last night is staged on the steps**, and the door-by-door choice is one chalked list, not 24 questions. What you chalk stands in the village afterward; what you leave grows anemones on the old street.
- **Finds and machine parts are rationed by date, not only by luck** (`findsBy`, `partsBy` in `src/sim/plan.ts`), and two quiet days are always followed by something. Pure chance left stretches with nothing new in them.
- **A visit has its own clock** instead of the real tide's. Real low water moves through the night and would lock out anybody with a job. Tide strength, moon, season and weekday are real.
- **WebGL2, not WebGPU.** It runs on every iPhone that can install the game, and the clay look does not need more.
- **No vibration.** Safari does not offer it to web apps. Weight has to come from motion, shadow and sound.
- **Backup code in Settings.** iPhones keep a Home Screen app's storage apart from Safari's and can clear it, so the save can be copied out as text.
- **Sea glass is the only money** and nothing you can buy makes the animals easier to find. Upgrades change how many things you can keep and how far a visit reaches.

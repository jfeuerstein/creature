# Calls made along the way

Why things are the way they are, newest first. The design doc says what the game is; this says where the build chose differently, or had to choose at all.

- **The game opens on a stone, not on a speech.** The first version had seven lines of dialog before the first touch. Now a new player lifts a stone and meets a crab, and only then does anybody talk.
- **The thing you found stands on its card and turns.** The first cards covered the animal you had just met. The picture is drawn from the model, ten poses a second.
- **Neighbors drift between two to four spots** in a tide and stop when you come near. Standing still all day made the street look like a shop window.
- **The last night is staged on the steps**, and the door-by-door choice is one chalked list, not 24 questions. What you chalk stands in the village afterward; what you leave grows anemones on the old street.
- **Finds and machine parts are rationed by date, not only by luck** (`findsBy`, `partsBy` in `src/sim/plan.ts`), and two quiet days are always followed by something. Pure chance gave one player in six a dead fortnight.
- **A visit has its own clock** instead of the real tide's. Real low water moves through the night and would lock out anybody with a job. Tide strength, moon, season and weekday are real.
- **WebGL2, not WebGPU.** It runs on every iPhone that can install the game, and the clay look does not need more.
- **No vibration.** Safari does not offer it to web apps. Weight has to come from motion, shadow and sound.
- **Backup code in Settings.** iPhones keep a Home Screen app's storage apart from Safari's and can clear it, so the save can be copied out as text.
- **Sea glass is the only money** and nothing you can buy makes the animals easier to find. Upgrades change how many things you can keep and how far a visit reaches.

# Playing Slackwater from a terminal

You hold a phone (390 x 844) that only moves when you tell it to. Every command below is `node tools/play.mjs PORT command ...`. Use only the port you were given. Game time passes only while a command runs, so think as long as you like.

Start: `tools/open.sh PORT fresh` (new game, takes up to a minute), then `tap 195 700` on the title.

| Command | What it does |
| --- | --- |
| `shot file.png` | take a picture of the screen; then look at it with the Read tool. This is how you see |
| `tap x y` | a finger tap |
| `drag x1 y1 x2 y2 ms [holdMs]` | press, move, let go |
| `path ms "x,y x,y x,y"` | one finger along several points |
| `down x y` / `move x y [ms]` / `up` | the same by hand, across several commands |
| `read` | tap through whatever somebody is saying and print it; stops at a choice or card |
| `press words` | press the button that contains these words |
| `text` | all words on screen |
| `wait ms` | let the game run. Its clock moves only while a command runs, so a pause in your script does nothing |
| `state` | day, clock (0 to .5 low water, .66 on is high water), things nearby and how to reach them |
| `goto id` | walk to one of the things listed in `state` and use it (a real player taps on it or walks up to it) |
| `auto [skill 0-1] [ms]` | a finger bot finishes the close-up you are in. Do a close-up by hand first, at least once for every kind, or you cannot judge it |
| `python3 tools/every.py PORT d30` | a saved day on an open phone: the bot finishes every close-up of it and prints one line each |
| `day [n]` | go to sleep, come back n days later at 9:30 |
| `hour h` | come back later the same day |
| `load .shots/saves/dN.json` | jump to somebody's save after N days (3, 7, 14, 30, 60, 100, 160, 220, 300, 350) and open the next morning |
| `quit` | put the phone down. Always do this at the end |

Lines that start with `!!` are errors in the game. Report them.

What this setup cannot show: sound, how it feels under a real thumb, and frame rate. Do not mark the game down for those, and do not guess at them.
Several people may be playing at once on a slow machine. A slow command says nothing about the game.

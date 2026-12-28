#!/bin/bash
# tools/touches.sh PORT "lift shoreCrab 3" "dig razorClam 2" ...   a practised finger plays each close-up; says how it ended
cd "$(dirname "$0")/.."; R=$1; shift; P="node tools/play.mjs $R"; tools/open.sh $R fresh --at 2026-12-28T10:00:00 --q skip >/dev/null; $P tap 195 700 >/dev/null;
for q in "$@"; do set -- $q; $P js "document.querySelectorAll('#ui .talk,#ui .veil,#ui .card').forEach(e=>e.remove()), SW.ui.open=0, SW.busyN=0, SW.go(SW.shore), 1" >/dev/null; $P wait 800 >/dev/null; $P open $1 $2 $3 | grep -v "^ok"; echo "$1 $2: $($P auto ${S:-1} ${M:-30000} $T)"; $P shot .shots/a_$1_$2.png | grep '!!'; done; $P quit >/dev/null

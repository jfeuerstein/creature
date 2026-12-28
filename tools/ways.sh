#!/bin/bash
# Plays animals in their close-ups with the bot and photographs them: tools/ways.sh OUT "lift:shoreCrab:3:50 dig:razorClam:2:150" [port] [save]
# FILM=1 keeps a picture every second in OUT-<animal>-NN.png. Prints how each one ended. SKILL sets how steady the finger is.
cd "$(dirname "$0")/.."; O=$1; L=$2; P=${3:-7001}; S=${4:-d7}; q() { node tools/play.mjs $P "$@"; }
C="document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.playing=false"
export URL=${URL:-http://localhost:5173/}
tools/open.sh $P fresh --q skip >/dev/null; q load .shots/saves/$S.json 10 >/dev/null; q tap 195 700 >/dev/null; q wait 900 >/dev/null
for x in $L; do IFS=: read v c z m <<<"$x"; q js "$C,SW.save.clock=.3,SW.shore.refresh(),SW.go(SW.shore),1" >/dev/null; q wait 900 >/dev/null; q open $v $c $z $m "${OPT:-{\}}" >/dev/null
  echo "$x: $(q auto ${SKILL:-1} 60000 ${FILM:+$O-$c-#.png} | head -c ${CH:-300})"; q wait 1500 >/dev/null; q shot $O-$c-card.png >/dev/null; done; q quit >/dev/null

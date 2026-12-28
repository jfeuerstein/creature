#!/bin/bash
# tools/home.sh SAVE OUT [clock] [port]   photographs the house: the room, panned left and right, and each tank through its glass
cd "$(dirname "$0")/.."; PT=${4:-7001}; P="node tools/play.mjs $PT"; export URL=${URL:-http://localhost:5173/}; tools/open.sh $PT fresh --q skip >/dev/null; $P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null; L=""
C="document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.playing=false"
$P js "$C,SW.save.clock=${3:-.3},SW.go(SW.house),1" >/dev/null; $P wait 1200 >/dev/null
for x in 0 -2.2 2.2; do $P js "$C,SW.house.panT=$x,1" >/dev/null; $P wait 900 >/dev/null; $P shot .shots/h_$x.png >/dev/null; L="$L .shots/h_$x.png"; done
for i in 0 1 2 3; do $P js "$C,void SW.tank($i),1" >/dev/null; $P wait 1700 >/dev/null; $P shot .shots/h_t$i.png >/dev/null; L="$L .shots/h_t$i.png"; $P js "$C,SW.house.zoomTo=null,1" >/dev/null; $P wait 700 >/dev/null; done; $P quit >/dev/null; python3 tools/strip.py $2 $L

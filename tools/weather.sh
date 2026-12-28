#!/bin/bash
# tools/weather.sh SAVE OUT "x,z" clock "storm rain ..."   the same place in each weather, on port 7001
cd "$(dirname "$0")/.."; P="node tools/play.mjs 7001"; tools/open.sh 7001 fresh --q skip >/dev/null; $P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null
$P js "document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.save.clock=$4,SW.go(SW.shore),SW.shore.pos.set(${3%,*},0,${3#*,}),1" >/dev/null; $P wait 1200 >/dev/null; L=""
for w in $5; do $P js "Object.defineProperty(SW,'wx',{configurable:true,get:()=>'$w'}),SW.shore.refresh(),1" >/dev/null; $P wait 2500 >/dev/null; $P shot .shots/w_$w.png >/dev/null; L="$L .shots/w_$w.png"; done; $P quit >/dev/null; python3 tools/strip.py $2 $L

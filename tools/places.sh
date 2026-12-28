#!/bin/bash
# tools/places.sh SAVE OUT "x,z x,z ..." [clock]   photographs the street or sand at each place, on port 7001
cd "$(dirname "$0")/.."; P="node tools/play.mjs 7001"; tools/open.sh 7001 fresh --q skip >/dev/null; $P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null
$P js "document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.save.clock=${4:-.2},SW.shore.refresh(),SW.go(SW.shore),1" >/dev/null; $P wait 900 >/dev/null; L=""; i=0
for q in $3; do i=$((i+1)); $P js "SW.shore.pos.set(${q%,*},0,${q#*,}),1" >/dev/null; $P wait 1100 >/dev/null; $P shot .shots/pl$i.png >/dev/null; L="$L .shots/pl$i.png"; done; $P quit >/dev/null; python3 tools/strip.py $2 $L

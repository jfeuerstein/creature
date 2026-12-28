#!/bin/bash
# tools/talks.sh SAVE OUT "wick ines ..." [clock]   opens a conversation with each neighbor and photographs the first line, on port 7001
cd "$(dirname "$0")/.."; P="node tools/play.mjs 7001"; tools/open.sh 7001 fresh --q skip >/dev/null; $P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null; L=""
C="document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.playing=false"
$P js "$C,SW.save.clock=${4:-.3},SW.shore.refresh(),SW.go(SW.shore),1" >/dev/null; $P wait 900 >/dev/null
for w in $3; do $P js "(()=>{$C;SW.shore.locked=false;SW.shore.uncast();const t=SW.shore.things.find(q=>q.id==='npc:$w');if(!t)return 'none';SW.shore.jetty=t.x>8.3&&t.z>0;SW.shore.pos.set(t.x+(t.x>8.3?1.9:-.4),0,t.z+1.7);return 1})()" >/dev/null; $P wait 700 >/dev/null; $P js "void SW.talkTo('$w'),1" >/dev/null; $P wait 2600 >/dev/null; $P shot .shots/t_$w.png >/dev/null; L="$L .shots/t_$w.png"; done; $P quit >/dev/null; python3 tools/strip.py $2 $L

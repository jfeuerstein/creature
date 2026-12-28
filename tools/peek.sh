#!/bin/bash
# tools/peek.sh PORT out.png "verb animal zone ms" ...   play each close-up for ms, photograph it mid-play, lay them side by side
cd "$(dirname "$0")/.."; R=$1; O=$2; shift 2; P="node tools/play.mjs $R"; tools/open.sh $R fresh --at 2026-12-28T10:00:00 --q skip >/dev/null; $P tap 195 700 >/dev/null; I=()
for q in "$@"; do set -- $q; $P js "document.querySelectorAll('#ui .talk,#ui .veil,#ui .card').forEach(e=>e.remove()), SW.ui.open=0, SW.busyN=0, SW.go(SW.shore), 1" >/dev/null; $P wait 700 >/dev/null; $P open $1 $2 $3 | grep '!!'; $P auto 1 $4 >/dev/null; f=.shots/_p${R}_${#I[@]}.png; $P shot $f | grep '!!'; I+=($f); done; $P quit >/dev/null
python3 - "$O" "${I[@]}" <<'P'
import sys; from PIL import Image
ims=[Image.open(f) for f in sys.argv[2:]]; w=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
for i in ims: w.paste(i,(x,0)); x+=i.width
w.save(sys.argv[1])
P

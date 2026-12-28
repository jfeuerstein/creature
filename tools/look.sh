#!/bin/bash
# tools/look.sh PORT out.png "x,z x,z ..." ["js to run first"]   stand at each point on the shore and lay the pictures side by side
cd "$(dirname "$0")/.."; P="node tools/play.mjs $1"; O=$2; [ -n "$4" ] && $P js "$4" >/dev/null; I=()
for q in $3; do x=${q%,*}; z=${q#*,}; $P js "(()=>{const s=SW.shore;s.path=null;s.pos.set($x,s.groundAt($x,$z),$z);s.snap?.()})(), 1" >/dev/null; $P wait 1300 >/dev/null; f=.shots/_l${1}_${#I[@]}.png; $P shot $f | grep '!!'; I+=($f); done
python3 - "$O" "${I[@]}" <<'P'
import sys; from PIL import Image
ims=[Image.open(f) for f in sys.argv[2:]]; w=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
for i in ims: w.paste(i,(x,0)); x+=i.width
w.save(sys.argv[1])
P

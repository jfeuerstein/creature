#!/bin/bash
# tools/ground.sh d300 OUT.png [port]   the village from straight above, every obstacle on, so free ground for new things can be picked: axes are game units
cd "$(dirname "$0")/.."; PT=${3:-7004}; P="node tools/play.mjs $PT"; export URL=${URL:-http://localhost:5173/}; tools/open.sh $PT fresh --q skip >/dev/null
$P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null; $P js "document.querySelectorAll('#ui .veil,#ui .card,#ui .talk').forEach(e=>e.remove()),SW.ui.open=0,SW.busyN=0,SW.playing=false,SW.save.clock=.3,SW.go(SW.shore),1" >/dev/null; $P wait 900 >/dev/null
$P js "(()=>{const h=SW.shore,o=[];for(const c of [...h.cols,...h.dcols])if(c.z<3)o.push([+c.x.toFixed(1),+c.z.toFixed(1),+c.r.toFixed(2)]);return {c:o,t:h.things.filter(t=>t.z<3).map(t=>[t.id,+t.x.toFixed(1),+t.z.toFixed(1)]),g:Array.from({length:30},(_,j)=>Array.from({length:29},(_,i)=>+h.groundAt(i-14,j-29).toFixed(1)))}})()" | sed 's/^!!.*//' > /tmp/ground.json; $P quit >/dev/null
python3 - "$2" <<'P'
import json,sys
from PIL import Image,ImageDraw
d=json.loads(open('/tmp/ground.json').read().strip().split('\n')[0]); S=34; W=Image.new('RGB',(29*S,33*S),'#e9e2cf'); D=ImageDraw.Draw(W)
X=lambda x:(x+14.5)*S; Y=lambda z:(z+29.5)*S
for j,r in enumerate(d['g']):
    for i,h in enumerate(r): D.rectangle([i*S,j*S,i*S+S-1,j*S+S-1],fill=(int(200+h*6)%256,215,180)); D.text((i*S+2,j*S+2),str(h),fill='#9a9'); 
for i in range(29): D.text((i*S+10,30.3*S),str(i-14),fill='black')
for j in range(30): D.text((2,Y(j-29)-4),str(j-29),fill='black')
for x,z,r in d['c']: D.ellipse([X(x-r),Y(z-r),X(x+r),Y(z+r)],outline='#b43',width=2)
for n,x,z in d['t']: D.text((X(x)-10,Y(z)-5),n[:12],fill='#024')
W.save(sys.argv[1])
P

#!/bin/bash
# tools/open.sh 7001 [fresh] [extra play.mjs options]   start a game on a port and wait for it; "fresh" forgets the old save on that port
cd "$(dirname "$0")/.."; P=$1; shift; node tools/play.mjs $P quit >/dev/null 2>&1; for i in $(seq 1 40); do (exec 3<>/dev/tcp/127.0.0.1/$P) 2>/dev/null || break; sleep .3; done; sleep .5; [ "$1" = fresh ] && { rm -rf /tmp/sw-$P; shift; }
mkdir -p .shots; nohup node tools/play.mjs serve $P ${URL:+--url $URL} "$@" > .shots/serve-$P.log 2>&1 &
for i in $(seq 1 200); do grep -q "ready\|Error" .shots/serve-$P.log 2>/dev/null && break; sleep .5; done; head -3 .shots/serve-$P.log

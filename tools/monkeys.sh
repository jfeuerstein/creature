#!/bin/bash
# tools/monkeys.sh STEPS "d3 11" "d30 12" "- 13"...   random players side by side, each on a saved day (or - for a new game) with its own seed; prints crashes
cd "$(dirname "$0")/.."; N=$1; shift; i=0
for a in "$@"; do set -- $a; p=$((7100 + i)); i=$((i + 1)); ( tools/open.sh $p fresh --q skip >/dev/null; P="node tools/play.mjs $p"; [ "$1" != - ] && $P load .shots/saves/$1.json 10 >/dev/null; $P tap 195 700 >/dev/null; $P wait 900 >/dev/null; echo "== $a: $(timeout ${T:-85} $P monkey $N $2 ${D:-18} 2>&1 | grep -v "^bye" | tail -5 | cut -c1-1100)" > .shots/mk-$p.txt; $P quit >/dev/null 2>&1 ) & done; wait
for ((k = 0; k < i; k++)); do cat .shots/mk-$((7100 + k)).txt; done

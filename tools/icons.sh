#!/bin/bash
# Photograph the app icon in every size (needs: npx vite --port 5173)
cd "$(dirname "$0")/.."; for s in 180 192 512; do node tools/shot.mjs icon.html public/icons/icon-$s.png $s $s 1 & done; wait

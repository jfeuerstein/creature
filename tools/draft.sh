#!/bin/bash
# Build a stable copy to play while files are still changing, and serve it on port 5180.
cd "$(dirname "$0")/.."; npx vite build --mode draft --outDir .draft --emptyOutDir --logLevel error || exit 1
curl -s -o /dev/null http://localhost:5180/ || (nohup python3 -m http.server 5180 --directory .draft >/dev/null 2>&1 &)

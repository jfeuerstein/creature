#!/bin/bash
# Run an art script headless, then pack what it wrote for the web.  usage: tools/blender.sh art/people.py [args]
set -e
cd "$(dirname "$0")/.."
B=${BLENDER:-$(command -v blender || true)}
[ -z "$B" ] && { echo "Blender not found. Set BLENDER=/path/to/blender"; exit 1; }
S=$1; shift || true; L=$(mktemp)
PYTHONPATH=art "$B" -b --factory-startup -t "${THREADS:-2}" --python-exit-code 1 --python-expr "import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'art')" --python "$S" -- "$@" > "$L" 2>&1 || { grep -v "^Info\|^$" "$L" | tail -25; rm -f "$L"; exit 1; }
grep -v "^Info\|^$\|INFO\|^Blender\|Fra:\|Saved:\|Read prefs\|WARNING: Mesh" "$L" || true
grep -o "WROTE [^ ]*\.glb" "$L" | cut -c7- | while read -r f; do node tools/pack.mjs "$f" "public/models/$(basename "$f")" 2>&1 | grep PACKED; done
rm -f "$L"

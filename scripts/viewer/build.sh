#!/usr/bin/env bash
# Bundle the tutor viewer with Learning Studio's own three and tutor code (the same as the app).
# Output: scripts/viewer/viewer.js (git-ignored). Run from anywhere.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
LS_FRONTEND="${LS_FRONTEND:-$HOME/projects/learning_studio/frontend}"

if [ ! -f "$LS_FRONTEND/node_modules/three/package.json" ]; then
  echo "build.sh: Learning Studio's three is missing ($LS_FRONTEND/node_modules/three)." >&2
  echo "Run 'npm install' in $LS_FRONTEND first; the viewer uses the app's own three and tutor code." >&2
  exit 1
fi
if [ ! -x "$ROOT/node_modules/.bin/esbuild" ]; then
  echo "build.sh: esbuild is missing. Run 'npm install' in $ROOT." >&2
  exit 1
fi

cd "$ROOT"
NODE_PATH="$LS_FRONTEND/node_modules" node_modules/.bin/esbuild scripts/viewer/viewer.ts \
  --bundle --format=esm --log-level=warning \
  --alias:@tutor="$LS_FRONTEND/src/components/tutor" \
  --outfile=scripts/viewer/viewer.js
echo "built scripts/viewer/viewer.js"

#!/usr/bin/env bash
# Bundle the tutor viewer with Learning Studio's own three and tutor code (the same as the app).
# Output: scripts/viewer/viewer.js (git-ignored). Run from anywhere.
# Environment:
#   LS_FRONTEND        the app's frontend folder (default ~/projects/learning_studio/frontend)
#   LS_NODE_MODULES    where three is (default $LS_FRONTEND/node_modules)
#   VIEWER_OUT         the bundle to write (default scripts/viewer/viewer.js)
#   VIEWER_BLOOM_STUB  1 = bundle the stand-in for the bloom module even when the app has one
# The bloom module is the app's tutorBloom.ts. An app checkout without it gets the stand-in
# (scripts/viewer/bloomStub.ts), and the viewer then reports bloom as "unavailable".
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
LS_FRONTEND="${LS_FRONTEND:-$HOME/projects/learning_studio/frontend}"
LS_NODE_MODULES="${LS_NODE_MODULES:-$LS_FRONTEND/node_modules}"
OUT="${VIEWER_OUT:-scripts/viewer/viewer.js}"

if [ ! -f "$LS_NODE_MODULES/three/package.json" ]; then
  echo "build.sh: Learning Studio's three is missing ($LS_NODE_MODULES/three)." >&2
  echo "Run 'npm install' in $LS_FRONTEND first; the viewer uses the app's own three and tutor code." >&2
  exit 1
fi
if [ ! -x "$ROOT/node_modules/.bin/esbuild" ]; then
  echo "build.sh: esbuild is missing. Run 'npm install' in $ROOT." >&2
  exit 1
fi

BLOOM="$LS_FRONTEND/src/components/tutor/tutorBloom.ts"
if [ "${VIEWER_BLOOM_STUB:-0}" = 1 ] || [ ! -f "$BLOOM" ]; then
  BLOOM="$ROOT/scripts/viewer/bloomStub.ts"
fi

cd "$ROOT"
NODE_PATH="$LS_NODE_MODULES" node_modules/.bin/esbuild scripts/viewer/viewer.ts \
  --bundle --format=esm --log-level=warning \
  --alias:@tutor="$LS_FRONTEND/src/components/tutor" \
  --alias:@tutor-bloom="$BLOOM" \
  --outfile="$OUT"
echo "built $OUT (bloom: ${BLOOM#"$ROOT"/})"

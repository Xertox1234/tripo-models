#!/usr/bin/env bash
# Review sheet for one character: bloom at several strengths, every face, every clip, drawn with the
# app's tutor code from a learning_studio checkout (LS_FRONTEND, default ~/projects/learning_studio-review,
# a detached worktree of origin/main). Needs Chrome.
# Usage: review.sh GLB LAYOUT OUT.png [APP_KEY] [NAME] [STRENGTHS]
set -eu
cd "$(dirname "$0")/../../.."
GLB=$1; LAYOUT=$2; OUT=$3; APP=${4:-}; NAME=${5:-character}; STR=${6:-0,0.4,0.8}
R=scripts/stages/review
LS_FRONTEND="${LS_FRONTEND:-$HOME/projects/learning_studio-review/frontend}"
NODE_PATH="$LS_FRONTEND/node_modules" node_modules/.bin/esbuild "$R/review.ts" --bundle --format=esm \
  --log-level=warning --alias:@tutor="$LS_FRONTEND/src/components/tutor" --outfile="$R/review.js"
PORT=${PORT:-8767}
rm -f "$OUT" "$OUT.error"
python3 "$R/review_server.py" $PORT "$OUT" &
SRV=$!
TMP="$(mktemp -d "${TMPDIR:-/tmp}/review.XXXXXX")"
CHROME_PID=""
cleanup() {
  kill $SRV 2>/dev/null || true
  if [ -n "$CHROME_PID" ]; then kill $CHROME_PID 2>/dev/null || true; wait $CHROME_PID 2>/dev/null || true; sleep 1; fi
  rm -f "$R/review.js"; rm -rf "$TMP" 2>/dev/null || true
}
trap cleanup EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null http://127.0.0.1:$PORT/ && break; sleep 0.1; done
URL="http://127.0.0.1:$PORT/$R/review.html?glb=/$GLB&layout=/$LAYOUT&app=$APP&name=$NAME&strengths=$STR"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$C" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$TMP/profile" \
  --no-first-run --enable-logging=stderr --v=0 "$URL" 2> "$TMP/chrome.log" &
CHROME_PID=$!
for i in $(seq 1 300); do   # up to 5 minutes
  [ -s "$OUT" ] && { echo "wrote $OUT ($(stat -f %z "$OUT") bytes, ${i} s)"; exit 0; }
  [ -s "$OUT.error" ] && { echo "review page failed:"; cat "$OUT.error"; exit 1; }
  sleep 1
done
echo "review page timed out after 300 s. Console lines from Chrome:"
grep -i "console\|error" "$TMP/chrome.log" | tail -20
exit 1

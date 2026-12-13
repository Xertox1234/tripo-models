#!/usr/bin/env bash
# Render Shard's still portrait for Learning Studio (640 x 800 WebP, transparent background) from the
# hand-over GLB, with the app's own scene code and the shard "full" camera view (portrait.ts).
# Shot at 2x and scaled down, for smooth edges. Needs the sandbox off (Chrome).
# Usage: characters/shard2/work/portrait.sh [out.webp]   (default: characters/shard2/export/shard-portrait.webp)
set -eu
cd "$(dirname "$0")/../../.."
OUT="${1:-characters/shard2/export/shard-portrait.webp}"
W=characters/shard2/work
LS_FRONTEND="${LS_FRONTEND:-$HOME/projects/learning_studio/frontend}"
NODE_PATH="$LS_FRONTEND/node_modules" node_modules/.bin/esbuild "$W/portrait.ts" --bundle --format=esm \
  --log-level=warning --alias:@tutor="$LS_FRONTEND/src/components/tutor" --outfile="$W/portrait.js"
python3 -m http.server 8766 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null; rm -f "$W/portrait.js"' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null http://localhost:8766/ && break; sleep 0.1; done
URL="http://localhost:8766/$W/portrait.html?glb=/characters/shard2/export/shard_web_plain.glb&layout=/characters/shard2/export/shard.layout.json&view=${VIEW:-full}"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PNG="$(mktemp -d "${TMPDIR:-/tmp}/portrait.XXXXXX")"
# A shot taken before the GLB has loaded is empty (a small PNG): take it again.
for try in 1 2 3 4 5; do
  "$C" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --force-device-scale-factor=2 \
    --user-data-dir="$PNG/profile" --virtual-time-budget=8000 --default-background-color=00000000 \
    --window-size=640,800 --screenshot="$PNG/shot.png" "$URL" >/dev/null 2>&1
  [ "$(stat -f %z "$PNG/shot.png")" -gt 60000 ] && break
done
cwebp -quiet -q 90 -alpha_q 100 -resize 640 800 "$PNG/shot.png" -o "$OUT"
rm -rf "$PNG"
echo "wrote $OUT (try $try, $(stat -f %z "$OUT") bytes)"

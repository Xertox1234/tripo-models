#!/usr/bin/env bash
# Screenshot clip poses in the tutor viewer (three.js, the app's engine). Needs the sandbox off.
# Usage: characters/shard/work/clip_shots.sh <glb url path> <out dir> <clip:t> [<clip:t> ...]
set -u
cd "$(dirname "$0")/../../.."
GLB="$1"; OUT="$2"; shift 2
mkdir -p "$OUT"
bash scripts/viewer/build.sh >/dev/null || { echo "build failed"; exit 1; }
python3 -m http.server 8765 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null http://localhost:8765/ && break; sleep 0.1; done
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
run() { local p; p="$(mktemp -d "${TMPDIR:-/tmp}/vc.XXXXXX")"; "$C" --headless=new --use-angle=swiftshader \
  --enable-unsafe-swiftshader --user-data-dir="$p" --virtual-time-budget=8000 "$@" 2>/dev/null; rm -rf "$p"; }
for ct in "$@"; do
  clip="${ct%%:*}"; t="${ct#*:}"; f="$OUT/${clip}_t$t.png"
  for try in 1 2 3 4 5; do
    run --window-size=800,700 --screenshot="$PWD/$f" "http://localhost:8765/scripts/viewer/index.html?glb=$GLB&clip=$clip&t=$t" >/dev/null
    [ "$(stat -f %z "$f")" -gt 60000 ] && break
  done
  echo "shot $clip t=$t (try $try)"
done

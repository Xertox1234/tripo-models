#!/usr/bin/env bash
# Screenshot Shard in the tutor viewer, one picture per face expression (bust framing), plus a
# full-body neutral shot and the viewer's #status JSON. Needs the sandbox off (Chrome).
# Usage: characters/shard/work/face_shots.sh <glb url path> <layout url path> <out dir> [expression ...]
set -u
cd "$(dirname "$0")/../../.."
GLB="$1"; LAYOUT="$2"; OUT="$3"; shift 3
EXPRS=("$@")
[ ${#EXPRS[@]} -eq 0 ] && EXPRS=(neutral happy glance joy wink surprised thinking worried sad angry sleepy love \
  starstruck dizzy error loading speaking alert warning success heart question)
mkdir -p "$OUT"
bash scripts/viewer/build.sh >/dev/null || { echo "build failed"; exit 1; }
python3 -m http.server 8765 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null http://localhost:8765/ && break; sleep 0.1; done
BASE="http://localhost:8765/scripts/viewer/index.html?glb=$GLB&layout=$LAYOUT"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
run() { local p; p="$(mktemp -d "${TMPDIR:-/tmp}/vc.XXXXXX")"; "$C" --headless=new --use-angle=swiftshader \
  --enable-unsafe-swiftshader --user-data-dir="$p" --virtual-time-budget=8000 "$@" 2>/dev/null; rm -rf "$p"; }
for e in "${EXPRS[@]}"; do
  # A shot taken before the GLB has loaded is an empty background (a small PNG): take it again.
  for try in 1 2 3 4 5; do
    run --window-size=700,700 --screenshot="$PWD/$OUT/$e.png" "$BASE&framing=bust&expression=$e" >/dev/null
    [ "$(stat -f %z "$OUT/$e.png")" -gt 60000 ] && break
  done
  echo "shot $e (try $try, $(stat -f %z "$OUT/$e.png") bytes)"
done
for try in 1 2 3 4 5; do
  run --window-size=900,900 --screenshot="$PWD/$OUT/full.png" "$BASE" >/dev/null
  [ "$(stat -f %z "$OUT/full.png")" -gt 60000 ] && break
done
echo "shot full (try $try, $(stat -f %z "$OUT/full.png") bytes)"
for _ in 1 2 3 4 5 6; do
  S="$(run --dump-dom "$BASE" | python3 -c 'import sys,re,html; m=re.search(r"<pre id=\"status\"[^>]*>(.*?)</pre>", sys.stdin.read(), re.S); print(html.unescape(m.group(1)) if m else "")')"
  [ -n "$S" ] && break
done
echo "STATUS: ${S:-none}"
echo "$S" > "$OUT/status.json"

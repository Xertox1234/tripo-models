#!/usr/bin/env bash
# Screenshot Alto's web GLB in the tutor viewer: one held pose per clip, plus the viewer's #status
# JSON. Run face_shots.sh first (it bundles the viewer). Needs the sandbox off (Chrome).
# Usage: characters/alto/work/web_shots.sh <glb url path> <layout url path> <out dir>
set -u
cd "$(dirname "$0")/../../.."
GLB="$1"; LAYOUT="$2"; OUT="$3"
mkdir -p "$OUT"
python3 -m http.server 8765 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null http://localhost:8765/ && break; sleep 0.1; done
BASE="http://localhost:8765/scripts/viewer/index.html?glb=$GLB&layout=$LAYOUT"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
run() { local p; p="$(mktemp -d "${TMPDIR:-/tmp}/vc.XXXXXX")"; "$C" --headless=new --use-angle=swiftshader \
  --enable-unsafe-swiftshader --user-data-dir="$p" "$@" 2>/dev/null; rm -rf "$p"; }
for spec in wave:1.2 think:1.8 point:1.3 nod:0.5 happy_hop:0.8 turn_point_up:1.8 sit_listen:2.2 cheer:1.2 stretch_yawn:2.2; do
  c="${spec%%:*}"; t="${spec##*:}"
  for try in 1 2 3 4 5; do
    run --force-device-scale-factor=2 --virtual-time-budget=8000 --window-size=440,580 \
      --screenshot="$PWD/$OUT/clip_$c.png" "$BASE&clip=$c&t=$t" >/dev/null
    [ "$(stat -f %z "$OUT/clip_$c.png")" -gt 100000 ] && break
  done
  echo "shot $c at ${t}s (try $try, $(stat -f %z "$OUT/clip_$c.png") bytes)"
done
S=""
for _ in 1 2 3 4 5 6 7 8; do
  S="$(run --virtual-time-budget=15000 --dump-dom "$BASE" | python3 -c 'import sys,re,html; m=re.search(r"<pre id=\"status\"[^>]*>(.*?)</pre>", sys.stdin.read(), re.S); print(html.unescape(m.group(1)) if m else "")')"
  [ -n "$S" ] && break
done
echo "STATUS: ${S:-none}"
echo "$S" > "$OUT/status.json"

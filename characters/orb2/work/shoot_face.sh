#!/usr/bin/env bash
# Screenshots of the exported Orb in the app's own tutor viewer: expressions (bust) and a bloom full view.
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; PORT=8766
OUT=characters/orb2/inspect/face
bash scripts/viewer/build.sh >/dev/null || exit 1
python3 -m http.server $PORT --directory "$ROOT" >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
Q="glb=/characters/orb2/export/orb_web_plain.glb&layout=/characters/orb2/export/orb.layout.json"
shot() { local p; p="$(mktemp -d)"; "$CHROME" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$p" --hide-scrollbars --window-size=${3:-420},${4:-560} --virtual-time-budget=15000 --screenshot="$OUT/$1.png" "http://localhost:$PORT/scripts/viewer/index.html?$Q&$2" 2>/dev/null; rm -rf "$p"; }
for e in neutral happy thinking question surprised; do shot "$e" "framing=bust&expression=$e"; done
shot full "bloom=1"
shot full_wave "bloom=1&clip=wave&t=0.8"
p="$(mktemp -d)"; "$CHROME" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$p" --virtual-time-budget=15000 --dump-dom "http://localhost:$PORT/scripts/viewer/index.html?$Q" 2>/dev/null | python3 -c 'import sys,re,html; m=re.search(r"<pre id=\"status\"[^>]*>(.*?)</pre>", sys.stdin.read(), re.S); print(html.unescape(m.group(1)) if m else "NO STATUS")' > $OUT/status.json; rm -rf "$p"
cat $OUT/status.json

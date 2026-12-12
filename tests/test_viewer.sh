#!/usr/bin/env bash
# Smoke test for the reusable tutor viewer (scripts/viewer): loads Orb's web GLBs in headless Chrome
# and reads the #status JSON the viewer writes after its first frame.
# Needs the sandbox off (Chrome) and a built scripts/viewer/viewer.js (bash scripts/viewer/build.sh).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT=8765
BASE="http://localhost:$PORT/scripts/viewer/index.html"
LAYOUT="/characters/orb/work/v3/orb.layout.json"
fail=0

cd "$ROOT"
if [ ! -f scripts/viewer/viewer.js ] || [ scripts/viewer/viewer.ts -nt scripts/viewer/viewer.js ]; then
  bash scripts/viewer/build.sh || { echo "FAIL: viewer build"; exit 1; }
fi
python3 -m http.server "$PORT" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null "http://localhost:$PORT/" && break; sleep 0.1; done

status_of() { # url -> the #status JSON, or empty
  local profile; profile="$(mktemp -d "${TMPDIR:-/tmp}/viewer_chrome.XXXXXX")"
  "$CHROME" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$profile" \
    --virtual-time-budget=15000 --dump-dom "$1" 2>/dev/null \
    | python3 -c 'import sys,re,html; m=re.search(r"<pre id=\"status\"[^>]*>(.*?)</pre>", sys.stdin.read(), re.S); print(html.unescape(m.group(1)) if m else "")'
  rm -rf "$profile"
}

check() { # name, url, python assertion on s
  local name="$1" url="$2" expr="$3" s
  # --virtual-time-budget doesn't wait for the real GLB fetch and WebGL work, so Chrome sometimes
  # dumps the page before the viewer has written #status (about 1 run in 4, whatever the budget).
  # Retry an empty status; never a wrong one.
  for _ in 1 2 3 4 5 6; do s="$(status_of "$url")"; [ -n "$s" ] && break; done
  if python3 -c "import json,sys; s=json.loads(sys.argv[1]); sys.exit(0 if ($expr) else 1)" "$s" 2>/dev/null; then
    echo "PASS: $name"
  else
    echo "FAIL: $name (status: ${s:-none; headless Chrome needs the sandbox off})"; fail=1
  fi
}

check "orb_web.glb: ready, face found, no clips missing" \
  "$BASE?glb=/characters/orb/export/orb_web.glb&layout=$LAYOUT" \
  "s.get('ready') is True and s.get('faceMaterials', 0) >= 1 and s.get('missing') == []"

check "orb_web_v1.glb: happy_hop reported missing" \
  "$BASE?glb=/characters/orb/export/orb_web_v1.glb&layout=$LAYOUT" \
  "s.get('ready') is True and 'happy_hop' in s.get('missing', [])"

exit $fail

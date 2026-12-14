#!/usr/bin/env bash
# Smoke test for the reusable tutor viewer (scripts/viewer): loads Orb's web GLBs in headless Chrome
# and reads the #status JSON the viewer writes after its first frame.
# Needs the sandbox off (Chrome). Rebuilds scripts/viewer/viewer.js first, every run: it bundles
# Learning Studio's tutor code, which can change without viewer.ts changing.
# Model files are git-ignored, so a worktree has none: MODELS_ROOT names the checkout that has them
# (default: this one). LS_FRONTEND and LS_NODE_MODULES go to build.sh (see there).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT=8765
BASE="http://localhost:$PORT/scripts/viewer/index.html"
LAYOUT="/characters/orb/work/v3/orb.layout.json"
fail=0

cd "$ROOT"
BUILT="$(bash scripts/viewer/build.sh)" || { echo "FAIL: viewer build"; exit 1; }
echo "$BUILT"
# The bloom checks need the app's bloom module. An app checkout without it gets the stand-in, and
# those checks are skipped, not failed.
case "$BUILT" in *bloomStub*) HAVE_BLOOM=0 ;; *) HAVE_BLOOM=1 ;; esac
# A missing module is a failure by default (the app has had it since PR 177), so a run that skipped
# every bloom check cannot pass for a tested one. REQUIRE_BLOOM=0 skips them, for an older app branch.
if [ "$HAVE_BLOOM" = 0 ] && [ "${REQUIRE_BLOOM:-1}" = 1 ]; then
  echo "FAIL: REQUIRE_BLOOM=1, but the app's checkout has no tutorBloom.ts (LS_FRONTEND)"; exit 1
fi
# A second bundle with the stand-in for the bloom module (picked in the page with ?bundle=stub), so
# "bloom asked for, no module" can be tested whether or not the app's checkout has the module.
VIEWER_BLOOM_STUB=1 VIEWER_OUT=scripts/viewer/viewer.stub.js bash scripts/viewer/build.sh \
  || { echo "FAIL: viewer build (stand-in)"; exit 1; }
# Serve a temporary folder with two links: this checkout's scripts, and the characters of the
# checkout that has the model files.
SERVE="$(mktemp -d "${TMPDIR:-/tmp}/viewer_serve.XXXXXX")"
ln -s "$ROOT/scripts" "$SERVE/scripts"
ln -s "${MODELS_ROOT:-$ROOT}/characters" "$SERVE/characters"
python3 -m http.server "$PORT" --directory "$SERVE" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null; rm -rf "$SERVE"' EXIT
for _ in $(seq 1 50); do curl -s -o /dev/null "http://localhost:$PORT/" && break; sleep 0.1; done

status_of() { # url -> the #status JSON, or empty
  local profile; profile="$(mktemp -d "${TMPDIR:-/tmp}/viewer_chrome.XXXXXX")"
  "$CHROME" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$profile" \
    --virtual-time-budget=15000 --dump-dom "$1" 2>/dev/null \
    | python3 -c 'import sys,re,html; m=re.search(r"<pre id=\"status\"[^>]*>(.*?)</pre>", sys.stdin.read(), re.S); print(html.unescape(m.group(1)) if m else "")'
  rm -rf "$profile"
}

status_retry() { # url -> the #status JSON, or empty after twelve tries
  # --virtual-time-budget doesn't wait for the real GLB fetch and WebGL work, so Chrome sometimes
  # dumps the page before the viewer has written #status (about 1 run in 4, whatever the budget).
  # Retry an empty status, after a short pause (the misses come in runs); never a wrong one.
  local s
  for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do s="$(status_of "$1")"; [ -n "$s" ] && break; sleep 0.5; done
  printf '%s' "$s"
}

expect() { # name, status JSON, python assertion on s
  local name="$1" s="$2" expr="$3"
  if python3 -c "import json,sys; s=json.loads(sys.argv[1]); sys.exit(0 if ($expr) else 1)" "$s" 2>/dev/null; then
    echo "PASS: $name"
  else
    echo "FAIL: $name (status: ${s:-none; headless Chrome needs the sandbox off})"; fail=1
  fi
}

check() { # name, url, python assertion on s
  expect "$1" "$(status_retry "$2")" "$3"
}

check "orb_web.glb: ready, face found, no clips missing" \
  "$BASE?glb=/characters/orb/export/orb_web.glb&layout=$LAYOUT" \
  "s.get('ready') is True and s.get('faceMaterials', 0) >= 1 and s.get('missing') == []"

check "orb_web_v1.glb: happy_hop reported missing" \
  "$BASE?glb=/characters/orb/export/orb_web_v1.glb&layout=$LAYOUT" \
  "s.get('ready') is True and 'happy_hop' in s.get('missing', [])"

ORB="$BASE?glb=/characters/orb/export/orb_web.glb&layout=$LAYOUT"

check "orb: bloom off by default" "$ORB" "s.get('bloom') == 'off'"

check "orb: bloom asked for with no module is unavailable, still ready" \
  "$ORB&bloom=1&bundle=stub" \
  "s.get('ready') is True and s.get('bloom') == 'unavailable'"

# Device pixels: 84 x 105 at pixel ratio 1.5 is 126 x 157.5, and three's setSize rounds down.
check "orb: canvas takes w, h and dpr" "$ORB&w=84&h=105&dpr=1.5" "s.get('canvas') == [126, 157]"

# Bloom, on Shard (her emissive map is the glow). One held frame, measured inside the viewer: see
# the `glow` block in viewer.ts for what each number is.
SHARD="$BASE?glb=/characters/shard/export/app/shard.glb&layout=/characters/shard/export/shard.layout.json"
SHARD="$SHARD&clip=idle&t=0&measure=1"
GLOW="bloom=1&strength=0.07&radius=0.1"

check "shard: off against off changes nothing" "$SHARD" \
  "s['bloom'] == 'off' and s['glow']['outside'] == 0 and s['glow']['bodyDelta'] == 0"

if [ "$HAVE_BLOOM" = 1 ]; then
  S_DARK="$(status_retry "$SHARD&$GLOW")"
  S_LIGHT="$(status_retry "$SHARD&$GLOW&bg=light")"
  expect "shard: bloom on" "$S_DARK" "s['bloom'] == 'on'"
  expect "shard dark: glow leaves the outline" "$S_DARK" "s['glow']['outside'] > 500"
  expect "shard light: glow leaves the outline" "$S_LIGHT" "s['glow']['outside'] > 500"
  # Her glow map lights nearly the whole body a little, so "the body far from the glow" is too few
  # pixels to measure (bodyPixels). The guard is: with nothing emitting, bloom changes nothing.
  expect "shard: only what emits blooms" "$S_DARK" "s['glow']['strayDelta'] <= 1"
  expect "shard: strength 0 is the plain picture" "$S_DARK" "s['glow']['zeroDelta'] <= 3"
  # Weak alone (her ears already clip to white); the strength 0 check is the real guard.
  expect "shard: core is not doubled" "$S_DARK" "s['glow']['coreRatio'] < 1.25"
  expect "shard: normal picture unchanged by bloom's first pass" "$S_DARK" "s['glow']['baseDelta'] <= 1"

  # The app makes the glow before the canvas has its size, then sizes both. resize=1 does the same:
  # the glow is made on a canvas of another size and shape, then both are set to the asked size.
  S_RESIZED="$(status_retry "$SHARD&$GLOW&resize=1")"
  if python3 -c "
import json, sys
r, d = json.loads(sys.argv[1]), json.loads(sys.argv[2])
a, b = r['glow']['outside'], d['glow']['outside']
print('glow outside the outline: %d after a resize, %d without' % (a, b))
sys.exit(0 if r.get('resized') is True and r['glow']['zeroDelta'] <= 3 and abs(a - b) <= 0.05 * b else 1)" "$S_RESIZED" "$S_DARK"; then
    echo "PASS: shard: same glow after a resize"
  else
    echo "FAIL: shard: same glow after a resize"; fail=1
  fi

  # Every size the app draws a tutor at. The glow must show, and must not be cut by the canvas edge.
  for BG in dark light; do
    S="$(status_retry "$SHARD&$GLOW&bg=$BG&w=84&h=105&dpr=1.5&framing=bust")"
    expect "shard $BG, step player size: glow shows, not cut off" "$S" \
      "s['glow']['outside'] > 20 and s['glow']['edge'] == 0"
    S="$(status_retry "$SHARD&$GLOW&bg=$BG&w=360&h=450&dpr=1.5")"
    expect "shard $BG, landing size: glow shows, not cut off" "$S" \
      "s['glow']['outside'] > 500 and s['glow']['edge'] == 0"
  done
  # The glow is the same part of the picture on a small canvas as on a large one.
  S_SMALL="$(status_retry "$SHARD&$GLOW&w=84&h=112")"
  if python3 -c "
import json, sys
def part(s): return s['glow']['outside'] / (s['canvas'][0] * s['canvas'][1])
small, large = part(json.loads(sys.argv[1])), part(json.loads(sys.argv[2]))
print('glow part of the canvas: %.3f at 84 px, %.3f at 420 px' % (small, large))
sys.exit(0 if large > 0 and 1 / 1.5 <= small / large <= 1.5 else 1)" "$S_SMALL" "$S_DARK"; then
    echo "PASS: shard: same look at both sizes"
  else
    echo "FAIL: shard: same look at both sizes"; fail=1
  fi
else
  SKIPPED="shard bloom checks (the app's checkout has no tutorBloom.ts; set LS_FRONTEND to one that has)"
  echo "SKIP: $SKIPPED"
fi

check "orb: still off and ready" "$ORB" "s['bloom'] == 'off' and s['ready'] is True"

[ -n "${SKIPPED:-}" ] && echo "NOT TESTED: $SKIPPED"
exit $fail

#!/bin/bash
# scripts/gen/runware.py, offline: builds the right request from a job file (--dry-run, no key, no network).
cd "$(dirname "$0")/.." || exit 1
T="$(mktemp -d "${TMPDIR:-/tmp}/gen.XXXXXX")"; trap 'rm -rf "$T"' EXIT
fails=0; pass() { echo "PASS $1"; }; fail() { echo "FAIL $1: $2"; fails=$((fails+1)); }
run() { python3 scripts/gen/runware.py run "$T/job.json" --dry-run 2>&1; }

cat > "$T/job.json" <<'J'
{"id": "t.r1.a", "character": "t", "purpose": "concept", "out": "x.png", "prompt": "a robot",
 "refs": [{"uuid": "11111111-1111-4111-8111-111111111111", "role": "front"}],
 "request": {"model": "google:gemini-nano-banana@3", "resolution": "1K"}}
J
out="$(run)"
echo "$out" | grep -q '"taskType": "imageInference"' && echo "$out" | grep -q '"referenceImages"' \
  && echo "$out" | grep -q '"deliveryMethod": "async"' && echo "$out" | grep -q '"includeCost": true' \
  && pass image || fail image "$out"

cat > "$T/job.json" <<'J'
{"id": "t.r1.b", "character": "t", "purpose": "3d", "out": "x.glb",
 "refs": [{"uuid": "11111111-1111-4111-8111-111111111111", "role": "front"}],
 "request": {"model": "meshy:meshy@7.5", "settings": {"textureModel": "meshy-n1"}}}
J
out="$(run)"
echo "$out" | grep -q '"taskType": "3dInference"' && echo "$out" | grep -q '"images"' \
  && ! echo "$out" | grep -q positivePrompt && pass meshy || fail meshy "$out"

sed -i.bak 's/"uuid": "11111111-1111-4111-8111-111111111111"/"file": "x.png"/' "$T/job.json"
run | grep -q "Meshy refuses uploaded images" && pass meshy_local_file || fail meshy_local_file "no refusal"

cat > "$T/job.json" <<'J'
{"id": "t.r1.c", "character": "t", "purpose": "concept", "out": "x.png", "template": "tpl.sheet4.house",
 "request": {"model": "google:gemini-nano-banana@3"}}
J
run | grep -q "vars not given" && pass template_vars || fail template_vars "missing vars not caught"

cat > "$T/job.json" <<'J'
{"id": "t.r1.d", "character": "t", "purpose": "nonsense", "out": "x.png", "prompt": "a",
 "request": {"model": "google:gemini-nano-banana@3"}}
J
run | grep -q "purpose must be one of" && pass purpose || fail purpose "bad purpose accepted"

[ "$fails" = 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }

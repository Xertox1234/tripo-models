#!/bin/bash
# Tests for scripts/check_character.py's Learning Studio checks (face, FaceScreen UVs, layout file).
# Runs Blender headless with --no-render, so it works inside the sandbox. The uvs_stripped case
# needs npm (registry.npmjs.org) to make a copy of Orb with its unused UVs pruned.
set -u
cd "$(dirname "$0")/.."
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
T="${TMPDIR:-/tmp}/chk"
rm -rf "$T"; mkdir -p "$T"
ORB_WEB=characters/orb/export/orb_web.glb
ORB_V1=characters/orb/export/orb_web_v1.glb
LAYOUT=characters/orb/work/v3/orb.layout.json
fails=0

check() {  # check LABEL [args to check_character.py...]
  local label=$1; shift
  "$BLENDER" -b --factory-startup -P scripts/check_character.py -- "$@" --out "$T/$label" --no-render \
    > "$T/$label.log" 2>&1
}

expect() {  # expect LABEL PYTHON_ASSERTIONS  (r = report["learning_studio"], w = warnings)
  local label=$1 code=$2
  if python3 - "$T/$label/report.json" <<EOF
import json, sys
rep = json.load(open(sys.argv[1]))
r = rep["learning_studio"]; w = rep["warnings"]
$code
EOF
  then echo "PASS $label"; else echo "FAIL $label (log: $T/$label.log)"; fails=$((fails + 1)); fi
}

check v3_ok "$ORB_WEB" --layout "$LAYOUT"
expect v3_ok '
assert r["face_screen_uvs"] is True, r
assert r["layout_file"].endswith("orb.layout.json"), r
assert r["face_ok"] is True, r
assert r["app_ready"] is True, r'

# A copy in a folder with no layout file (export/ now ships orb.layout.json beside orb_web.glb).
mkdir -p "$T/bare"; cp "$ORB_WEB" "$T/bare/orb_web.glb"
check v3_no_layout "$T/bare/orb_web.glb"
expect v3_no_layout '
assert r["layout_file"] is None, r
assert r["face_ok"] is False, r
assert any("layout" in x for x in w), w'

# Default layout: export/<name>_web.glb finds export/<name>.layout.json beside it.
mkdir -p "$T/export"; cp "$ORB_WEB" "$T/export/orb_web.glb"; cp "$LAYOUT" "$T/export/orb.layout.json"
check web_default_layout "$T/export/orb_web.glb"
expect web_default_layout '
assert r["layout_file"] and r["layout_file"].endswith("export/orb.layout.json"), r
assert r["face_ok"] is True, r'

if npx --yes @gltf-transform/cli@4 optimize characters/orb/work/v3/orb_reduced_v3.glb "$T/stripped.glb" \
     --compress meshopt --join false > "$T/stripped_make.log" 2>&1; then
  check uvs_stripped "$T/stripped.glb" --layout "$LAYOUT"
  expect uvs_stripped '
assert r["face_screen_material"] is True, r
assert r["face_screen_uvs"] is False, r
assert r["face_ok"] is False, r'
else
  echo "FAIL uvs_stripped (could not make stripped.glb; log: $T/stripped_make.log)"; fails=$((fails + 1))
fi

check face_none "$ORB_V1" --face none
expect face_none '
assert r["face_ok"] is True, r
assert r["app_ready"] is False, r'

if check shape_keys_rejected "$ORB_WEB" --face shape_keys; then
  echo "FAIL shape_keys_rejected (Blender exited 0)"; fails=$((fails + 1))
else
  echo "PASS shape_keys_rejected"
fi

[ "$fails" -eq 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }

#!/bin/zsh
# Orb's post-build step: from a fresh build_orb.py export to the light web GLB Learning Studio ships.
#
# art/robot/build_orb.py's export_glb() writes the heavy model (about 4 MB, 120k+ triangles, modelled
# eyes, orb_* clip names). Run this on it afterwards:
#   1. prep_reduce.py:   import, drop the importer's bone-shape Icosphere, add Decimate to the helmet and big parts
#   2. rebuild_v2.py:    helmet 0.15, body 0.15, custom normals from the full-res parts, baked
#   3. make_tutor_v3.py: FaceScreen visor + layout, standard clip names, happy_hop, turn_point_up
#   4. optimize.sh --plain (Learning Studio's CSP blocks MeshoptDecoder)
#   5. check_character.py with the layout file: budgets, app_ready, contact sheet
#
# Usage: characters/orb/work/rebuild_from_build.sh RAW_GLB OUT_DIR
# OUT_DIR gets orb_prep.blend, orb_v2.blend, orb_v3.blend, orb_v3.glb, orb.layout.json,
# orb_web_plain.glb and check/. Nothing in export/ or on the drive is touched: copy the result over
# by hand, after a backup, once the check passes.
# Run with the sandbox off: Blender needs the GPU for the contact sheet.
set -e
RAW="$1"; OUT="$2"
[ -f "$RAW" ] && [ -n "$OUT" ] || { echo "Usage: $0 RAW_GLB OUT_DIR"; exit 1; }
HERE="${0:A:h}"
ROOT="${HERE:h:h:h}"
B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$OUT"

run() { "$B" -b --factory-startup "$@" 2>&1 | grep -E '^\[(prep|v2|v3)\]|Error|Traceback' || true; }

run -P "$HERE/prep_reduce.py" -- "$RAW" "$OUT/orb_prep.blend"
run "$OUT/orb_prep.blend" -P "$HERE/rebuild_v2.py" -- 0.15 0.15 "$OUT/orb_v2.blend" "$OUT/orb_v2.glb"
run "$OUT/orb_v2.blend" -P "$HERE/make_tutor_v3.py" -- "$OUT/orb_v3.blend" "$OUT/orb_v3.glb" "$OUT/orb.layout.json"
[ -f "$OUT/orb_v3.glb" ] || { echo "make_tutor_v3.py wrote no GLB"; exit 1; }

"$ROOT/scripts/optimize.sh" --plain "$OUT/orb_v3.glb" "$OUT/orb_web_plain.glb"
"$B" -b --factory-startup -P "$ROOT/scripts/check_character.py" -- "$OUT/orb_web_plain.glb" \
  --out "$OUT/check" --face screen --layout "$OUT/orb.layout.json" >/dev/null 2>&1 || true
python3 - "$OUT/check/report.json" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1]))
print(json.dumps({k: r.get(k) for k in ("summary", "budgets", "all_budgets_ok", "learning_studio", "warnings")}, indent=1))
sys.exit(0 if r.get("all_budgets_ok") and r["learning_studio"].get("app_ready") else 1)
EOF

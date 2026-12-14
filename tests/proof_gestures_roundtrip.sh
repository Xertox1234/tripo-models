#!/bin/bash
# Proof for the gesture library: rebuild Shard's and Orb's clips from library data and compare every
# bone at every frame with the approved clips. Pass: within 1 degree and 1 mm. Then Orb's gestures are
# played on a differently built rig and compared with his clips (tests/gestures/proof_other_rig.py).
# Not part of run_all.sh: it needs the characters' .blend files, which are git-ignored and live in the
# main checkout. Nothing in the characters' folders is written; output goes to $OUT.
#   MODELS=<repo with the .blend files> OUT=<scratch dir> bash tests/proof_gestures_roundtrip.sh
set -u
cd "$(dirname "$0")/.."
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
MODELS="${MODELS:-$HOME/projects/tripo-models}"
OUT="${OUT:-${TMPDIR:-/tmp}/gestures_proof}"
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
mkdir -p "$OUT"
b() { "$BLENDER" -b "$1" --factory-startup --python-exit-code 1 -P "scripts/gestures/$2" -- "${@:3}"; }
fails=0
prove() {  # prove NAME APPROVED_BLEND RIG_BLEND
  local name=$1 approved="$MODELS/characters/$1/work/$2" rig="$MODELS/characters/$1/work/$3"
  for f in "$approved" "$rig"; do [ -f "$f" ] || { echo "FAIL $name: missing $f"; fails=$((fails + 1)); return; }; done
  echo "== $name"
  b "$approved" dump.py --out "$OUT/${name}_ref.json" > "$OUT/${name}_ref.log" 2>&1 \
    && b "$rig" apply.py --profile "characters/$name/gestures.json" --out "$OUT/${name}_applied.blend" > "$OUT/${name}_apply.log" 2>&1 \
    && b "$OUT/${name}_applied.blend" dump.py --out "$OUT/${name}_new.json" > "$OUT/${name}_new.log" 2>&1 \
    || { echo "FAIL $name: a step failed (logs in $OUT)"; grep -h "\[gestures\] cannot\|Error" "$OUT/${name}"_*.log | tail -5; fails=$((fails + 1)); return; }
  "$PY" scripts/gestures/compare.py "$OUT/${name}_ref.json" "$OUT/${name}_new.json" --deg 1 --mm 1 || fails=$((fails + 1))
}
prove shard shard_clips.blend shard_rig.blend
prove orb orb_work_v3.blend orb_work_v3.blend
# Most of Orb's gestures were read out of his own clips, so the comparison above cannot catch an error
# that reading and writing share. This one plays them on a rig built differently (see the script).
echo "== orb's gestures on another rig"
"$BLENDER" -b "$MODELS/characters/orb/work/orb_work_v3.blend" --factory-startup --python-exit-code 1 \
  -P tests/gestures/proof_other_rig.py -- --profile characters/orb/gestures.json > "$OUT/orb_other_rig.log" 2>&1
[ $? -eq 0 ] || fails=$((fails + 1))
grep -E "^(ok|FAIL|other rig)|Error" "$OUT/orb_other_rig.log"
[ "$fails" -eq 0 ] && echo "PROOF PASSES: rebuilt clips match the approved ones" || { echo "PROOF FAILS ($fails)"; exit 1; }

#!/usr/bin/env bash
# Rebuild Shard from the generation to the web GLBs, check them and take viewer shots.
# Run from the repo root with the sandbox off (Blender renders, Chrome, npx): bash characters/shard/work/rebuild.sh
set -euo pipefail
cd "$(dirname "$0")/../../.."
B=/Applications/Blender.app/Contents/MacOS/Blender; S=characters/shard; W=$S/work
q() { grep -E "Error|Traceback|\[mat\] (glow|ear)|twist|→|No errors" || true; }
$B -b --factory-startup -P $W/make_slim.py 2>&1 | q
$B -b --factory-startup -P $W/fix_material.py 2>&1 | q
$B -b --factory-startup -P $W/make_rig.py 2>&1 | q
$B -b --factory-startup -P $W/make_clips.py 2>&1 | q
$B -b --factory-startup $W/shard_clips.blend -P $W/make_face.py 2>&1 | q
$B -b --factory-startup $W/shard_face.blend -P $W/export_preview.py -- "$PWD/$W/shard_reduced.glb" 2>&1 | q
cp $W/shard.layout.json $S/export/shard.layout.json
zsh scripts/optimize.sh --plain $W/shard_reduced.glb $S/export/shard_web_plain.glb 2>&1 | q
zsh scripts/optimize.sh $W/shard_reduced.glb $S/export/shard_web.glb 2>&1 | q
# Learning Studio's copy: the same plain file with its textures as files beside it (see the script).
python3 scripts/externalize_textures.py $S/export/shard_web_plain.glb $S/export/app shard
$B -b --factory-startup -P scripts/check_character.py -- $S/export/shard_web_plain.glb --out $S/inspect/web \
  --face screen --layout $S/export/shard.layout.json >/dev/null 2>&1 || true
bash $W/face_shots.sh /$S/export/shard_web_plain.glb /$S/export/shard.layout.json $S/inspect/web/viewer neutral happy love question | grep STATUS | cut -c1-60
bash $W/clip_shots.sh /$S/export/shard_web_plain.glb $S/inspect/web/clips idle:0 sit_listen:2 curl_rest:2 tail_swirl:1 | grep -c shot
ls -la $S/export $S/inspect/web/contact_sheet.png $S/inspect/web/report.json

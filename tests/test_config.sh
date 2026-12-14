#!/bin/bash
# scripts/stages/config.py and new_character.sh --body: the tutors' configs pass, mistakes are caught,
# and a new character's starter config passes. Plain Python (repo .venv), no Blender.
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
T="$(mktemp -d "${TMPDIR:-/tmp}/config.XXXXXX")"; trap 'rm -rf "$T"' EXIT
fails=0; pass() { echo "PASS $1"; }; fail() { echo "FAIL $1: $2"; fails=$((fails+1)); }

out="$($PY scripts/stages/config.py 2>&1)" && pass tutors_ok || fail tutors_ok "$out"

mkdir -p "$T/typo"
sed -e 's/^sharp_deg/sharp_dge/' -e 's/^voxel_size = .*/voxel_size = "small"/' -e 's/^mirror = .*/mirror = "X"/' \
  characters/orb2/character.toml > "$T/typo/character.toml"
out="$(CHARACTERS_DIR="$T" $PY scripts/stages/config.py typo 2>&1)"
echo "$out" | grep -q "unknown key slim.sharp_dge (did you mean sharp_deg" && pass typo_key || fail typo_key "$out"
echo "$out" | grep -q "rig.voxel_size must be a number" && pass bad_type || fail bad_type "$out"
echo "$out" | grep -q "slim.mirror must be one of" && pass bad_enum || fail bad_enum "$out"
echo "$out" | grep -q "slim.source: work/v1.glb does not exist" && pass missing_source_warns || fail missing_source_warns "$out"
CHARACTERS_DIR="$T" $PY scripts/stages/config.py typo > /dev/null 2>&1 && fail typo_exit "exit 0" || pass typo_exit

CHARACTERS_DIR="$T" scripts/new_character.sh --body biped_chibi newbot > /dev/null 2>&1
grep -q 'template = "biped_chibi"' "$T/newbot/character.toml" 2>/dev/null && grep -q 'prefix = "Newbot"' "$T/newbot/character.toml" \
  && pass starter_written || fail starter_written "$(cat "$T/newbot/character.toml" 2>&1 | head -5)"
out="$(CHARACTERS_DIR="$T" $PY scripts/stages/config.py newbot 2>&1)" && pass starter_valid || fail starter_valid "$out"
out="$(CHARACTERS_DIR="$T" $PY -c 'import sys; sys.path.insert(0, "scripts/stages"); import config; print(config.check("newbot", "face")[0])')"
echo "$out" | grep -q "missing face.centre (needed by face)" && pass face_needs_face || fail face_needs_face "$out"
CHARACTERS_DIR="$T" scripts/new_character.sh --body quadruped pup > /dev/null 2>&1
grep -q 'template = "quadruped"' "$T/pup/character.toml" && grep -q 'body_type = "quadruped"' "$T/pup/character.toml" \
  && pass quadruped_rig || fail quadruped_rig "$(grep template "$T/pup/character.toml")"
CHARACTERS_DIR="$T" scripts/new_character.sh --body wobbly x > /dev/null 2>&1 && fail bad_body "accepted" || pass bad_body
CHARACTERS_DIR="$T" scripts/new_character.sh plain > /dev/null 2>&1
[ ! -e "$T/plain/character.toml" ] && pass no_body_no_toml || fail no_body_no_toml "toml written"

[ "$fails" = 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }

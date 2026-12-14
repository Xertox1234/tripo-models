#!/bin/zsh
# Create the folder layout, NOTES.md and STATUS.md for a new character.
# Usage: scripts/new_character.sh [--imported] [--body biped_chibi|biped_stocky|biped_long_arm|quadruped] <name>
# --body writes a starter character.toml (scripts/character_template.toml) with that clip template and the
#   matching rig template; without it (or with --imported) no character.toml is written.
# --imported (the router's intake, for a model made elsewhere): stages 1 to 4 are written as
#   `skipped (imported)` and Next: intake, so an intake that stops part-way resumes at the intake.
# CHARACTERS_DIR overrides where the folder goes (default: <repo>/characters).
set -e
IMPORTED=0
BODY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --imported) IMPORTED=1; shift ;;
    --body) BODY="$2"; shift 2 ;;
    *) break ;;
  esac
done
case "$BODY" in
  ""|biped_chibi|biped_stocky|biped_long_arm|quadruped) ;;
  *) echo "Bad --body '$BODY': biped_chibi, biped_stocky, biped_long_arm or quadruped"; exit 1 ;;
esac
NAME="$1"
[ -z "$NAME" ] && { echo "Usage: scripts/new_character.sh [--imported] [--body TEMPLATE] <name>"; exit 1; }
# The name becomes a folder and a sed replacement: keep it to letters, digits, - and _.
case "$NAME" in
  -*|*[!A-Za-z0-9_-]*) echo "Bad name '$NAME': use letters, digits, - and _ (not starting with -)"; exit 1 ;;
esac
SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
ROOT="${CHARACTERS_DIR:-$SCRIPTS/../characters}/$NAME"
# An existing folder with a STATUS.md is a character already in the flow: refuse.
# One without (made before the flow, or by hand) gets only what is missing; this is the intake's case.
[ -e "$ROOT/STATUS.md" ] && { echo "$ROOT already exists"; exit 1; }
mkdir -p "$ROOT"/{concept,views,gen,source,work,inspect,export}
[ -e "$ROOT/NOTES.md" ] || cat > "$ROOT/NOTES.md" <<EOF
# $NAME

- Body type: (robot / humanoid / creature)
- Face: (screen face / none)
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up
- Generator and settings used:
- Decisions:
EOF
if [ "$IMPORTED" -eq 1 ]; then
  sed -e "s/{{name}}/$NAME/g" \
      -e 's/^Stage: .*/Stage: intake/' -e 's/^Next: .*/Next: intake/' \
      -e 's/^Waiting for: .*/Waiting for: the rest of the intake (NOTES.md, the check, the evidence)/' \
      -e '/^| [1-4] |/s/| todo  |/| skipped (imported) |/' \
      "$SCRIPTS/status_template.md" > "$ROOT/STATUS.md"
else
  sed "s/{{name}}/$NAME/g" "$SCRIPTS/status_template.md" > "$ROOT/STATUS.md"
fi
if [ -n "$BODY" ] && [ ! -e "$ROOT/character.toml" ]; then
  RIG=biped; [ "$BODY" = quadruped ] && RIG=quadruped
  PREFIX="$(printf '%s' "${NAME:0:1}" | tr '[:lower:]' '[:upper:]')${NAME:1}"
  sed -e "s/{{name}}/$NAME/g" -e "s/{{Prefix}}/$PREFIX/g" -e "s/{{body_type}}/$RIG/g" \
      -e "s/{{rig_template}}/$RIG/g" -e "s/{{clip_template}}/$BODY/g" \
      "$SCRIPTS/character_template.toml" > "$ROOT/character.toml"
fi
echo "Created $ROOT"

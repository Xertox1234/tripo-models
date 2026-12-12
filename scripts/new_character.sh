#!/bin/zsh
# Create the folder layout, NOTES.md and STATUS.md for a new character.
# Usage: scripts/new_character.sh [--imported] <name>
# --imported (the router's intake, for a model made elsewhere): stages 1 to 4 are written as
#   `skipped (imported)` and Next: intake, so an intake that stops part-way resumes at the intake.
# CHARACTERS_DIR overrides where the folder goes (default: <repo>/characters).
set -e
IMPORTED=0
[ "$1" = --imported ] && { IMPORTED=1; shift; }
NAME="$1"
[ -z "$NAME" ] && { echo "Usage: scripts/new_character.sh [--imported] <name>"; exit 1; }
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
echo "Created $ROOT"

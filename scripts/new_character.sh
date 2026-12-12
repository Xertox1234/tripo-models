#!/bin/zsh
# Create the folder layout, NOTES.md and STATUS.md for a new character.
# Usage: scripts/new_character.sh <name>
# CHARACTERS_DIR overrides where the folder goes (default: <repo>/characters).
set -e
NAME="$1"
[ -z "$NAME" ] && { echo "Usage: scripts/new_character.sh <name>"; exit 1; }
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
sed "s/{{name}}/$NAME/g" "$SCRIPTS/status_template.md" > "$ROOT/STATUS.md"
echo "Created $ROOT"

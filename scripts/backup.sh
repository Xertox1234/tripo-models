#!/bin/bash
# Mirror the files git ignores (models, blends, images) into iCloud Drive, so they live off this Mac.
# Text files are backed up by git (origin: github.com/Xertox1234/tripo-models).
#
# Usage: scripts/backup.sh [--dry-run] [--delete]
#   --dry-run  list what would be copied, copy nothing
#   --delete   also remove backup files whose source is gone (off by default: a deleted or
#              broken file here never takes the backup copy with it)
# Destination: $BACKUP_DIR, default iCloud Drive/Backups/tripo-models.
# Copies characters/ and kb/ (test images); skips Blender's .blend1 copies and __pycache__.
# Run after each stage that writes new models, and at least at the end of each character.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ICLOUD="$HOME/Library/Mobile Documents/com~apple~CloudDocs"
DEST="${BACKUP_DIR:-$ICLOUD/Backups/tripo-models}"
dry=0
opts=(-a --exclude '*.blend1' --exclude '__pycache__' --exclude '.DS_Store' --exclude 'kb.sqlite')
for arg in "$@"; do
  case "$arg" in
    --dry-run) opts+=(-n -v); dry=1 ;;
    --delete) opts+=(--delete) ;;
    *) echo "unknown option: $arg"; exit 2 ;;
  esac
done
if [ -z "${BACKUP_DIR:-}" ] && [ ! -d "$ICLOUD" ]; then
  echo "iCloud Drive not found at $ICLOUD (turn on iCloud Drive, or set BACKUP_DIR)"; exit 1
fi
mkdir -p "$DEST"
for dir in characters kb; do
  rsync "${opts[@]}" "$ROOT/$dir/" "$DEST/$dir/"
done
[ "$dry" = 1 ] && { echo "dry run: nothing copied"; exit 0; }
date "+%Y-%m-%d %H:%M" > "$DEST/LAST_BACKUP.txt"
echo "backed up to $DEST ($(du -sh "$DEST" | cut -f1))"

#!/bin/bash
# Tests for scripts/new_character.sh: STATUS.md from the template, CHARACTERS_DIR override, NOTES.md face line.
set -u
cd "$(dirname "$0")/.."
REPO_CHARS="$(pwd)/characters"
T="$(mktemp -d "${TMPDIR:-/tmp}/newchar.XXXXXX")" || { echo "FAIL mktemp"; exit 1; }
fails=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1"; fails=$((fails + 1)); }

CHARACTERS_DIR="$T" scripts/new_character.sh testbot > "$T/run1.log" 2>&1
S="$T/testbot/STATUS.md"; N="$T/testbot/NOTES.md"

[ -f "$S" ] && pass status_exists || fail status_exists
grep -qx 'Stage: 1 brief' "$S" 2>/dev/null && pass stage_line || fail stage_line
grep -qx 'Next: character-brief' "$S" 2>/dev/null && pass next_line || fail next_line
grep -qx 'Waiting for: nothing' "$S" 2>/dev/null && pass waiting_line || fail waiting_line
grep -qx 'Current file: none' "$S" 2>/dev/null && pass current_file_line || fail current_file_line
todo=$(grep -cE '^\| *[0-9]+ *\|.*\| *todo *\|' "$S" 2>/dev/null); todo=${todo:-0}
[ "$todo" -eq 12 ] && pass twelve_todo_rows || fail "twelve_todo_rows (got $todo)"
grep -q '{{name}}' "$S" 2>/dev/null && fail name_filled || pass name_filled
[ -d "$T/testbot/source" ] && pass source_dir || fail source_dir
grep -q 'screen face / none' "$N" 2>/dev/null && pass notes_face || fail notes_face
grep -q 'shape keys' "$N" 2>/dev/null && fail notes_no_shape_keys || pass notes_no_shape_keys
[ -e "$REPO_CHARS/testbot" ] && fail not_in_repo || pass not_in_repo

if CHARACTERS_DIR="$T" scripts/new_character.sh testbot > "$T/run2.log" 2>&1; then
  fail second_run_refused
else
  pass second_run_refused
fi

# An existing folder with no STATUS.md (the intake case): add only what is missing, keep NOTES.md.
mkdir -p "$T/oldbot/work"; echo "# hand-written notes" > "$T/oldbot/NOTES.md"
if CHARACTERS_DIR="$T" scripts/new_character.sh oldbot > "$T/run3.log" 2>&1; then
  pass existing_folder_accepted
else
  fail existing_folder_accepted
fi
[ -f "$T/oldbot/STATUS.md" ] && pass existing_folder_status || fail existing_folder_status
grep -qx '# hand-written notes' "$T/oldbot/NOTES.md" && pass existing_notes_kept || fail existing_notes_kept
[ -d "$T/oldbot/source" ] && pass existing_folder_dirs || fail existing_folder_dirs

rm -rf "$T"
[ "$fails" -eq 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }

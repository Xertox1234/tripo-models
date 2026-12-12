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

# Names go into a path and a sed replacement: only letters, digits, - and _ are accepted.
for bad in 'a/b' 'a&b' '../up' '-x' 'has space'; do
  if CHARACTERS_DIR="$T/names" scripts/new_character.sh "$bad" > "$T/bad.log" 2>&1; then
    fail "bad_name_refused ($bad)"
  else
    pass "bad_name_refused ($bad)"
  fi
done
[ -e "$T/names" ] && [ -n "$(ls -A "$T/names")" ] && fail bad_names_create_nothing || pass bad_names_create_nothing
grep -q 'letters, digits' "$T/bad.log" && pass bad_name_says_why || fail bad_name_says_why

# --imported (the intake): rows 1 to 4 skipped (imported), and STATUS.md points back to the intake,
# so an intake interrupted after this step resumes there instead of at character-brief.
CHARACTERS_DIR="$T" scripts/new_character.sh --imported impbot > "$T/run4.log" 2>&1
I="$T/impbot/STATUS.md"
skipped=$(grep -cE '^\| *[1-4] *\|.*\| *skipped \(imported\) *\|' "$I" 2>/dev/null); skipped=${skipped:-0}
[ "$skipped" -eq 4 ] && pass imported_rows_skipped || fail "imported_rows_skipped (got $skipped)"
todo=$(grep -cE '^\| *[0-9]+ *\|.*\| *todo *\|' "$I" 2>/dev/null); todo=${todo:-0}
[ "$todo" -eq 8 ] && pass imported_rest_todo || fail "imported_rest_todo (got $todo)"
grep -qx 'Stage: intake' "$I" 2>/dev/null && pass imported_stage || fail imported_stage
grep -qx 'Next: intake' "$I" 2>/dev/null && pass imported_next || fail imported_next
grep -q 'character-brief' <(grep -E '^(Stage|Next|Waiting for):' "$I" 2>/dev/null) && fail imported_not_brief || pass imported_not_brief

rm -rf "$T"
[ "$fails" -eq 0 ] && echo "ALL PASS" || { echo "$fails FAILED"; exit 1; }

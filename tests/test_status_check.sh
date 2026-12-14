#!/bin/bash
# Tests for scripts/status_check.py (STATUS.md drift against files and git).
# Usage: bash tests/test_status_check.sh
cd "$(dirname "$0")/.." || exit 1
REPO="$PWD"
CHECK="$REPO/scripts/status_check.py"
T="$(mktemp -d "${TMPDIR:-/tmp}/statuscheck.XXXXXX")"
FAIL=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; FAIL=1; }

# status <dir> <stage line> <current file> <state of every row 1-12, space separated>
status() {
  local dir="$1" stage="$2" current="$3"; shift 3
  mkdir -p "$dir"
  { echo "# x status"; echo "Stage: $stage"; echo "Next: none"; echo "Waiting for: nothing"
    echo "Current file: $current"; echo
    echo "| # | Stage | Skill | State | Approved / note |"; echo "|---|---|---|---|---|"
    local n=1; for s in "$@"; do printf '|%2d | S | k | %s | %s |\n' "$n" "$s" "${NOTE-reviewer PASS, approved 2026-12-14}"; n=$((n+1)); done
  } > "$dir/STATUS.md"
}
DONE="done done done done done done done done done done done done"
TODO="todo todo todo todo todo todo todo todo todo todo todo todo"

R="$T/repo"; mkdir -p "$R/characters"
git -C "$R" init -q -b main && git -C "$R" config user.email t@t && git -C "$R" config user.name t

# good: complete, export there, all committed.
status "$R/characters/good" complete export/good.glb $DONE
mkdir -p "$R/characters/good/export" && touch "$R/characters/good/export/good.glb"
# ref: reference folder, no STATUS.md.
mkdir -p "$R/characters/ref" && touch "$R/characters/ref/REFERENCE.md"
git -C "$R" add -A && git -C "$R" commit -qm init

out="$(python3 "$CHECK" --root "$R")"; code=$?
[ "$code" -eq 0 ] && [ "$out" = "no drift" ] && pass clean || fail clean "exit $code: $out"

# behind: STATUS says stage 1, but export and gen outputs are on disk (the orb2 case).
status "$R/characters/behind" "1 brief" none $TODO
mkdir -p "$R/characters/behind/export" "$R/characters/behind/gen"
touch "$R/characters/behind/export/b.glb" "$R/characters/behind/gen/a.glb"
# missing: Current file names a file that is not there.
status "$R/characters/missing" "12 viewer" export/gone.glb $DONE
# open: complete with a todo row.
status "$R/characters/open" complete none done done done done done done done todo done done done done
# nostatus: a folder with neither STATUS.md nor REFERENCE.md.
mkdir -p "$R/characters/nostatus"; touch "$R/characters/nostatus/x.txt"

out="$(python3 "$CHECK" --root "$R")"; code=$?
[ "$code" -eq 1 ] && pass drift-exit || fail drift-exit "exit $code"
has() { printf '%s\n' "$out" | grep -qF -- "$2" && pass "$1" || fail "$1" "missing '$2' in: $out"; }
has behind-row "behind: stage 10 row says todo, but its output is there (export/b.glb)"
has behind-gen "behind: stage 4 row says todo"
has behind-stage "behind: Stage: 1 brief is behind the files (stage 10 output exists)"
has missing "missing: Current file: export/gone.glb does not exist"
has missing-export "missing: stage 10 says done, but export/ has no .glb"
has open "open: Stage: complete, but rows 8 are still todo/doing"
has nostatus "nostatus: no STATUS.md"
has untracked "behind: not committed:"
printf '%s\n' "$out" | grep -q -- "- good:" && fail good-silent "good reported: $out" || pass good-silent
printf '%s\n' "$out" | grep -q -- "- ref:" && fail ref-silent "ref reported: $out" || pass ref-silent

# gates: done rows with no reviewer PASS (6, 11) or, once complete, no approval (8, 9).
NOTE="" status "$R/characters/gates" complete none $DONE
mkdir -p "$R/characters/gates/export" && touch "$R/characters/gates/export/g.glb"
NOTE="" status "$R/characters/midway" "12 viewer" none $DONE
mkdir -p "$R/characters/midway/export" && touch "$R/characters/midway/export/m.glb"
out="$(python3 "$CHECK" --root "$R")"
has gate-reviewer6 "gates: stage 6 is done without a recorded reviewer PASS"
has gate-reviewer11 "gates: stage 11 is done without a recorded reviewer PASS"
has gate-approval8 "gates: stage 8 is done without a recorded approval"
has gate-approval9 "gates: stage 9 is done without a recorded approval"
printf '%s\n' "$out" | grep -q -- "midway: stage 8 is done without a recorded approval" \
  && fail gate-midway "approval demanded before complete" || pass gate-midway
rm -rf "$R/characters/gates" "$R/characters/midway"

# branch: a local branch with a commit not on main.
git -C "$R" checkout -q -b side && git -C "$R" commit -q --allow-empty -m side && git -C "$R" checkout -q main
out="$(python3 "$CHECK" --root "$R")"
has branch "repo: branch side has 1 commit(s) not on main"

# worktree: git-ignored export only in the main checkout counts as there.
printf 'export/\n' > "$R/.gitignore"; git -C "$R" add -A && git -C "$R" commit -qm all
git -C "$R" worktree add -q "$T/wt" -b wt
out="$(python3 "$CHECK" --root "$T/wt")"
printf '%s\n' "$out" | grep -q -- "- good: Current file" && fail worktree "export not found via main: $out" || pass worktree

# quiet: nothing printed when clean.
C="$T/clean"; mkdir -p "$C/characters"; status "$C/characters/a" complete none $DONE
mkdir -p "$C/characters/a/export" && touch "$C/characters/a/export/a.glb"
out="$(python3 "$CHECK" --root "$C" --quiet)"; code=$?
[ "$code" -eq 0 ] && [ -z "$out" ] && pass quiet || fail quiet "exit $code: $out"

rm -rf "$T"
exit $FAIL

#!/bin/bash
# Structure test for the workshop flow's skills.
# - using-workshop (the router): frontmatter, the routing rules and a red-flags table.
# - every skill named in the STATUS template's Skill column: the stage frame
#   (## Entry check / ## Checklist / ## Exit), the next skill named in Exit, and no shape-key face option.
# A stage skill whose folder is missing is a FAIL: the flow needs all of them.
# Usage: bash tests/test_skills.sh [SKILLS_DIR]

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
SKILLS="${1:-$REPO/.claude/skills}"
TEMPLATE="$REPO/scripts/status_template.md"

fails=0
pass() { echo "PASS: $1"; }
fail() { echo "FAIL: $1"; fails=$((fails + 1)); }

# section FILE HEADING -> the lines under "## HEADING" up to the next "## " heading
section() {
  awk -v h="## $2" '
    $0 == h { on = 1; next }
    on && /^## / { exit }
    on { print }
  ' "$1"
}

frontmatter_ok() { # FILE NAME
  local f="$1" n="$2"
  [ "$(head -1 "$f")" = "---" ] || return 1
  awk 'NR==1{next} /^---$/{exit} {print}' "$f" > "$TMPF"
  grep -qx "name: $n" "$TMPF" && grep -q '^description: .' "$TMPF"
}

TMPF="$(mktemp "${TMPDIR:-/tmp}/skills.XXXXXX")"
trap 'rm -f "$TMPF"' EXIT

# --- stage order from the template: unique skills in row order ---
order=()
prev=""
while IFS='|' read -r _ num stage skill _; do
  skill="${skill// /}"
  [[ "$num" =~ [0-9] ]] || continue
  [ -n "$skill" ] || continue
  [ "$prev" = "$skill" ] || order+=("$skill")
  prev="$skill"
done < "$TEMPLATE"
[ "${#order[@]}" -gt 0 ] || { echo "FAIL: no skills read from $TEMPLATE"; exit 1; }

# --- router ---
R="$SKILLS/using-workshop/SKILL.md"
if [ ! -f "$R" ]; then
  fail "using-workshop: SKILL.md missing"
else
  frontmatter_ok "$R" using-workshop && pass "using-workshop: frontmatter" || fail "using-workshop: frontmatter name/description"
  for word in STATUS.md character-brief intake "Stage: complete" "Going back" "Current file:" "Stage 7, rig: using rig-character."; do
    grep -qF "$word" "$R" && pass "using-workshop: mentions '$word'" || fail "using-workshop: does not mention '$word'"
  done
  rows=$(awk '/[Rr]ed flags/{on=1} on && /^\|/ && !/^\|[- |]+\|$/ {n++} END{print n+0}' "$R")
  # rows includes the header row
  [ "$rows" -ge 6 ] && pass "using-workshop: red-flags table has $((rows - 1)) rows" || fail "using-workshop: red-flags table needs >= 5 rows (has $((rows > 0 ? rows - 1 : 0)))"
fi

# --- stage skills ---
last=$(( ${#order[@]} - 1 ))
for i in "${!order[@]}"; do
  s="${order[$i]}"
  f="$SKILLS/$s/SKILL.md"
  if [ ! -f "$f" ]; then
    fail "$s: no SKILL.md"
    continue
  fi
  frontmatter_ok "$f" "$s" && pass "$s: frontmatter" || fail "$s: frontmatter name: $s / description:"
  for h in "Entry check" "Checklist" "Exit"; do
    grep -qx "## $h" "$f" && pass "$s: ## $h" || fail "$s: no '## $h' heading"
  done

  entry="$(section "$f" "Entry check")"
  if grep -qF "STATUS.md" <<<"$entry" && grep -q '`todo`' <<<"$entry" && grep -q '`doing`' <<<"$entry"; then
    pass "$s: Entry check reads STATUS.md and stops on earlier todo/doing"
  else
    fail "$s: Entry check must name STATUS.md and earlier \`todo\` / \`doing\` rows"
  fi

  exit_s="$(section "$f" "Exit")"
  grep -qF "Current file:" <<<"$exit_s" && pass "$s: Exit updates Current file:" || fail "$s: Exit does not name 'Current file:'"
  if [ "$i" -eq "$last" ]; then
    if grep -q '`none`' <<<"$exit_s" && grep -q 'complete' <<<"$exit_s"; then
      pass "$s: Exit ends the flow (Next: none, Stage: complete)"
    else
      fail "$s: last stage's Exit must set \`none\` and complete"
    fi
  else
    nxt="${order[$((i + 1))]}"
    if grep -qF "$nxt" <<<"$exit_s"; then
      if [ -d "$SKILLS/$nxt" ]; then
        pass "$s: Exit names next skill $nxt"
      else
        fail "$s: Exit names $nxt, which has no folder"
      fi
    else
      fail "$s: Exit does not name the next skill $nxt"
    fi
  fi

  # shape keys are not a face option: any mention must be a negation
  bad=$(grep -in 'shape[ _-]key' "$f" | grep -viE "not|never|no |cannot|can't|isn't|retired|removed" || true)
  [ -z "$bad" ] && pass "$s: no shape-key face option" || fail "$s: offers shape keys: $bad"
done

# --- resume paths and docs agree with the skills ---
grep -qF '`reopened' "$R" && pass "using-workshop: Going back uses a reopened state" || fail "using-workshop: Going back must use a \`reopened\` state, not \`doing\`"
bad=$(grep -ln 'back to `doing`' "$SKILLS"/*/SKILL.md 2>/dev/null || true)
[ -z "$bad" ] && pass "no skill reopens a row as doing" || fail "reopens a row as \`doing\` (Entry checks would route back): $bad"
E="$SKILLS/export-character/SKILL.md"
if [ -f "$E" ]; then
  section "$E" "Entry check" | grep -qF "first of rows 10 to 12" && pass "export-character: resumes at the first unfinished of rows 10 to 12" || fail "export-character: Entry must resume at the first of rows 10 to 12 not done"
fi
grep -qF "Stage 5, stage 11" "$REPO/CLAUDE.md" && fail "CLAUDE.md: says stage 5 needs a reviewer PASS (it only records the verdict)" || pass "CLAUDE.md: stage 5 records the verdict"
grep -E '^\| 5 \|' "$REPO/README.md" | grep -q "must PASS" && fail "README: stage 5 row says the reviewer must PASS" || pass "README: stage 5 row records the verdict"

echo
if [ "$fails" -gt 0 ]; then
  echo "FAILED: $fails failure(s)"; exit 1
fi
echo "ALL PASS"

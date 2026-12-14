#!/bin/bash
# Tests for .claude/hooks/session-start.sh (the SessionStart hook).
# Usage: bash tests/test_session_start.sh
cd "$(dirname "$0")/.." || exit 1
REPO="$PWD"
HOOK="$REPO/.claude/hooks/session-start.sh"
FX="$REPO/tests/fixtures/hook"
T="$(mktemp -d "${TMPDIR:-/tmp}/hook.XXXXXX")"
FAIL=0

pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; FAIL=1; }

# run_hook <case> [root]: runs the hook, checks exit 0 and valid JSON, leaves the context in $T/<case>.ctx
run_hook() {
  local name="$1"; shift
  env -u CLAUDE_PROJECT_DIR bash "$HOOK" "$@" > "$T/$name.json" 2> "$T/$name.err"
  local code=$?
  [ "$code" -eq 0 ] || { fail "$name" "exit $code ($(head -c 300 "$T/$name.err"))"; return 1; }
  python3 -c 'import json,sys; d=json.load(sys.stdin); sys.stdout.write(d["hookSpecificOutput"]["additionalContext"])' \
    < "$T/$name.json" > "$T/$name.ctx" 2> "$T/$name.perr" \
    || { fail "$name" "output is not the hook JSON ($(head -c 300 "$T/$name.perr"))"; return 1; }
  return 0
}

has() { grep -qF -- "$2" "$T/$1.ctx"; }

# ok: full STATUS.md, and a router skill with quotes, a backslash and a tab.
SKILL_LINE="$(grep -F 'quotes' "$FX/ok/.claude/skills/using-workshop/SKILL.md")"
if ! printf '%s' "$SKILL_LINE" | grep -q "$(printf '\t')"; then
  fail ok "fixture skill line has no tab"
elif run_hook ok "$FX/ok"; then
  if ! has ok "$SKILL_LINE"; then fail ok "skill text not intact"
  elif ! has ok "stage 4 generate, next new-character (generate)"; then fail ok "status line missing"
  elif ! has ok "<EXTREMELY_IMPORTANT>"; then fail ok "no EXTREMELY_IMPORTANT tag"
  else pass ok; fi
fi

# nostatus: a character folder with no STATUS.md.
if run_hook nostatus "$FX/nostatus"; then
  has nostatus "no STATUS.md (run the intake)" && pass nostatus || fail nostatus "intake line missing"
fi

# garbled: STATUS.md without a Next: line.
if run_hook garbled "$FX/garbled"; then
  has garbled "next ?" && pass garbled || fail garbled "missing field not shown as ?"
fi

# ctrl: a STATUS.md with control characters JSON can't carry raw (\x01, ESC, \x1f) must still give valid JSON.
mkdir -p "$T/ctrl/characters/zap"
printf 'Stage: 6 clean\001up\033[0m\nNext: slim-mesh\037\nWaiting for: nothing\nCurrent file: work/zap.blend\n' \
  > "$T/ctrl/characters/zap/STATUS.md"
if run_hook ctrl "$T/ctrl"; then
  has ctrl "next slim-mesh, waiting for nothing" && pass ctrl || fail ctrl "status line missing"
fi

# real: no argument and no CLAUDE_PROJECT_DIR, so the hook finds the repo from its own path.
if run_hook real; then
  has real "orb: stage complete" && pass real || fail real "orb line missing"
fi

# drift: a character whose STATUS.md is behind its files gets a Drift section (needs the check script in ROOT).
mkdir -p "$T/drift/characters/zed/export" "$T/drift/scripts"
cp "$REPO/scripts/status_check.py" "$T/drift/scripts/"
sed 's/{{name}}/zed/g' "$REPO/scripts/status_template.md" > "$T/drift/characters/zed/STATUS.md"
touch "$T/drift/characters/zed/export/zed.glb"
if run_hook drift "$T/drift"; then
  if ! has drift "## Drift"; then fail drift "no Drift section"
  elif ! has drift "zed: stage 10 row says todo"; then fail drift "drift line missing"
  else pass drift; fi
fi
# no drift section when the ok fixture has no check script.
if has ok "## Drift"; then fail nodrift "Drift section without drift"; else pass nodrift; fi

rm -rf "$T"
[ "$FAIL" -eq 0 ] && echo "ALL PASS" || exit 1

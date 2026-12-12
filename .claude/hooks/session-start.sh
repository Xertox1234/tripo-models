#!/bin/bash
# SessionStart hook: injects the using-workshop router skill and one status line per character.
# Usage: session-start.sh [ROOT]   (ROOT defaults to $CLAUDE_PROJECT_DIR, else this script's ../..)
# Bash builtins only; always exits 0 so a bad STATUS.md never blocks a session.

if [ -n "$1" ]; then
  ROOT="$1"
elif [ -n "$CLAUDE_PROJECT_DIR" ]; then
  ROOT="$CLAUDE_PROJECT_DIR"
else
  here="${BASH_SOURCE[0]%/*}"
  [ "$here" = "${BASH_SOURCE[0]}" ] && here=.
  ROOT="$(cd "$here/../.." 2>/dev/null && pwd)"
fi

escape_for_json() {
  local s="$1"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  s="${s//$'\n'/\\n}"
  s="${s//$'\r'/\\r}"
  s="${s//$'\t'/\\t}"
  printf '%s' "$s"
}

SKILL_FILE="$ROOT/.claude/skills/using-workshop/SKILL.md"
if [ -f "$SKILL_FILE" ]; then
  skill="$(< "$SKILL_FILE")"
else
  skill="using-workshop skill missing: run the flow by reading CLAUDE.md"
fi

chars=""
for dir in "$ROOT"/characters/*/; do
  [ -d "$dir" ] || continue
  name="${dir%/}"; name="${name##*/}"
  status="$dir/STATUS.md"
  if [ ! -f "$status" ]; then
    chars+="- $name: no STATUS.md (run the intake)"$'\n'
    continue
  fi
  stage="" next="" waiting="" current=""
  while IFS= read -r line || [ -n "$line" ]; do
    line="${line%$'\r'}"
    case "$line" in
      "Stage: "*)        [ -z "$stage" ]   && stage="${line#Stage: }" ;;
      "Next: "*)         [ -z "$next" ]    && next="${line#Next: }" ;;
      "Waiting for: "*)  [ -z "$waiting" ] && waiting="${line#Waiting for: }" ;;
      "Current file: "*) [ -z "$current" ] && current="${line#Current file: }" ;;
    esac
  done < "$status"
  chars+="- $name: stage ${stage:-?}, next ${next:-?}, waiting for ${waiting:-?}, file ${current:-?}"$'\n'
done
[ -z "$chars" ] && chars="- none yet"$'\n'

context="<EXTREMELY_IMPORTANT>"$'\n'"$skill"$'\n\n'"## Characters"$'\n'"$chars""</EXTREMELY_IMPORTANT>"

printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$(escape_for_json "$context")"
exit 0

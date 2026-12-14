#!/bin/bash
# Tests for scripts/gestures (the gesture library). Plain-Python tests (tests/gestures/py_*.py) run
# with the project's Python; Blender tests (tests/gestures/bl_*.py) run headless with no render, so
# they work inside the sandbox. They build their own armatures: no model files are needed.
# Run one file: bash tests/test_gestures.sh bl_apply
set -u
cd "$(dirname "$0")/.."
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
T="${TMPDIR:-/tmp}/gestures"
mkdir -p "$T"
fails=0
for f in tests/gestures/py_*.py tests/gestures/bl_*.py; do
  [ -e "$f" ] || continue
  name="$(basename "$f" .py)"
  [ $# -gt 0 ] && [ "$1" != "$name" ] && continue
  case "$name" in
    py_*) "$PY" "$f" > "$T/$name.log" 2>&1 ;;
    bl_*) "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$f" > "$T/$name.log" 2>&1 ;;
  esac
  if [ $? -eq 0 ]; then echo "PASS $name"; else
    echo "FAIL $name (log: $T/$name.log)"; grep -vE "^(Blender|Read|$)" "$T/$name.log" | tail -n 12 | sed 's/^/     /'
    fails=$((fails + 1)); fi
done
[ "$fails" -eq 0 ] && echo "ALL GESTURE TESTS PASS" || { echo "$fails FAILED"; exit 1; }

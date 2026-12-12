#!/bin/bash
# Runs every tests/test_*.sh; exits non-zero if any fails. Output of each test goes to its own log.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOGS="$(mktemp -d "${TMPDIR:-/tmp}/run_all.XXXXXX")"
failed=()
for t in "$HERE"/test_*.sh; do
  name="$(basename "$t" .sh)"
  if bash "$t" > "$LOGS/$name.log" 2>&1; then
    echo "ok   $name"
  else
    echo "FAIL $name (log: $LOGS/$name.log)"
    tail -n 15 "$LOGS/$name.log" | sed 's/^/     /'
    failed+=("$name")
  fi
done
echo
if [ "${#failed[@]}" -gt 0 ]; then
  echo "FAILED: ${failed[*]}"
  exit 1
fi
echo "ALL TESTS PASS"

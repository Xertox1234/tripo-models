#!/bin/bash
# Tests for scripts/optimize.sh: the default output is meshopt-compressed; --plain gives an
# uncompressed copy (for an app with no MeshoptDecoder) with the same parts and FaceScreen UVs.
# Needs npm (registry.npmjs.org) for glTF Transform.
set -u
cd "$(dirname "$0")/.."
IN=characters/orb/work/v3/orb_reduced_v3.glb
T="$(mktemp -d "${TMPDIR:-/tmp}/opt.XXXXXX")" || { echo "FAIL mktemp"; exit 1; }
fails=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1"; fails=$((fails + 1)); }

# glb_json FILE -> the GLB's JSON chunk
glb_json() {
  python3 - "$1" <<'EOF'
import json, struct, sys
b = open(sys.argv[1], "rb").read()
n = struct.unpack_from("<I", b, 12)[0]
print(json.dumps(json.loads(b[20:20 + n])))
EOF
}

# expect FILE PYTHON_ASSERTIONS  (g = the glTF JSON)
expect() {
  local name=$1 file=$2 code=$3
  if glb_json "$file" 2>/dev/null | python3 -c "
import json, sys
g = json.load(sys.stdin)
used = g.get('extensionsUsed', []); req = g.get('extensionsRequired', [])
names = {n.get('name') for n in g.get('nodes', [])}
mats = {m.get('name') for m in g.get('materials', [])}
$code"; then pass "$name"; else fail "$name"; fi
}

if scripts/optimize.sh "$IN" "$T/web.glb" > "$T/web.log" 2>&1; then
  expect default_meshopt "$T/web.glb" "assert 'EXT_meshopt_compression' in req, req"
else
  fail "default_runs (log: $T/web.log)"
fi

if scripts/optimize.sh --plain "$IN" "$T/plain.glb" > "$T/plain.log" 2>&1; then
  expect plain_uncompressed "$T/plain.glb" "assert 'EXT_meshopt_compression' not in used + req, (used, req)"
  expect plain_keeps_parts "$T/plain.glb" "assert {'OrbUpperArm.L', 'OrbUpperArm.R', 'OrbTorso', 'OrbNeck'} <= names, sorted(names)"
  expect plain_keeps_facescreen "$T/plain.glb" "assert 'FaceScreen' in mats, mats"
  grep -q "Validation" "$T/plain.log" && pass plain_validated || fail plain_validated
else
  fail "plain_runs (log: $T/plain.log)"
fi

[ "$fails" -eq 0 ] && { rm -rf "$T"; echo "ALL PASS"; } || { echo "$fails FAILED (logs in $T)"; exit 1; }

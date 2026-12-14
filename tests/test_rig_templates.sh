#!/bin/bash
# Rig templates (scripts/stages/rig_templates.py): bones placed from landmarks on saved voxel grids of
# the shipped tutors must stay close to their hand-placed [[rig.bones]] (regression guard for the
# landmark ratios). Needs Blender only for its numpy; no .blend files are opened.
set -u -o pipefail
cd "$(dirname "$0")/.."
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b --factory-startup --python-exit-code 1 --python-expr '
import sys, tomllib
from pathlib import Path
import numpy as np
sys.path.insert(0, "scripts/stages")
import rig_templates as rt
D = Path("kb/tests/2026-12-14_rig_templates/data")
cases = [("joe", "biped", {}), ("alto2", "biped", {"ears": True, "tail": True}),
         ("orb2", "biped", {}), ("shard2", "quadruped", {})]
fails = 0
for name, tpl, opts in cases:
    toml = Path(f"characters/{name}/character.toml")
    if not toml.exists():
        print(f"SKIP {name} (no character.toml)"); continue
    d = np.load(D / f"{name}_vox.npz")
    g = rt.Grid(d["G"], d["lo"], float(d["r"]), float(d["H"]))
    tb = rt.biped(rt.probe_biped(g), **opts) if tpl == "biped" else rt.quadruped(rt.probe_quadruped(g))
    ref = {b["name"]: b for b in tomllib.loads(toml.read_text())["rig"]["bones"]}
    errs = [np.linalg.norm(np.subtract(b[e], ref[b["name"]][e])) / g.H * 100
            for b in tb if b["name"] in ref and b["name"] != "root" for e in ("head", "tail")]
    missing = [n for n in ref if n not in {b["name"] for b in tb}]
    ok = not missing and np.mean(errs) < 4.0 and max(errs) < 8.0
    print(("PASS" if ok else "FAIL"), name, f"mean {np.mean(errs):.1f}% max {max(errs):.1f}% of height", missing or "")
    fails += not ok
print("ALL PASS" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
' 2>&1 | grep -E "PASS|FAIL|SKIP|Error|Traceback"

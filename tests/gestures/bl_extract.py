"""Extract is the opposite of apply: a clip read back out of a rig and applied again gives the same motion."""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, make_biped, profile_for, seven  # noqa: E402
from gestures.build import apply_profile, make_context, write_action  # noqa: E402
from gestures.compare import compare  # noqa: E402
from gestures.dump import dump_rig  # noqa: E402
from gestures.extract import extract_action  # noqa: E402
from gestures.schema import load_gesture, save_gesture  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())

# a rolled rig in another rest pose: apply, extract, apply the extract, compare
rig = make_biped("Rig", roll_deg=25, arms="apose")
prof = profile_for(rig, clips=seven("_test_nod"))
apply_profile(rig, prof, library_dir=TEST_LIBRARY)
before = dump_rig(rig)
assert set(before) == set(prof.clips) and len(before["nod"]) == 34 and "head" in before["nod"]["9"]["turn"]
ctx = make_context(rig, prof)
g = extract_action(rig, bpy.data.actions["nod"], "nod_again", ctx)
assert g.kind == "sampled" and g.body == "biped" and not g.loop
assert 4 <= len(g.keys) < 34, len(g.keys)                       # reduced, not one key per frame
assert g.keys[0].frame == 1 and g.keys[-1].frame == 34
k9 = min(g.keys, key=lambda k: abs(k.frame - 9))
assert k9.turns is not None and abs(k9.turns["head"].turn[0] - 14) < 1.0, k9   # in reference-pose turns, not this rig's
assert "torso" not in g.keys[0].turns                             # roles that never move are left out
assert max(k.root[2] for k in g.keys) > 0.09                      # root movement as a fraction of height
save_gesture(g, library_dir=tmp)
prof.clips["nod"] = "nod_again"
(tmp / "biped" / "_test_nod.json").write_text((TEST_LIBRARY / "biped" / "_test_nod.json").read_text())
apply_profile(rig, prof, library_dir=tmp)
worst = compare(before, dump_rig(rig), clips=["nod"])
assert worst["nod"]["deg"] < 0.5 and worst["nod"]["mm"] < 0.5, worst

# the extract fits a different rig too: same pose on the reference-pose rig
other = make_biped("Other")
prof_o = profile_for(other, clips=seven("_test_nod"))
apply_profile(other, prof_o, library_dir=TEST_LIBRARY)
want = dump_rig(other)
prof_o.clips["nod"] = "nod_again"
apply_profile(other, prof_o, library_dir=tmp)
worst = compare(want, dump_rig(other), clips=["nod"])
assert worst["nod"]["deg"] < 0.5, worst

# two equal rotations compare as equal, a known turn as its angle (no rounding floor)
from gestures.compare import turn_between  # noqa: E402
assert turn_between([0.9238795, 0.3826834, 0, 0], [0.9238795, 0.3826834, 0, 0]) < 1e-4
assert abs(turn_between([1, 0, 0, 0], [0.9238795, 0.3826834, 0, 0]) - 45) < 1e-3
assert abs(turn_between([1, 0, 0, 0], [-0.9238795, -0.3826834, 0, 0]) - 45) < 1e-3

# compare notices a difference and a missing clip
shifted = json.loads(json.dumps(want))
shifted["nod"]["9"]["turn"]["head"] = [1.0, 0.0, 0.0, 0.0]
assert compare(want, shifted, clips=["nod"])["nod"]["deg"] > 10
try:
    compare(want, {}, clips=["nod"]); raise AssertionError("compare accepted a missing clip")
except KeyError as e:
    assert "nod" in str(e)

# Review Focus 5: a half turn of the root and an arm turned 170 degrees never go the long way round
spin = make_biped("Spin")
sctx = make_context(spin, profile_for(spin))
write_action(spin, "spin", load_gesture("biped", "_test_spin", TEST_LIBRARY), sctx)
d = dump_rig(spin)["spin"]


def step_deg(frames: dict, bone: str) -> float:
    worst_step = 0.0
    for f in range(2, len(frames) + 1):
        a, b = frames[str(f - 1)]["turn"][bone], frames[str(f)]["turn"][bone]
        dot = min(1.0, abs(sum(x * y for x, y in zip(a, b))))
        worst_step = max(worst_step, math.degrees(2 * math.acos(dot)))
    return worst_step


assert step_deg(d, "root") < 20 and step_deg(d, "shoulder.R") < 20, (step_deg(d, "root"), step_deg(d, "shoulder.R"))
mid = d["25"]["turn"]["root"]
assert abs(abs(mid[3]) - 1) < 1e-3, mid                           # facing away at the middle key
g2 = extract_action(spin, bpy.data.actions["spin"], "spin2", sctx)
turned = [k.turns["root"].turn[2] for k in g2.keys if k.turns and "root" in k.turns]
assert max(abs(t) for t in turned) > 179 and all(abs(b - a) < 100 for a, b in zip(turned, turned[1:])), turned
write_action(spin, "spin2", g2, sctx)
worst = compare({"spin": d}, {"spin": dump_rig(spin)["spin2"]}, clips=["spin"])
assert worst["spin"]["deg"] < 0.5 and worst["spin"]["mm"] < 0.5, worst

# command lines: extract a clip to a library folder, dump two files, compare them
bpy.ops.wm.read_factory_settings(use_empty=True)
cli = make_biped("Cli", arms="tpose")
apply_profile(cli, profile_for(cli, clips=seven("_test_nod")), library_dir=TEST_LIBRARY)
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "clips.blend"))
doc = {"character": "cli", "body": "biped", "rig": "Cli", "bones": json.loads(cli["roles"]), "clips": seven("_test_nod")}
(tmp / "gestures.json").write_text(json.dumps(doc))
B = [bpy.app.binary_path, "-b", str(tmp / "clips.blend"), "--factory-startup", "--python-exit-code", "1", "-P"]


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(B + [str(REPO / "scripts/gestures" / script), "--", *args], capture_output=True, text=True)


r = run("extract_cli.py", "--profile", str(tmp / "gestures.json"), "--action", "wave", "--as", "wave_x",
        "--loop", "--library", str(tmp))
assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
gx = load_gesture("biped", "wave_x", tmp)
assert gx.loop and gx.kind == "sampled" and "[gestures] wave_x:" in r.stdout
r = run("extract_cli.py", "--profile", str(tmp / "gestures.json"), "--action", "nope", "--as", "x", "--library", str(tmp))
assert r.returncode != 0 and "nope" in r.stdout
r = run("dump.py", "--out", str(tmp / "a.json"))
assert r.returncode == 0 and len(json.loads((tmp / "a.json").read_text())) == 7, r.stdout[-800:]
PY = sys.executable
same = subprocess.run([PY, str(REPO / "scripts/gestures/compare.py"), str(tmp / "a.json"), str(tmp / "a.json"),
                       "--deg", "1", "--mm", "1"], capture_output=True, text=True)
assert same.returncode == 0 and "nod" in same.stdout, same.stdout + same.stderr
bad = json.loads((tmp / "a.json").read_text())
bad["nod"]["9"]["turn"]["head"] = [1.0, 0.0, 0.0, 0.0]
del bad["wave"]
(tmp / "b.json").write_text(json.dumps(bad))
diff = subprocess.run([PY, str(REPO / "scripts/gestures/compare.py"), str(tmp / "a.json"), str(tmp / "b.json"),
                       "--deg", "1", "--mm", "1"], capture_output=True, text=True)
assert diff.returncode == 1 and "FAIL nod" in diff.stdout and "wave" in diff.stdout and "missing" in diff.stdout, diff.stdout
print("bl_extract ok")

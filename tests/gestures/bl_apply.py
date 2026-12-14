"""Apply: the clips meet the tutor's contract, and a rig or profile the engine cannot use is refused whole."""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, delta, make_biped, pitch_deg, profile_for, seven, tail_at  # noqa: E402
from gestures.build import apply_profile, check_lean  # noqa: E402
from gestures.schema import STANDARD_CLIPS, SchemaError  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
rig = make_biped("Rig", roll_deg=20)
prof = profile_for(rig, clips=seven("_test_nod"))
res = apply_profile(rig, prof, library_dir=TEST_LIBRARY)
ad = rig.animation_data

# the contract
assert res.clips == list(STANDARD_CLIPS), res.clips
assert sorted(a.name for a in bpy.data.actions) == sorted(STANDARD_CLIPS)
assert sorted(t.name for t in ad.nla_tracks) == sorted(STANDARD_CLIPS)
for t in ad.nla_tracks:
    assert t.mute and len(t.strips) == 1 and t.strips[0].name == t.name, t.name
    assert t.strips[0].action.name == t.name and int(t.strips[0].frame_start) == 1
assert ad.action.name == "idle" and bpy.context.scene.render.fps == 24
assert res.bone_count == len(rig.data.bones) == 21
assert all(pb.rotation_quaternion == Quaternion() and pb.location.length == 0 for pb in rig.pose.bones)
assert res.skipped_roles == ["thumb.L", "thumb.R"]

# the pose is what the gesture says: head pitched 14 degrees at frame 9, root lifted 0.1 of the height
assert abs(pitch_deg(delta(rig, "nod", 9, "head")) - 14) < 0.05
assert abs(pitch_deg(delta(rig, "nod", 17, "head")) + 4) < 0.05
assert abs(tail_at(rig, "nod", 9, "root").z - tail_at(rig, "nod", 1, "root").z - 0.1) < 1e-4
# a chain turn is split over its bones: 30 degrees over three finger bones, 10 each
f0 = delta(rig, "nod", 9, "finger0.L")
f2 = delta(rig, "nod", 9, "finger2.L")
assert abs(math.degrees(f0.to_quaternion().angle) - 10) < 0.05 and abs(math.degrees(f2.to_quaternion().angle) - 30) < 0.05

# applying again replaces, never duplicates
apply_profile(rig, prof, library_dir=TEST_LIBRARY)
assert len(bpy.data.actions) == 7 and len(ad.nla_tracks) == 7
# --only makes just those clips
rig_o = make_biped("Only")
res_o = apply_profile(rig_o, profile_for(rig_o, clips=seven("_test_nod")), only=["nod", "wave"], library_dir=TEST_LIBRARY)
assert res_o.clips == ["wave", "nod"] and [t.name for t in rig_o.animation_data.nla_tracks] == ["wave", "nod"]


def refused(r, p, word: str) -> None:
    n = len(bpy.data.actions)
    try:
        apply_profile(r, p, library_dir=TEST_LIBRARY)
        raise AssertionError(f"applied a rig or profile that should fail on {word!r}")
    except SchemaError as e:
        assert word in str(e), (word, str(e))
    assert len(bpy.data.actions) == n and r.animation_data is None, "something was written before the refusal"


# Review Focus 1: a role mapped to a bone the rig lacks
r = make_biped("Bad1"); p = profile_for(r, clips=seven("_test_nod")); p.bones["torso"] = ["nope"]
refused(r, p, "nope")
# a missing required role
r = make_biped("Bad2"); p = profile_for(r, clips=seven("_test_nod")); del p.bones["head"]
refused(r, p, "head")
# a gesture the library lacks
r = make_biped("Bad3"); p = profile_for(r, clips=seven("_test_nod")); p.clips["wave"] = "no_such_gesture"
refused(r, p, "no_such_gesture")
# Review Focus 3: not a lean rig
r = make_biped("Bad4"); r.pose.bones["elbow.L"].constraints.new("COPY_ROTATION")
refused(r, profile_for(r, clips=seven("_test_nod")), "constraint on elbow.L")
r = make_biped("Bad5")
bpy.context.view_layer.objects.active = r
bpy.ops.object.mode_set(mode="EDIT")
for i in range(40):
    eb = r.data.edit_bones.new(f"extra{i}")
    eb.head, eb.tail = (0, 0, 0), (0, 0.1, 0)
bpy.ops.object.mode_set(mode="OBJECT")
refused(r, profile_for(r, clips=seven("_test_nod")), "61 bones (limit 60)")
check_lean(rig)

# Review Focus 2: a rig without fingers gets the gesture without them
nof = make_biped("NoFingers", fingers=False)
res_n = apply_profile(nof, profile_for(nof, clips=seven("_test_nod")), library_dir=TEST_LIBRARY)
assert {"fingers.L", "fingers.R"} <= set(res_n.skipped_roles)
assert abs(pitch_deg(delta(nof, "nod", 9, "head")) - 14) < 0.05

# amplitude and limits come from the profile
half = make_biped("Half")
apply_profile(half, profile_for(half, clips=seven("_test_nod"), scale={"head": 0.5}), library_dir=TEST_LIBRARY)
assert abs(pitch_deg(delta(half, "nod", 9, "head")) - 7) < 0.05
assert abs(tail_at(half, "nod", 9, "root").z - tail_at(half, "nod", 1, "root").z - 0.1) < 1e-4
small = make_biped("Small")
apply_profile(small, profile_for(small, clips=seven("_test_nod"), scale={"all": 0.5}), library_dir=TEST_LIBRARY)
assert abs(pitch_deg(delta(small, "nod", 9, "head")) - 7) < 0.05
assert abs(tail_at(small, "nod", 9, "root").z - tail_at(small, "nod", 1, "root").z - 0.05) < 1e-4
lim = make_biped("Lim")
apply_profile(lim, profile_for(lim, clips=seven("_test_nod"),
                               limits={"head": {"min": [-5, 0, 0], "max": [5, 0, 0]}}), library_dir=TEST_LIBRARY)
assert abs(pitch_deg(delta(lim, "nod", 9, "head")) - 5) < 0.05
# a pose override changes one pose of one clip
ov = make_biped("Ov")
p = profile_for(ov, clips=seven("_test_nod"))
p.overrides = {"nod": {"down": {"head": __import__("gestures.schema", fromlist=["RoleTurn"]).RoleTurn((20, 0, 0))}}}
apply_profile(ov, p, library_dir=TEST_LIBRARY)
assert abs(pitch_deg(delta(ov, "nod", 9, "head")) - 20) < 0.05 and abs(pitch_deg(delta(ov, "wave", 9, "head")) - 14) < 0.05

# a rig in another rest pose gets the same pose: hands end up where the reference rig's do
tp = make_biped("TP", arms="tpose", roll_deg=50)
apply_profile(tp, profile_for(tp, clips=seven("_test_nod")), library_dir=TEST_LIBRARY)
got = {f: tail_at(tp, "nod", f, "hand.L").copy() for f in (1, 9)}
ref = make_biped("Ref")  # clip names are global in a file, so this replaces TP's actions: read TP first
apply_profile(ref, profile_for(ref, clips=seven("_test_nod")), library_dir=TEST_LIBRARY)
for f in (1, 9):
    assert (got[f] - tail_at(ref, "nod", f, "hand.L")).length < 2e-3, f

# the command line: a saved rig and a profile file in, a .blend with the clips out
tmp = Path(tempfile.mkdtemp())
bpy.ops.wm.read_factory_settings(use_empty=True)  # a clean file holding only this rig
cli = make_biped("Cli")
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "rig.blend"))
doc = {"character": "cli", "body": "biped", "rig": "Cli", "bones": json.loads(cli["roles"]), "clips": seven("_test_nod")}
(tmp / "gestures.json").write_text(json.dumps(doc))
run = subprocess.run([bpy.app.binary_path, "-b", str(tmp / "rig.blend"), "--factory-startup", "--python-exit-code", "1",
                      "-P", str(REPO / "scripts/gestures/apply.py"), "--", "--profile", str(tmp / "gestures.json"),
                      "--out", str(tmp / "out.blend"), "--only", "idle,nod", "--library", str(TEST_LIBRARY)],
                     capture_output=True, text=True)
assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
assert "[gestures] nod: frames 1-34" in run.stdout and "skipped roles: thumb.L, thumb.R" in run.stdout, run.stdout[-800:]
bpy.ops.wm.open_mainfile(filepath=str(tmp / "out.blend"))
assert sorted(a.name for a in bpy.data.actions) == ["idle", "nod"]
assert bpy.data.objects["Cli"].animation_data.action.name == "idle"
# and a bad profile fails the command without writing the file
doc["bones"]["torso"] = "nope"
(tmp / "bad.json").write_text(json.dumps(doc))
run = subprocess.run([bpy.app.binary_path, "-b", str(tmp / "rig.blend"), "--factory-startup", "--python-exit-code", "1",
                      "-P", str(REPO / "scripts/gestures/apply.py"), "--", "--profile", str(tmp / "bad.json"),
                      "--out", str(tmp / "bad.blend"), "--library", str(TEST_LIBRARY)], capture_output=True, text=True)
assert run.returncode != 0 and "nope" in run.stdout + run.stderr and not (tmp / "bad.blend").exists()
print("bl_apply ok")

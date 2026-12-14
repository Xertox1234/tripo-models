"""The smaller cases the whole-branch review left for later: inputs that should be refused, the end of a
resampled transfer, overwriting a library gesture, and what an apply leaves behind when it fails."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, all_fcurves, make_biped, make_quadruped, profile_for, seven  # noqa: E402
from gestures.build import apply_profile, make_context, write_action  # noqa: E402
from gestures.extract import extract_action  # noqa: E402
from gestures.schema import LIBRARY_DIR, PoleSpec, SchemaError, load_body, load_gesture  # noqa: E402
from gestures.transfer import transfer_action  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())
body = load_body("biped")


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def refused(call, *words):
    """The call raises SchemaError and the message has every word."""
    try:
        call()
    except SchemaError as e:
        assert all(w in str(e) for w in words), str(e)
        return str(e)
    raise AssertionError(f"accepted; expected a refusal mentioning {words}")


# a mirrored armature (negative scale) is refused, for a source and for a rig to apply to
src = make_biped("Src")
write_action(src, "wave", load_gesture("biped", "wave"), make_context(src, profile_for(src)))
roles = json.loads(src["roles"])
src.scale = (-1, 1, 1)
bpy.context.view_layer.update()
refused(lambda: transfer_action(src, bpy.data.actions["wave"], body, roles, "x"), "mirrored")
refused(lambda: apply_profile(src, profile_for(src)), "mirrored")
src.scale = (1, 1, 1)
bpy.context.view_layer.update()

# extract refuses a profile that scales or limits: what it stored would not be what the clip does
wave = bpy.data.actions["wave"]
refused(lambda: extract_action(src, wave, "x", make_context(src, profile_for(src, scale={"all": 0.5}))), "scale")
refused(lambda: extract_action(src, wave, "x", make_context(
    src, profile_for(src, limits={"head": {"min": [-5, -5, -5], "max": [5, 5, 5]}}))), "limits")
assert extract_action(src, wave, "x", make_context(src, profile_for(src))).keys

# a transfer keeps the source's last pose when the new length is not a whole number of frames:
# 13 intervals at 30 fps are 10.4 at 24; the root is still rising at the end
fresh()
# (keyed by hand, on an armature 100 units tall inside an object scaled 0.01: root movement is stored as a
# fraction of height whatever the units)
rise = make_biped("Rise", height=100)
rise.scale = (0.01, 0.01, 0.01)
bpy.context.view_layer.update()
root = rise.pose.bones["root"]
for frame, up in ((1, 0.0), (14, 13.0)):
    root.location = (0.0, up, 0.0)          # the root bone lies along +Z, so its own Y is up
    root.keyframe_insert("location", frame=frame)
for fc in all_fcurves():
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
bpy.context.scene.render.fps = 30
g = transfer_action(rise, rise.animation_data.action, body, json.loads(rise["roles"]), "rise")
bpy.context.scene.render.fps = 24
assert g.keys[-1].frame == 11, g.keys[-1].frame
assert abs(g.keys[-1].root[2] - 0.13) < 0.001, g.keys[-1].root

# an authored turn of 180 degrees or more between two keys is refused (it would play the short way round)
fresh()
rig = make_biped("Big")
refused(lambda: apply_profile(rig, profile_for(rig, clips=seven("_test_bigturn")), library_dir=TEST_LIBRARY),
        "root", "270", "in between")
assert not bpy.data.actions
# judged after the profile's scale: at half size the same gesture is 135 and 180, which can be played
apply_profile(rig, profile_for(rig, clips=seven("_test_bigturn"), scale={"root": 0.5}), library_dir=TEST_LIBRARY)
# nothing in the shipped library trips it, on rigs with other chain lengths either
for make, kind in ((make_biped, "biped"), (make_quadruped, "quadruped"), (lambda n: make_quadruped(n, tail_bones=4), "quadruped")):
    fresh()
    r = make("Lib")
    names = sorted(p.stem for p in (LIBRARY_DIR / kind).glob("*.json"))
    assert len(apply_profile(r, profile_for(r, clips={n: n for n in names})).clips) == len(names)

# clips keyed in Euler angles on a bone the library is about to switch to quaternions: refused unless
# this apply replaces them
fresh()
rig = make_biped("Eul")
head = rig.pose.bones["head"]
head.rotation_mode = "XYZ"
for frame, x in ((1, 0.0), (10, 0.3)):
    head.rotation_euler = (x, 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=frame)
old = rig.animation_data.action
old.name = "old_look"
refused(lambda: apply_profile(rig, profile_for(rig), only=["nod"]), "old_look", "head", "Euler")
assert head.rotation_mode == "XYZ" and "nod" not in bpy.data.actions
old.name = "nod"
apply_profile(rig, profile_for(rig), only=["nod"])
assert head.rotation_mode == "QUATERNION"

# an apply that fails while writing (a limb spun by a wrong pole) leaves none of its clips behind
fresh()
quad = make_quadruped()
n_bones = len(quad.data.bones)
clips = {**seven("_test_twist"), "turn_point_up": "_test_hop"}     # six clips are written before the one that fails
bad = profile_for(quad, clips=clips, pole={"front": PoleSpec(-90.0, (0.0, 0.9, 0.0)), "back": PoleSpec(-90.0, (0.0, -0.9, 0.0))})
refused(lambda: apply_profile(quad, bad, library_dir=TEST_LIBRARY), "pole")
assert not [a.name for a in bpy.data.actions], [a.name for a in bpy.data.actions]
assert not quad.animation_data.nla_tracks and quad.animation_data.action is None
assert len(quad.data.bones) == n_bones and not any(len(pb.constraints) for pb in quad.pose.bones)

# turn_point_up: the library raises the arm high; with Orb's override the upper arm is level, and the
# forearm points the same way in both
import math  # noqa: E402
from gestures.schema import load_profile  # noqa: E402


def arm_at_point(overrides):
    fresh()
    r = make_biped("Arm")
    apply_profile(r, profile_for(r, overrides=overrides), only=["turn_point_up"])
    r.animation_data.action = bpy.data.actions["turn_point_up"]
    bpy.context.scene.frame_set(25)
    return [(r.pose.bones[b].tail - r.pose.bones[b].head).normalized() for b in ("shoulder.R", "elbow.R")]


def from_down(v):
    return math.degrees(math.acos(max(-1.0, min(1.0, -v.z))))


plain_upper, plain_fore = arm_at_point({})
orb_upper, orb_fore = arm_at_point(load_profile(REPO / "characters" / "orb" / "gestures.json").overrides)
assert 145 <= from_down(plain_upper) <= 160, from_down(plain_upper)
assert 95 <= from_down(orb_upper) <= 105, from_down(orb_upper)
assert math.degrees(plain_fore.angle(orb_fore)) < 0.5 and from_down(orb_fore) > 150, (from_down(plain_fore), from_down(orb_fore))

# the command lines: no silent overwrite of a library gesture, no silent choice between several actions
fresh()
rig = make_biped("Rig")
ctx = make_context(rig, profile_for(rig))
write_action(rig, "wave", load_gesture("biped", "wave"), ctx)
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "one.blend"))
write_action(rig, "other", load_gesture("biped", "nod"), ctx)
rig.animation_data.action = bpy.data.actions["wave"]
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "two.blend"))
(tmp / "map.json").write_text(rig["roles"])
(tmp / "p.json").write_text(json.dumps({"character": "t", "body": "biped", "rig": "Rig", "bones": json.loads(rig["roles"]),
                                        "clips": seven("wave")}))
B = [bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1"]
TRANSFER = B + ["-P", str(REPO / "scripts/gestures/transfer.py"), "--", "--body", "biped", "--map", str(tmp / "map.json"),
                "--library", str(tmp)]
EXTRACT = B + [str(tmp / "one.blend"), "-P", str(REPO / "scripts/gestures/extract_cli.py"), "--", "--profile", str(tmp / "p.json"),
               "--action", "wave", "--library", str(tmp)]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def says_no(cmd, *words):
    code, out = run(cmd)
    assert code != 0 and "[gestures] cannot" in out and "Traceback" not in out and all(w in out for w in words), out[-1200:]


made = tmp / "biped" / "dup.json"
code, out = run(TRANSFER + ["--source", str(tmp / "one.blend"), "--as", "dup"])
assert code == 0 and made.exists(), out[-1200:]
made.write_text(made.read_text() + "\n")                       # mark it, to see that a refusal leaves it alone
marked = made.read_text()
says_no(TRANSFER + ["--source", str(tmp / "one.blend"), "--as", "dup"], "dup", "--force")
says_no(EXTRACT + ["--as", "dup"], "dup", "--force")
assert made.read_text() == marked
for cmd in (TRANSFER + ["--source", str(tmp / "one.blend"), "--as", "dup", "--force"], EXTRACT + ["--as", "dup", "--force"]):
    made.write_text(marked)
    code, out = run(cmd)
    assert code == 0 and made.read_text() != marked, out[-1200:]

says_no(TRANSFER + ["--source", str(tmp / "two.blend"), "--as", "pick"], "--action", "other", "wave")
assert not (tmp / "biped" / "pick.json").exists()
code, out = run(TRANSFER + ["--source", str(tmp / "two.blend"), "--as", "pick", "--action", "other"])
assert code == 0 and "from other" in out, out[-1200:]
print("bl_deferred ok")

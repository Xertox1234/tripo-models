"""Cases the whole-branch review found: profile scale on a half turn, inputs that were wrong but accepted,
per-bone chain poses on a chain of another length, and loops."""
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, make_biped, make_quadruped, profile_for, seven, use_clip  # noqa: E402
from gestures.build import apply_profile, make_context, write_action  # noqa: E402
from gestures.compare import compare  # noqa: E402
from gestures.dump import dump_rig  # noqa: E402
from gestures.schema import SchemaError, load_body, load_gesture  # noqa: E402
from gestures.transfer import transfer_action  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())


def yaw(rig, clip):
    """The root's turn about up at every frame of the clip, in degrees, unwrapped."""
    use_clip(rig, clip)
    action = bpy.data.actions[clip]
    pb = rig.pose.bones["root"]
    rest_inv = pb.bone.matrix_local.to_3x3().inverted()
    out, last = [], 0.0
    for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
        bpy.context.scene.frame_set(f)
        z = math.degrees((pb.matrix.to_3x3() @ rest_inv).to_euler().z)
        while z - last > 180:
            z -= 360
        while z - last < -180:
            z += 360
        out.append(z)
        last = z
    return out


# scale.root halves the turn-away of turn_point_up: 90 degrees, the same way round, never back through the front
rig = make_biped("Half")
apply_profile(rig, profile_for(rig, scale={"root": 0.5}), only=["turn_point_up"])
turn = yaw(rig, "turn_point_up")
assert abs(max(turn) - 90) < 1 and min(turn) > -1, (min(turn), max(turn))
assert max(abs(b - a) for a, b in zip(turn, turn[1:])) < 20
bpy.ops.wm.read_factory_settings(use_empty=True)

# an override must name a pose the gesture has
rig = make_biped("Rig")
for overrides, word in (({"nod": {"dwon": {}}}, "dwon"),):
    try:
        apply_profile(rig, profile_for(rig, clips=seven("_test_nod"), overrides=overrides), library_dir=TEST_LIBRARY)
        raise AssertionError("accepted an override for a pose the gesture does not have")
    except SchemaError as e:
        assert word in str(e) and not bpy.data.actions, str(e)
bpy.ops.wm.read_factory_settings(use_empty=True)

# a per-bone tail pose bends a shorter or longer tail as far as Shard's six bones
def tip_turn(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q = make_quadruped("Quad", tail_bones=n)
    g = load_gesture("quadruped", "tail_swirl")
    assert g.poses["swirl_l"]["tail"].per_bone is not None
    write_action(q, "tail_swirl", g, make_context(q, profile_for(q)))
    use_clip(q, "tail_swirl")
    frame = next(k.frame for k in g.keys if k.pose == "swirl_l")
    bpy.context.scene.frame_set(frame)
    pb = q.pose.bones[f"tail_{n:02d}"]
    return math.degrees((pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()).to_quaternion().angle)


six = tip_turn(6)
assert six > 90, six
for n in (4, 8):
    assert abs(tip_turn(n) - six) < 8, (n, tip_turn(n), six)
bpy.ops.wm.read_factory_settings(use_empty=True)

# transfer: a trim outside the action, and an action that does not move this rig, are refused
body = load_body("biped")
src = make_biped("Src")
ctx = make_context(src, profile_for(src))
write_action(src, "spin", load_gesture("biped", "spin"), ctx)
roles = ctx.roles.bones
spin = bpy.data.actions["spin"]
try:
    transfer_action(src, spin, body, roles, "x", trim=(500, 600))
    raise AssertionError("transferred frames the action does not have")
except SchemaError as e:
    assert "500" in str(e), str(e)
stranger = make_biped("Stranger", rename={b: "x_" + b for b in src.pose.bones.keys()})
try:
    transfer_action(stranger, spin, body, {r: ["x_" + b for b in bs] for r, bs in roles.items()}, "x")
    raise AssertionError("transferred an action that does not animate the rig")
except SchemaError as e:
    assert "spin" in str(e), str(e)

# --loop leaves a motion that already loops alone
plain = transfer_action(src, spin, body, roles, "plain")
looped = transfer_action(src, spin, body, roles, "looped", loop=True)
a, b = make_biped("A"), make_biped("B")
write_action(a, "plain", plain, make_context(a, profile_for(a)))
write_action(b, "looped", looped, make_context(b, profile_for(b)))
w = compare({"c": dump_rig(a)["plain"]}, {"c": dump_rig(b)["looped"]})["c"]
assert w["deg"] < 1.0 and w["mm"] < 1.0, w

# the command lines answer a bad file with one line, not a traceback
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_biped("Rig")
write_action(rig, "wave", load_gesture("biped", "wave"), make_context(rig, profile_for(rig)))
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "rig.blend"))
(tmp / "map.json").write_text(rig["roles"])
(tmp / "broken.json").write_text("{not json")
(tmp / "junk.fbx").write_text("not an fbx")
(tmp / "p.json").write_text('{"character": "t", "body": "biped", "rig": "Rig", "bones": ["torso"], "clips": {}}')
B = [bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1"]
T = ["-P", str(REPO / "scripts/gestures/transfer.py"), "--", "--body", "biped", "--as", "x", "--library", str(tmp)]
cases = {
    "trim": B + T + ["--source", str(tmp / "rig.blend"), "--map", str(tmp / "map.json"), "--trim", "abc"],
    "map": B + T + ["--source", str(tmp / "rig.blend"), "--map", str(tmp / "broken.json")],
    "fbx": B + T + ["--source", str(tmp / "junk.fbx"), "--map", str(tmp / "map.json")],
    "profile": B + [str(tmp / "rig.blend"), "-P", str(REPO / "scripts/gestures/apply.py"), "--",
                    "--profile", str(tmp / "p.json"), "--out", str(tmp / "out.blend")],
}
for name, cmd in cases.items():
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + r.stderr
    assert r.returncode != 0 and "[gestures] cannot" in out and "Traceback" not in out, (name, out[-1200:])
assert not (tmp / "biped" / "x.json").exists() and not (tmp / "out.blend").exists()
# a missing output folder is made, not a crash after the work is done
(tmp / "ok.json").write_text('{"character": "t", "body": "biped", "rig": "Rig", "bones": %s, "clips": %s}'
                             % (rig["roles"], __import__("json").dumps(seven("wave"))))
r = subprocess.run(B + [str(tmp / "rig.blend"), "-P", str(REPO / "scripts/gestures/apply.py"), "--",
                        "--profile", str(tmp / "ok.json"), "--out", str(tmp / "new" / "dir" / "out.blend")],
                   capture_output=True, text=True)
assert r.returncode == 0 and (tmp / "new" / "dir" / "out.blend").exists(), (r.stdout + r.stderr)[-1200:]
print("bl_review ok")

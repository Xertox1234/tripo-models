"""Limb targets: feet stay planted or reach a target, and the temporary IK leaves nothing behind."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, all_fcurves, delta, make_quadruped, profile_for, tail_at  # noqa: E402
from gestures.build import make_context, write_action  # noqa: E402
from gestures.limbs import twist_guard  # noqa: E402
from gestures.rigmath import limb_length  # noqa: E402
from gestures.schema import PoleSpec, SchemaError, load_gesture  # noqa: E402

rig = make_quadruped()
n = len(rig.data.bones)
ctx = make_context(rig, profile_for(rig))
LEG_BONES = [f"{b}.{s}" for b in ("upper_arm", "forearm", "thigh", "shin") for s in "LR"]
ENDS = ("forearm.L", "forearm.R", "shin.L", "shin.R")
rest_tail = {b: (rig.matrix_world @ rig.data.bones[b].tail_local).copy() for b in ENDS}

# planted: the body drops, the paws stay where they were
write_action(rig, "hop", load_gesture("quadruped", "_test_hop", TEST_LIBRARY), ctx)
assert abs(tail_at(rig, "hop", 8, "root").z - tail_at(rig, "hop", 1, "root").z + 0.05 * ctx.height) < 1e-4
for f in (1, 4, 8, 12, 16):
    for b in ENDS:
        off = (tail_at(rig, "hop", f, b) - rest_tail[b]).length
        assert off < 0.002, (f, b, off)
# the legs really bent to do it
assert math.degrees(delta(rig, "hop", 8, "forearm.L").to_quaternion().angle) > 5
# at the planted rest frame the IK leaves the legs as they were (the pole choice does not spin them)
for b in LEG_BONES:
    a = math.degrees(delta(rig, "hop", 1, b).to_quaternion().angle)
    assert a < 1.0, (b, a)

# nothing left behind
assert len(rig.data.bones) == n and not any(len(pb.constraints) for pb in rig.pose.bones)
assert not any("constraints[" in fc.data_path or "gesture_ik" in fc.data_path for fc in all_fcurves())
assert [t.name for t in rig.animation_data.nla_tracks] == ["hop"] and rig.mode == "OBJECT"

# a target: the front paws go to an offset given in limb lengths, mirrored for the right side
write_action(rig, "reach", load_gesture("quadruped", "_test_reach", TEST_LIBRARY), ctx)
L = limb_length(rig, ctx.roles, ctx.body.limbs["front"], "L")
moved_l = tail_at(rig, "reach", 10, "forearm.L") - rest_tail["forearm.L"]
moved_r = tail_at(rig, "reach", 10, "forearm.R") - rest_tail["forearm.R"]
assert (moved_l - Vector((0.05 * L, -0.3 * L, 0.1 * L))).length < 0.003, moved_l
assert (moved_r - Vector((-0.05 * L, -0.3 * L, 0.1 * L))).length < 0.003, moved_r
assert (tail_at(rig, "reach", 10, "shin.L") - rest_tail["shin.L"]).length < 1e-4     # back legs untouched
assert abs(math.degrees(delta(rig, "reach", 10, "head").to_euler("XYZ").x) - 10) < 0.1  # the keyed pose survives the bake

# the twist guard
assert twist_guard(rig, bpy.data.actions["reach"], ctx) < 30
write_action(rig, "twist", load_gesture("quadruped", "_test_twist", TEST_LIBRARY), ctx)
try:
    twist_guard(rig, bpy.data.actions["twist"], ctx)
    raise AssertionError("the twist guard passed a leg spun 120 degrees")
except SchemaError as e:
    assert "upper_arm.L" in str(e), str(e)

# a profile can fix the pole: stated angle and position are used as given
rig2 = make_quadruped("Quad2")
ctx2 = make_context(rig2, profile_for(rig2, pole={"front": PoleSpec(90.0, (0.0, 0.9, 0.0)), "back": PoleSpec(-90.0, (0.0, -0.9, 0.0))}))
write_action(rig2, "hop", load_gesture("quadruped", "_test_hop", TEST_LIBRARY), ctx2)
for b in ENDS:
    assert (tail_at(rig2, "hop", 8, b) - rest_tail[b]).length < 0.002, b

# a dead straight leg has no bend to follow: the knee goes the way the body type says (a biped's, forward),
# also when the armature is built Y-up inside a turned object
from rigs import make_biped, stand_up  # noqa: E402
for turned in (False, True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    man = make_biped("Man", straight_legs=True)
    if turned:
        stand_up(man)
    write_action(man, "step", load_gesture("biped", "_test_step", TEST_LIBRARY), make_context(man, profile_for(man)))
    for s in "LR":
        knee0, knee = tail_at(man, "step", 1, f"leg.{s}"), tail_at(man, "step", 10, f"leg.{s}")
        assert knee.y < knee0.y - 0.02 and abs(knee.x - knee0.x) < 0.01, (turned, s, tuple(knee - knee0))
        assert tail_at(man, "step", 10, f"knee.{s}").z > tail_at(man, "step", 1, f"knee.{s}").z + 0.05   # the foot came up
print("bl_limbs ok")

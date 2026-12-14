"""Rig maths: turns survive bone roll, a rig in another rest pose is corrected to the reference pose."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import make_biped, make_quadruped, profile_for  # noqa: E402
from gestures.rigmath import (limb_length, local_to_turn, matrix_turn, resolve_bones, rest_corrections,  # noqa: E402
                              rig_height, spread, turn_matrix, turn_to_local)
from gestures.schema import SchemaError, load_body  # noqa: E402


def angle(m) -> float:
    return math.degrees(m.to_quaternion().angle)


def posed_direction(rig, bone: str) -> Vector:
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    return (pb.tail - pb.head).normalized()


body = load_body("biped")
down, tpose = make_biped("A"), make_biped("B", arms="tpose", roll_deg=37)

# a turn survives the trip through a rolled bone's local frame
t = turn_matrix((20, -35, 60))
b = tpose.data.bones["elbow.L"]
back = local_to_turn(b, turn_to_local(b, t))
assert angle(back @ t.inverted()) < 1e-3, angle(back @ t.inverted())
# and on an unrolled bone pointing along +Z a turn about X is a pitch about the bone's own X
assert abs(turn_to_local(down.data.bones["torso"], turn_matrix((30, 0, 0))).angle - math.radians(30)) < 1e-5

# the reference-pose rig needs no correction
roles = resolve_bones(down, body, profile_for(down))
assert roles.skipped == ["thumb.L", "thumb.R"]  # the test biped has no thumbs
assert roles.bones["fingers.L"] == ["finger0.L", "finger1.L", "finger2.L"]
c_down = rest_corrections(down, body, profile_for(down), roles)
assert all(angle(m) < 1.0 for m in c_down.values()), {r: angle(m) for r, m in c_down.items()}

# a T-pose rig is turned into the reference pose: shoulders come down about 46 degrees
prof_t = profile_for(tpose)
roles_t = resolve_bones(tpose, body, prof_t)
c = rest_corrections(tpose, body, prof_t, roles_t)
assert 40 < angle(c["shoulder.L"]) < 50, angle(c["shoulder.L"])
for role in ("shoulder.L", "elbow.L", "hand.L", "shoulder.R", "elbow.R", "hand.R"):
    tpose.pose.bones[role].rotation_quaternion = turn_to_local(tpose.data.bones[role], c[role])
for role in ("shoulder.L", "elbow.L", "hand.L", "shoulder.R", "elbow.R", "hand.R"):
    off = math.degrees(posed_direction(tpose, role).angle(Vector(body.reference[role])))
    assert off < 0.5, (role, off)

# a profile can state a correction outright
forced = rest_corrections(tpose, body, profile_for(tpose, rest_correction={"hand.L": (0, 0, 80)}), roles_t)
assert angle(forced["hand.L"] @ turn_matrix((0, 0, 80)).inverted()) < 1e-3

# chains
assert spread((12, 0, 6), 1.0, 6) == [(2, 0, 1)] * 6
w = spread((10, 0, 0), 1.6, 6)
assert abs(sum(x[0] for x in w) - 10) < 1e-6 and w[5][0] > w[0][0]

# measurements
assert abs(rig_height(down) - 1.0) < 1e-5 and abs(rig_height(make_biped("C", height=2.0)) - 2.0) < 1e-5
quad = make_quadruped()
qroles = resolve_bones(quad, load_body("quadruped"), profile_for(quad))
assert abs(limb_length(quad, qroles, load_body("quadruped").limbs["front"], "L") - (0.1641 + 0.1702)) < 2e-3

# Euler choice follows the previous key
got = matrix_turn(turn_matrix((0, 0, 180)), near=(0, 0, 170))
assert all(abs(a - e) < 1e-3 for a, e in zip(got, (0, 0, 180))), got
got = matrix_turn(turn_matrix((0, 0, -170)), near=(0, 0, 185))
assert abs(got[2] - 190) < 1e-3, got

# a mapped bone the rig lacks, and a required role with no bone
p = profile_for(down); p.bones["torso"] = ["nope"]
try:
    resolve_bones(down, body, p); raise AssertionError("accepted a missing bone")
except SchemaError as e:
    assert "nope" in str(e) and "torso" in str(e)
p = profile_for(down); del p.bones["head"]
try:
    resolve_bones(down, body, p); raise AssertionError("accepted a missing required role")
except SchemaError as e:
    assert "head" in str(e)
nof = make_biped("NF", fingers=False)
assert set(resolve_bones(nof, body, profile_for(nof)).skipped) == {"fingers.L", "fingers.R", "thumb.L", "thumb.R"}
print("bl_rigmath ok")

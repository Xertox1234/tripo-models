"""Stage 8 for Alto (rebuild, alto2; ported from the old Alto's make_clips.py with the new
body's arm and leg lengths, and more head life in idle): key the 7 standard tutor clips and the brief's 3 extras.

Run from the repo root:
  Blender -b --factory-startup -P characters/alto2/work/make_clips.py
Reads work/alto_rig.blend, writes work/alto_clips.blend. One action per clip, each on its own muted
NLA track of the same name (the glTF exporter writes every action); idle is left active.

Poses are written in world terms, so bone rolls don't matter. Alto faces -Y, up is +Z, and `.L`
is his own left (+X). A bone's turn is given in the rest pose and rides on its parent's pose:
- `t((axis, degrees), ...)`: turns about world axes. X: + nods or leans forward, - lifts a leg
  forward. Z: + turns to his left. Y: + tilts toward his left... for the head; for arms use arm().
- `arm(side, upper, fore, hand)`: the directions the upper arm, forearm and hand should point,
  relative to the body, written for the left arm (x is mirrored for "R").
- `squat(deg)`: bends both knees with the feet kept flat, and returns how far the root must drop.
Alto is a calm coach: measured, deliberate, unhurried. Slow eases, modest amplitudes.
"""
import math
from pathlib import Path
from typing import cast

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/alto2/work/alto_rig.blend"
OUT = ROOT / "characters/alto2/work/alto_clips.blend"

Pose = dict[str, Quaternion]
Loc = tuple[float, float, float]
Key = tuple[int, Pose, Loc]  # frame, turns, root location

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# Rest directions of the left arm's bones (make_rig.py).
ARM_REST = {"upper_arm": Vector((0.10, -0.02, -0.14)), "forearm": Vector((0.02, -0.055, -0.11)),
            "hand": Vector((0.03, -0.025, -0.10))}
THIGH_LEN, SHIN_LEN = 0.120, 0.070


def t(*turns: tuple[Vector, float]) -> Quaternion:
    """Turns about world axes, applied in order."""
    q = Quaternion()
    for axis, deg in turns:
        q = Quaternion(axis, math.radians(deg)) @ q
    return q


def arm(side: str, upper: tuple[float, float, float], fore: tuple[float, float, float],
        hand: tuple[float, float, float] | None = None) -> Pose:
    """Point the arm's bones along the given directions (written for the left arm)."""
    m = 1.0 if side == "L" else -1.0
    out: Pose = {}
    parent = Quaternion()
    for bone, want in (("upper_arm", upper), ("forearm", fore), ("hand", hand or fore)):
        rest = ARM_REST[bone].copy()
        rest.x *= m
        target = Vector((want[0] * m, want[1], want[2]))
        local_target = parent.inverted() @ target  # the direction in the parent's posed frame
        q = rest.rotation_difference(local_target)
        out[f"{bone}.{side}"] = q
        parent = parent @ q
    return out


def arms(upper: tuple[float, float, float], fore: tuple[float, float, float],
         hand: tuple[float, float, float] | None = None) -> Pose:
    return {**arm("L", upper, fore, hand), **arm("R", upper, fore, hand)}


def squat(deg: float) -> tuple[Pose, Loc]:
    """Bend both knees by deg with flat feet; returns the pose and the root offset that keeps
    the feet where they were."""
    a = math.radians(deg)
    pose: Pose = {}
    for s in "LR":
        pose[f"thigh.{s}"] = t((X, -deg))
        pose[f"shin.{s}"] = t((X, 2 * deg))
        pose[f"foot.{s}"] = t((X, -deg))
    drop = (THIGH_LEN + SHIN_LEN) * (1 - math.cos(a))
    back = (THIGH_LEN - SHIN_LEN) * math.sin(a)
    return pose, (0.0, back, -drop)


def merge(*poses: Pose) -> Pose:
    out: Pose = {}
    for p in poses:
        out.update(p)
    return out


def add(loc: Loc, dz: float) -> Loc:
    return (loc[0], loc[1], loc[2] + dz)


O: Loc = (0.0, 0.0, 0.0)
REST: Pose = {}
HANG = ((0.57, -0.11, -0.81), (0.20, -0.44, -0.88))  # relaxed arms: the new body's rest pose

# ---- standard clips ----
breath_in = merge({"chest": t((X, -2.0)), "spine": t((X, -1.0)), "head": t((X, 1.5))},
                  arms((0.62, -0.10, -0.78), (0.28, -0.40, -0.87)), {"ear.L": t((Y, 3)), "ear.R": t((Y, -3))})
look_l = merge({"head": t((Z, 12), (Y, 4)), "neck": t((Z, 4)), "chest": t((Z, 2))})
look_r = merge({"head": t((Z, -9), (Y, -3), (X, 3)), "neck": t((Z, -3))})
breath_out = merge({"chest": t((X, 1.0)), "head": t((X, -1.0), (Z, 2))},
                   arms((0.58, -0.12, -0.81), (0.22, -0.44, -0.87)))

wave_base = merge({"chest": t((Y, -3)), "head": t((Y, -6), (Z, 4)), "shoulder.L": t((Y, -8))},
                  arm("R", *HANG))
wave_up = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (0.30, -0.15, 0.94)))
wave_a = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (-0.05, -0.15, 1.0), (-0.25, -0.15, 0.95)))
wave_b = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (0.62, -0.15, 0.77), (0.80, -0.15, 0.58)))

think = merge({"head": t((Y, 9), (X, -5), (Z, -6)), "chest": t((X, -2)), "shoulder.R": t((Y, 6)),
               "ear.L": t((Y, 6))},
              arm("R", (-0.16, -0.91, -0.37), (-0.60, -0.13, 0.80), (-0.35, -0.30, 0.88)),
              arm("L", (0.45, -0.30, -0.84), (0.05, -0.75, -0.66)))
think_b = merge(think, {"head": t((Y, 11), (X, -7), (Z, -8))})

point = merge({"chest": t((Z, 7)), "spine": t((Z, 4)), "head": t((Z, 22), (X, 2)), "shoulder.L": t((Y, -5))},
              arm("L", (1.0, -0.18, 0.02), (1.0, -0.22, 0.06), (1.0, -0.20, 0.10)), arm("R", *HANG))
point_b = merge(point, arm("L", (1.0, -0.18, 0.08), (1.0, -0.22, 0.10), (1.0, -0.20, 0.02)))

nod_down: Pose = {"head": t((X, 15)), "neck": t((X, 6)), "chest": t((X, 2))}
nod_up: Pose = {"head": t((X, -5)), "neck": t((X, -2))}

sq_small, SQ_SMALL = squat(22)
sq_deep, SQ_DEEP = squat(34)
crouch = merge(sq_deep, {"spine": t((X, 7)), "chest": t((X, 5)), "head": t((X, -6))},
               arms((0.45, 0.35, -0.82), (0.40, 0.10, -0.91)))
leap = merge({"spine": t((X, -4)), "chest": t((X, -5)), "head": t((X, -8)),
              "thigh.L": t((X, 8)), "thigh.R": t((X, 8)), "foot.L": t((X, 22)), "foot.R": t((X, 22)),
              "ear.L": t((Y, -8)), "ear.R": t((Y, 8))},
             arms((0.62, -0.10, 0.78), (0.42, -0.12, 0.90)))
land = merge(sq_small, {"spine": t((X, 4)), "head": t((X, 3))}, arms((0.78, -0.08, -0.32), (0.80, -0.25, -0.05)))

# A part turn only (38 deg to his left), pointing with the left arm held up and out. Tried and
# dropped: a 65 deg turn hid the left arm behind the head (Orb had the same problem), and the
# right arm, being toward the camera, covered the face.
turn_half = merge({"root": t((Z, 20)), "head": t((Z, 8))})
point_up = merge({"root": t((Z, 38)), "chest": t((X, -5)), "neck": t((X, -6)), "head": t((X, -16), (Z, 10)),
                  "shoulder.L": t((Y, -10))},
                 arm("L", (0.62, -0.25, 0.74), (0.36, -0.30, 0.88), (0.28, -0.36, 0.89)), arm("R", *HANG))
point_up_b = merge(point_up, arm("L", (0.62, -0.25, 0.74), (0.32, -0.36, 0.88), (0.22, -0.46, 0.86)))

# ---- extras ----
# Sit on the haunches: the root drops until the seat is on the floor and the short legs swing
# forward to lie along it; the paws rest on the belly.
SIT: Loc = (0.0, 0.03, -0.135)
sit_legs: Pose = {}
for _s, _m in (("L", 1.0), ("R", -1.0)):
    sit_legs[f"thigh.{_s}"] = t((X, -78), (Z, -14 * _m))
    sit_legs[f"shin.{_s}"] = t((X, 6))
    sit_legs[f"foot.{_s}"] = t((X, 12))
sit = merge(sit_legs, {"spine": t((X, -5)), "chest": t((X, 3)), "head": t((X, 2))},
            arms((0.42, -0.45, -0.79), (-0.15, -0.80, -0.58), (-0.35, -0.75, -0.55)))
listen_a = merge(sit, {"head": t((Y, 12), (Z, -8), (X, 2)), "ear.L": t((Y, 10)), "chest": t((X, 3), (Z, -3))})
listen_b = merge(sit, {"head": t((Y, 14), (Z, -10), (X, 5)), "ear.L": t((Y, 14)), "chest": t((X, 3), (Z, -3))})

cheer_up = merge({"chest": t((X, -5)), "head": t((X, -8)), "shoulder.L": t((Y, -8)), "shoulder.R": t((Y, 8))},
                 arms((0.62, -0.10, 0.78), (0.35, -0.12, 0.93)))
cheer_l = merge(cheer_up, {"spine": t((Y, 6)), "chest": t((X, -5), (Y, 6)), "head": t((X, -8), (Y, 5))},
                arms((0.62, -0.10, 0.78), (0.55, -0.12, 0.83)))
cheer_r = merge(cheer_up, {"spine": t((Y, -6)), "chest": t((X, -5), (Y, -6)), "head": t((X, -8), (Y, -5))},
                arms((0.62, -0.10, 0.78), (0.12, -0.12, 0.99)))
cheer_dip = merge(sq_small, {"head": t((X, 4))}, arms((0.80, -0.20, 0.30), (0.50, -0.45, 0.74)))

stretch_gather = merge({"chest": t((X, 4)), "head": t((X, 8))}, arms((0.55, -0.55, -0.62), (-0.10, -0.75, 0.10)))
stretch_wide = merge({"spine": t((X, -5)), "chest": t((X, -8)), "neck": t((X, -6)), "head": t((X, -14)),
                      "shoulder.L": t((Y, -10)), "shoulder.R": t((Y, 10)),
                      "ear.L": t((Y, -10)), "ear.R": t((Y, 10))},
                     arms((0.80, 0.12, 0.58), (0.72, 0.15, 0.68), (0.85, 0.10, 0.50)))
stretch_peak = merge(stretch_wide, {"head": t((X, -18), (Y, 4))},
                     arms((0.72, 0.15, 0.68), (0.60, 0.18, 0.78), (0.80, 0.12, 0.58)))
stretch_settle = merge({"chest": t((X, 3)), "head": t((X, 6), (Y, -3))}, arms(*HANG))

CLIPS: dict[str, list[Key]] = {
    "idle": [(1, REST, O), (25, breath_in, (0, 0, 0.004)), (49, REST, O), (73, breath_out, (0, 0, -0.002)),
             (97, REST, O), (121, merge(breath_in, look_l), (0, 0, 0.004)), (145, look_l, O),
             (169, merge(breath_out, look_r), (0, 0, -0.002)), (193, REST, O)],
    "wave": [(1, REST, O), (14, wave_up, O), (23, wave_a, O), (32, wave_b, O), (41, wave_a, O),
             (50, wave_b, O), (60, wave_up, O), (74, REST, O)],
    "think": [(1, REST, O), (18, think, O), (44, think_b, O), (68, think, O), (86, REST, O)],
    "point": [(1, REST, O), (16, point, O), (32, point_b, O), (48, point, O), (66, REST, O)],
    "nod": [(1, REST, O), (10, nod_down, O), (19, nod_up, O), (28, nod_down, O), (38, REST, O)],
    "happy_hop": [(1, REST, O), (9, crouch, SQ_DEEP), (15, leap, (0, 0, 0.085)), (19, leap, (0, 0, 0.10)),
                  (25, land, SQ_SMALL), (34, REST, O), (42, REST, O)],
    "turn_point_up": [(1, REST, O), (14, turn_half, O), (28, point_up, O), (42, point_up_b, O),
                      (56, point_up, O), (70, turn_half, O), (84, REST, O)],
    "sit_listen": [(1, REST, O), (10, sq_small, SQ_SMALL), (24, sit, SIT), (40, listen_a, SIT),
                   (64, listen_b, SIT), (82, sit, SIT), (94, sq_small, SQ_SMALL), (104, REST, O)],
    "cheer": [(1, REST, O), (7, cheer_dip, SQ_SMALL), (14, cheer_up, (0, 0, 0.02)), (21, cheer_l, O),
              (28, cheer_r, (0, 0, 0.015)), (35, cheer_l, O), (42, cheer_r, (0, 0, 0.015)),
              (50, cheer_up, O), (64, REST, O)],
    "stretch_yawn": [(1, REST, O), (16, stretch_gather, O), (40, stretch_wide, (0, 0, 0.006)),
                     (64, stretch_peak, (0, 0, 0.008)), (84, stretch_settle, O), (104, REST, O)],
}

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
assert scene is not None
scene.render.fps = 24
rig = bpy.data.objects["AltoRig"]
assert rig.pose is not None
arm_data = cast(bpy.types.Armature, rig.data)
anim = rig.animation_data_create()
rest_rot = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}
unknown = {n for keys in CLIPS.values() for _f, pose, _l in keys for n in pose} - set(rest_rot)
assert not unknown, f"poses name bones the rig doesn't have: {unknown}"
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"

for name, keys in CLIPS.items():
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    for track in [tr for tr in anim.nla_tracks if tr.name == name]:
        anim.nla_tracks.remove(track)
    anim.action = bpy.data.actions.new(name)
    previous: dict[str, Quaternion] = {}
    for frame, pose, loc in keys:
        for pb in rig.pose.bones:
            world = pose.get(pb.name, Quaternion())
            r = rest_rot[pb.name]
            q = (r.inverted() @ world.to_matrix() @ r).to_quaternion()
            if pb.name in previous and q.dot(previous[pb.name]) < 0:
                q.negate()
            previous[pb.name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        root = rig.pose.bones["root"]
        root.location = Vector(loc)
        root.keyframe_insert("location", frame=frame)
    action = anim.action
    anim.action = None
    track = anim.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action)
    track.mute = True
    print(f"[clips] {name}: frames 1-{keys[-1][0]}, {len(keys)} keys")

anim.action = bpy.data.actions["idle"]
for pb in rig.pose.bones:
    pb.rotation_quaternion = Quaternion()
    pb.location = (0, 0, 0)
scene.frame_start, scene.frame_end = 1, 193
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[clips] actions", sorted(a.name for a in bpy.data.actions))
print("[clips] saved", OUT)

"""Stage 8 for Shard: key the 7 standard tutor clips and the brief's 4 extras.

Run from the repo root:
  Blender -b --factory-startup -P characters/shard2/work/make_clips.py
Reads work/shard_rig.blend, writes work/shard_clips.blend. One action per clip, each on its own muted
NLA track of the same name (the glTF exporter writes every action); idle is left active.

Keys are bone-local Euler turns in degrees (bones have roll 0). Axis notes (from the pose test):
- pitch is local X: tail +X lifts, neck/head +X lowers the head, upper_arm -X swings the front leg
  forward and up, forearm +X folds the paw back;
- head local Y turns the head (yaw), head local Z tilts it sideways;
- root's local axes are the world axes: Z yaw (+ turns her to her left), location in metres.
Shard is a calm, wise mentor: slow eases, small amplitudes, nothing bouncy.
"""
import math
from pathlib import Path
from typing import cast

import bpy
from mathutils import Euler, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/shard2/work/shard_rig.blend"
OUT = ROOT / "characters/shard2/work/shard_clips.blend"

Turn = tuple[float, float, float]
Pose = dict[str, Turn]
Key = tuple[int, Pose, tuple[float, float, float]]  # frame, turns, root location

TAIL = [f"tail_{i:02d}" for i in range(1, 7)]


def tail(x: float = 0.0, z: float = 0.0, taper: float = 1.0) -> Pose:
    """Spread a total lift x and sweep z along the tail; taper > 1 puts more at the tip."""
    w = [(i + 1) ** (taper - 1) for i in range(6)]
    s = sum(w)
    return {b: (x * wi / s, 0.0, z * wi / s) for b, wi in zip(TAIL, w)}


def both(name: str, turn: Turn) -> Pose:
    return {f"{name}.L": turn, f"{name}.R": (turn[0], -turn[1], -turn[2])}


def merge(*poses: Pose) -> Pose:
    out: Pose = {}
    for p in poses:
        out.update(p)
    return out


Z = (0.0, 0.0, 0.0)
REST: Pose = {}

# ---- standard clips ----
breath_in = merge({"chest": (-1.5, 0, 0), "spine": (-1, 0, 0), "neck": (-1.5, 0, 0), "head": (0, 3, -2)},
                  tail(10, 8), both("ear_01", (-3, 0, 0)))
breath_out = merge({"chest": (1, 0, 0), "neck": (1, 0, 0), "head": (0, -3, 2)}, tail(4, -8))

paw_up = merge({"upper_arm.L": (-80, 0, -48), "forearm.L": (35, 0, 0), "front_paw.L": (10, 0, 0),
                "chest": (-6, 0, 6), "head": (-4, 12, -8), "neck": (-6, 0, 0)}, tail(12, 0))
paw_wave_a = merge(paw_up, {"forearm.L": (15, 0, -18), "front_paw.L": (-25, 0, 0)})
paw_wave_b = merge(paw_up, {"forearm.L": (55, 0, 18), "front_paw.L": (40, 0, 0)})

think = merge({"neck": (-6, 0, 0), "head": (-14, 10, 16), "chest": (-2, 0, 0)},
              {"ear_01.L": (0, 0, 10), "ear_01.R": (14, 0, 0)}, tail(8, 25, 1.6))
think_b = merge(think, {"head": (-16, 12, 19)}, tail(10, 32, 1.6))

point = merge({"root": (0, 0, 22), "upper_arm.L": (-58, 0, -24), "forearm.L": (8, 0, 0),
               "front_paw.L": (-8, 0, 0), "chest": (-4, 0, 6), "neck": (-4, 0, 0), "head": (-4, 18, -4)},
              both("ear_01", (-8, 0, 0)), tail(6, -12))
point_b = merge(point, {"upper_arm.L": (-62, 0, -26), "front_paw.L": (-16, 0, 0)})

nod_down: Pose = {"neck": (10, 0, 0), "head": (14, 0, 0), "ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0)}
nod_up: Pose = {"neck": (-2, 0, 0), "head": (-4, 0, 0)}

crouch = merge({"chest": (3, 0, 0), "neck": (6, 0, 0), "head": (4, 0, 0)},
               both("upper_arm", (12, 0, 0)), both("forearm", (-14, 0, 0)), both("front_paw", (4, 0, 0)),
               both("thigh", (-16, 0, 0)), both("shin", (24, 0, 0)), both("hock", (-10, 0, 0)), tail(-6, 0))
leap = merge({"chest": (-6, 0, 0), "neck": (-10, 0, 0), "head": (-12, 0, 0)},
             both("upper_arm", (-38, 0, 0)), both("forearm", (55, 0, 0)), both("front_paw", (20, 0, 0)),
             both("thigh", (24, 0, 0)), both("shin", (-20, 0, 0)), both("hock", (14, 0, 0)),
             both("ear_01", (-12, 0, 0)), tail(40, 0, 1.4))
float_pose = merge(leap, both("upper_arm", (-24, 0, 0)), both("forearm", (35, 0, 0)), tail(30, 0, 1.4))

half_turn = merge({"root": (0, 0, 40), "head": (-6, 12, 0)}, tail(4, -10))
look_up = merge({"root": (0, 0, 70), "neck": (-28, 0, 0), "head": (-30, 6, 0), "chest": (-6, 0, 0),
                 "upper_arm.L": (-95, 0, -8), "forearm.L": (-10, 0, 0), "front_paw.L": (-20, 0, 0)},
                both("ear_01", (-10, 0, 0)), tail(18, -16))
look_up_b = merge(look_up, {"upper_arm.L": (-102, 0, -8), "front_paw.L": (-32, 0, 0)})

# ---- extras ----
swirl_l = merge({"head": (0, -14, 0), "chest": (0, 0, -5)}, tail(55, 100, 1.8))
swirl_r = merge({"head": (0, 14, 0), "chest": (0, 0, 5)}, tail(55, -100, 1.8))
swirl_up = merge(tail(95, 0, 1.8), {"head": (-8, 0, 0)})

# Lie down (sphinx) then curl: the legs are placed by IK (see IK below); here only body, head, tail
# and the paws' own angle. The body bends to her right, head and tail meet at her right side.
lie = merge({"neck": (18, 0, 0), "head": (6, 0, 0)}, both("front_paw", (-40, 0, 0)),
            both("hock", (-55, 0, 0)), both("back_paw", (20, 0, 0)), tail(-4, -30))
curl = merge(lie, {"hips": (0, 0, -10), "spine": (0, 0, 12), "chest": (0, 0, 14), "neck": (30, 0, 26),
                   "head": (14, 22, 10)}, tail(-6, -230, 0.8), both("ear_01", (24, 0, 0)))  # shard2: longer body, wider curl

# Sit: the body pitches 45 deg nose-up about the hips and drops 0.2 m (root, set below), the legs
# are placed by IK; the neck and head level the gaze, the tail wraps round her right side.
sit = merge({"chest": (4, 0, 0), "neck": (26, 0, 0), "head": (16, 0, 0)},
            both("hock", (-75, 0, 0)), both("back_paw", (30, 0, 0)), both("front_paw", (-4, 0, 0)),
            tail(50, -95, 1.2))
listen = merge(sit, {"head": (14, -14, -12)}, {"ear_01.L": (-14, 0, 6), "ear_01.R": (-6, 0, -12)})
listen_b = merge(sit, {"head": (18, 12, 10)}, {"ear_01.L": (-6, 0, 12), "ear_01.R": (-14, 0, -6)})

flick = merge({"ear_01.R": (-38, 0, -14), "ear_02.R": (-20, 0, 0), "head": (0, -4, -7)})
flick_b = merge({"ear_01.R": (8, 0, 4), "head": (0, -2, -3)})

# Sit root: rotate -45 deg about X around the hip joint H, then drop 0.2 m. Root's axes are world axes.
_H = Vector((0, 0.10, 0.40))
_R = Euler((math.radians(-45), 0, 0)).to_matrix()
_v = _H - _R @ _H + Vector((0, 0, -0.20))
_SIT_LOC: tuple[float, float, float] = (_v.x, _v.y, _v.z)
sit["root"] = (-45, 0, 0)
listen["root"] = listen_b["root"] = (-45, 0, 0)
SIT_LIFT = _SIT_LOC
LIE = (0.0, 0.0, -0.25)  # shard2: belly is 0.29 m up (the old body 0.23 m), so she drops further
CLIPS: dict[str, list[Key]] = {
    "idle": [(1, REST, Z), (25, breath_in, (0, 0, 0.004)), (49, REST, Z), (73, breath_out, (0, 0, -0.002)),
             (97, REST, Z)],
    "wave": [(1, REST, Z), (12, paw_up, Z), (20, paw_wave_a, Z), (28, paw_wave_b, Z), (36, paw_wave_a, Z),
             (44, paw_wave_b, Z), (54, paw_up, Z), (66, REST, Z)],
    "think": [(1, REST, Z), (16, think, Z), (40, think_b, Z), (64, think, Z), (80, REST, Z)],
    "point": [(1, REST, Z), (14, point, Z), (30, point_b, Z), (46, point, Z), (62, REST, Z)],
    "nod": [(1, REST, Z), (9, nod_down, Z), (17, nod_up, Z), (25, nod_down, Z), (34, REST, Z)],
    "happy_hop": [(1, REST, Z), (8, crouch, (0, 0, -0.022)), (15, leap, (0, 0.0, 0.09)),
                  (20, float_pose, (0, 0, 0.1)), (26, crouch, (0, 0, -0.015)), (34, REST, Z), (40, REST, Z)],
    "turn_point_up": [(1, REST, Z), (14, half_turn, Z), (26, look_up, Z), (40, look_up_b, Z),
                      (52, look_up, Z), (64, half_turn, Z), (76, REST, Z)],
    "tail_swirl": [(1, REST, Z), (14, swirl_l, Z), (28, swirl_up, Z), (42, swirl_r, Z), (56, REST, Z)],
    "curl_rest": [(1, REST, Z), (22, lie, LIE), (40, curl, LIE), (70, curl, LIE),
                  (88, lie, LIE), (108, REST, Z)],
    "sit_listen": [(1, REST, Z), (20, sit, SIT_LIFT), (36, listen, SIT_LIFT),
                   (60, listen_b, SIT_LIFT), (78, sit, SIT_LIFT), (96, REST, Z)],
    "ear_flick": [(1, REST, Z), (5, flick, Z), (9, flick_b, Z), (13, flick, Z), (20, REST, Z)],
}

# ---- IK: planted paws for clips where the body moves over the feet ----
# Targets are world offsets from rest for the wrist (forearm tail) and ankle (shin tail), per side
# (x is mirrored for .R). Influence 1 = IK places the leg; 0 = the FK keys above.
IkKey = tuple[int, float, dict[str, tuple[float, float, float]]]
PLANT: dict[str, tuple[float, float, float]] = {}
SIT_T = {"front": (0, 0.085, 0.005), "back": (0.012, 0.05, -0.085)}
LIE_T = {"front": (0, -0.17, -0.05), "back": (0.05, -0.08, -0.095)}  # shard2: longer legs
IK: dict[str, list[IkKey]] = {
    "happy_hop": [(1, 1, PLANT), (10, 1, PLANT), (13, 0, PLANT), (23, 0, PLANT), (26, 1, PLANT),
                  (40, 1, PLANT)],
    "sit_listen": [(1, 1, PLANT), (20, 1, SIT_T), (78, 1, SIT_T), (96, 1, PLANT)],
    "curl_rest": [(1, 1, PLANT), (22, 1, LIE_T), (88, 1, LIE_T), (108, 1, PLANT)],
}
# bone, pole helper, IK helper, pole offset in Y, pole angle. The front pole angle is +90: with -90
# the IK spun the upper arm ~180 degrees about its own axis (joints in place, shoulder skin twisted;
# found at export 2026-12-12).
LEGS = {"front": ("forearm", "pole_front", "ik_front", +0.3, +90),
        "back": ("shin", "pole_back", "ik_back", -0.3, -90)}

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
scene.render.fps = 24
rig = bpy.data.objects["ShardRig"]
anim = rig.animation_data_create()
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"

for name, keys in CLIPS.items():
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    for t in [t for t in anim.nla_tracks if t.name == name]:
        anim.nla_tracks.remove(t)
    anim.action = bpy.data.actions.new(name)
    previous: dict[str, Quaternion] = {}
    for frame, pose, loc in keys:
        for pb in rig.pose.bones:
            q = Euler([math.radians(d) for d in pose.get(pb.name, (0, 0, 0))], "XYZ").to_quaternion()
            if pb.name in previous and q.dot(previous[pb.name]) < 0:
                q.negate()
            previous[pb.name] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        rig.pose.bones["root"].location = Vector(loc)
        rig.pose.bones["root"].keyframe_insert("location", frame=frame)
    action = anim.action
    anim.action = None
    track = anim.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action)
    track.mute = True
    print(f"[clips] {name}: frames 1-{keys[-1][0]}, {len(keys)} keys")

# ---- IK pass: add helper bones and constraints, key targets, bake, then remove all helpers ----
arm = cast(bpy.types.Armature, rig.data)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
helpers = []
for leg, (bone, pole, ik, pole_dy, _ang) in LEGS.items():
    for s in ("L", "R"):
        eb_src = arm.edit_bones[f"{bone}.{s}"]
        for name, at in ((f"{ik}.{s}", eb_src.tail.copy()),
                         (f"{pole}.{s}", (eb_src.head + Vector((0, pole_dy, 0))).copy())):
            eb = arm.edit_bones.new(name)
            eb.head, eb.tail = at, at + Vector((0, 0.05, 0))
            eb.roll = 0
            eb.use_deform = False
            helpers.append(name)
bpy.ops.object.mode_set(mode="POSE")
for leg, (bone, pole, ik, _dy, pole_deg) in LEGS.items():
    for s in ("L", "R"):
        con = cast(bpy.types.KinematicConstraint, rig.pose.bones[f"{bone}.{s}"].constraints.new("IK"))
        con.name = "IK"
        con.target, con.subtarget = rig, f"{ik}.{s}"
        con.pole_target, con.pole_subtarget = rig, f"{pole}.{s}"
        con.pole_angle = math.radians(pole_deg)
        con.chain_count = 2
        con.influence = 0.0

for name, ikeys in IK.items():
    action = bpy.data.actions[name]
    anim.action = action
    for frame, infl, targets in ikeys:
        for leg, (bone, _pole, ik, _dy, _ang) in LEGS.items():
            for s in ("L", "R"):
                con = rig.pose.bones[f"{bone}.{s}"].constraints["IK"]
                con.influence = infl
                con.keyframe_insert("influence", frame=frame)
                off = targets.get(leg, (0.0, 0.0, 0.0))
                tb = rig.pose.bones[f"{ik}.{s}"]
                tb.location = Vector((off[0] if s == "L" else -off[0], off[1], off[2]))
                tb.keyframe_insert("location", frame=frame)
    f0, f1 = (int(v) for v in action.frame_range)
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.nla.bake(frame_start=f0, frame_end=f1, only_selected=True, visual_keying=True,
                     clear_constraints=False, use_current_action=True, bake_types={"POSE"})
    print(f"[clips] {name}: IK baked frames {f0}-{f1}")

# Remove the IK constraints, helper bones and every curve that drove them.
for pb in rig.pose.bones:
    for con in list(pb.constraints):
        pb.constraints.remove(con)
removed = 0
for action in bpy.data.actions:  # Blender 5: curves live in layer > strip > channelbag per slot
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:  # pyright: ignore[reportAttributeAccessIssue]
                for fc in [fc for fc in bag.fcurves if "constraints[" in fc.data_path
                           or any(f'"{h}"' in fc.data_path for h in helpers)]:
                    bag.fcurves.remove(fc)
                    removed += 1
print(f"[clips] removed {removed} helper curves")
bpy.ops.object.mode_set(mode="EDIT")
for h in helpers:
    arm.edit_bones.remove(arm.edit_bones[h])
bpy.ops.object.mode_set(mode="OBJECT")
print(f"[clips] bones after cleanup: {len(arm.bones)}")

# Guard: no leg bone may be spun about its own axis (local Y twist) in the baked clips.
worst = 0.0
for name in IK:
    anim.action = bpy.data.actions[name]
    f0, f1 = (int(v) for v in anim.action.frame_range)
    for f in range(f0, f1 + 1, 3):
        scene.frame_set(f)
        for b in ("upper_arm", "forearm", "thigh", "shin"):
            for s in ("L", "R"):
                q = rig.pose.bones[f"{b}.{s}"].rotation_quaternion
                twist = abs(math.degrees(2 * math.atan2(q.y, q.w)))
                worst = max(worst, min(twist, 360 - twist))
print(f"[clips] worst leg twist in IK clips: {worst:.1f} deg")
assert worst < 30, f"IK spun a leg bone {worst:.0f} deg about its axis: check the pole angles"

anim.action = bpy.data.actions["idle"]
for pb in rig.pose.bones:
    pb.rotation_quaternion = Quaternion()
    pb.location = (0, 0, 0)
scene.frame_start, scene.frame_end = 1, 97
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[clips] actions", sorted(a.name for a in bpy.data.actions))
print("[clips] saved", OUT)

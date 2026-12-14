"""Stage 8 for Orb (rebuild, orb2; ported from alto2's make_clips.py for Orb's short arms, short
legs and big rigid helmet): key the 7 standard tutor clips and the brief's 3 extras (cheer, spin, no).

Run from the repo root:
  Blender -b --factory-startup -P characters/orb2/work/make_clips.py
Reads work/orb_rig.blend, writes work/orb_clips.blend. One action per clip, each on its own muted
NLA track of the same name (the glTF exporter writes every action); idle is left active.

Poses are written in world terms, so bone rolls don't matter. Orb faces -Y, up is +Z, and `.L`
is his own left (+X). See alto2/work/make_clips.py for t(), arm() and squat().
Orb is the curious, youngest-feeling buddy: quicker, bouncier timing than Alto, bigger head moves.
The helmet is wide (x +-0.26 at z 0.75), so raised arms go out to the side to clear it.
"""
import math
from pathlib import Path
from typing import cast

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/orb2/work/orb_rig.blend"
OUT = ROOT / "characters/orb2/work/orb_clips.blend"

Pose = dict[str, Quaternion]
Loc = tuple[float, float, float]
Key = tuple[int, Pose, Loc]  # frame, turns, root location

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# Rest directions of the left arm's bones (character.toml [rig]).
ARM_REST = {"upper_arm": Vector((0.055, 0.0, -0.10)), "forearm": Vector((0.065, -0.04, -0.10)),
            "hand": Vector((0.045, -0.02, -0.065))}
THIGH_LEN, SHIN_LEN = 0.080, 0.060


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
HANG = ((0.48, 0.0, -0.88), (0.52, -0.32, -0.79))  # relaxed arms: the rest pose

# ---- standard clips ----
breath_in = merge({"chest": t((X, -2.0)), "spine": t((X, -1.0)), "head": t((X, 2.0))},
                  arms((0.53, 0.0, -0.85), (0.58, -0.30, -0.76)))
breath_out = merge({"chest": t((X, 1.0)), "head": t((X, -1.5), (Z, 2))},
                   arms((0.46, -0.02, -0.89), (0.48, -0.34, -0.81)))
look_l = merge({"head": t((Z, 18), (Y, 7)), "neck": t((Z, 5)), "chest": t((Z, 2))})
look_r = merge({"head": t((Z, -14), (Y, -6), (X, 4)), "neck": t((Z, -4))})
tilt = merge({"head": t((Y, 12), (X, 3)), "neck": t((Y, 3))})

wave_base = merge({"chest": t((Y, -4)), "head": t((Y, -9), (Z, 6)), "shoulder.L": t((Y, -10))},
                  arm("R", *HANG))
wave_up = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.55, -0.25, 0.80)))
wave_a = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.25, -0.25, 0.94), (0.05, -0.25, 0.97)))
wave_b = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.85, -0.25, 0.47), (0.95, -0.20, 0.25)))

think = merge({"head": t((Y, 12), (X, -7), (Z, -8)), "chest": t((X, -2)), "shoulder.R": t((Y, 6))},
              arm("R", (-0.20, -0.90, 0.10), (-0.62, -0.70, 0.38), (-0.30, -0.50, 0.81)),
              arm("L", (0.40, -0.30, -0.87), (0.10, -0.75, -0.65)))
think_b = merge(think, {"head": t((Y, 15), (X, -9), (Z, -11))})

point = merge({"chest": t((Z, 8)), "spine": t((Z, 4)), "head": t((Z, 24), (X, 2)), "shoulder.L": t((Y, -6))},
              arm("L", (1.0, -0.18, 0.02), (1.0, -0.22, 0.06), (1.0, -0.20, 0.10)), arm("R", *HANG))
point_b = merge(point, arm("L", (1.0, -0.18, 0.08), (1.0, -0.22, 0.10), (1.0, -0.20, 0.02)))

nod_down: Pose = {"head": t((X, 17)), "neck": t((X, 6)), "chest": t((X, 2))}
nod_up: Pose = {"head": t((X, -6)), "neck": t((X, -2))}

sq_small, SQ_SMALL = squat(24)
sq_deep, SQ_DEEP = squat(38)
crouch = merge(sq_deep, {"spine": t((X, 7)), "chest": t((X, 5)), "head": t((X, -6))},
               arms((0.45, 0.35, -0.82), (0.40, 0.10, -0.91)))
leap = merge({"spine": t((X, -4)), "chest": t((X, -5)), "head": t((X, -10)),
              "thigh.L": t((X, 10)), "thigh.R": t((X, 10)), "foot.L": t((X, 24)), "foot.R": t((X, 24))},
             arms((0.80, -0.10, 0.59), (0.55, -0.12, 0.83)))
land = merge(sq_small, {"spine": t((X, 4)), "head": t((X, 4))}, arms((0.80, -0.08, -0.32), (0.80, -0.25, -0.05)))

# A part turn (38 deg to his left), pointing up with the left arm held out to the side: a fully
# raised arm hides behind the helmet (the old Orb had the same problem).
turn_half = merge({"root": t((Z, 20)), "head": t((Z, 8))})
point_up = merge({"root": t((Z, 38)), "chest": t((X, -5)), "neck": t((X, -6)), "head": t((X, -16), (Z, 10)),
                  "shoulder.L": t((Y, -10))},
                 arm("L", (0.85, -0.20, 0.48), (0.35, -0.30, 0.89), (0.25, -0.36, 0.90)), arm("R", *HANG))
point_up_b = merge(point_up, arm("L", (0.85, -0.20, 0.48), (0.30, -0.36, 0.88), (0.18, -0.46, 0.87)))

# ---- extras ----
cheer_up = merge({"chest": t((X, -5)), "head": t((X, -9)), "shoulder.L": t((Y, -10)), "shoulder.R": t((Y, 10))},
                 arms((0.80, -0.10, 0.59), (0.55, -0.12, 0.83)))
cheer_l = merge(cheer_up, {"spine": t((Y, 6)), "chest": t((X, -5), (Y, 6)), "head": t((X, -9), (Y, 7))},
                arms((0.80, -0.10, 0.59), (0.70, -0.12, 0.70)))
cheer_r = merge(cheer_up, {"spine": t((Y, -6)), "chest": t((X, -5), (Y, -6)), "head": t((X, -9), (Y, -7))},
                arms((0.80, -0.10, 0.59), (0.40, -0.12, 0.91)))
cheer_dip = merge(sq_small, {"head": t((X, 4))}, arms((0.85, -0.20, 0.30), (0.60, -0.45, 0.66)))

# spin: a full turn on the spot with a little bounce, arms out for balance
spin_arms = arms((0.90, 0.0, -0.44), (0.95, -0.05, -0.30))
spin_keys: list[Key] = [(1, REST, O), (7, merge(sq_small, {"head": t((X, 3))}), SQ_SMALL)]
for i, deg in enumerate((60, 120, 180, 240, 300, 360)):
    lift = 0.03 if i in (1, 2, 3) else 0.012
    spin_keys.append((12 + i * 5, merge(spin_arms, {"root": t((Z, deg)), "head": t((Z, -6))}), (0, 0, lift)))
spin_keys += [(46, merge(sq_small, {"head": t((X, 3))}), SQ_SMALL), (56, REST, O)]

# no: a quick, friendly head shake
no_l = merge({"head": t((Z, 20), (X, 3)), "neck": t((Z, 6))})
no_r = merge({"head": t((Z, -20), (X, 3)), "neck": t((Z, -6))})

CLIPS: dict[str, list[Key]] = {
    "idle": [(1, REST, O), (25, breath_in, (0, 0, 0.004)), (49, REST, O), (73, breath_out, (0, 0, -0.002)),
             (97, REST, O), (121, merge(breath_in, look_l), (0, 0, 0.004)), (145, look_l, O),
             (169, merge(breath_out, look_r), (0, 0, -0.002)), (185, tilt, O), (205, REST, O)],
    "wave": [(1, REST, O), (11, wave_up, O), (19, wave_a, O), (27, wave_b, O), (35, wave_a, O),
             (43, wave_b, O), (52, wave_up, O), (64, REST, O)],
    "think": [(1, REST, O), (16, think, O), (40, think_b, O), (62, think, O), (78, REST, O)],
    "point": [(1, REST, O), (14, point, O), (30, point_b, O), (44, point, O), (60, REST, O)],
    "nod": [(1, REST, O), (9, nod_down, O), (17, nod_up, O), (25, nod_down, O), (34, REST, O)],
    "happy_hop": [(1, REST, O), (8, crouch, SQ_DEEP), (13, leap, (0, 0, 0.09)), (17, leap, (0, 0, 0.11)),
                  (23, land, SQ_SMALL), (31, REST, O), (38, REST, O)],
    "turn_point_up": [(1, REST, O), (12, turn_half, O), (25, point_up, O), (39, point_up_b, O),
                      (52, point_up, O), (65, turn_half, O), (78, REST, O)],
    "cheer": [(1, REST, O), (6, cheer_dip, SQ_SMALL), (12, cheer_up, (0, 0, 0.025)), (18, cheer_l, O),
              (24, cheer_r, (0, 0, 0.02)), (30, cheer_l, O), (36, cheer_r, (0, 0, 0.02)),
              (43, cheer_up, O), (56, REST, O)],
    "spin": spin_keys,
    "no": [(1, REST, O), (8, no_l, O), (15, no_r, O), (22, no_l, O), (29, no_r, O), (38, REST, O)],
}

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
assert scene is not None
scene.render.fps = 24
rig = bpy.data.objects["OrbRig"]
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
scene.frame_start, scene.frame_end = 1, 205
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[clips] actions", sorted(a.name for a in bpy.data.actions))
print("[clips] saved", OUT)

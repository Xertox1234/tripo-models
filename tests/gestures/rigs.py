"""Test armatures for the gesture tests, built in the test itself (no model files).

make_biped / make_quadruped return an armature object linked to the scene. Bones are named as the
body type's roles unless renamed; profile_for() gives the matching profile.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from gestures.schema import STANDARD_CLIPS, Limit, Profile, load_body  # noqa: E402

ARMS = {"tpose": [(1, 0, 0)] * 3, "apose": [(0.7071, 0, -0.7071)] * 3}


def _build(name: str, bones: dict, roll_deg: float = 0.0) -> bpy.types.Object:
    """bones: name -> (head, tail, parent or None), parents first."""
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(rig)
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (head, tail, _parent) in bones.items():
        eb = data.edit_bones.new(bone)
        eb.head, eb.tail = Vector(head), Vector(tail)
        eb.roll = math.radians(roll_deg)
    for bone, (_h, _t, parent) in bones.items():
        if parent:
            data.edit_bones[bone].parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return rig


# Orb's rest legs; the biped reference pose says nothing about legs
LEGS = {"leg.L": (0.052, 0.0492, -0.9974), "leg.R": (-0.052, 0.0492, -0.9974),
        "knee.L": (0.1024, -0.0895, -0.9907), "knee.R": (-0.1024, -0.0895, -0.9907)}


def make_biped(name: str = "Rig", rename: dict | None = None, roll_deg: float = 0.0, arms: str = "down",
               height: float = 1.0, fingers: bool = True, straight_legs: bool = False) -> bpy.types.Object:
    """arms: "down" (the biped reference pose), "tpose" or "apose". Three finger bones per hand, in a chain.
    straight_legs: hip, knee and ankle in one vertical line (nothing in the rest pose says which way the knee bends)."""
    ref = {**({r: (0.0, 0.0, -1.0) for r in LEGS} if straight_legs else LEGS), **load_body("biped").reference}
    h = height
    bones: dict = {"root": ((0, 0, 0), (0, 0, 0.1 * h), None),
                   "torso": ((0, 0, 0.45 * h), (0, 0, 0.75 * h), "root"),
                   "head": ((0, 0, 0.75 * h), (0, 0, h), "torso")}
    roles: dict[str, list[str]] = {"root": ["root"], "torso": ["torso"], "head": ["head"]}
    for s, sx in (("L", 1), ("R", -1)):
        def chain(start: Vector, parts: list, parent: str) -> Vector:
            at = start
            for role, d, length in parts:
                end = at + Vector(d).normalized() * length * h
                bones[role] = (tuple(at), tuple(end), parent)
                parent, at = role, end
            return at
        if arms == "down":
            dirs = [ref[f"shoulder.{s}"], ref[f"elbow.{s}"], ref[f"hand.{s}"]]
        else:
            dirs = [(d[0] * sx, d[1], d[2]) for d in ARMS[arms]]
        tip = chain(Vector((0.15 * h * sx, 0, 0.72 * h)),
                    [(f"shoulder.{s}", dirs[0], 0.18), (f"elbow.{s}", dirs[1], 0.16), (f"hand.{s}", dirs[2], 0.08)], "torso")
        for r in ("shoulder", "elbow", "hand"):
            roles[f"{r}.{s}"] = [f"{r}.{s}"]
        if fingers:
            names = [f"finger{i}.{s}" for i in range(3)]
            chain(tip, [(n, dirs[2], 0.02) for n in names], f"hand.{s}")
            roles[f"fingers.{s}"] = names
        knee_end = chain(Vector((0.08 * h * sx, 0, 0.45 * h)),
                         [(f"leg.{s}", ref[f"leg.{s}"], 0.2), (f"knee.{s}", ref[f"knee.{s}"], 0.2)], "root")
        bones[f"foot.{s}"] = (tuple(knee_end), tuple(knee_end + Vector((0, -0.08 * h, 0))), f"knee.{s}")
        for r in ("leg", "knee", "foot"):
            roles[f"{r}.{s}"] = [f"{r}.{s}"]
    rename = rename or {}
    named = {rename.get(b, b): (hd, tl, rename.get(p, p) if p else None) for b, (hd, tl, p) in bones.items()}
    rig = _build(name, named, roll_deg)
    rig["body"] = "biped"
    rig["roles"] = json.dumps({r: [rename.get(b, b) for b in bs] for r, bs in roles.items()})
    return rig


def make_quadruped(name: str = "Quad", tail_bones: int = 6) -> bpy.types.Object:
    """Shard's bones and proportions (characters/shard/work/make_rig.py): head toward -Y, feet on z = 0."""
    bones: dict = {
        "root": ((0, 0, 0), (0, 0.15, 0), None),
        "hips": ((0, 0.10, 0.40), (0, 0.00, 0.40), "root"),
        "spine": ((0, 0.00, 0.40), (0, -0.12, 0.41), "hips"),
        "chest": ((0, -0.12, 0.41), (0, -0.21, 0.45), "spine"),
        "neck": ((0, -0.21, 0.45), (0, -0.29, 0.58), "chest"),
        "head": ((0, -0.29, 0.58), (0, -0.30, 0.76), "neck"),
    }
    roles: dict[str, list[str]] = {b: [b] for b in bones}
    for s, sx in (("L", 1), ("R", -1)):
        side = {
            f"ear_01.{s}": ((0.075 * sx, -0.30, 0.74), (0.10 * sx, -0.31, 0.83), "head"),
            f"ear_02.{s}": ((0.10 * sx, -0.31, 0.83), (0.124 * sx, -0.325, 0.915), f"ear_01.{s}"),
            f"upper_arm.{s}": ((0.075 * sx, -0.20, 0.40), (0.066 * sx, -0.235, 0.24), "chest"),
            f"forearm.{s}": ((0.066 * sx, -0.235, 0.24), (0.063 * sx, -0.228, 0.07), f"upper_arm.{s}"),
            f"front_paw.{s}": ((0.063 * sx, -0.228, 0.07), (0.064 * sx, -0.29, 0.015), f"forearm.{s}"),
            f"thigh.{s}": ((0.08 * sx, 0.07, 0.40), (0.075 * sx, 0.035, 0.24), "hips"),
            f"shin.{s}": ((0.075 * sx, 0.035, 0.24), (0.078 * sx, 0.095, 0.12), f"thigh.{s}"),
            f"hock.{s}": ((0.078 * sx, 0.095, 0.12), (0.085 * sx, 0.085, 0.035), f"shin.{s}"),
            f"back_paw.{s}": ((0.085 * sx, 0.085, 0.035), (0.094 * sx, 0.035, 0.012), f"hock.{s}"),
        }
        bones.update(side)
        roles[f"ear.{s}"] = [f"ear_01.{s}", f"ear_02.{s}"]
        for r in ("upper_arm", "forearm", "front_paw", "thigh", "shin", "hock", "back_paw"):
            roles[f"{r}.{s}"] = [f"{r}.{s}"]
    a, b = Vector((0, 0.11, 0.42)), Vector((0, 0.49, 0.41))
    for i in range(tail_bones):
        bones[f"tail_{i + 1:02d}"] = (tuple(a.lerp(b, i / tail_bones)), tuple(a.lerp(b, (i + 1) / tail_bones)),
                                      "hips" if i == 0 else f"tail_{i:02d}")
    if tail_bones:
        roles["tail"] = [f"tail_{i + 1:02d}" for i in range(tail_bones)]
    rig = _build(name, bones)
    rig["body"] = "quadruped"
    rig["roles"] = json.dumps(roles)
    return rig


def stand_up(rig: bpy.types.Object) -> None:
    """Rebuild the armature Y-up inside an object turned to stand it upright, as FBX and BVH imports arrive.
    The character looks the same in the scene; only the armature's own axes differ."""
    rig.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
    rig.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update()


def profile_for(rig: bpy.types.Object, clips: dict[str, str] | None = None, **extra) -> Profile:
    """The profile that maps each role to the test rig's own bone(s). extra: scale, limits, pole, ..."""
    p = Profile(rig.name, rig["body"], rig.name, json.loads(rig["roles"]), clips or {c: c for c in STANDARD_CLIPS})
    for k, v in extra.items():
        if k == "limits":
            v = {r: Limit(tuple(x["min"]), tuple(x["max"])) for r, x in v.items()}
        setattr(p, k, v)
    return p


def seven(gesture: str) -> dict[str, str]:
    return {c: gesture for c in STANDARD_CLIPS}


# ---- helpers shared by the Blender tests ----
TEST_LIBRARY = Path(__file__).resolve().parent / "library"


def delta(rig: bpy.types.Object, clip: str, frame: int, bone: str):
    """How the bone is turned from rest at this frame of the clip, in armature space (a 3x3 matrix)."""
    use_clip(rig, clip)
    bpy.context.scene.frame_set(frame)
    return rig.pose.bones[bone].matrix.to_3x3() @ rig.data.bones[bone].matrix_local.to_3x3().inverted()


def use_clip(rig: bpy.types.Object, clip: str) -> None:
    rig.animation_data.action = bpy.data.actions[clip]


def pitch_deg(m) -> float:
    return math.degrees(m.to_euler("XYZ").x)


def tail_at(rig: bpy.types.Object, clip: str, frame: int, bone: str) -> Vector:
    """The bone's tail in world space at this frame of the clip."""
    use_clip(rig, clip)
    bpy.context.scene.frame_set(frame)
    return rig.matrix_world @ rig.pose.bones[bone].tail


def all_fcurves():
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    yield from bag.fcurves

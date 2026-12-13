"""Stage 7 for Shard: a lean deform-only quadruped rig, bound with automatic (heat) weights.

Run from the repo root:
  Blender -b --factory-startup -P characters/shard/work/make_rig.py
Reads work/shard_slim.blend, writes work/shard_rig.blend. Joint positions come from
work/probe_landmarks.py (Blender units, head toward -Y, feet on z = 0). 30 bones, all deform except
root. Weights limited to 4 per vertex and normalised (glTF keeps 4).
"""
from pathlib import Path
from typing import cast

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/shard/work/shard_slim.blend"
OUT = ROOT / "characters/shard/work/shard_rig.blend"

# name: (head, tail, parent, connected)
SPINE = {
    "root": ((0, 0, 0), (0, 0.15, 0), None, False),
    "hips": ((0, 0.10, 0.40), (0, 0.00, 0.40), "root", False),
    "spine": ((0, 0.00, 0.40), (0, -0.12, 0.41), "hips", True),
    "chest": ((0, -0.12, 0.41), (0, -0.21, 0.45), "spine", True),
    "neck": ((0, -0.21, 0.45), (0, -0.29, 0.58), "chest", True),
    "head": ((0, -0.29, 0.58), (0, -0.30, 0.76), "neck", True),
}
TAIL_START, TAIL_END = Vector((0, 0.11, 0.42)), Vector((0, 0.49, 0.41))


def side(x: float, s: str) -> dict[str, tuple]:
    """Bones for one side; s is 'L' (x > 0) or 'R'."""
    sx = x if s == "L" else -x
    return {
        f"ear_01.{s}": ((0.075 * sx, -0.30, 0.74), (0.10 * sx, -0.31, 0.83), "head", False),
        f"ear_02.{s}": ((0.10 * sx, -0.31, 0.83), (0.124 * sx, -0.325, 0.915), f"ear_01.{s}", True),
        f"upper_arm.{s}": ((0.075 * sx, -0.20, 0.40), (0.066 * sx, -0.235, 0.24), "chest", False),
        f"forearm.{s}": ((0.066 * sx, -0.235, 0.24), (0.063 * sx, -0.228, 0.07), f"upper_arm.{s}", True),
        f"front_paw.{s}": ((0.063 * sx, -0.228, 0.07), (0.064 * sx, -0.29, 0.015), f"forearm.{s}", True),
        f"thigh.{s}": ((0.08 * sx, 0.07, 0.40), (0.075 * sx, 0.035, 0.24), "hips", False),
        f"shin.{s}": ((0.075 * sx, 0.035, 0.24), (0.078 * sx, 0.095, 0.12), f"thigh.{s}", True),
        f"hock.{s}": ((0.078 * sx, 0.095, 0.12), (0.085 * sx, 0.085, 0.035), f"shin.{s}", True),
        f"back_paw.{s}": ((0.085 * sx, 0.085, 0.035), (0.094 * sx, 0.035, 0.012), f"hock.{s}", True),
    }


bones: dict[str, tuple] = dict(SPINE)
bones.update(side(1.0, "L"))
bones.update(side(1.0, "R"))
for i in range(6):
    a = TAIL_START.lerp(TAIL_END, i / 6)
    b = TAIL_START.lerp(TAIL_END, (i + 1) / 6)
    bones[f"tail_{i + 1:02d}"] = (tuple(a), tuple(b), "hips" if i == 0 else f"tail_{i:02d}", i > 0)

bpy.ops.wm.open_mainfile(filepath=str(SRC))
body = bpy.data.objects["ShardBody"]

arm_data = bpy.data.armatures.new("ShardRig")
rig = bpy.data.objects.new("ShardRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, parent, conn) in bones.items():
    eb = arm_data.edit_bones.new(name)
    eb.head, eb.tail = Vector(h), Vector(t)
    eb.roll = 0.0
for name, (_h, _t, parent, conn) in bones.items():
    eb = arm_data.edit_bones[name]
    if parent:
        eb.parent = arm_data.edit_bones[parent]
        eb.use_connect = conn
    eb.use_deform = name != "root"
bpy.ops.object.mode_set(mode="OBJECT")
print(f"[rig] {len(arm_data.bones)} bones")

# Bind with automatic weights.
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
mesh = cast(bpy.types.Mesh, body.data)
unweighted = sum(1 for v in mesh.vertices if not any(g.weight > 0 for g in v.groups))
print(f"[rig] vertex groups {len(body.vertex_groups)}, unweighted verts {unweighted}")

# Limit to 4 influences and normalise.
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")
over4 = sum(1 for v in mesh.vertices if sum(1 for g in v.groups if g.weight > 0) > 4)
print(f"[rig] verts over 4 influences {over4}")
for vg in body.vertex_groups:
    n = sum(1 for v in mesh.vertices for g in v.groups if g.group == vg.index and g.weight > 0.5)
    print(f"[rig]   {vg.name}: {n} verts > 0.5")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[rig] saved", OUT)

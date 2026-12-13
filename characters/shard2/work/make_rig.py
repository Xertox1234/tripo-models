"""Stage 7 for Shard (rebuild, shard2), from the live Shard's make_rig.py: a lean deform-only quadruped rig, bound with automatic (heat) weights.

Run from the repo root:
  Blender -b --factory-startup -P characters/shard2/work/make_rig.py
Reads work/shard_slim.blend, writes work/shard_rig.blend. Joint positions come from
work/probe_landmarks.py (Blender units, head toward -Y, feet on z = 0). 30 bones, all deform except
root. Weights limited to 4 per vertex and normalised (glTF keeps 4).
"""
from pathlib import Path
from typing import cast

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/shard2/work/shard_slim.blend"
OUT = ROOT / "characters/shard2/work/shard_rig.blend"

# name: (head, tail, parent, connected)
SPINE = {
    "root": ((0, 0, 0), (0, 0.15, 0), None, False),
    "hips": ((0, 0.12, 0.40), (0, 0.00, 0.41), "root", False),
    "spine": ((0, 0.00, 0.41), (0, -0.14, 0.42), "hips", True),
    "chest": ((0, -0.14, 0.42), (0, -0.24, 0.47), "spine", True),
    "neck": ((0, -0.24, 0.47), (0, -0.37, 0.60), "chest", True),
    "head": ((0, -0.37, 0.60), (0, -0.39, 0.78), "neck", True),
}
TAIL_START, TAIL_END = Vector((0, 0.16, 0.42)), Vector((0, 0.60, 0.335))


def side(x: float, s: str) -> dict[str, tuple]:
    """Bones for one side; s is 'L' (x > 0) or 'R'."""
    sx = x if s == "L" else -x
    return {
        f"ear_01.{s}": ((0.071 * sx, -0.432, 0.75), (0.098 * sx, -0.428, 0.836), "head", False),
        f"ear_02.{s}": ((0.098 * sx, -0.428, 0.836), (0.124 * sx, -0.424, 0.915), f"ear_01.{s}", True),
        f"upper_arm.{s}": ((0.075 * sx, -0.22, 0.42), (0.068 * sx, -0.27, 0.25), "chest", False),
        f"forearm.{s}": ((0.068 * sx, -0.27, 0.25), (0.066 * sx, -0.278, 0.08), f"upper_arm.{s}", True),
        f"front_paw.{s}": ((0.066 * sx, -0.278, 0.08), (0.070 * sx, -0.34, 0.015), f"forearm.{s}", True),
        f"thigh.{s}": ((0.085 * sx, 0.10, 0.40), (0.085 * sx, 0.07, 0.24), "hips", False),
        f"shin.{s}": ((0.085 * sx, 0.07, 0.24), (0.087 * sx, 0.14, 0.12), f"thigh.{s}", True),
        f"hock.{s}": ((0.087 * sx, 0.14, 0.12), (0.090 * sx, 0.125, 0.035), f"shin.{s}", True),
        f"back_paw.{s}": ((0.090 * sx, 0.125, 0.035), (0.095 * sx, 0.06, 0.012), f"hock.{s}", True),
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

# Bind with automatic weights. Heat weighting fails on the raw Meshy mesh (overlapping ruff facets,
# self-intersections: every vertex came back unweighted), so the weights are made on a closed voxel
# proxy and copied to the body (nearest face, interpolated).
proxy = body.copy()
proxy.data = body.data.copy()
proxy.name = "ShardProxy"
bpy.context.scene.collection.objects.link(proxy)
proxy.modifiers.clear()
rm = proxy.modifiers.new("vox", "REMESH")
rm.mode = "VOXEL"
rm.voxel_size = 0.006
bpy.ops.object.select_all(action="DESELECT")
proxy.select_set(True)
bpy.context.view_layer.objects.active = proxy
bpy.ops.object.modifier_apply(modifier="vox")
pm = cast(bpy.types.Mesh, proxy.data)
print(f"[rig] proxy {len(pm.vertices)} verts")
bpy.ops.object.select_all(action="DESELECT")
proxy.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
p_unw = sum(1 for v in pm.vertices if not any(g.weight > 0 for g in v.groups))
print(f"[rig] proxy unweighted {p_unw}")
assert p_unw < len(pm.vertices) * 0.01, "heat weighting failed on the proxy too"
for vg in proxy.vertex_groups:
    body.vertex_groups.new(name=vg.name)
dt = body.modifiers.new("wt", "DATA_TRANSFER")
dt.object = proxy
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"
dt.layers_vgroup_select_dst = "NAME"
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier="wt")
bpy.data.objects.remove(proxy, do_unlink=True)
body.parent = rig
am = body.modifiers.new("Armature", "ARMATURE")
am.object = rig
mesh = cast(bpy.types.Mesh, body.data)
unweighted = sum(1 for v in mesh.vertices if not any(g.weight > 0 for g in v.groups))
print(f"[rig] vertex groups {len(body.vertex_groups)}, unweighted verts {unweighted}")
assert unweighted == 0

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

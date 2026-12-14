"""Stage 7 for Alto (rebuild, alto2): the old AltoRig layout (23 bones, same names and axes, so the
old clips carry over) placed on the new body, weights made on a voxel proxy and copied over.

Run from the repo root:
  Blender -b --factory-startup -P characters/alto2/work/make_rig.py
Reads work/alto_slim.blend, writes work/alto_rig.blend. Joints from work/probe_landmarks.py (1.0 m
tall, facing -Y, feet on z = 0): legs part below z 0.17, hands hang to z 0.26 at x 0.36, neck at
z 0.70, muzzle tip at z 0.80, tail stub at y 0.24, z 0.27. `.L` is the character's left (+X).
"""
from pathlib import Path
from typing import cast

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/alto2/work/alto_slim.blend"
OUT = ROOT / "characters/alto2/work/alto_rig.blend"

LEG_FADE = (0.17, 0.26)   # z: leg bones own everything below, nothing above
TAIL_FADE = (0.15, 0.20)  # y: the tail bone owns only the stub

Bone = tuple[tuple[float, float, float], tuple[float, float, float], str | None, bool]

SPINE: dict[str, Bone] = {
    "root": ((0, 0, 0), (0, 0.15, 0), None, False),
    "hips": ((0, 0.0, 0.22), (0, 0.0, 0.36), "root", False),
    "spine": ((0, 0.0, 0.36), (0, 0.0, 0.50), "hips", True),
    "chest": ((0, 0.0, 0.50), (0, 0.0, 0.66), "spine", True),
    "neck": ((0, 0.0, 0.66), (0, -0.01, 0.71), "chest", True),
    "head": ((0, -0.01, 0.71), (0, -0.02, 0.98), "neck", True),
    "tail": ((0, 0.20, 0.27), (0, 0.26, 0.27), "hips", False),
}


def side(s: str) -> dict[str, Bone]:
    m = 1.0 if s == "L" else -1.0
    return {
        f"ear.{s}": ((0.12 * m, -0.01, 0.93), (0.15 * m, -0.01, 1.0), "head", False),
        f"shoulder.{s}": ((0.07 * m, 0.0, 0.63), (0.21 * m, 0.0, 0.61), "chest", False),
        f"upper_arm.{s}": ((0.21 * m, 0.0, 0.61), (0.31 * m, -0.02, 0.47), f"shoulder.{s}", True),
        f"forearm.{s}": ((0.31 * m, -0.02, 0.47), (0.33 * m, -0.075, 0.36), f"upper_arm.{s}", True),
        f"hand.{s}": ((0.33 * m, -0.075, 0.36), (0.36 * m, -0.10, 0.26), f"forearm.{s}", True),
        f"thigh.{s}": ((0.13 * m, 0.0, 0.24), (0.13 * m, -0.005, 0.12), "hips", False),
        f"shin.{s}": ((0.13 * m, -0.005, 0.12), (0.13 * m, 0.01, 0.05), f"thigh.{s}", True),
        f"foot.{s}": ((0.13 * m, 0.01, 0.05), (0.13 * m, -0.12, 0.02), f"shin.{s}", True),
    }


bones: dict[str, Bone] = dict(SPINE)
bones.update(side("L"))
bones.update(side("R"))

bpy.ops.wm.open_mainfile(filepath=str(SRC))
body = bpy.data.objects["AltoBody"]
mesh = cast(bpy.types.Mesh, body.data)
for z0 in (0.30, 0.36, 0.42, 0.48, 0.54, 0.60):
    arm = [v.co for v in mesh.vertices if v.co.x > 0.24 and abs(v.co.z - z0) < 0.015]
    if arm:
        print(f"[rig] arm z {z0:.2f}: x {sum(c.x for c in arm)/len(arm):.3f} y {sum(c.y for c in arm)/len(arm):.3f} ({len(arm)})")

arm_data = bpy.data.armatures.new("AltoRig")
rig = bpy.data.objects.new("AltoRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, _p, _c) in bones.items():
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

# Weights on a closed voxel proxy (Meshy meshes can self-intersect; heat weighting then fails),
# copied to the body by nearest face, interpolated.
proxy = body.copy()
proxy.data = body.data.copy()
proxy.name = "AltoProxy"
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
assert p_unw < len(pm.vertices) * 0.01, "heat weighting failed on the proxy"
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
unweighted = sum(1 for v in mesh.vertices if not any(g.weight > 0 for g in v.groups))
print(f"[rig] vertex groups {len(body.vertex_groups)}, unweighted verts {unweighted}")
assert unweighted == 0


def sstep(lo: float, hi: float, x: float) -> float:
    u = min(max((x - lo) / (hi - lo), 0.0), 1.0)
    return u * u * (3 - 2 * u)


groups = body.vertex_groups
hips_group = groups["hips"]
leg_ids = {groups[f"{n}.{s}"].index for n in ("thigh", "shin", "foot") for s in "LR"}
tail_id = groups["tail"].index
moved = 0
for v in mesh.vertices:
    give = 0.0
    for g in v.groups:
        keep = 1.0
        if g.group in leg_ids:
            keep = 1.0 - sstep(LEG_FADE[0], LEG_FADE[1], v.co.z)
        elif g.group == tail_id:
            keep = sstep(TAIL_FADE[0], TAIL_FADE[1], v.co.y)
        if keep < 1.0 and g.weight > 0:
            give += g.weight * (1 - keep)
            g.weight *= keep
    if give > 0:
        hips_group.add([v.index], give, "ADD")
        moved += 1
print(f"[rig] belly and tail fix: weight moved to hips on {moved} verts")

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

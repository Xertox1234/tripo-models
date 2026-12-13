"""Stage 7 for Alto: a lean deform-only biped rig, bound with automatic (heat) weights.

Run from the repo root:
  Blender -b --factory-startup -P characters/alto/work/make_rig.py
Reads work/alto_slim.blend, writes work/alto_rig.blend. Joint positions come from
work/probe_landmarks.py (Blender units, facing -Y, feet on z = 0). 23 bones, all deform except
root. Weights limited to 4 per vertex and normalised (glTF keeps 4). `.L` is the character's left
(+X). Rolls are 0; the script prints each bone's local axes in world terms for the clips stage.
"""
from pathlib import Path
from typing import cast

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/alto/work/alto_slim.blend"
OUT = ROOT / "characters/alto/work/alto_rig.blend"

LEG_FADE = (0.18, 0.27)   # z: leg bones own everything below, nothing above
TAIL_FADE = (0.17, 0.22)  # y: the tail bone owns only the stub

Bone = tuple[tuple[float, float, float], tuple[float, float, float], str | None, bool]

# name: (head, tail, parent, connected)
SPINE: dict[str, Bone] = {
    "root": ((0, 0, 0), (0, 0.15, 0), None, False),
    "hips": ((0, 0.0, 0.24), (0, 0.0, 0.36), "root", False),
    "spine": ((0, 0.0, 0.36), (0, 0.0, 0.50), "hips", True),
    "chest": ((0, 0.0, 0.50), (0, 0.0, 0.67), "spine", True),
    "neck": ((0, 0.0, 0.67), (0, -0.01, 0.72), "chest", True),
    "head": ((0, -0.01, 0.72), (0, -0.02, 0.96), "neck", True),
    "tail": ((0, 0.235, 0.25), (0, 0.29, 0.25), "hips", False),
}


def side(s: str) -> dict[str, Bone]:
    """Bones for one side; s is 'L' (x > 0) or 'R'."""
    m = 1.0 if s == "L" else -1.0
    return {
        f"ear.{s}": ((0.125 * m, -0.01, 0.92), (0.15 * m, -0.01, 1.0), "head", False),
        f"shoulder.{s}": ((0.07 * m, 0.0, 0.63), (0.20 * m, 0.0, 0.61), "chest", False),
        f"upper_arm.{s}": ((0.20 * m, 0.0, 0.61), (0.31 * m, 0.0, 0.49), f"shoulder.{s}", True),
        f"forearm.{s}": ((0.31 * m, 0.0, 0.49), (0.40 * m, -0.01, 0.42), f"upper_arm.{s}", True),
        f"hand.{s}": ((0.40 * m, -0.01, 0.42), (0.49 * m, -0.02, 0.34), f"forearm.{s}", True),
        f"thigh.{s}": ((0.13 * m, 0.0, 0.25), (0.13 * m, -0.005, 0.14), "hips", False),
        f"shin.{s}": ((0.13 * m, -0.005, 0.14), (0.13 * m, 0.01, 0.055), f"thigh.{s}", True),
        f"foot.{s}": ((0.13 * m, 0.01, 0.055), (0.13 * m, -0.11, 0.02), f"shin.{s}", True),
    }


bones: dict[str, Bone] = dict(SPINE)
bones.update(side("L"))
bones.update(side("R"))

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
view_layer = bpy.context.view_layer
assert scene is not None and view_layer is not None
body = bpy.data.objects["AltoBody"]

arm_data = bpy.data.armatures.new("AltoRig")
rig = bpy.data.objects.new("AltoRig", arm_data)
scene.collection.objects.link(rig)
view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, _parent, _conn) in bones.items():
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


def world_name(v: Vector) -> str:
    """The nearest world axis to v, as text."""
    i = max(range(3), key=lambda k: abs(v[k]))
    return ("+" if v[i] > 0 else "-") + "XYZ"[i] + f"({v[i]:+.2f})"


for b in arm_data.bones:
    m = b.matrix_local.to_3x3()
    print(f"[rig] axes {b.name}: local X = {world_name(m.col[0])}, Y = {world_name(m.col[1])}, "
          f"Z = {world_name(m.col[2])}")

# Bind with automatic weights.
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
mesh = cast(bpy.types.Mesh, body.data)
unweighted = sum(1 for v in mesh.vertices if not any(g.weight > 0 for g in v.groups))
print(f"[rig] vertex groups {len(body.vertex_groups)}, unweighted verts {unweighted}")
assert unweighted == 0, "heat weighting left vertices without weights"

# The belly hangs over the short legs, and heat weights give its underside to the thighs, so a
# leg lift dents the belly. Fade the leg bones out above the crotch (z 0.17) and the tail bone out
# in front of the stub, and hand that weight to the hips.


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

# Limit to 4 influences and normalise.
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
view_layer.objects.active = body
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")
over4 = sum(1 for v in mesh.vertices if sum(1 for g in v.groups if g.weight > 0) > 4)
print(f"[rig] verts over 4 influences {over4}")
for vg in body.vertex_groups:
    idx = [v.index for v in mesh.vertices for g in v.groups if g.group == vg.index and g.weight > 0.5]
    xs = [mesh.vertices[i].co.x for i in idx]
    span = f"x {min(xs):+.2f}..{max(xs):+.2f}" if xs else ""
    print(f"[rig]   {vg.name}: {len(idx)} verts > 0.5 {span}")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[rig] saved", OUT)

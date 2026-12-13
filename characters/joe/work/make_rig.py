"""Stage 7 for Joe: a lean deform-only biped rig, bound with automatic (heat) weights.

Run from the repo root:
  Blender -b --factory-startup -P characters/joe/work/make_rig.py
Reads work/joe_slim.blend, writes work/joe_rig.blend. Joint positions come from
work/probe_landmarks.py (metres, facing -Y, feet on z = 0, height 1.737). 20 bones, all deform except
root. Adapted from characters/alto/work/make_rig.py. The person asked for good head movement: the head
pivots at the base of the skull (z 1.30, where the head leaves the shoulders), the neck runs from the
top of the chest, and after binding the shoulder tops (|x| > 0.30) are kept off the neck and head so a
nod or turn doesn't drag them, while the whole skull above z 1.36 goes fully to the head.
Weights limited to 4 per vertex and normalised (glTF keeps 4). `.L` is the character's left (+X).
"""
from pathlib import Path
from typing import cast

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/joe/work/joe_slim.blend"
OUT = ROOT / "characters/joe/work/joe_rig.blend"

LEG_FADE = (0.40, 0.50)    # z: leg bones own everything below, nothing above (the belly)
HEAD_FULL = 1.36           # z: above this, the neck/head keep their weight even past SHOULDER_X
SKULL_Z = (1.28, 1.42)     # z: the head takes over the skull smoothly across this band
SKULL_X = (0.22, 0.30)     # |x|: ...and fades out sideways across this band
NECK_BAND = (1.18, 1.36)   # z: neck/head blend here, only near the middle
SHOULDER_X = (0.26, 0.34)  # |x|: beyond this the neck and head give way to chest/shoulders

Bone = tuple[tuple[float, float, float], tuple[float, float, float], str | None, bool]

# name: (head, tail, parent, connected)
SPINE: dict[str, Bone] = {
    "root": ((0, 0, 0), (0, 0.2, 0), None, False),
    "hips": ((0, 0.06, 0.40), (0, 0.05, 0.58), "root", False),
    "spine": ((0, 0.05, 0.58), (0, 0.04, 0.82), "hips", True),
    "chest": ((0, 0.04, 0.82), (0, 0.02, 1.16), "spine", True),
    "neck": ((0, 0.02, 1.16), (0, -0.01, 1.30), "chest", True),
    "head": ((0, -0.01, 1.30), (0, -0.04, 1.70), "neck", True),
}


def side(s: str) -> dict[str, Bone]:
    """Bones for one side; s is 'L' (x > 0) or 'R'."""
    m = 1.0 if s == "L" else -1.0
    return {
        f"shoulder.{s}": ((0.12 * m, 0.03, 1.17), (0.38 * m, 0.02, 1.14), "chest", False),
        f"upper_arm.{s}": ((0.38 * m, 0.02, 1.14), (0.58 * m, -0.04, 0.84), f"shoulder.{s}", True),
        f"forearm.{s}": ((0.58 * m, -0.04, 0.84), (0.76 * m, -0.15, 0.62), f"upper_arm.{s}", True),
        f"hand.{s}": ((0.76 * m, -0.15, 0.62), (0.90 * m, -0.27, 0.54), f"forearm.{s}", True),
        f"thigh.{s}": ((0.22 * m, 0.07, 0.40), (0.22 * m, 0.06, 0.21), "hips", False),
        f"shin.{s}": ((0.22 * m, 0.06, 0.21), (0.22 * m, 0.09, 0.07), f"thigh.{s}", True),
        f"foot.{s}": ((0.22 * m, 0.09, 0.07), (0.22 * m, -0.09, 0.03), f"shin.{s}", True),
    }


bones: dict[str, Bone] = dict(SPINE)
bones.update(side("L"))
bones.update(side("R"))

bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
view_layer = bpy.context.view_layer
assert scene is not None and view_layer is not None
body = bpy.data.objects["JoeBody"]

arm_data = bpy.data.armatures.new("JoeRig")
rig = bpy.data.objects.new("JoeRig", arm_data)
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

# Weight fixes. 1) The belly hangs low over the short legs: fade the leg bones out above the crotch
# and hand that to the hips. 2) Head movement: the head sits low between high shoulders, and heat
# weights spread the neck and head onto the shoulder tops. Beyond |x| SHOULDER_X the neck and head
# hand their weight to the chest; above HEAD_FULL near the middle the head takes everything.


def sstep(lo: float, hi: float, x: float) -> float:
    u = min(max((x - lo) / (hi - lo), 0.0), 1.0)
    return u * u * (3 - 2 * u)


groups = body.vertex_groups
hips_group, chest_group, head_group = groups["hips"], groups["chest"], groups["head"]
leg_ids = {groups[f"{n}.{s}"].index for n in ("thigh", "shin", "foot") for s in "LR"}
neckhead_ids = {groups["neck"].index, groups["head"].index}
moved_legs = moved_neck = took_head = 0
for v in mesh.vertices:
    give_hips = give_chest = 0.0
    for g in v.groups:
        if g.group in leg_ids and g.weight > 0:
            keep = 1.0 - sstep(LEG_FADE[0], LEG_FADE[1], v.co.z)
            give_hips += g.weight * (1 - keep)
            g.weight *= keep
        elif g.group in neckhead_ids and g.weight > 0:
            keep = 1.0 - sstep(SHOULDER_X[0], SHOULDER_X[1], abs(v.co.x))
            if v.co.z > HEAD_FULL:
                keep = 1.0
            give_chest += g.weight * (1 - keep)
            g.weight *= keep
    if give_hips > 0:
        hips_group.add([v.index], give_hips, "ADD"); moved_legs += 1
    if give_chest > 1e-4:
        chest_group.add([v.index], give_chest, "ADD"); moved_neck += 1
    # Soft, not a hard cut: a step here tore a crease behind the ear in a head turn.
    f = sstep(SKULL_Z[0], SKULL_Z[1], v.co.z) * (1.0 - sstep(SKULL_X[0], SKULL_X[1], abs(v.co.x)))
    if f > 1e-3:
        cur = 0.0
        for g in v.groups:
            if g.group == head_group.index:
                cur = g.weight
            else:
                g.weight *= 1.0 - f
        head_group.add([v.index], cur * (1.0 - f) + f, "REPLACE"); took_head += 1
print(f"[rig] weight fixes: legs->hips {moved_legs} verts, neck/head->chest {moved_neck}, skull->head {took_head}")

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

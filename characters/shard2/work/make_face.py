"""Stage 9 for Shard (rebuild, shard2): a FaceScreen visor over the dark face plate (inside its cyan
rim), a separate glowing four-point star (ShardStar) just in front of it where the concept has the
star, and the layout. Adapted from Joe's make_face.py.

Run: Blender -b --factory-startup characters/shard2/work/shard_clips.blend -P characters/shard2/work/make_face.py
Writes work/shard_face.blend and work/shard.layout.json. Measured from work/face/probe_render.png
(probe_face.py: 1 px = 0.5 mm, centre z 0.68).

The body mesh is not changed. The visor is a superellipse inside the eye band (between the brow
ridge above, the cheek facets at the sides and the nose below), with a shallow arch cut out of its
bottom middle for the top of the nose. Measured from work/probe_face.py (front render and ray-cast
depth, 1 px = 1 mm). Each vertex takes the band's depth under it, smoothed, GAP in front, so it
covers the painted glowing eyes. Weights are copied from JoeBody, so it moves exactly as the head
does. Adapted from Alto's make_face.py.
"""
import json
import math
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(bpy.data.filepath).parent
CX, CZ = 0.0, 0.686  # visor centre
A, B = 0.117, 0.068  # half width, half height of the visor (inside the plate's cyan rim)
N = 2.6  # superellipse exponent
EYE_X, EYE_Z, EYE_R = 0.0565, 0.665, 0.0235  # the painted eyes: centre and half-height
GAP = 0.002  # how far the panel sits in front of the plate
EYE_U, EYE_V, EYE_RV = 0.24, 0.40, 0.21  # the layout: eye offset, height and half-height (eyes as painted, clear of the star)
STAR_Z, STAR_R, STAR_IN = 0.731, 0.0175, 0.0045  # the painted star: centre height, outer and inner radius

body = bpy.data.objects["ShardBody"]
rig = bpy.data.objects["ShardRig"]
assert rig.animation_data is not None and rig.pose is not None
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)

bmesh_data = cast(bpy.types.Mesh, body.data)
mw = body.matrix_world
verts = [(w.x, w.y, w.z) for w in (mw @ v.co for v in bmesh_data.vertices)]
polys = [[bmesh_data.loops[li].vertex_index for li in range(p.loop_start, p.loop_start + p.loop_total)]
         for p in bmesh_data.polygons]
tree = BVHTree.FromPolygons(verts, polys)


def depth(x: float, z: float) -> float | None:
    hit, _n, _i, _d = tree.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    return None if hit is None else hit.y


# 1. Panel outline: rings of a superellipse (a rounded-rectangle oval like the plate) with an arch
# cut out of the bottom middle for the snout, quads, and a triangle fan at the centre. Each ray
# from the centre stops at the arch, so the outline is clean. x and z first; depth comes next.
RINGS, SEGS = 14, 72
NOTCH_Z, NOTCH_A, NOTCH_B = 0.606, 0.05, 0.03  # the muzzle's arch: centre height, half width, half height


def oval(r: float, t: float) -> tuple[float, float]:
    c, s = math.cos(t), math.sin(t)
    return (CX + A * r * math.copysign(abs(c) ** (2 / N), c),
            CZ + B * r * math.copysign(abs(s) ** (2 / N), s))


def in_notch(x: float, z: float) -> bool:
    return (x / NOTCH_A) ** 2 + ((z - NOTCH_Z) / NOTCH_B) ** 2 < 1.0


def reach(t: float) -> float:
    """How far along the ray at angle t the panel goes before the arch (1 = the oval's edge)."""
    steps = [i / 400 for i in range(1, 401)]
    first = next((r for r in steps if in_notch(*oval(r, t))), None)
    if first is None:
        return 1.0
    lo, hi = first - 1 / 400, first
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if in_notch(*oval(mid, t)) else (mid, hi)
    return lo


reaches = [reach(2 * math.pi * si / SEGS) for si in range(SEGS)]
xz = [(CX, CZ)]
ring_of = [0]
rim_side = [False]
for ri in range(1, RINGS + 1):
    for si in range(SEGS):
        xz.append(oval(ri / RINGS * reaches[si], 2 * math.pi * si / SEGS))
        ring_of.append(ri)
        rim_side.append(reaches[si] >= 1.0)
faces: list[tuple[int, ...]] = []
for si in range(SEGS):
    faces.append((0, 1 + si, 1 + (si + 1) % SEGS))
for ri in range(1, RINGS):
    b0, b1 = 1 + (ri - 1) * SEGS, 1 + ri * SEGS
    for si in range(SEGS):
        sj = (si + 1) % SEGS
        faces.append((b0 + si, b1 + si, b1 + sj, b0 + sj))
nbrs: list[set[int]] = [set() for _ in xz]
for f in faces:
    for i, a in enumerate(f):
        b = f[(i + 1) % len(f)]
        nbrs[a].add(b)
        nbrs[b].add(a)

# 2. Depth: the surface under each vertex. The eye sockets are recessed, so they are filled from
# their neighbours (harmonic fill); then the field is smoothed and set GAP in front of the surface,
# over the snout bridge too. Only at the outer edge, where the raised rim stands more than 4 mm
# proud, is the rim left in front, so it frames the screen.
hit = np.array([depth(x, z) if depth(x, z) is not None else np.nan for x, z in xz])
X = np.array([p[0] for p in xz])
Z = np.array([p[1] for p in xz])
socket = np.zeros(len(xz), dtype=bool)
for sx in (-EYE_X, EYE_X):
    socket |= ((X - sx) / (EYE_R * 1.6)) ** 2 + ((Z - EYE_Z) / (EYE_R * 1.8)) ** 2 <= 1
known = ~socket & ~np.isnan(hit)
surface = np.nan_to_num(hit, nan=1.0)


def smooth(y: np.ndarray, passes: int) -> np.ndarray:
    for _ in range(passes):
        y = 0.5 * y + 0.5 * np.array([np.mean(y[list(n)]) for n in nbrs])
    return y


y = np.where(known, hit, np.nanmean(hit[known]))
for _ in range(500):  # harmonic fill of the sockets
    y = np.where(known, hit, np.array([np.mean(y[list(n)]) for n in nbrs]))
y = smooth(y, 30)
rim = np.zeros(len(xz), dtype=bool)  # the visor stays inside the band, clear of the brow
# Alto's plate is faceted, and a visor that hugged the facets showed their creases as glare. So
# the depth is smoothed hard, then the whole visor moves forward until it clears the surface.
# Joe: even hard smoothing left an X of creases (glare lines from the nose to the corners), so the
# visor is a smooth symmetric fit instead: y = c0 + c1 x^2 + c2 x^4 + c3 z' + c4 z'^2 over the
# band's own points (sockets left out), then pushed forward until it clears the surface.
zc = Z - CZ
basis = np.stack([np.ones_like(X), X ** 2, X ** 4, zc, zc ** 2], axis=1)
coef, *_ = np.linalg.lstsq(basis[known], hit[known], rcond=None)
y = basis @ coef
print(f"[face] visor fit {np.round(coef, 4).tolist()}")
poke = float(np.max(y - surface))  # how far the smoothed visor still sits behind the surface
Y = y - max(poke, 0.0) - GAP
print(f"[face] verts {len(xz)}: sockets {socket.sum()}, under the rim {rim.sum()}, "
      f"snout arch reach {min(reaches):.2f}; panel y {Y.min():.3f}..{Y.max():.3f}")
co = [(float(X[i]), float(Y[i]), float(Z[i])) for i in range(len(xz))]
mesh = bpy.data.meshes.new("FaceScreen")
mesh.from_pydata(co, [], faces)
mesh.update()
# Normals must face the viewer (-Y).
mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
if mesh.polygons[0].normal.y > 0:
    for p in mesh.polygons:
        p.flip()
mesh.update()

# 3. UVs: front projection, u with x, v with z, 0..1 over the panel's box.
uv = mesh.uv_layers.new(name="UVMap")
for loop in mesh.loops:
    x, _y, z = co[loop.vertex_index]
    uv.data[loop.index].uv = ((x - (CX - A)) / (2 * A), (z - (CZ - B)) / (2 * B))

# 4. Material: dark glossy screen; the app adds the emissive face texture.
mat = bpy.data.materials.new("FaceScreen")
mat.use_nodes = True
assert mat.node_tree is not None
bsdf = cast(bpy.types.ShaderNodeBsdfPrincipled, mat.node_tree.nodes["Principled BSDF"])
ins = bsdf.inputs
assert ins is not None
cast(bpy.types.NodeSocketColor, ins["Base Color"]).default_value[:] = (0.002, 0.002, 0.003, 1.0)
# Satin, not mirror: at roughness 0.08 with a full clear coat the visor mirrored the viewer's
# lights and washed out the eyes when the head tilted back (sit_listen).
# Joe (Will, 2026-12-13): even satin left a soft light blob in the middle of his wide visor, so the
# screen is matte with almost no specular: an unlit display, not glass.
cast(bpy.types.NodeSocketFloat, ins["Roughness"]).default_value = 0.85
cast(bpy.types.NodeSocketFloat, ins["Specular IOR Level"]).default_value = 0.0
cast(bpy.types.NodeSocketFloat, ins["Metallic"]).default_value = 0.0
cast(bpy.types.NodeSocketFloat, ins["Coat Weight"]).default_value = 0.0
mat.diffuse_color[:] = (0.03, 0.06, 0.12, 1.0)  # viewport and workbench previews only
mesh.materials.append(mat)

obj = bpy.data.objects.new("FaceScreen", mesh)
body.users_collection[0].objects.link(obj)
obj.parent = rig
obj.matrix_parent_inverse = rig.matrix_world.inverted()

# 5. Weights: copy from the body (nearest face, interpolated), limit 4, normalise.
for vg in body.vertex_groups:
    obj.vertex_groups.new(name=vg.name)
dt = cast(bpy.types.DataTransferModifier, obj.modifiers.new("wt", "DATA_TRANSFER"))
dt.object = body
dt.use_vert_data = True
dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"
dt.layers_vgroup_select_dst = "NAME"
view_layer = bpy.context.view_layer
assert view_layer is not None
view_layer.objects.active = obj
for o in view_layer.objects:
    o.select_set(o == obj)
bpy.ops.object.modifier_apply(modifier="wt")
bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.01)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
for vg in list(obj.vertex_groups):  # shard2: the ears must not pull the visor's edge in ear_flick
    if vg.name.startswith("ear_"):
        obj.vertex_groups.remove(vg)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
for vg in list(obj.vertex_groups):  # drop groups nothing uses
    if not any(g.group == vg.index for v in mesh.vertices for g in v.groups):
        obj.vertex_groups.remove(vg)
arm = cast(bpy.types.ArmatureModifier, obj.modifiers.new("Armature", "ARMATURE"))
arm.object = rig
print(f"[face] FaceScreen: {len(mesh.vertices)} verts, {len(mesh.polygons)} faces, "
      f"groups {[vg.name for vg in obj.vertex_groups]}")


# 7. The star: a flat four-point star just in front of the visor, unlit cyan-white, weighted to the
# head like the visor, so it stays between the eyes over every expression.
sy = float(np.interp(STAR_Z, Z[np.abs(X) < 0.01], Y[np.abs(X) < 0.01])) if (np.abs(X) < 0.01).any() else float(Y.min())
pts = [(0.0, sy - 0.0015, STAR_Z)]
for k in range(8):
    ang = math.pi / 2 + k * math.pi / 4
    r = STAR_R if k % 2 == 0 else STAR_IN
    pts.append((r * math.cos(ang), sy - 0.0015, STAR_Z + r * math.sin(ang)))
smesh = bpy.data.meshes.new("ShardStar")
smesh.from_pydata(pts, [], [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)])
smesh.update()
for p in smesh.polygons:
    if p.normal.y > 0:
        p.flip()
smat = bpy.data.materials.new("ShardStar")
smat.use_nodes = True
assert smat.node_tree is not None
sb = cast(bpy.types.ShaderNodeBsdfPrincipled, smat.node_tree.nodes["Principled BSDF"])
cast(bpy.types.NodeSocketColor, sb.inputs["Base Color"]).default_value[:] = (0.55, 0.95, 1.0, 1.0)
cast(bpy.types.NodeSocketColor, sb.inputs["Emission Color"]).default_value[:] = (0.55, 0.95, 1.0, 1.0)
cast(bpy.types.NodeSocketFloat, sb.inputs["Emission Strength"]).default_value = 2.5
smesh.materials.append(smat)
star = bpy.data.objects.new("ShardStar", smesh)
body.users_collection[0].objects.link(star)
star.parent = rig
star.matrix_parent_inverse = rig.matrix_world.inverted()
# Same weights as the visor at the star's centre (the head region is shared between neck and head).
near = min(range(len(mesh.vertices)), key=lambda i: (co[i][0]) ** 2 + (co[i][2] - STAR_Z) ** 2)
for g in mesh.vertices[near].groups:
    sg = star.vertex_groups.new(name=obj.vertex_groups[g.group].name)
    sg.add(list(range(len(pts))), g.weight, "REPLACE")
sarm = cast(bpy.types.ArmatureModifier, star.modifiers.new("Armature", "ARMATURE"))
sarm.object = rig
print(f"[face] ShardStar at z {STAR_Z}, y {sy - 0.0015:.4f}")

# 6. Layout. The generated eyes sat at EYE_X, EYE_Z: eyeU 0.30, eyeV 0.42. The drawn eyes go a
# little closer together and at the visor's mid height, so they and the icons clear the arch.
layout = {"uvAspect": round(A / B, 5), "eyeU": EYE_U, "eyeV": EYE_V, "eyeRadiusV": EYE_RV}
(HERE / "shard.layout.json").write_text(json.dumps(layout))
print(f"[face] layout {layout}")

rig.animation_data.action = bpy.data.actions["idle"]
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "shard_face.blend"))
print(f"[face] saved {HERE / 'shard_face.blend'}")

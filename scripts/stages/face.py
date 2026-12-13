"""Stage 9, add-face: a FaceScreen visor in front of the face plate, and the layout JSON.

  Blender -b --factory-startup -P scripts/stages/face.py -- --character NAME [--out DIR] [--src BLEND]

Reads work/<file>_clips.blend (or --src), writes <file>_face.blend and <file>.layout.json.
Config [face] (metres, character facing -Y, feet on z = 0):
  centre [x, z], half [a, b], n (superellipse exponent), gap (in front of the surface),
  eyes [x, z, r] (painted eyes to fill over; omit for a blank plate),
  notch [z, a, b] (an elliptic arch cut from the bottom for a nose or muzzle; optional),
  layout {eye_u, eye_v, eye_rv}, weights "copy" (from the body, groups in drop removed) or "head" (rigid),
  drop ["ear*"], extra "work/face_extra.py" (optional: run after, with ctx, body, rig, face, X, Y, Z).
The visor's depth is a smooth symmetric fit y = c0 + c1 x^2 + c2 x^4 + c3 z' + c4 z'^2 of the surface
under it, pushed forward until it clears the surface (hugging a faceted plate shows creases as glare).
Matte material (roughness 0.85, no specular): an unlit display, per Will 2026-12-13.
"""
import fnmatch
import json
import math
import sys
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import numpy as np  # noqa: E402  # pyright: ignore[reportMissingImports]
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from common import Ctx, copy_weights, log, tidy_weights  # noqa: E402

ctx = Ctx([("--src", {"default": None})])
cfg = ctx.section("face")
src = Path(ctx.args.src) if ctx.args.src else ctx.dir / "work" / f"{ctx.file}_clips.blend"
bpy.ops.wm.open_mainfile(filepath=str(src))

CX, CZ = cfg["centre"]
A, B = cfg["half"]
N = float(cfg.get("n", 2.6))
GAP = float(cfg.get("gap", 0.002))
eyes = cfg.get("eyes")
notch = cfg.get("notch")
lay = cast(dict[str, float], cfg["layout"])
RINGS, SEGS = 14, 72

body, rig = ctx.body, ctx.rig
assert rig.animation_data is not None and rig.pose is not None
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)

bmd = cast(bpy.types.Mesh, body.data)
mw = body.matrix_world
verts = [(w.x, w.y, w.z) for w in (mw @ v.co for v in bmd.vertices)]
polys = [[bmd.loops[li].vertex_index for li in range(p.loop_start, p.loop_start + p.loop_total)]
         for p in bmd.polygons]
tree = BVHTree.FromPolygons(verts, polys)


def depth(x: float, z: float) -> float | None:
    hit, _n, _i, _d = tree.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    return None if hit is None else hit.y


def oval(r: float, t: float) -> tuple[float, float]:
    c, s = math.cos(t), math.sin(t)
    return (CX + A * r * math.copysign(abs(c) ** (2 / N), c), CZ + B * r * math.copysign(abs(s) ** (2 / N), s))


def in_notch(x: float, z: float) -> bool:
    if not notch:
        return False
    nz, na, nb = notch
    return (x / na) ** 2 + ((z - nz) / nb) ** 2 < 1.0


def reach(t: float) -> float:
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
for ri in range(1, RINGS + 1):
    for si in range(SEGS):
        xz.append(oval(ri / RINGS * reaches[si], 2 * math.pi * si / SEGS))
faces: list[tuple[int, ...]] = [(0, 1 + si, 1 + (si + 1) % SEGS) for si in range(SEGS)]
for ri in range(1, RINGS):
    b0, b1 = 1 + (ri - 1) * SEGS, 1 + ri * SEGS
    for si in range(SEGS):
        sj = (si + 1) % SEGS
        faces.append((b0 + si, b1 + si, b1 + sj, b0 + sj))

hit = np.array([d if (d := depth(x, z)) is not None else np.nan for x, z in xz])
X = np.array([p[0] for p in xz]); Z = np.array([p[1] for p in xz])
socket = np.zeros(len(xz), dtype=bool)
if eyes:
    ex, ez, er = eyes
    for sx in (-ex, ex):
        socket |= ((X - sx) / (er * 1.6)) ** 2 + ((Z - ez) / (er * 1.8)) ** 2 <= 1
known = ~socket & ~np.isnan(hit)
surface = np.nan_to_num(hit, nan=1.0)
zc = Z - CZ
basis = np.stack([np.ones_like(X), X ** 2, X ** 4, zc, zc ** 2], axis=1)
coef, *_ = np.linalg.lstsq(basis[known], hit[known], rcond=None)
y = basis @ coef
poke = float(np.max(y - surface))
Y = y - max(poke, 0.0) - GAP
log("face", f"fit {np.round(coef, 4).tolist()}; verts {len(xz)}, sockets {int(socket.sum())}, "
    f"arch reach {min(reaches):.2f}, panel y {Y.min():.3f}..{Y.max():.3f}")
co = [(float(X[i]), float(Y[i]), float(Z[i])) for i in range(len(xz))]
mesh = bpy.data.meshes.new("FaceScreen")
mesh.from_pydata(co, [], faces)
mesh.update()
mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
if mesh.polygons[0].normal.y > 0:
    for p in mesh.polygons:
        p.flip()
mesh.update()
uv = mesh.uv_layers.new(name="UVMap")
for loop in mesh.loops:
    x, _y, z = co[loop.vertex_index]
    uv.data[loop.index].uv = ((x - (CX - A)) / (2 * A), (z - (CZ - B)) / (2 * B))

mat = bpy.data.materials.new("FaceScreen")
mat.use_nodes = True
assert mat.node_tree is not None
ins = cast(bpy.types.ShaderNodeBsdfPrincipled, mat.node_tree.nodes["Principled BSDF"]).inputs
assert ins is not None
cast(bpy.types.NodeSocketColor, ins["Base Color"]).default_value[:] = (0.002, 0.002, 0.003, 1.0)
cast(bpy.types.NodeSocketFloat, ins["Roughness"]).default_value = 0.85
cast(bpy.types.NodeSocketFloat, ins["Specular IOR Level"]).default_value = 0.0
cast(bpy.types.NodeSocketFloat, ins["Metallic"]).default_value = 0.0
cast(bpy.types.NodeSocketFloat, ins["Coat Weight"]).default_value = 0.0
mat.diffuse_color[:] = (0.03, 0.06, 0.12, 1.0)
mesh.materials.append(mat)

face = bpy.data.objects.new("FaceScreen", mesh)
body.users_collection[0].objects.link(face)
face.parent = rig
face.matrix_parent_inverse = rig.matrix_world.inverted()
if cfg.get("weights", "copy") == "head":
    face.vertex_groups.new(name="head").add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
else:
    copy_weights(body, face)
    tidy_weights(face, clean=0.01)
    drop = list(cfg.get("drop", []))
    for vg in list(face.vertex_groups):
        if any(fnmatch.fnmatchcase(vg.name, p) for p in drop):
            face.vertex_groups.remove(vg)
    tidy_weights(face)
    for vg in list(face.vertex_groups):
        if not any(g.group == vg.index for v in mesh.vertices for g in v.groups):
            face.vertex_groups.remove(vg)
am = cast(bpy.types.ArmatureModifier, face.modifiers.new("Armature", "ARMATURE"))
am.object = rig
log("face", f"FaceScreen {len(mesh.vertices)} verts, groups {[vg.name for vg in face.vertex_groups]}")

if cfg.get("extra"):
    extra = ctx.path(str(cfg["extra"]))
    g: dict[str, Any] = {"ctx": ctx, "body": body, "rig": rig, "face": face, "X": X, "Y": Y, "Z": Z,
                         "bpy": bpy, "np": np, "math": math, "log": log, "__file__": str(extra)}
    exec(compile(extra.read_text(), str(extra), "exec"), g)

layout = {"uvAspect": round(A / B, 5), "eyeU": lay["eye_u"], "eyeV": lay["eye_v"], "eyeRadiusV": lay["eye_rv"]}
(ctx.work / f"{ctx.file}.layout.json").write_text(json.dumps(layout))
log("face", f"layout {layout}")
rig.animation_data.action = bpy.data.actions.get("idle")
out = ctx.out("face.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
log("face", "saved", out)

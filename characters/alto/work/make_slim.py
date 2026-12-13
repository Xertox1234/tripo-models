"""Stage 6 for Alto: tidy the Tripo v3 generation into work/alto_slim.blend.

Run from the repo root:
  Blender -b --factory-startup -P characters/alto/work/make_slim.py
No reduction: v3 is 14,896 triangles, under budget. v3 is the triangle variant with real flat
facets: the person asked for the angular crystal look after v1 (smooth quads, facets only painted)
came out too smooth. It welds the mesh (the GLB arrives split into unwelded islands, 2,934 open
edges, which would tear when skinned), marks the facet edges sharp so they stay crisp with smooth
shading inside each facet, rotates the bear so the face points to -Y, stands it on z = 0, centres it, applies transforms,
names the mesh and material, and prints the material setup so the colour can be judged.
Adapted from characters/shard/work/make_slim.py.
"""
import math
from pathlib import Path
from typing import cast

import bmesh
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/alto/work/v3.glb"
SHARP_DEG = 14.0  # edges whose faces meet at more than this are facet edges
# The eye pads on the face plate, as fractions of the height and metres (probe_slim.py, fix_material.py)
EYE_CX = 0.064     # eye centre, metres from the middle
EYE_CZ = 0.841     # eye centre, fraction of the height
EYE_PAD_R = 0.044  # the pad footprint
EYE_RING_R = 0.066 # plate round the pad, used for the fit
EYE_Y = -0.12      # only the front of the head
OUT = ROOT / "characters/alto/work/alto_slim.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SRC))

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert len(meshes) == 1, [o.name for o in meshes]
body = meshes[0]
print("[slim] imported", body.name, "parent", body.parent, "matrix", body.matrix_world)

# Unparent (keep transform), then drop any empties FBX added.
mw = body.matrix_world.copy()
body.parent = None
body.matrix_world = mw
for o in list(bpy.context.scene.objects):
    if o is not body:
        bpy.data.objects.remove(o, do_unlink=True)

mesh = cast(bpy.types.Mesh, body.data)
# Bake the current world transform into the vertices, then rotate -90 deg about Z so +X -> -Y.
mesh.transform(body.matrix_world)
body.matrix_world = Matrix.Identity(4)
mesh.transform(Matrix.Rotation(math.radians(-90), 4, "Z"))

# Centre on X/Y and stand on z = 0.
xs = [v.co.x for v in mesh.vertices]
ys = [v.co.y for v in mesh.vertices]
zs = [v.co.z for v in mesh.vertices]
offset = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
mesh.transform(Matrix.Translation((offset.x, offset.y, offset.z)))
mesh.update()

# Facing. An upright bear's ears sit over its centre, so test the muzzle and the tail instead:
# in the head's height band the vertex farthest from the middle is the nose (must be at -Y), and
# in the hips' band it is the tail stub (must be at +Y).
height = max(v.co.z for v in mesh.vertices)
head = [v.co.y for v in mesh.vertices if 0.70 * height < v.co.z < 0.88 * height]
hips = [v.co for v in mesh.vertices if 0.25 * height < v.co.z < 0.42 * height]
# The belly and the tail reach equally far (the model is centred on its bounds), so compare widths:
# the tail stub is narrow, the belly is wide.
back_w = max(abs(c.x) for c in hips if c.y > max(c.y for c in hips) - 0.03)
front_w = max(abs(c.x) for c in hips if c.y < min(c.y for c in hips) + 0.03)
print(f"[slim] offset {tuple(round(c, 4) for c in offset)}, head y {min(head):.3f}..{max(head):.3f}, "
      f"hips half-width at the back {back_w:.3f}, at the front {front_w:.3f}")
assert -min(head) > max(head), "the nose is not toward -Y"
assert back_w < front_w, "the tail is not toward +Y"

# Weld the islands, then mark facet edges sharp. The imported custom normals go: they belong to
# the split vertices and would keep every island's edge hard.
bm = bmesh.new()
bm.from_mesh(mesh)
before = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
# The eye bumps: v3 has two raised pads modelled on the face plate where the painted eyes were.
# The tutor draws the eyes on a FaceScreen visor in front of the plate (stage 9), and raised pads
# would poke through it. Only the pad footprint moves (a disc round each eye centre), and only in
# y: each pad vertex goes onto a quadratic surface y(x, z) fitted to the ring of plate round it.
# A first try relaxed a whole box on all axes; it dented the plate and reached the muzzle.
# Both eyes share one fit, in mirrored coordinates (|x|), so the plate stays symmetric.
cz = EYE_CZ * height
front = [v for v in bm.verts if v.co.y < EYE_Y]


def eye_r(v: bmesh.types.BMVert) -> float:
    return math.hypot(abs(v.co.x) - EYE_CX, v.co.z - cz)


def eye_row(v: bmesh.types.BMVert) -> list[float]:
    dx, dz = abs(v.co.x) - EYE_CX, v.co.z - cz
    return [1, dx, dz, dx * dx, dz * dz, dx * dz]


pad = [v for v in front if eye_r(v) < EYE_PAD_R]
ring = [v for v in front if EYE_PAD_R <= eye_r(v) < EYE_RING_R]
ring_y = sorted(v.co.y for v in ring)
mid_y = ring_y[len(ring_y) // 2]
ring = [v for v in ring if abs(v.co.y - mid_y) < 0.02]  # not the muzzle or the rim step
coef = np.linalg.lstsq(np.array([eye_row(v) for v in ring]), np.array([v.co.y for v in ring]), rcond=None)[0]
resid = max(abs(float(coef @ np.array(eye_row(v))) - v.co.y) for v in ring)
moved = 0.0
for v in pad:
    y = float(coef @ np.array(eye_row(v)))
    moved = max(moved, abs(v.co.y - y))
    v.co.y = y
pad_verts = set(pad)
print(f"[slim] eye pads: {len(pad)} verts onto a fit of {len(ring)} ring verts "
      f"(worst ring error {resid * 1000:.1f} mm), largest move {moved * 1000:.1f} mm")
sharp = 0
for e in bm.edges:
    in_pad = e.verts[0] in pad_verts and e.verts[1] in pad_verts
    if len(e.link_faces) == 2 and not in_pad and e.calc_face_angle(0.0) > math.radians(SHARP_DEG):
        e.smooth = False
        sharp += 1
    else:
        e.smooth = True
open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
loose = sum(1 for e in bm.edges if len(e.link_faces) > 2)
for f in bm.faces:
    f.smooth = True
bm.to_mesh(mesh)
bm.free()
if "custom_normal" in mesh.attributes:
    mesh.attributes.remove(mesh.attributes["custom_normal"])
mesh.update()
print(f"[slim] welded {before} -> {len(mesh.vertices)} verts, sharp edges {sharp} of {len(mesh.edges)}, "
      f"open edges {open_edges}, edges with more than 2 faces {loose}")

body.name = "AltoBody"
mesh.name = "AltoBody"

mat = body.active_material
assert mat is not None
mat.name = "AltoBody"
assert mat.node_tree is not None
for node in mat.node_tree.nodes:
    img = getattr(node, "image", None)
    print("[slim] node", node.bl_idname, node.name, img.name if img else "")
    if node.bl_idname == "ShaderNodeBsdfPrincipled":
        for key in ("Base Color", "Metallic", "Roughness", "Emission Color", "Emission Strength"):
            sock = node.inputs.get(key)
            if sock is None:
                continue
            links = [lk.from_node.name for lk in sock.links]
            print(f"[slim]   {key}: linked {links}")
for img in bpy.data.images:
    print("[slim] image", img.name, (img.size[0], img.size[1]), img.colorspace_settings.name)

xs = [v.co.x for v in mesh.vertices]
ys = [v.co.y for v in mesh.vertices]
zs = [v.co.z for v in mesh.vertices]
print(f"[slim] size x {max(xs)-min(xs):.3f} y {max(ys)-min(ys):.3f} z {max(zs)-min(zs):.3f}")
print(f"[slim] tris {len(mesh.loop_triangles) or sum(p.loop_total - 2 for p in mesh.polygons)}")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[slim] saved", OUT)

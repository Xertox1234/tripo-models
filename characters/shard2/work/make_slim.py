"""Stage 6 for Shard (rebuild, shard2), adapted from Joe's make_slim.py: tidy the Meshy 7.5 generation into work/shard_slim.blend (+ shard_slim.glb).

Run from the repo root:
  Blender -b --factory-startup -P characters/shard2/work/make_slim.py
No reduction: Meshy gave 25,000 triangles (26,118 after the mirror), under the 30,000 budget; decimating
would soften the facets. Steps: bake the transform, centre and stand on z = 0 (Meshy faces -Y), weld,
mirror the -X half onto +X, mark facet edges sharp (> 20 deg), cap the texture at 1,024 px, and add an
emission map from the painted glow (cyan pixels plus white-hot star/tips) so the seams, ears, paw pads,
star and tail tip glow in three.js instead of being flat paint. Scaled to the live Shard's
height (0.923 m) so its clips and app framing carry over. Writes inspect/glow_mask.png.
"""
import math
from pathlib import Path
from typing import cast

import bmesh
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/shard2/work/v1.glb"
OUT = ROOT / "characters/shard2/work/shard_slim.blend"
OUT_GLB = ROOT / "characters/shard2/work/shard_slim.glb"
SHARP_DEG = 20.0
TEX = 1024
GLOW_V = 0.50      # cyan glow: value above this
CYAN_R = 0.75      # and red below CYAN_R x min(green, blue)
STAR_V = 0.85      # white-hot star / tips: value above this
STAR_S = 0.25      # and saturation below this
EMIT_STRENGTH = 1.8
TARGET_H = 0.923   # the live Shard's height, so clips, framing and app size carry over

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SRC))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert len(meshes) == 1, [o.name for o in meshes]
body = meshes[0]
mw = body.matrix_world.copy()
body.parent = None
for o in list(bpy.context.scene.objects):
    if o is not body:
        bpy.data.objects.remove(o, do_unlink=True)
mesh = cast(bpy.types.Mesh, body.data)
mesh.transform(mw)
body.matrix_world = Matrix.Identity(4)

xs = [v.co.x for v in mesh.vertices]; ys = [v.co.y for v in mesh.vertices]; zs = [v.co.z for v in mesh.vertices]
mesh.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
mesh.update()
H0 = max(v.co.z for v in mesh.vertices)
mesh.transform(Matrix.Scale(TARGET_H / H0, 4))
mesh.update()
H = max(v.co.z for v in mesh.vertices)
print(f"[slim] scaled {H0:.3f} m -> {H:.3f} m tall")
head = [v.co.y for v in mesh.vertices if v.co.z > 0.8 * H]
assert -min(head) > max(head), "the face is not toward -Y"

bm = bmesh.new()
bm.from_mesh(mesh)
before_v = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4 * TARGET_H / H0)
welded_v = len(bm.verts)
# Mirror: keep -X (the character's right), copy it onto +X. Symmetrize also cuts at x = 0 and merges.
bmesh.ops.symmetrize(bm, input=list(bm.verts) + list(bm.edges) + list(bm.faces), direction="-X", dist=1e-4)
for v in bm.verts:
    if abs(v.co.x) < 1e-5:
        v.co.x = 0.0
sharp = 0
for e in bm.edges:
    if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(SHARP_DEG):
        e.smooth = False; sharp += 1
    else:
        e.smooth = True
for f in bm.faces:
    f.smooth = True
open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
multi = sum(1 for e in bm.edges if len(e.link_faces) > 2)
bm.to_mesh(mesh); bm.free()
if "custom_normal" in mesh.attributes:
    mesh.attributes.remove(mesh.attributes["custom_normal"])
mesh.update()
# Centre the depth again after the mirror.
ys = [v.co.y for v in mesh.vertices]
mesh.transform(Matrix.Translation((0, -(min(ys) + max(ys)) / 2, 0)))
mesh.update()
tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
print(f"[slim] verts {before_v} -> welded {welded_v} -> {len(mesh.vertices)}, tris {tris}, sharp {sharp}, "
      f"open edges {open_edges}, >2 faces {multi}")

body.name = mesh.name = "ShardBody"
mat = body.active_material
assert mat is not None and mat.node_tree is not None
mat.name = "ShardBody"
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
texn = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage")
img = texn.image
assert img is not None
img.scale(TEX, TEX)
img.name = "ShardBase"
img.pack()
px = np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)
rgb = px[..., :3]
v = rgb.max(axis=2); mn = rgb.min(axis=2)
s = np.where(v > 1e-6, (v - mn) / np.maximum(v, 1e-6), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
cyan = (v > GLOW_V) & (r < CYAN_R * np.minimum(g, b))
star = (v > STAR_V) & (s < STAR_S)
glow = (cyan | star).astype(np.float32)
mask_img = bpy.data.images.new("glow_mask", TEX, TEX, alpha=False)
mp = np.zeros_like(px); mp[..., 0] = mp[..., 1] = mp[..., 2] = glow; mp[..., 3] = 1
mask_img.pixels[:] = mp.ravel()
mask_img.filepath_raw = str(ROOT / "characters/shard2/inspect/glow_mask.png"); mask_img.file_format = "PNG"; mask_img.save()
# soften: 3x3 box blur so seams have a soft edge, then keep the colour of the painted glow
k = np.zeros_like(glow)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        k += np.roll(np.roll(glow, dy, 0), dx, 1)
glow = np.clip(k / 9.0 * 1.4, 0, 1)
em = np.zeros_like(px)
em[..., :3] = rgb * glow[..., None]
em[..., 3] = 1.0
emi = bpy.data.images.new("ShardEmissive", TEX, TEX, alpha=False)
emi.pixels[:] = em.ravel()
emi.pack()
print(f"[slim] glow share {float((glow > 0.5).mean()) * 100:.2f}% of the texture")
en = nt.nodes.new("ShaderNodeTexImage"); en.image = emi
en.location = (texn.location.x, texn.location.y - 320)
nt.links.new(en.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = EMIT_STRENGTH
for key in ("Metallic", "Roughness"):
    sock = bsdf.inputs[key]
    print("[slim]", key, "linked" if sock.is_linked else round(float(sock.default_value), 3))

bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=str(OUT_GLB), export_format="GLB")
print("[slim] saved", OUT, OUT_GLB)

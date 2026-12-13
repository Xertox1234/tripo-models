"""Stage 6 for Joe: tidy the Meshy 7.5 generation into work/joe_slim.blend (+ joe_slim.glb).

Run from the repo root:
  Blender -b --factory-startup -P characters/joe/work/make_slim.py
No reduction: Meshy gave 25,000 triangles, under the 30,000 budget, and decimating would soften the
facets the person asked to keep. Steps: bake the transform, centre and stand on z = 0 (Meshy already
faces -Y), weld the islands, make the arms even by mirroring the character's right half (-X, the arm
that hangs forward) onto the left (the raw +X arm swung back; probe_arms.py), mark facet edges sharp so
the angular look stays crisp, cap the texture at 1,024 px, and add an emission map made from the
painted glow (bright, low-saturation pixels of the base colour) so the silver-white seams, eyes and
chest hexagon actually glow in three.js instead of being flat paint.
"""
import math
from pathlib import Path
from typing import cast

import bmesh
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/joe/work/v1.glb"
OUT = ROOT / "characters/joe/work/joe_slim.blend"
OUT_GLB = ROOT / "characters/joe/work/joe_slim.glb"
SHARP_DEG = 20.0
TEX = 1024
GLOW_V = 0.62      # value (max channel) above which a pixel counts as glow
GLOW_S = 0.35      # and saturation below this (the glow is silver-white)
EMIT_STRENGTH = 1.8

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
H = max(v.co.z for v in mesh.vertices)
head = [v.co.y for v in mesh.vertices if v.co.z > 0.8 * H]
assert -min(head) > max(head), "the face is not toward -Y"

bm = bmesh.new()
bm.from_mesh(mesh)
before_v = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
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
# The mirror dropped the arm that swung back, so centre the depth again.
ys = [v.co.y for v in mesh.vertices]
mesh.transform(Matrix.Translation((0, -(min(ys) + max(ys)) / 2, 0)))
mesh.update()
tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
pos = [v.co for v in mesh.vertices if v.co.x > 0.55]; neg = [v.co for v in mesh.vertices if v.co.x < -0.55]
print(f"[slim] verts {before_v} -> welded {welded_v} -> {len(mesh.vertices)}, tris {tris}, sharp {sharp}, "
      f"open edges {open_edges}, >2 faces {multi}, arm mean y +X {sum(c.y for c in pos)/len(pos):.3f} "
      f"-X {sum(c.y for c in neg)/len(neg):.3f}")

body.name = mesh.name = "JoeBody"
mat = body.active_material
assert mat is not None and mat.node_tree is not None
mat.name = "JoeBody"
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
texn = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage")
img = texn.image
assert img is not None
img.scale(TEX, TEX)
img.name = "JoeBase"
img.pack()
px = np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)
rgb = px[..., :3]
v = rgb.max(axis=2); mn = rgb.min(axis=2)
s = np.where(v > 1e-6, (v - mn) / np.maximum(v, 1e-6), 0)
glow = ((v > GLOW_V) & (s < GLOW_S)).astype(np.float32)
# soften: 3x3 box blur so seams have a soft edge, then keep the colour of the painted glow
k = np.zeros_like(glow)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        k += np.roll(np.roll(glow, dy, 0), dx, 1)
glow = np.clip(k / 9.0 * 1.4, 0, 1)
em = np.zeros_like(px)
em[..., :3] = rgb * glow[..., None]
em[..., 3] = 1.0
emi = bpy.data.images.new("JoeEmissive", TEX, TEX, alpha=False)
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

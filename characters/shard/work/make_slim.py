"""Stage 6 for Shard: tidy the Tripo v2 generation into work/shard_slim.blend.

Run from the repo root:
  Blender -b --factory-startup -P characters/shard/work/make_slim.py
No reduction: v2 is 18,832 triangles, under budget, and its quad grid is wanted for skinning.
It rotates the fox so the head points to -Y, stands it on z = 0, centres it, applies transforms,
names the mesh and material, and prints the material setup so the colour can be judged.
"""
import math
from pathlib import Path
from typing import cast

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "characters/shard/work/v2.fbx"
OUT = ROOT / "characters/shard/work/shard_slim.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(SRC))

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
mesh.transform(Matrix.Translation(offset))
mesh.update()

# The head is the part with the highest vertices (the ears): it must now be at negative Y.
top = sorted(mesh.vertices, key=lambda v: v.co.z)[-50:]
head_y = sum(v.co.y for v in top) / len(top)
print(f"[slim] offset {tuple(round(c, 4) for c in offset)}, ears mean y {head_y:.3f} (want < 0)")
assert head_y < 0, "head is not toward -Y"

body.name = "ShardBody"
mesh.name = "ShardBody"
for poly in mesh.polygons:
    poly.use_smooth = True

mat = body.active_material
assert mat is not None
mat.name = "ShardBody"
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
            val = getattr(sock, "default_value", None)
            val = tuple(val) if hasattr(val, "__len__") else val
            print(f"[slim]   {key}: linked {links} value {val}")
for img in bpy.data.images:
    print("[slim] image", img.name, tuple(img.size), img.colorspace_settings.name)

xs = [v.co.x for v in mesh.vertices]
ys = [v.co.y for v in mesh.vertices]
zs = [v.co.z for v in mesh.vertices]
print(f"[slim] size x {max(xs)-min(xs):.3f} y {max(ys)-min(ys):.3f} z {max(zs)-min(zs):.3f}")
print(f"[slim] tris {sum(len(p.vertices) - 2 for p in mesh.polygons)}")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("[slim] saved", OUT)

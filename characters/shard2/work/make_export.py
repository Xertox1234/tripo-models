"""Stage 10 for Shard: fit the export under 1 MB.

Run: Blender -b --factory-startup characters/shard2/work/shard_face.blend -P characters/shard2/work/make_export.py -- RATIO
Writes work/shard_export.blend and work/shard_reduced.glb. The plain export of joe_face.blend was 1.32 MB
(1.15 MB even with 8-bit normals and 768 px textures): the faceted body splits into 27.8k vertices.
So ShardBody gets a symmetric Decimate (collapse) at RATIO, the sharp edges are re-marked at 20 deg
(as make_slim.py did), weights are cleaned and limited to 4 again, then everything is exported with
all clips. FaceScreen, rig and clips are not changed.
"""
import math
import sys
from pathlib import Path
from typing import cast

import bmesh
import bpy

ratio = float(sys.argv[sys.argv.index("--") + 1])
HERE = Path(bpy.data.filepath).parent
body = bpy.data.objects["ShardBody"]
me = cast(bpy.types.Mesh, body.data)
before = sum(len(p.vertices) - 2 for p in me.polygons)
view_layer = bpy.context.view_layer
assert view_layer is not None
view_layer.objects.active = body
for o in view_layer.objects:
    o.select_set(o == body)
dec = cast(bpy.types.DecimateModifier, body.modifiers.new("dec", "DECIMATE"))
dec.decimate_type = "COLLAPSE"
dec.ratio = ratio
dec.use_symmetry = True
dec.symmetry_axis = "X"
bpy.ops.object.modifier_move_to_index(modifier="dec", index=0)
bpy.ops.object.modifier_apply(modifier="dec")
bm = bmesh.new()
bm.from_mesh(me)
for e in bm.edges:
    e.smooth = not (e.is_manifold and e.calc_face_angle(0) > math.radians(20)) if e.is_manifold else False
bm.to_mesh(me)
bm.free()
bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.01)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
after = sum(len(p.vertices) - 2 for p in me.polygons)
print(f"[export] ShardBody triangles {before} -> {after} (ratio {ratio})")
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "shard_export.blend"))
bpy.ops.export_scene.gltf(filepath=str(HERE / "shard_reduced.glb"), export_format="GLB", export_apply=True,
                          export_animations=True, export_animation_mode="ACTIONS", use_visible=True)
print("[export] saved shard_export.blend, shard_reduced.glb")

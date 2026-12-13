"""Export a .blend to GLB the way export-character does (all actions, visible objects only).

Run: Blender -b --factory-startup <blend> -P characters/shard/work/export_preview.py -- <out.glb>
"""
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_animations=True,
                          export_animation_mode="ACTIONS", use_visible=True)
print(f"[export] {out}")

"""Orb post-build step 1: turn a fresh build_orb.py export into the working file rebuild_v2.py expects.

This replaces the hand set-up that made orb_work.blend: import the heavy GLB that
art/robot/build_orb.py's export_glb() writes, drop the Icosphere that Blender's glTF importer adds
to draw the bones (it is not in the file, but would otherwise be exported), keep a hidden
full-res copy of the helmet ("OrbHeadShell_original", the normals source), and give the helmet and
every part over MIN_FACES faces a Decimate modifier. rebuild_v2.py sets the ratios and bakes.

Usage: Blender -b --factory-startup -P prep_reduce.py -- RAW_GLB OUT_BLEND
"""
import sys
from typing import cast

import bpy

MIN_FACES = 600  # the small parts (neck, shoulder pads, eyes) stay as built

argv = sys.argv[sys.argv.index("--") + 1 :]
raw_glb, out_blend = argv[0], argv[1]

for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj)
bpy.ops.import_scene.gltf(filepath=raw_glb)

# The importer's bone display shape, not part of Orb.
stray = bpy.data.objects.get("Icosphere")
if stray is not None:
    bpy.data.objects.remove(stray)

head = bpy.data.objects["OrbHeadShell"]
original = head.copy()  # shares the full-res mesh, keeps the bone parent and transform
assert original is not None
original.name = "OrbHeadShell_original"
for coll in head.users_collection:
    coll.objects.link(original)
original.hide_render = True
original.hide_set(True)

decimated = 0
for obj in list(bpy.data.objects):
    if obj.type != "MESH" or obj.name.endswith("_original"):
        continue
    mesh = cast(bpy.types.Mesh, obj.data)
    if obj.name != "OrbHeadShell" and len(mesh.polygons) <= MIN_FACES:
        continue
    mod = cast(bpy.types.DecimateModifier, obj.modifiers.new("Decimate", "DECIMATE"))
    mod.ratio = 0.35  # placeholder: rebuild_v2.py sets the real ratios
    decimated += 1

print(f"[prep] {decimated} parts get a Decimate modifier; importer's bone-shape Icosphere removed: {stray is not None}")
bpy.ops.wm.save_as_mainfile(filepath=out_blend)

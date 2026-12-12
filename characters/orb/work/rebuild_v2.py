"""Orb v2 reduction: lighter decimation on the helmet, more on the body, and custom normals
transferred from the full-res originals so curved surfaces shade smoothly.
Usage: Blender -b characters/orb/work/orb_work.blend -P rebuild_v2.py -- HEAD_RATIO BODY_RATIO OUT_BLEND OUT_GLB
"""
import bpy, sys
from typing import cast

argv = sys.argv[sys.argv.index("--") + 1:]
head_ratio, body_ratio = float(argv[0]), float(argv[1])
out_blend, out_glb = argv[2], argv[3]

src_head = bpy.data.objects["OrbHeadShell_original"]
tris = 0
for o in list(bpy.data.objects):
    if o.type != "MESH" or o.hide_render or o.name.endswith(("_original", "_QR", "_nsrc")):
        continue
    dec = next((m for m in o.modifiers if m.type == "DECIMATE"), None)
    if dec is None:
        continue
    dec = cast(bpy.types.DecimateModifier, dec)
    if o.name == "OrbHeadShell":
        dec.ratio = head_ratio
        src = src_head
    else:
        dec.ratio = body_ratio
        # A hidden copy that shares the full-res mesh, used only as the normals source.
        src = bpy.data.objects.get(o.name + "_nsrc")
        if src is None:
            src = o.copy()  # shares mesh data, keeps parent and transform
            src.name = o.name + "_nsrc"
            src.modifiers.clear()
            for c in o.users_collection:
                c.objects.link(src)
            src.hide_render = True
            src.hide_set(True)
    for m in [m for m in o.modifiers if m.type == "DATA_TRANSFER"]:
        o.modifiers.remove(m)
    dt = cast(bpy.types.DataTransferModifier, o.modifiers.new("normals_from_original", "DATA_TRANSFER"))
    dt.object = src
    dt.use_loop_data = True
    dt.data_types_loops = {"CUSTOM_NORMAL"}
    dt.loop_mapping = "POLYINTERP_NEAREST"
    dt.use_object_transform = True

deps = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render and not o.hide_get():
        me = o.evaluated_get(deps).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
        o.evaluated_get(deps).to_mesh_clear()
print(f"[v2] head {head_ratio} body {body_ratio} -> {tris} triangles")
bpy.ops.wm.save_as_mainfile(filepath=out_blend, copy=True)
# Bake the modifiers into the meshes before export. Otherwise the exporter re-evaluates the
# data transfer against the full-res originals on every animation frame, which takes ages.
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.modifiers and not o.hide_render:
        ev = o.evaluated_get(deps)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
        o.modifiers.clear()
        o.data = me
for o in [o for o in bpy.data.objects if o.name.endswith(("_nsrc", "_original", "_QR"))]:
    bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format="GLB", export_apply=True,
                          export_animations=True, export_animation_mode="ACTIONS", use_visible=True)

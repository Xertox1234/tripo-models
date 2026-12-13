"""Stage 10, export-character: decimate the body at RATIO and export the GLB with all clips.

  Blender -b --factory-startup -P scripts/stages/export.py -- --character NAME --ratio R [--out DIR] [--src BLEND]

Reads work/<file>_face.blend (or --src), writes <file>_export.blend and <file>_reduced.glb. The body
gets a symmetric Decimate (collapse); sharp edges re-marked at [slim] sharp_deg; weights cleaned,
limited to 4 and normalised again. FaceScreen, extras, rig and clips are not changed.
Use run.py fit-export to find the ratio that lands under the size budget automatically.
"""
import math
import sys
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402

from common import Ctx, activate, log, tidy_weights, tris  # noqa: E402

ctx = Ctx([("--ratio", {"type": float, "required": True}), ("--src", {"default": None})])
src = Path(ctx.args.src) if ctx.args.src else ctx.dir / "work" / f"{ctx.file}_face.blend"
bpy.ops.wm.open_mainfile(filepath=str(src))
ratio = float(ctx.args.ratio)
sharp = math.radians(float(ctx.section("slim").get("sharp_deg", 20.0)))
body = ctx.body
me = cast(bpy.types.Mesh, body.data)
before = tris(me)
if ratio < 1.0:
    activate(body)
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
        e.smooth = not (e.calc_face_angle(0) > sharp) if e.is_manifold else False
    bm.to_mesh(me)
    bm.free()
    tidy_weights(body, clean=0.01)
log("export", f"{body.name} triangles {before} -> {tris(me)} (ratio {ratio})")
bpy.ops.wm.save_as_mainfile(filepath=str(ctx.out("export.blend")))
bpy.ops.export_scene.gltf(filepath=str(ctx.out("reduced.glb")), export_format="GLB", export_apply=True,
                          export_animations=True, export_animation_mode="ACTIONS", use_visible=True)
log("export", "saved", ctx.out("export.blend"), ctx.out("reduced.glb"))

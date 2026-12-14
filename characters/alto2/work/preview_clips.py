"""Preview strips for Alto's clips: 6 frames per clip, a front row and a three-quarter row.

Run (sandbox off, it renders):
  Blender -b --factory-startup characters/alto/work/alto_clips.blend \
    -P characters/alto/work/preview_clips.py -- <out dir> [--grey] [clip ...]
Writes <out dir>/<clip>.png. Each frame is stamped with the clip name and frame number. Default is
EEVEE with the textures and glow; --grey is a plain grey Workbench render that shows folds.
"""
import math
import sys
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out_dir = Path(args[0])
out_dir.mkdir(parents=True, exist_ok=True)
grey = "--grey" in args
rig = bpy.data.objects["AltoRig"]
anim = rig.animation_data
assert anim is not None
names = [a for a in args[1:] if a != "--grey"] or [tr.name for tr in anim.nla_tracks]

scene = bpy.context.scene
assert scene is not None
S = 420
r = scene.render
r.resolution_x = r.resolution_y = S
world = bpy.data.worlds.new("w")
scene.world = world
if grey:
    r.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "SINGLE"
    shading.single_color = (0.75, 0.76, 0.78)
    shading.show_cavity = True
    world.color = (0.8, 0.81, 0.83)
else:
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            r.engine = engine
            break
        except TypeError:
            continue
    scene.view_settings.view_transform = "Standard"
    world.use_nodes = True
    assert world.node_tree is not None
    bg = cast(bpy.types.ShaderNodeBackground, world.node_tree.nodes.get("Background"))
    assert bg.inputs is not None
    cast(bpy.types.NodeSocketColor, bg.inputs[0]).default_value[:] = (0.62, 0.64, 0.68, 1)
    for energy, rot in ((4.0, (50, 0, -30)), (2.0, (70, 0, 150)), (2.5, (-60, 0, 20))):
        sun = cast(bpy.types.SunLight, bpy.data.lights.new("PreviewSun", "SUN"))
        sun.energy = energy
        sun_ob = bpy.data.objects.new("PreviewSun", sun)
        sun_ob.rotation_euler = tuple(math.radians(a) for a in rot)
        scene.collection.objects.link(sun_ob)
r.use_stamp = True
for attr in dir(r):
    if attr.startswith("use_stamp_") and attr not in ("use_stamp_note", "use_stamp_labels"):
        try:
            setattr(r, attr, False)
        except (AttributeError, TypeError):
            pass
r.use_stamp_note = True
r.use_stamp_labels = False
r.stamp_font_size = 18
r.stamp_background = (0.15, 0.15, 0.17, 1.0)

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.5
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.55))
VIEWS = {"front": Vector((0, -3, 0.55)), "threeq": Vector((-2.3, -2.3, 1.35))}

tmp = out_dir / "_frame.png"
for name in names:
    action = bpy.data.actions[name]
    anim.action = action
    f0, f1 = (int(v) for v in action.frame_range)
    frames = [round(f0 + (f1 - f0) * i / 5) for i in range(6)]
    rows = []
    for view, loc in VIEWS.items():
        cam.location = loc
        cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
        tiles = []
        for f in frames:
            scene.frame_set(f)
            r.stamp_note_text = f"{name}  f{f}"
            r.filepath = str(tmp)
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(str(tmp), check_existing=False)
            a = np.empty(S * S * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            bpy.data.images.remove(img)
            tiles.append(a.reshape(S, S, 4))
        rows.append(np.concatenate(tiles, axis=1))
    sheet = np.concatenate(rows[::-1], axis=0)  # pixel rows go bottom-up: front row on top
    h, w = sheet.shape[:2]
    out = bpy.data.images.new(f"strip_{name}", w, h)
    out.pixels.foreach_set(np.ascontiguousarray(sheet).ravel())
    out.filepath_raw = str(out_dir / f"{name}.png")
    out.file_format = "PNG"
    out.save()
    print(f"[preview] {name}: frames {frames}")
anim.action = bpy.data.actions["idle"]
tmp.unlink(missing_ok=True)

"""Preview strips for Shard's clips: 6 frames per clip, front row and three-quarter row.

Run (sandbox off, it renders):
  Blender -b --factory-startup characters/shard2/work/shard_clips.blend \
    -P characters/shard2/work/preview_clips.py -- <out dir> [clip ...]
Writes <out dir>/<clip>.png. Each frame is stamped with the clip name and frame number.
"""
import sys
from pathlib import Path

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out_dir = Path(args[0])
out_dir.mkdir(parents=True, exist_ok=True)
rig = bpy.data.objects["ShardRig"]
anim = rig.animation_data
assert anim is not None
names = args[1:] or [t.name for t in anim.nla_tracks]

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
S = 420
scene.render.resolution_x = scene.render.resolution_y = S
world = bpy.data.worlds.new("w")
world.color = (0.8, 0.81, 0.83)
scene.world = world
r = scene.render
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
cam_data.ortho_scale = 1.45
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.42))
VIEWS = {"front": Vector((0, -3, 0.5)), "threeq": Vector((2.3, -2.3, 1.25))}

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
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw = str(out_dir / f"{name}.png")
    out.file_format = "PNG"
    out.save()
    print(f"[preview] {name}: frames {frames}")
anim.action = bpy.data.actions["idle"]
tmp.unlink(missing_ok=True)

"""Render every 2nd frame of the given clips from a rear three-quarter view (Workbench).
  Blender -b --factory-startup X.blend -P render_seq.py -- OUTDIR clip ..."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0]); out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x = scene.render.resolution_y = 360
scene.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("w"); w.color = (0.8, 0.81, 0.83); scene.world = w
cam_d = bpy.data.cameras.new("c"); cam_d.type = "ORTHO"; cam_d.ortho_scale = 1.25
cam = bpy.data.objects.new("c", cam_d); scene.collection.objects.link(cam); scene.camera = cam
cam.location = Vector((1.5, 1.3, 0.85))
cam.rotation_euler = (Vector((0, 0.05, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
rig = bpy.data.objects["ShardRig"]; ad = rig.animation_data
for t in ad.nla_tracks: t.mute = True
for name in args[1:]:
    act = bpy.data.actions[name]; ad.action = act
    if ad.action_slot is None and act.slots: ad.action_slot = act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range)
    for i, f in enumerate(range(f0, f1 + 1, 2)):
        scene.frame_set(f)
        scene.render.filepath = str(out / f"{name}_{i:03d}.png")
        bpy.ops.render.render(write_still=True)

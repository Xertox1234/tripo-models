"""Import a GLB and render Shard from the side: rest pose, then the idle clip's first frame.

Run (sandbox off): Blender -b --factory-startup -P sharp/render_glb.py -- <in.glb> <out_prefix>
Writes <out_prefix>_rest.png, <out_prefix>_idle.png and <out_prefix>_asimported.png.
"""
import sys

import bpy
from mathutils import Vector

src, prefix = sys.argv[sys.argv.index("--") + 1:][:2]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == "ARMATURE")
for o in scene.objects:  # the importer's bone-shape sphere
    if o.type == "MESH" and o.name.startswith("Icosphere"):
        o.hide_render = True

scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x, scene.render.resolution_y = 900, 700
world = bpy.data.worlds.new("w")
world.color = (0.8, 0.81, 0.83)
scene.world = world
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.35
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
# glTF import is Y-up converted back to Blender Z-up; Shard faces -Y. Look from +X.
cam.location = Vector((3, 0, 0.45))
cam.rotation_euler = (1.5707963, 0, 1.5707963)


def shot(name: str) -> None:
    scene.render.filepath = f"{prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)


anim = arm.animation_data
print("[glb] active action as imported:", anim.action.name if anim and anim.action else None)
shot("asimported")
if anim:
    anim.action = None
for t in (anim.nla_tracks if anim else []):
    t.mute = True
arm.data.pose_position = "REST"
shot("rest")
arm.data.pose_position = "POSE"
if anim:
    anim.action = bpy.data.actions.get("idle") or next(a for a in bpy.data.actions if a.name.startswith("idle"))
    scene.frame_set(int(anim.action.frame_range[0]))
shot("idle")
print("[glb] actions:", [a.name for a in bpy.data.actions][:15])

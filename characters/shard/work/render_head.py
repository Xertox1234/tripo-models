"""Front orthographic close-up of Shard's head at rest, textured, with a 1 cm grid behind it.

Run (sandbox off, it renders):
  Blender -b --factory-startup <blend> -P characters/shard/work/render_head.py -- <out.png> [cx cz scale]
Image is 800 px square; world x = cx + (px/800 - 0.5) * scale, z = cz + (0.5 - row/800) * scale.
"""
import math
import sys

from typing import cast

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
cx, cz, scale = (float(a) for a in args[1:4]) if len(args) >= 4 else (0.0, 0.72, 0.45)
az = math.radians(float(args[4])) if len(args) >= 5 else 0.0  # camera turned about Z, toward +x

rig = bpy.data.objects.get("ShardRig")
if rig is not None and rig.animation_data is not None:
    rig.animation_data.action = None
    pose = cast(bpy.types.Pose, rig.pose)
    for pb in pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.rotation_euler = (0, 0, 0)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x = scene.render.resolution_y = 800
world = bpy.data.worlds.new("w")
world.color = (0.85, 0.85, 0.85)
scene.world = world
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = scale
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = Vector((cx + 3 * math.sin(az), -0.3 - 3 * math.cos(az), cz))  # aimed at the face (y = -0.3)
cam.rotation_euler = (1.5707963, 0, az)
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print(f"[head] wrote {out} centre ({cx},{cz}) scale {scale}")

"""Pose test for Shard's rig: render rest and a test pose from three angles into one sheet.

Run (sandbox off, it renders): Blender -b --factory-startup characters/shard2/work/shard_rig.blend \
  -P characters/shard2/work/pose_test.py -- <out.png>
Top row rest, bottom row posed; columns side (+X camera), front (-Y camera), three-quarter.
"""
import math
import sys
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Euler, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
rig = bpy.data.objects["ShardRig"]
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "TEXTURE"
scene.render.resolution_x = scene.render.resolution_y = 640
scene.render.film_transparent = False
world = bpy.data.worlds.new("w")
world.color = (0.8, 0.81, 0.83)
scene.world = world

POSE = {  # bone: (x, y, z) degrees, in bone-local axes
    "upper_arm.L": (-55, 0, 0), "forearm.L": (70, 0, 0), "front_paw.L": (30, 0, 0),
    "neck": (20, 0, 0), "head": (15, 0, 10),
    "ear_01.R": (0, 0, 0), "ear_01.L": (-25, 0, 0), "ear_02.L": (-15, 0, 0),
    "thigh.R": (25, 0, 0), "shin.R": (-30, 0, 0),
    **{f"tail_{i:02d}": (-14, 0, 6) for i in range(1, 7)},
}

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.35
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.46))
VIEWS = {"side": Vector((3, 0, 0.46)), "front": Vector((0, -3, 0.46)), "threeq": Vector((2.2, -2.2, 1.2))}


def render(view: str) -> np.ndarray:
    cam.location = VIEWS[view]
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    path = f"{OUT}.{view}.png"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    a = np.empty(640 * 640 * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(640, 640, 4)


def set_pose(on: bool) -> None:
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        deg = POSE.get(pb.name, (0, 0, 0)) if on else (0, 0, 0)
        pb.rotation_euler = Euler(tuple(math.radians(d) for d in deg), "XYZ")
    bpy.context.view_layer.update()


rows = []
for on in (False, True):
    set_pose(on)
    rows.append(np.concatenate([render(v) for v in VIEWS], axis=1))
set_pose(False)
sheet = np.concatenate([rows[1], rows[0]], axis=0)  # image rows go bottom-up: posed at the bottom
h, w = sheet.shape[:2]
out = bpy.data.images.new("sheet", w, h)
out.pixels.foreach_set(sheet.ravel())
out.filepath_raw = OUT
out.file_format = "PNG"
out.save()
print("[pose] wrote", OUT)

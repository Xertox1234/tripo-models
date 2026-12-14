"""Pose test for Alto's rig: rest and two test poses, each from three angles, in one sheet.

Run (sandbox off, it renders): Blender -b --factory-startup characters/alto/work/alto_rig.blend \
  -P characters/alto/work/pose_test.py -- <out.png>
Rows from the top: rest, pose A (wave, head turn, leg lift, lean), pose B (sit, arms forward, nod).
Columns: front (-Y camera), side (+X camera), three-quarter. Turns are given about world axes in
the rest pose (degrees), so they don't depend on bone rolls; child bones turn with their parents.
"""
import math
import sys
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Quaternion, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
RES = 800
rig = bpy.data.objects["AltoRig"]
scene = bpy.context.scene
view_layer = bpy.context.view_layer
assert scene is not None and view_layer is not None and rig.pose is not None
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "SINGLE"  # plain grey: the charcoal texture hides folds
shading.single_color = (0.75, 0.76, 0.78)
shading.show_cavity = True
scene.render.resolution_x = scene.render.resolution_y = RES
world = bpy.data.worlds.new("w")
world.color = (0.8, 0.81, 0.83)
scene.world = world

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
Turn = tuple[tuple[int, int, int], float]
POSES: dict[str, dict[str, list[Turn]]] = {
    "rest": {},
    "A": {
        "upper_arm.L": [(Y, -95)], "forearm.L": [(Y, -45)], "hand.L": [(Y, -20)],
        "upper_arm.R": [(Y, -35)],
        "head": [(Z, 30), (X, -8)], "spine": [(Y, 6)], "chest": [(Y, 6)],
        "thigh.R": [(X, -45)], "shin.R": [(X, 50)], "ear.L": [(Y, 25)], "tail": [(X, 30)],
    },
    "B": {
        "thigh.L": [(X, -80)], "thigh.R": [(X, -80)], "shin.L": [(X, 70)], "shin.R": [(X, 70)],
        "spine": [(X, 10)], "chest": [(X, 8)], "neck": [(X, 8)], "head": [(X, 18)],
        "shoulder.L": [(Z, -15)], "shoulder.R": [(Z, 15)],
        "upper_arm.L": [(Z, -60)], "upper_arm.R": [(Z, 60)],
        "forearm.L": [(Z, -40)], "forearm.R": [(Z, 40)],
    },
}

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.2
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.5))
VIEWS = {"front": Vector((0, -3, 0.5)), "side": Vector((3, 0, 0.5)), "threeq": Vector((-2.2, -2.2, 1.3))}


def render(view: str) -> np.ndarray:
    cam.location = VIEWS[view]
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    path = f"{OUT}.{view}.png"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    a = np.empty(RES * RES * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(RES, RES, 4)


def set_pose(name: str) -> None:
    assert rig.pose is not None
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        q = Quaternion()
        rest = pb.bone.matrix_local.to_3x3()
        for axis, deg in POSES[name].get(pb.name, []):
            turn = Quaternion(Vector(axis), math.radians(deg)).to_matrix()
            q = (rest.inverted() @ turn @ rest).to_quaternion() @ q
        pb.rotation_quaternion = q
    cast(bpy.types.ViewLayer, view_layer).update()


rows = []
for name in POSES:
    set_pose(name)
    rows.append(np.concatenate([render(v) for v in VIEWS], axis=1))
set_pose("rest")
sheet = np.concatenate(rows[::-1], axis=0)  # image rows go bottom-up: rest at the top
h, w = sheet.shape[:2]
out = bpy.data.images.new("sheet", w, h)
out.pixels.foreach_set(np.ascontiguousarray(sheet).ravel())
out.filepath_raw = OUT
out.file_format = "PNG"
out.save()
print("[pose] wrote", OUT)

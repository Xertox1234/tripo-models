"""Large textured renders of a work .blend: front, three-quarter and back, in one image.

Run from the repo root, sandbox off (it renders):
  Blender -b --factory-startup <file.blend> -P characters/alto/work/look.py -- <out.png>
EEVEE with the same three suns as scripts/check_character.py. It is not the app's tone mapping.
"""
import math
import os
import sys
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
RES = 900
scene = bpy.context.scene
assert scene is not None
cam_data = bpy.data.cameras.new("LookCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.12
cam = bpy.data.objects.new("LookCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
world = bpy.data.worlds.new("LookWorld")
scene.world = world
world.use_nodes = True
assert world.node_tree is not None
bg = cast(bpy.types.ShaderNodeBackground, world.node_tree.nodes.get("Background"))
assert bg.inputs is not None
cast(bpy.types.NodeSocketColor, bg.inputs[0]).default_value[:] = (0.62, 0.64, 0.68, 1)
for energy, rot in ((4.0, (50, 0, -30)), (2.0, (70, 0, 150)), (2.5, (-60, 0, 20))):
    light_data = cast(bpy.types.SunLight, bpy.data.lights.new("LookSun", "SUN"))
    light_data.energy = energy
    light = bpy.data.objects.new("LookSun", light_data)
    light.rotation_euler = tuple(math.radians(a) for a in rot)
    scene.collection.objects.link(light)
for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = RES
scene.render.image_settings.file_format = "PNG"
tiles = []
for i, d in enumerate(((0, -1, 0), (-0.6, -0.8, 0.25), (0, 1, 0))):
    dv = Vector(d).normalized()
    cam.location = Vector((0, 0, 0.5)) + dv * 6
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    path = f"{out}.{i}.png"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.empty(RES * RES * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    tiles.append(px.reshape(RES, RES, 4).copy())
    os.remove(path)
sheet = bpy.data.images.new("sheet", RES * 3, RES, alpha=True)
sheet.pixels.foreach_set(np.ascontiguousarray(np.concatenate(tiles, axis=1)).ravel())
sheet.filepath_raw = out
sheet.file_format = "PNG"
sheet.save()

"""Probe Shard's face for stage 9: a front ortho render of the head (1 px = 0.5 mm, centre x 0, z 0.68)
and a ray-cast depth map over the same window. Writes work/face/probe_render.png, probe_depth.png
and probe_depth.npy (y of the first hit from the front, nan where nothing).
Run: Blender -b --factory-startup characters/shard2/work/shard_clips.blend -P characters/shard2/work/probe_face.py
"""
import math
from pathlib import Path
from typing import cast
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(bpy.data.filepath).parent
OUT = HERE / "face"; OUT.mkdir(exist_ok=True)
CZ, SIZE, S = 0.68, 0.30, 600
rig = bpy.data.objects["ShardRig"]
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
body = bpy.data.objects["ShardBody"]
me = cast(bpy.types.Mesh, body.data); mw = body.matrix_world
verts = [tuple(mw @ v.co) for v in me.vertices]
tree = BVHTree.FromPolygons(verts, [list(p.vertices) for p in me.polygons])
d = np.full((S, S), np.nan)
for j in range(S):
    z = CZ + SIZE / 2 - (j + 0.5) * SIZE / S
    for i in range(S):
        x = -SIZE / 2 + (i + 0.5) * SIZE / S
        hit = tree.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0]
        if hit is not None: d[j, i] = hit.y
np.save(OUT / "probe_depth.npy", d)
v = d.copy(); lo, hi = np.nanmin(v), np.nanmax(v)
print(f"[probe] depth y {lo:.3f}..{hi:.3f}")
g = np.where(np.isnan(v), 1.0, (v - lo) / (hi - lo + 1e-9))
img = bpy.data.images.new("depth", S, S)
px = np.stack([g, g, g, np.ones_like(g)], -1)[::-1].astype(np.float32)
img.pixels.foreach_set(px.ravel()); img.filepath_raw = str(OUT / "probe_depth.png"); img.file_format = "PNG"; img.save()
scene = bpy.context.scene
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: scene.render.engine = e; break
    except TypeError: pass
scene.render.resolution_x = scene.render.resolution_y = S
scene.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); w.use_nodes = True; scene.world = w
cast(bpy.types.ShaderNodeBackground, w.node_tree.nodes["Background"]).inputs[0].default_value[:] = (0.6, 0.62, 0.66, 1)
for en, rot in ((4.0, (50, 0, -30)), (2.5, (-60, 0, 20))):
    sun = bpy.data.lights.new("s", "SUN"); sun.energy = en
    o = bpy.data.objects.new("s", sun); o.rotation_euler = tuple(math.radians(a) for a in rot); scene.collection.objects.link(o)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = SIZE
cam = bpy.data.objects.new("c", cd); scene.collection.objects.link(cam); scene.camera = cam
cam.location = (0, -3, CZ); cam.rotation_euler = (math.radians(90), 0, 0)
scene.render.filepath = str(OUT / "probe_render.png"); bpy.ops.render.render(write_still=True)
print("[probe] done")

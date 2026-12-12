"""Render candidate peak poses for turn_point_up (app view from behind, and from the side)."""
import bpy, math, os, sys
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Euler, Vector

out = sys.argv[sys.argv.index("--") + 1]
rig = bpy.data.objects["OrbRig"]
rig.animation_data.action = None
FINGER = {"finger0.R": (0, -75, 0), "finger1.R": (0, -75, 0), "finger2.R": (0, -75, 0), "thumb.R": (0, -40, 0)}
STAND = {"shoulder.L": (0, -44, 0), "elbow.L": (-10, 12, 0), "hand.L": (0, 0, 80)}
BASE = {"root": (0, 0, 180), "head": (-14, 14, 0), "torso": (0, -3, 0), **FINGER, **STAND}
CANDS = {
    "A now 122": {"shoulder.R": (0, 122, 0), "elbow.R": (0, 12, 0)},
    "E L-shape": {"shoulder.R": (0, 95, 0), "elbow.R": (0, 75, 0)},
    "F L-shape 100/60": {"shoulder.R": (0, 100, 0), "elbow.R": (0, 60, 0), "hand.R": (0, 15, 0)},
    "G toward cam": {"shoulder.R": (25, 110, 0), "elbow.R": (0, 55, 0)},
}
def bone_turn(bone, deg):
    rest = bone.matrix_local.to_3x3()
    return (rest.inverted() @ Euler([math.radians(d) for d in deg], "XYZ").to_matrix() @ rest).to_quaternion()
def pose(turns):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = bone_turn(pb.bone, turns.get(pb.name, (0, 0, 0)))
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"; scene.render.resolution_x = scene.render.resolution_y = 360
sh = scene.display.shading; sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.75, 0.75, 0.78)
sh.background_type = "VIEWPORT"; sh.background_color = (0.3, 0.33, 0.4); sh.show_object_outline = True
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.35
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.endswith(("_nsrc", "_original", "_QR")): o.hide_render = True
views = {"app (behind)": Vector((0.12, -3, 0.2)), "side": Vector((3, 0, 0))}
tiles = []
for v in views.values():
    row = []
    for name, c in CANDS.items():
        pose({**BASE, **c})
        cam.location = Vector((0, 0, 0.55)) + v
        cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(os.path.dirname(out), "_t.png"); scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); a = np.array(im.pixels[:], dtype=np.float32).reshape(360, 360, 4); bpy.data.images.remove(im)
        row.append(a)
    tiles.append(np.concatenate(row, axis=1))
sheet = np.concatenate(tiles[::-1], axis=0)
img = bpy.data.images.new("s", sheet.shape[1], sheet.shape[0], alpha=True); img.pixels = sheet.ravel()
img.filepath_raw = out; img.file_format = "PNG"; img.save(); os.remove(p)
print("[pose] columns:", list(CANDS), "rows: app view from behind, side")

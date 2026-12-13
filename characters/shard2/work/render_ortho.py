# Orthographic front/left/back/right renders of a standardized GLB (faces -Y), framed tight, to compare
# against the concept views. Run: Blender -b --factory-startup -P render_ortho.py -- in.glb out_dir key [res]
import bpy, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, key = argv[:3]
res = int(argv[3]) if len(argv) > 3 else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
ctr = (lo + hi) / 2
scn = bpy.context.scene
scn.render.resolution_x = scn.render.resolution_y = res
scn.view_settings.view_transform = "Standard"
scn.render.engine = "BLENDER_EEVEE"
world = bpy.data.worlds.new("w"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.78, 0.79, 0.81, 1); bg.inputs[1].default_value = 1.0
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"
span = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
cam.data.ortho_scale = span * 1.1
for name, loc, e in (("key", (1.5, -3, 3), 2.5), ("fill", (-2, -2, 1.5), 1.0), ("back", (0, 3, 3), 1.5)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    L.data.energy = e; scn.collection.objects.link(L); L.location = loc
    L.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
d = span * 5
for name, direction in (("o_front", (0, -1, 0)), ("o_left", (1, 0, 0)), ("o_back", (0, 1, 0)), ("o_right", (-1, 0, 0))):
    cam.location = ctr + Vector(direction) * d
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.filepath = os.path.join(out_dir, f"{key}_{name}.png")
    bpy.ops.render.render(write_still=True)
print("[ortho] ok", key)

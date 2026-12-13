# Textured views of a standardized quadruped GLB (faces -Y): front 3/4, left, right, back 3/4.
# Run: Blender -b --factory-startup -P render_turn.py -- in.glb out_dir key
import bpy, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, key = argv
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
hgt = max(v.z for v in bb) - min(v.z for v in bb)
size = max(hgt, max(v.y for v in bb) - min(v.y for v in bb))
scn = bpy.context.scene
scn.render.resolution_x = scn.render.resolution_y = 512
scn.view_settings.view_transform = "Standard"
scn.render.engine = "BLENDER_EEVEE"
world = bpy.data.worlds.new("w"); scn.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.6, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.lens = 85
tgt = Vector((0, 0, hgt * 0.5))
for name, loc, e in (("key", (1.5, -3, 3), 3.0), ("fill", (-2, -2, 1.5), 1.2), ("rim", (0, 3, 3), 2.0)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    L.data.energy = e; scn.collection.objects.link(L); L.location = loc
    L.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
d = size * 4.0
for name, az in (("q_front", -35), ("left", 90), ("right", -90), ("q_back", 145)):
    # az: degrees from -Y (front) towards +X... left side of the fox is +X? Fox faces -Y, so her left is +X.
    a = math.radians(az)
    cam.location = Vector((math.sin(a) * d, -math.cos(a) * d, hgt * 0.75))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.render.filepath = os.path.join(out_dir, f"{key}_{name}.png")
    bpy.ops.render.render(write_still=True)
print("[turn] ok", key)

# Bake-off: back view (textured) and front wireframe of a standardized GLB, same camera as standardize.py.
# Run: Blender -b --factory-startup -P render_views.py -- <key>_std.glb out_dir key
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, key = argv
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
hgt = max(v[2] for v in ob.bound_box) - min(v[2] for v in ob.bound_box)
scn = bpy.context.scene
scn.render.resolution_x = scn.render.resolution_y = 512
scn.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w"); scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.6, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scn.collection.objects.link(cam); scn.camera = cam
cam.data.lens = 85
for name, loc, e in (("key", (1.5, 3, 3), 3.0), ("fill", (-2, 2, 1.5), 1.2), ("rim", (0, -3, 3), 2.0)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    L.data.energy = e; scn.collection.objects.link(L); L.location = loc
    L.rotation_euler = (Vector((0, 0, hgt / 2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

# Back, textured (EEVEE).
scn.render.engine = "BLENDER_EEVEE"
cam.location = (0, hgt * 4.2, hgt * 0.55)
cam.rotation_euler = (math.radians(90), 0, math.radians(180))
scn.render.filepath = os.path.join(out_dir, f"{key}_back.png")
bpy.ops.render.render(write_still=True)

# Front wireframe (Workbench, flat grey + wire).
scn.render.engine = "BLENDER_WORKBENCH"
sh = scn.display.shading
sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.8, 0.8, 0.82)
sh.show_object_outline = False
ob.show_wire = True; ob.show_all_edges = True
scn.display.shading.show_xray = False
# Workbench draws object wire overlays only in the viewport, so add a wireframe modifier copy.
dup = ob.copy(); dup.data = ob.data.copy(); scn.collection.objects.link(dup)
m = dup.modifiers.new("wf", "WIREFRAME"); m.thickness = 0.0015 * hgt; m.use_replace = True
mat = bpy.data.materials.new("wire"); mat.diffuse_color = (0.05, 0.05, 0.06, 1)
dup.data.materials.clear(); dup.data.materials.append(mat)
sh.color_type = "MATERIAL"
ob.active_material.diffuse_color = (0.82, 0.82, 0.84, 1)
for s in ob.material_slots:
    if s.material: s.material.diffuse_color = (0.82, 0.82, 0.84, 1)
cam.location = (0, -hgt * 4.2, hgt * 0.55)
cam.rotation_euler = (math.radians(90), 0, 0)
scn.render.filepath = os.path.join(out_dir, f"{key}_wire.png")
bpy.ops.render.render(write_still=True)
print("[views] ok", key)

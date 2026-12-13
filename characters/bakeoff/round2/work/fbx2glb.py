# Blender -b --factory-startup -P fbx2glb.py -- in.fbx out.glb ; reports quads/tris
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[0])
q = t = n = 0
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        for p in o.data.polygons:
            k = len(p.vertices); q += k == 4; t += k == 3; n += k > 4
        print("MAT", o.name, [m.name for m in o.data.materials])
print("POLYS quads", q, "tris", t, "ngons", n)
for im in bpy.data.images: print("IMG", im.name, im.size[:], im.packed_file is not None, im.filepath)
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB")

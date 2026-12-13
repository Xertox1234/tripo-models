# Proportion test: enlarge the head (smooth falloff into the neck) of a standardized GLB (faces -Y).
# Run: Blender -b --factory-startup -P head_scale_test.py -- in.glb out.glb scale
import bpy, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
src, dst, s = argv[0], argv[1], float(argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
pivot = Vector((0.0, -0.60, 0.95))
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
for v in ob.data.vertices:
    p = v.co  # transforms applied by standardize
    w = ss((-p.y - 0.48) / 0.16) * ss((p.z - 0.72) / 0.22)
    if w > 0:
        v.co = pivot + (p - pivot) * (1 + (s - 1) * w)
# re-ground
zmin = min(v.co.z for v in ob.data.vertices)
for v in ob.data.vertices: v.co.z -= zmin
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
print("[head] ok", dst)

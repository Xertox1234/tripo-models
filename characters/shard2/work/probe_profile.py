import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
ob = next(o for o in bpy.context.scene.objects if o.type == "MESH")
vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
y0 = min(v.y for v in vs); y1 = max(v.y for v in vs)
n = 30
for i in range(n):
    a = y0 + (y1 - y0) * i / n; b = y0 + (y1 - y0) * (i + 1) / n
    s = [v for v in vs if a <= v.y < b]
    if s: print(f"y {a:6.3f}..{b:6.3f} n={len(s):5d} zmin {min(v.z for v in s):.3f} zmax {max(v.z for v in s):.3f} xw {max(v.x for v in s)-min(v.x for v in s):.3f}")

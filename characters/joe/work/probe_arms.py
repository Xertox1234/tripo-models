import bpy, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "characters/joe/work/v1.glb"))
ob = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
me = ob.data; me.transform(ob.matrix_world)
vs = [v.co.copy() for v in me.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs); H = zmax - zmin
print("H", H, "x", min(v.x for v in vs), max(v.x for v in vs), "y", min(v.y for v in vs), max(v.y for v in vs))
head = [v for v in vs if v.z > zmin + 0.8 * H]
print("head y range", min(v.y for v in head), max(v.y for v in head))
for side in (1, -1):
    arm = [v for v in vs if side * v.x > 0.55]
    if arm:
        print("side", side, "n", len(arm), "mean y %.3f mean z %.3f  tip x %.3f" % (sum(v.y for v in arm)/len(arm), (sum(v.z for v in arm)/len(arm)-zmin)/H, max(side*v.x for v in arm)))
    for band in (0.35, 0.5, 0.7):
        sel=[v for v in vs if side*v.x > band and side*v.x < band+0.15]
        if sel: print("  band", band, "n", len(sel), "y %.3f..%.3f mean %.3f  zfrac %.2f" % (min(v.y for v in sel), max(v.y for v in sel), sum(v.y for v in sel)/len(sel), (sum(v.z for v in sel)/len(sel)-zmin)/H))
mat = ob.active_material
for n in mat.node_tree.nodes:
    print("node", n.bl_idname, getattr(getattr(n,'image',None),'name',''))
print("uv layers", [u.name for u in me.uv_layers])

import bpy
from mathutils import Vector
rig = bpy.data.objects["OrbRig"]; rig.data.pose_position = "REST"
print("BONES", [b.name for b in rig.data.bones])
print("ACTIONS", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
ad = rig.animation_data
print("NLA", [t.name for t in ad.nla_tracks] if ad else None, ad.action if ad else None)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
h = bpy.data.objects["OrbHeadShell"]; ev = h.evaluated_get(deps); me = ev.to_mesh()
mw = ev.matrix_world
gi = [i for i, m in enumerate(h.data.materials) if m and m.name == "OrbGlass"][0]
gl = [p for p in me.polygons if p.material_index == gi]
pts = [mw @ me.vertices[v].co for p in gl for v in p.vertices]
mn = Vector([min(c[i] for c in pts) for i in range(3)]); mx = Vector([max(c[i] for c in pts) for i in range(3)])
print("GLASS faces", len(gl), "of", len(me.polygons), "bbox", tuple(round(c,4) for c in mn), tuple(round(c,4) for c in mx))
n = mw.to_3x3()
fwd = sum(1 for p in gl if (n @ p.normal).normalized().y < -0.3); back = sum(1 for p in gl if (n @ p.normal).normalized().y > 0.3)
print("GLASS normals front", fwd, "back", back, "other", len(gl)-fwd-back)
# how many distinct y-layers at the centre
cen = [c for c in pts if abs(c.x) < 0.01 and abs(c.z - (mn.z+mx.z)/2) < 0.01]
print("GLASS centre ys", sorted(round(c.y,4) for c in cen)[:20])
ev.to_mesh_clear()
for e in ("OrbEye.L", "OrbEye.R"):
    o = bpy.data.objects[e]; ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print("EYE", e, tuple(round(min(c[i] for c in ws),4) for i in range(3)), tuple(round(max(c[i] for c in ws),4) for i in range(3)))

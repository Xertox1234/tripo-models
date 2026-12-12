import bpy
rig = bpy.data.objects["OrbRig"]; rig.data.pose_position = "REST"; bpy.context.view_layer.update()
s = bpy.data.objects["FaceScreen"]; me = s.data; mw = s.matrix_world
pts = [mw @ v.co for v in me.vertices]
print("SCR n", len(me.polygons), "bbox", [round(min(p[i] for p in pts),4) for i in range(3)], [round(max(p[i] for p in pts),4) for i in range(3)])
xs = sorted(pts, key=lambda p: p.x)
print("XMIN pts", [[round(c,3) for c in p] for p in xs[:3]], "XMAX", [[round(c,3) for c in p] for p in xs[-3:]])
import statistics
print("x quantiles", [round(q,4) for q in statistics.quantiles([p.x for p in pts], n=100)[::10]])

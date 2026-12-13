"""Shard's extra for the shared face stage (scripts/stages/face.py runs this after the visor).

A flat four-point star just in front of the visor, unlit cyan-white, weighted like the visor vertex
nearest its centre, so it stays between the eyes over every expression. Globals from face.py:
ctx, body, rig, face, X, Y, Z, bpy, np, math, log.
"""
from typing import cast

STAR_Z, STAR_R, STAR_IN = 0.731, 0.0175, 0.0045  # centre height, outer and inner radius

mesh = face.data
mid = np.abs(X) < 0.01
sy = float(np.interp(STAR_Z, Z[mid], Y[mid])) if mid.any() else float(Y.min())
pts = [(0.0, sy - 0.0015, STAR_Z)]
for k in range(8):
    ang = math.pi / 2 + k * math.pi / 4
    r = STAR_R if k % 2 == 0 else STAR_IN
    pts.append((r * math.cos(ang), sy - 0.0015, STAR_Z + r * math.sin(ang)))
smesh = bpy.data.meshes.new("ShardStar")
smesh.from_pydata(pts, [], [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)])
smesh.update()
for p in smesh.polygons:
    if p.normal.y > 0:
        p.flip()
smat = bpy.data.materials.new("ShardStar")
smat.use_nodes = True
sb = cast(bpy.types.ShaderNodeBsdfPrincipled, smat.node_tree.nodes["Principled BSDF"])
sb.inputs["Base Color"].default_value[:] = (0.55, 0.95, 1.0, 1.0)
sb.inputs["Emission Color"].default_value[:] = (0.55, 0.95, 1.0, 1.0)
sb.inputs["Emission Strength"].default_value = 2.5
smesh.materials.append(smat)
star = bpy.data.objects.new("ShardStar", smesh)
body.users_collection[0].objects.link(star)
star.parent = rig
star.matrix_parent_inverse = rig.matrix_world.inverted()
co = [v.co for v in mesh.vertices]
near = min(range(len(co)), key=lambda i: co[i][0] ** 2 + (co[i][2] - STAR_Z) ** 2)
for g in mesh.vertices[near].groups:
    sg = star.vertex_groups.new(name=face.vertex_groups[g.group].name)
    sg.add(list(range(len(pts))), g.weight, "REPLACE")
sarm = star.modifiers.new("Armature", "ARMATURE")
sarm.object = rig
log("face", f"ShardStar at z {STAR_Z}, y {sy - 0.0015:.4f}")

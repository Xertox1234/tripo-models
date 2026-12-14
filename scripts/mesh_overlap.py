"""Find overlapping and hidden faces in a mesh (the idea of rpopovici/mesh-utils, written for us).

  Blender -b --factory-startup -P scripts/mesh_overlap.py -- MODEL [--json OUT] [--render OUT.png]

- self-intersecting faces: face pairs whose triangles cross and share no vertex (BVHTree.overlap);
  typical of AI meshes where a ruff, collar or armour plate passes through the body.
- hidden faces: faces enclosed by the rest of the mesh: rays from the face (just off its surface) in
  DIRS directions over its outward hemisphere all hit the mesh within REACH. Interior shells and
  plates buried inside the body; they waste triangles and texture and can poke through when skinned.
Reported per mesh as counts and share of the surface area. Used by check_character.py.
--render draws front, side and back views with crossing faces red and hidden faces blue (Workbench).
"""
import math
import sys
from typing import cast
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIRS = 12
REACH_OF_HEIGHT = 0.6      # a hit further than this (x model height) counts as open sky
EPS_OF_HEIGHT = 1e-4


def _hemisphere(n: Vector) -> list[Vector]:
    t = n.orthogonal().normalized()
    b = n.cross(t)
    out = [n.copy()]
    for ring, elev in ((6, 55.0), (5, 20.0)):
        for k in range(ring):
            a = 2 * math.pi * k / ring + (0.3 if ring == 5 else 0)
            e = math.radians(elev)
            side = cast(Vector, t * math.cos(a) + b * math.sin(a))
            out.append(cast(Vector, n * math.sin(e) + side * math.cos(e)).normalized())
    return out


def analyse(obj: bpy.types.Object, height: float | None = None) -> dict:
    dg = bpy.context.evaluated_depsgraph_get()
    me = cast(bpy.types.Mesh, obj.evaluated_get(dg).to_mesh())
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(obj.matrix_world)
    zs0 = [v.co.z for v in bm.verts]
    h0 = height or ((max(zs0) - min(zs0)) if zs0 else 1.0) or 1.0
    # glTF splits vertices along UV seams: weld them, or every seam reads as crossing faces
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5 * h0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    zs = [v.co.z for v in bm.verts]
    h = height or (max(zs) - min(zs)) or 1.0
    reach, eps = REACH_OF_HEIGHT * h, EPS_OF_HEIGHT * h
    total_area = sum(f.calc_area() for f in bm.faces) or 1.0

    crossing: set[int] = set()
    for a, b in tree.overlap(tree):
        if a == b:
            continue
        fa, fb = bm.faces[a], bm.faces[b]
        if {v.index for v in fa.verts} & {v.index for v in fb.verts}:
            continue
        crossing.update((a, b))

    hidden: set[int] = set()
    for f in bm.faces:
        n = f.normal
        if n.length < 0.5:
            continue
        c = f.calc_center_median() + n * eps
        if all(tree.ray_cast(c, d, reach)[0] is not None for d in _hemisphere(n)):
            hidden.add(f.index)

    def area(ix: set[int]) -> float:
        return sum(bm.faces[i].calc_area() for i in ix) / total_area

    res = {
        "faces": len(bm.faces),
        "self_intersecting_faces": len(crossing),
        "self_intersecting_area_pct": round(100 * area(crossing), 2),
        "hidden_faces": len(hidden),
        "hidden_area_pct": round(100 * area(hidden), 2),
        "_crossing": crossing, "_hidden": hidden, "_bm": bm.copy(),
    }
    bm.free()
    obj.evaluated_get(dg).to_mesh_clear()
    return res


if __name__ == "__main__":
    import json
    import os
    argv = sys.argv[sys.argv.index("--") + 1:]
    model = os.path.abspath(argv[0])
    if model.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=model)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=model)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]
    zs = [(o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box]
    h = (max(zs) - min(zs)) if zs else 1.0
    report = {}
    marked: list[dict] = []
    for o in meshes:
        r = analyse(o, h)
        if "--render" in argv:
            marked.append(r)
        report[o.name] = {k: v for k, v in r.items() if not k.startswith("_")}
        print(f"[overlap] {o.name}: {r['faces']} tris, crossing {r['self_intersecting_faces']} "
              f"({r['self_intersecting_area_pct']}% area), hidden {r['hidden_faces']} ({r['hidden_area_pct']}% area)")
    if "--render" in argv and marked:
        out = argv[argv.index("--render") + 1]
        scene = bpy.context.scene
        for o in list(scene.objects):
            o.hide_render = True
        cols = {"grey": (0.6, 0.6, 0.62, 1), "red": (0.95, 0.1, 0.1, 1), "blue": (0.1, 0.35, 1.0, 1)}
        mats = {}
        for k, c in cols.items():
            m = bpy.data.materials.new(k); m.diffuse_color = c  # pyright: ignore[reportAttributeAccessIssue]
            mats[k] = m
        for r in marked:
            bm = r["_bm"]
            me = bpy.data.meshes.new("marked"); bm.to_mesh(me)
            for m in ("grey", "red", "blue"):
                me.materials.append(mats[m])
            for poly in me.polygons:
                poly.material_index = 1 if poly.index in r["_crossing"] else 2 if poly.index in r["_hidden"] else 0
            ob = bpy.data.objects.new("marked", me); scene.collection.objects.link(ob)
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_xray = True
        scene.display.shading.xray_alpha = 0.6
        w = bpy.data.worlds.new("w"); w.color = (1, 1, 1); scene.world = w
        scene.render.resolution_x, scene.render.resolution_y = 600, 600
        cam_d = bpy.data.cameras.new("c"); cam_d.type = "ORTHO"; cam_d.ortho_scale = h * 1.1
        cam = bpy.data.objects.new("c", cam_d); scene.collection.objects.link(cam); scene.camera = cam
        xs = [(o.matrix_world @ Vector(c)).x for o in meshes for c in o.bound_box]
        cx, cz = (max(xs) + min(xs)) / 2, min(zs) + h / 2
        import os as _os
        stem, ext = _os.path.splitext(out)
        for name, loc in (("front", (cx, -5 * h, cz)), ("side", (cx + 5 * h, 0, cz)), ("back", (cx, 5 * h, cz))):
            cam.location = Vector(loc)
            cam.rotation_euler = (Vector((cx, 0, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = f"{stem}_{name}{ext}"
            bpy.ops.render.render(write_still=True)
        print("[overlap] renders:", f"{stem}_front/side/back{ext}")
    if "--json" in argv:
        json.dump(report, open(argv[argv.index("--json") + 1], "w"), indent=1)

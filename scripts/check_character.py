"""Inspect a character model headless and write a JSON report plus a contact sheet.

Usage:
  blender -b -P check_character.py -- MODEL [--out DIR] [--res 512] [--no-render]
                                          [--max-tris 30000] [--max-tex 1024 | --hero] [--max-bones 60]
                                          [--max-mb 1.0] [--face screen|none] [--layout FILE]

MODEL can be .glb, .gltf, .fbx or .blend. Output goes to DIR (default: <model dir>/inspect/<model name>/):
  report.json      numbers, warnings, budget pass/fail and Learning Studio compatibility
  contact_sheet.png  5 fixed views (front, back, left, top, three-quarter) x (textured, wireframe)
"""
import bpy, bmesh, sys, os, re, json, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_overlap  # noqa: E402
from typing import cast
from mathutils import Vector

# What the tutor in Learning Studio expects (frontend/src/components/tutor/avatarMachine.ts and
# avatarScene.ts). The clip names must match exactly; the face is drawn on a material of this name.
STANDARD_CLIPS = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]
FACE_SCREEN_MATERIAL = "FaceScreen"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("model")
ap.add_argument("--out")
ap.add_argument("--res", type=int, default=512)
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--max-tris", type=int, default=30000)
ap.add_argument("--max-tex", type=int, default=None, help="largest texture side; default 1024, 2048 with --hero")
ap.add_argument("--hero", action="store_true", help="allow 2048 px textures (hero characters only)")
ap.add_argument("--max-bones", type=int, default=60)
ap.add_argument("--max-mb", type=float, default=1.0, help="GLB file size limit in MB (glTF input only)")
ap.add_argument("--face", choices=["screen", "none"], default="screen",
                help="face type from NOTES.md; 'screen' needs a FaceScreen material with UVs and a layout file")
ap.add_argument("--layout", help="the face layout JSON (default: <model dir>/<model name>.layout.json, "
                                 "then <model dir>/<name without _web/_face/...>.layout.json)")
args = ap.parse_args(argv)
if args.max_tex is None:
    args.max_tex = 2048 if args.hero else 1024

model = os.path.abspath(args.model)
name = os.path.splitext(os.path.basename(model))[0]
out = os.path.abspath(args.out or os.path.join(os.path.dirname(model), "inspect", name))
os.makedirs(out, exist_ok=True)

# ---------- load into an empty scene ----------
ext = os.path.splitext(model)[1].lower()
if ext == ".blend":
    bpy.ops.wm.open_mainfile(filepath=model)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=model)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=model)
    else:
        sys.exit(f"Unsupported file type: {ext}")

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
arms = [o for o in scene.objects if o.type == "ARMATURE"]
# Blender's glTF importer makes an Icosphere to draw skinned bones with (a bone custom shape). It is
# not in the file: leave it out of every count.
bone_shapes = {pb.custom_shape for a in arms if a.pose for pb in a.pose.bones if pb.custom_shape}
meshes = [o for o in scene.objects if o.type == "MESH" and o not in bone_shapes]

# Stray objects: when the model has a rig, a mesh that is neither parented nor skinned and has no
# material is almost always a leftover (a default cube or sphere). Report it and leave it out of framing.
def is_rigged(o):
    return o.parent is not None or any(m.type == "ARMATURE" for m in o.modifiers)
strays = [o for o in meshes if arms and not is_rigged(o) and not any(o.data.materials)]
all_meshes = meshes
meshes = [o for o in meshes if o not in strays] or all_meshes

# ---------- bounds ----------
pts = []
for o in meshes:
    ev = o.evaluated_get(deps)
    pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
if not pts:
    sys.exit("No meshes found")
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
size = mx - mn
height = size.z
diag = size.length

# ---------- per-mesh checks ----------
warnings = [f"Stray object (unparented, no material, left out of framing): {o.name}" for o in strays]
objs = []
total_tris = 0
all_world_verts = []
for o in all_meshes:
    ev = o.evaluated_get(deps)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    total_tris += tris
    bm = bmesh.new(); bm.from_mesh(me)
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    bm.free()
    mw = ev.matrix_world
    wv = [mw @ v.co for v in me.vertices]
    if o in meshes:
        all_world_verts += wv
    # bone influences
    max_inf = 0
    over4 = 0
    if o.vertex_groups:
        for v in o.data.vertices:
            n = sum(1 for g in v.groups if g.weight > 0.0001)
            max_inf = max(max_inf, n)
            over4 += n > 4
    sk = [k.name for k in o.data.shape_keys.key_blocks][1:] if o.data.shape_keys else []
    # Read rotation from matrix_basis so it works in every rotation mode (glTF imports use quaternions).
    _, rot_q, scl = o.matrix_basis.decompose()
    unapplied = (o.parent is None) and (any(abs(s - 1) > 1e-4 for s in scl) or rot_q.angle > 1e-4)
    objs.append({
        "name": o.name, "tris": tris, "faces": len(me.polygons), "quads": quads, "ngons": ngons,
        "verts": len(me.vertices), "non_manifold_edges": non_manifold, "open_boundary_edges": boundary,
        "loose_verts": loose_verts, "materials": [m.name for m in o.data.materials if m],
        "shape_keys": sk, "max_bone_influences": max_inf, "verts_over_4_influences": over4,
        "unapplied_transform": unapplied,
    })
    ev.to_mesh_clear()
    if loose_verts: warnings.append(f"{o.name}: {loose_verts} loose vertices")
    if non_manifold: warnings.append(f"{o.name}: {non_manifold} non-manifold edges")
    if over4: warnings.append(f"{o.name}: {over4} vertices have more than 4 bone influences (glTF keeps 4)")
    if unapplied: warnings.append(f"{o.name}: unapplied rotation or scale on an unparented mesh (apply transforms)")
    # crossing and hidden faces (scripts/mesh_overlap.py); limits from Meshy 7.5 raw output, which is
    # at or under 0.01% crossing and 0.24% hidden by area (Alto2, Shard2, Joe, Orb2; 2026-12-14)
    if o in meshes and tris <= 200000:
        ov = mesh_overlap.analyse(o)
        objs[-1].update({k: v for k, v in ov.items() if not k.startswith("_")})
        if ov["self_intersecting_area_pct"] > 0.5:
            warnings.append(f"{o.name}: {ov['self_intersecting_faces']} faces cross other faces "
                            f"({ov['self_intersecting_area_pct']}% of the area; see scripts/mesh_overlap.py --render)")
        if ov["hidden_area_pct"] > 1.0:
            warnings.append(f"{o.name}: {ov['hidden_faces']} faces are hidden inside the mesh "
                            f"({ov['hidden_area_pct']}% of the area; wasted triangles)")

# ---------- symmetry (mirror across X = centre, measured to the surface) ----------
# Mirrors sampled vertices across the centre plane and measures the distance to the nearest point on
# the model's surface, so it works on decimated or remeshed parts whose vertices don't line up.
sym = None
if all_world_verts:
    from mathutils.bvhtree import BVHTree
    cx = (mn.x + mx.x) / 2
    tri_verts, tri_polys = [], []
    for o in meshes:
        ev = o.evaluated_get(deps); me = ev.to_mesh(); me.calc_loop_triangles()
        base = len(tri_verts)
        tri_verts += [ev.matrix_world @ v.co for v in me.vertices]
        tri_polys += [tuple(base + i for i in t.vertices) for t in me.loop_triangles]
        ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(tri_verts, tri_polys)
    step = max(1, len(all_world_verts) // 20000)
    sample = all_world_verts[::step]
    tol = 0.005 * diag
    hits = 0
    for v in sample:
        loc, _, _, d = bvh.find_nearest(Vector((2 * cx - v.x, v.y, v.z)))
        hits += d is not None and d <= tol
    sym = round(hits / len(sample), 3)
    if sym < 0.9: warnings.append(f"Left/right symmetry score {sym} (below 0.9): check for uneven parts")

# ---------- textures ----------
tex = []
for img in bpy.data.images:
    if img.size[0] == 0: continue
    tex.append({"name": img.name, "size": [int(img.size[0]), int(img.size[1])], "packed": bool(img.packed_file)})

# ---------- rig and animation ----------
bones = sum(len(a.data.bones) for a in arms)
actions = []
for a in bpy.data.actions:
    fr = a.frame_range
    actions.append({"name": a.name, "start": int(fr[0]), "end": int(fr[1]), "frames": int(fr[1] - fr[0] + 1)})

# ---------- placement ----------
if abs(mn.z) > 0.02 * max(height, 1e-6):
    warnings.append(f"Feet are not on the ground (lowest point z = {mn.z:.3f})")
centre_off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2))
if centre_off.length > 0.05 * max(height, 1e-6):
    warnings.append(f"Model is not centred on the origin (offset {centre_off.x:.3f}, {centre_off.y:.3f})")

budgets = {
    "triangles": {"value": total_tris, "max": args.max_tris, "ok": total_tris <= args.max_tris},
    "largest_texture": {"value": max([max(t["size"]) for t in tex], default=0), "max": args.max_tex,
                         "ok": max([max(t["size"]) for t in tex], default=0) <= args.max_tex},
    "bones": {"value": bones, "max": args.max_bones, "ok": bones <= args.max_bones},
}
if ext in (".glb", ".gltf"):
    mb = os.path.getsize(model) / 1e6
    budgets["file_mb"] = {"value": round(mb, 2), "max": args.max_mb, "ok": mb <= args.max_mb}
for k, b in budgets.items():
    if not b["ok"]: warnings.append(f"Over budget: {k} = {b['value']} (max {b['max']})")

# ---------- Learning Studio compatibility ----------
action_names = {a["name"] for a in actions}
missing_clips = [c for c in STANDARD_CLIPS if c not in action_names]
material_names = sorted({m for o in objs for m in o["materials"]})
has_face_screen = FACE_SCREEN_MATERIAL in material_names
# The face texture is added at runtime, so the FaceScreen mesh's UVs are only kept if nothing pruned them.
has_face_uvs = any(len(o.data.uv_layers) > 0 for o in all_meshes
                   if any(m and m.name == FACE_SCREEN_MATERIAL for m in o.data.materials))
# Default: <stem>.layout.json beside the model, then the character's own name (orb_web.glb -> orb.layout.json).
_base = re.sub(r"_(web_plain|web|face|reduced|slim|rig|clips)$", "", name)
layout_candidates = ([os.path.abspath(args.layout)] if args.layout else
                     [os.path.join(os.path.dirname(model), n + ".layout.json") for n in dict.fromkeys([name, _base])])
layout_file = next((p for p in layout_candidates if os.path.isfile(p)), None)
if args.face == "screen":
    face_ok = has_face_screen and has_face_uvs and layout_file is not None
else:
    face_ok = True
if missing_clips:
    near = sorted(n for n in action_names if any(n.endswith(c) or n.endswith("_" + c) for c in missing_clips))
    hint = f"; clips with near-matching names: {', '.join(near)}" if near else ""
    warnings.append(f"Missing standard clips (the tutor plays these exact names): {', '.join(missing_clips)}{hint}")
if args.face == "screen":
    if not has_face_screen:
        warnings.append(f"No '{FACE_SCREEN_MATERIAL}' material: the tutor draws the screen face on it "
                        f"(materials: {', '.join(material_names) or 'none'})")
    elif not has_face_uvs:
        warnings.append(f"The '{FACE_SCREEN_MATERIAL}' mesh has no UVs: the face texture can't be placed "
                        "(was it exported without --prune-attributes false?)")
    if layout_file is None:
        warnings.append(f"No face layout file ({layout_candidates[0]}): the tutor needs uvAspect, eyeU, eyeV "
                        "and eyeRadiusV to draw the face; pass --layout")
compat = {"standard_clips_missing": missing_clips, "face": args.face,
          "face_screen_material": has_face_screen, "face_screen_uvs": has_face_uvs,
          "layout_file": layout_file, "face_ok": face_ok,
          "app_ready": not missing_clips and face_ok}

objs.sort(key=lambda d: -d["tris"])
report = {
    "model": model, "blender": bpy.app.version_string,
    "summary": {"triangles": total_tris, "stray_objects": [o.name for o in strays], "mesh_objects": len(meshes), "armatures": len(arms), "bones": bones,
                "actions": len(actions), "shape_keys": sorted({k for o in objs for k in o["shape_keys"]}),
                "materials": len(bpy.data.materials), "textures": len(tex), "symmetry_score": sym},
    "dimensions_m": {"width_x": round(size.x, 3), "depth_y": round(size.y, 3), "height_z": round(height, 3),
                     "min": [round(c, 3) for c in mn], "max": [round(c, 3) for c in mx]},
    "budgets": budgets, "all_budgets_ok": all(b["ok"] for b in budgets.values()),
    "learning_studio": compat,
    "warnings": warnings, "objects": objs, "textures": tex, "actions": actions,
}
with open(os.path.join(out, "report.json"), "w") as f:
    json.dump(report, f, indent=2)
print(f"[check] report -> {os.path.join(out, 'report.json')}")

# ---------- contact sheet ----------
if not args.no_render:
    import numpy as np  # pyright: ignore[reportMissingImports]  (Blender bundles numpy; the venv doesn't need it)
    res = args.res
    centre = (mn + mx) / 2
    radius = max(diag / 2, 1e-3)
    # In Blender after glTF import the character faces -Y.
    views = [("front", (0, -1, 0)), ("back", (0, 1, 0)), ("left", (-1, 0, 0)),
             ("top", (0, -0.001, 1)), ("three_quarter", (-0.7, -0.7, 0.35))]
    cam_data = bpy.data.cameras.new("InspectCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = radius * 2.3
    cam = bpy.data.objects.new("InspectCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam_data.clip_end = radius * 20
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.film_transparent = False
    sh = scene.display.shading
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.62, 0.64, 0.68)
    sh.light = "STUDIO"
    sh.show_object_outline = True
    sh.show_cavity = True
    scene.render.image_settings.file_format = "PNG"

    def render_pass(tag):
        files = []
        for vname, d in views:
            dvec = Vector(d).normalized()
            cam.location = centre + dvec * radius * 6
            cam.rotation_euler = (-dvec).to_track_quat("-Z", "Y").to_euler()
            p = os.path.join(out, f"_{tag}_{vname}.png")
            scene.render.filepath = p
            bpy.ops.render.render(write_still=True)
            files.append(p)
        return files

    # Textured row: EEVEE so real material colours, roughness and emission show
    for o in strays: o.hide_render = True
    world = bpy.data.worlds.new("InspectWorld"); scene.world = world
    world.use_nodes = True
    bg = cast(bpy.types.ShaderNodeBackground, world.node_tree.nodes.get("Background"))
    assert bg.inputs is not None  # the stubs mark node inputs optional; a Background node always has them
    bg_color = cast(bpy.types.NodeSocketColor, bg.inputs[0])
    bg_strength = cast(bpy.types.NodeSocketFloat, bg.inputs[1])
    bg_color.default_value[:] = (0.62, 0.64, 0.68, 1); bg_strength.default_value = 1.0
    sun_data = cast(bpy.types.SunLight, bpy.data.lights.new("InspectSun", "SUN"))
    sun_data.energy = 4.0
    sun = bpy.data.objects.new("InspectSun", sun_data)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    scene.collection.objects.link(sun)
    # Fill and rim lights so dark materials still show their shape (a key light alone left Orb's
    # dark shell almost black, which hides the shading problems the sheet is meant to show).
    for lname, energy, rot in (("InspectFill", 2.0, (70, 0, 150)), ("InspectRim", 2.5, (-60, 0, 20))):
        ld = cast(bpy.types.SunLight, bpy.data.lights.new(lname, "SUN"))
        ld.energy = energy
        lo = bpy.data.objects.new(lname, ld)
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        scene.collection.objects.link(lo)
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng; break
        except TypeError:
            continue
    scene.view_settings.view_transform = "Standard"
    try: scene.eevee.taa_render_samples = 16
    except AttributeError: pass
    textured = render_pass("tex")
    scene.render.engine = "BLENDER_WORKBENCH"
    # wireframe pass: flat grey with black wire on top
    sh.color_type = "SINGLE"; sh.single_color = (0.8, 0.8, 0.8)
    wires = []
    deps = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        ev = o.evaluated_get(deps)
        wm = bpy.data.meshes.new_from_object(ev)  # posed, in object space
        w = bpy.data.objects.new(o.name + "_wire", wm)
        w.matrix_world = ev.matrix_world.copy()  # no parent, so nothing can move it
        scene.collection.objects.link(w)
        m = cast(bpy.types.WireframeModifier, w.modifiers.new("wire", "WIREFRAME"))
        # About one pixel wide at this resolution. A fixed fraction of the model size came out thinner
        # than a pixel and rendered as scattered dots instead of edges.
        m.thickness = cam_data.ortho_scale / res; m.use_replace = True
        m.use_even_offset = False  # even offset makes long spikes on thin or degenerate faces
        w.color[:] = (0, 0, 0, 1)
        wires.append(w)
    sh.color_type = "OBJECT"
    for o in meshes: o.color[:] = (0.8, 0.8, 0.8, 1)
    wired = render_pass("wire")

    tiles = []
    for row in (textured, wired):
        imgs = []
        for p in row:
            im = bpy.data.images.load(p)
            a = np.array(im.pixels[:], dtype=np.float32).reshape(res, res, 4)
            imgs.append(a); bpy.data.images.remove(im)
        tiles.append(np.concatenate(imgs, axis=1))
    sheet = np.concatenate(tiles[::-1], axis=0)  # pixels are bottom-up: put textured row on top
    out_img = bpy.data.images.new("contact_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    out_img.pixels = sheet.ravel()
    out_img.filepath_raw = os.path.join(out, "contact_sheet.png")
    out_img.file_format = "PNG"
    out_img.save()
    for p in textured + wired: os.remove(p)
    print(f"[check] contact sheet -> {out_img.filepath_raw}  (columns: front, back, left, top, 3/4; rows: textured, wireframe)")

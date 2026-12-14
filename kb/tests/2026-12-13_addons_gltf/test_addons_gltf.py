"""Headless check: what each add-on produces, and what survives a glTF export.

Run: Blender -b -P test_addons_gltf.py -- <out_dir>
Uses the user's preferences (no --factory-startup) so installed add-ons are enabled.
"""
import bpy, sys, os, json, struct, importlib, traceback

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
R = {}


def reset():
    bpy.ops.wm.read_homefile(use_empty=True)


def glb_summary(path):
    with open(path, "rb") as f:
        f.read(12)
        ln, _t = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(ln))
    return {
        "bytes": os.path.getsize(path),
        "meshes": [m.get("name") for m in j.get("meshes", [])],
        "nodes": [n.get("name") for n in j.get("nodes", [])],
        "materials": [m.get("name") for m in j.get("materials", [])],
        "images": len(j.get("images", [])),
        "emissive": [m.get("name") for m in j.get("materials", []) if m.get("emissiveFactor") or m.get("emissiveTexture")],
        "alpha": [m.get("name") + ":" + m.get("alphaMode", "") for m in j.get("materials", []) if m.get("alphaMode")],
    }


def export(name):
    p = os.path.join(out, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_apply=True)
    return glb_summary(p)


def ctx3d():
    """A context override with a 3D view, for operators that need one (none in -b, so best effort)."""
    return {}


def step(name, fn):
    try:
        R[name] = fn()
    except Exception as e:
        R[name] = {"error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-600:]}


# --- Decal Beast Free: projection node group driven by an empty -----------------------------------
def decal():
    reset()
    bpy.ops.mesh.primitive_cube_add()
    cube = bpy.context.active_object
    mat = bpy.data.materials.new("Body")
    cube.data.materials.append(mat)
    # a decal image of our own (the free edition ships no decals)
    img_dir = os.path.join(out, "decals")
    os.makedirs(img_dir, exist_ok=True)
    im = bpy.data.images.new("badge", 64, 64, alpha=True)
    im.pixels[:] = [1.0, 0.2, 0.2, 1.0] * (64 * 64)
    im.filepath_raw = os.path.join(img_dir, "badge.png")
    im.file_format = "PNG"
    im.save()
    gs = bpy.context.scene.gallery_settings
    gs.folder_path = img_dir
    gs.selected_image = "badge.png"
    mod = importlib.import_module("bl_ext.superhivemarket_com.decal_beast_free.normal_graffiti")
    e = bpy.data.objects.new("badge.png_Graffiti", None)
    e.empty_display_type = "CUBE"
    e.rotation_mode = "QUATERNION"
    bpy.context.collection.objects.link(e)
    e.location = (0, -1.0, 0)
    e.rotation_quaternion = (0.7071, 0.7071, 0, 0)  # face -Y
    e.scale = (0.5, 0.5, 0.2)
    mod.sync_preview_for_empty(bpy.context, e, "badge.png", grid=(5, 5))
    groups = [n.node_tree.name for n in mat.node_tree.nodes if n.type == "GROUP"]
    res = {"material_groups_after_decal": groups}
    res["glb"] = export("decal_beast")
    return res


# --- Fluffy Maker: Blender Quick Fur (hair curves + geometry nodes) -------------------------------
def fluffy():
    reset()
    bpy.ops.mesh.primitive_uv_sphere_add()
    s = bpy.context.active_object
    before = {o.name for o in bpy.data.objects}
    try:
        bpy.ops.object.quick_fur(density="LOW", radius=0.01, apply_hair_guides=True, use_noise=True, use_frizz=True)
    except Exception as e:
        return {"quick_fur_error": str(e)}
    new = [(o.name, o.type) for o in bpy.data.objects if o.name not in before]
    res = {"new_objects": new}
    res["glb"] = export("fluffy_maker")
    return res


# --- Procedural Cartoon VFX: a plane with a procedural shader ---------------------------------------
def vfx():
    reset()
    r = bpy.ops.cartoon_vfx.add(kind="FIRE")
    o = bpy.context.active_object
    res = {"op": list(r), "object": o.name if o else None, "type": o.type if o else None,
           "materials": [m.name for m in o.data.materials] if o and o.type == "MESH" else []}
    if o and o.active_material:
        res["nodes"] = sorted({n.type for n in o.active_material.node_tree.nodes})
    res["glb"] = export("cartoon_vfx")
    return res


# --- ND: a bevel + weighted normals + triangulate stack, applied on export -------------------------
def nd():
    reset()
    bpy.ops.mesh.primitive_cube_add()
    c = bpy.context.active_object
    tri0 = sum(len(p.vertices) - 2 for p in c.data.polygons)
    res = {}
    for op in ("bevel", "wn", "triangulate"):
        try:
            res[op] = list(getattr(bpy.ops.nd, op)("EXEC_DEFAULT"))
        except Exception as e:
            res[op] = "error: " + str(e)[:160]
    res["modifiers"] = [(m.name, m.type) for m in c.modifiers]
    dg = bpy.context.evaluated_depsgraph_get()
    me = c.evaluated_get(dg).to_mesh()
    res["tris_before_after"] = [tri0, len(me.polygons)]
    c.evaluated_get(dg).to_mesh_clear()
    res["glb"] = export("nd")
    return res


for n, f in (("decal_beast", decal), ("fluffy_maker", fluffy), ("cartoon_vfx", vfx), ("nd", nd)):
    step(n, f)

with open(os.path.join(out, "result.json"), "w") as fh:
    json.dump(R, fh, indent=1)
print("RESULT_JSON", os.path.join(out, "result.json"))

# Bake-off: bring one raw generation to a common, app-like state and measure it.
# Run: Blender -b --factory-startup -P standardize.py -- in.glb out_dir key rot_z_deg [--flat]
#   rot_z_deg: rotation about Z so the character faces -Y (Blender), like the pipeline wants.
#   --flat: replace the generated base colour / roughness / metal maps with flat values and keep
#           only the emissive map (the amber glow), at 512 px. This is the "clean materials" variant.
# Writes <out_dir>/<key>_std.glb, <key>_front.png (512 px, app-like light), <key>_stats.json.
import bpy, bmesh, sys, json, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, key, rot = argv[0], argv[1], argv[2], float(argv[3])
flat = "--flat" in argv
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
stats = {"key": key, "source": os.path.basename(src), "source_mb": round(os.path.getsize(src) / 1e6, 2)}

# Unparent, apply transforms, join into one mesh.
for o in meshes:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
for o in list(bpy.context.scene.objects):
    if o != ob:
        bpy.data.objects.remove(o)
from mathutils import Matrix
ob.matrix_world = Matrix.Rotation(math.radians(rot), 4, "Z") @ ob.matrix_world
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Ground and centre.
me = ob.data
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs)))
for v in me.vertices:
    v.co += off
stats["height_m"] = round(max(zs) - min(zs), 3)

# Mesh health before and after a tiny weld.
def open_edges(m):
    bm = bmesh.new(); bm.from_mesh(m)
    n = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free(); return n
stats["open_edges_raw"] = open_edges(me)
stats["verts_raw"] = len(me.vertices)
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bm.to_mesh(me); bm.free()
stats["open_edges_welded"] = open_edges(me)
stats["triangles"] = sum(len(p.vertices) - 2 for p in me.polygons)

# Left/right symmetry of the shape (mirror X), as a facing sanity check.
from mathutils.kdtree import KDTree
kd = KDTree(len(me.vertices))
for i, v in enumerate(me.vertices):
    kd.insert(v.co, i)
kd.balance()
h = stats["height_m"] or 1
d = [kd.find(Vector((-v.co.x, v.co.y, v.co.z)))[2] for v in list(me.vertices)[::7]]
stats["mirror_x_err_pct"] = round(100 * sum(d) / len(d) / h, 2)
# Front-back: the face (-Y side) should be the busier one; record depth split for review.

# Texture colour stats on the base colour map (iridescence / lightness vs the charcoal brief).
mat = ob.active_material
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
def tex_from(socket):
    if not socket.is_linked:
        return None
    n = socket.links[0].from_node
    while n.type != "TEX_IMAGE":
        ins = [i for i in n.inputs if i.is_linked]
        if not ins:
            return None
        n = ins[0].links[0].from_node
    return n
base = tex_from(bsdf.inputs["Base Color"])
glow = None
if flat and base and base.image:
    # Glow mask from the generated colours: keep amber texels, black elsewhere (1024 px).
    import numpy as np
    src_img = base.image
    w, h = src_img.size
    a = np.empty(w * h * 4, dtype=np.float32); src_img.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    mx = a[:, :3].max(1); mn = a[:, :3].min(1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    amber = (r > g) & (g > b) & (sat > 0.45) & (mx > 0.35) & ((g - b) > 0.15 * mx)
    out = np.zeros_like(a); out[:, 3] = 1
    out[amber, :3] = a[amber, :3]
    glow = bpy.data.images.new("Glow", w, h)
    glow.pixels.foreach_set(out.ravel())
    stats["glow_texel_pct"] = round(100 * float(amber.mean()), 2)
if base and base.image:
    img = base.image.copy()
    img.scale(256, 256)
    px = list(img.pixels)
    import colorsys
    lum, sat, n = 0.0, 0.0, 0
    hues = []
    for i in range(0, len(px), 4):
        r, g, b, a = px[i:i + 4]
        if a < 0.5:
            continue
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        lum += ll; sat += ss; n += 1
        if ss > 0.25 and ll > 0.15:
            hues.append(hh)
    stats["base_mean_lightness"] = round(lum / max(n, 1), 3)
    stats["base_mean_saturation"] = round(sat / max(n, 1), 3)
    # Share of saturated texels that are NOT amber/orange (hue 0.03-0.15): blue/green/purple wash.
    off_amber = [x for x in hues if not (0.03 <= x <= 0.15)]
    stats["iridescent_share_pct"] = round(100 * len(off_amber) / max(n, 1), 2)
    stats["amber_share_pct"] = round(100 * (len(hues) - len(off_amber)) / max(n, 1), 2)

if flat:
    # Clean materials: flat charcoal glass look, keep only the emissive glow map.
    for sock in ("Base Color", "Roughness", "Metallic", "Normal"):
        s = bsdf.inputs[sock]
        for l in list(s.links):
            nt.links.remove(l)
    bsdf.inputs["Base Color"].default_value = (0.035, 0.038, 0.045, 1)  # charcoal, linear
    bsdf.inputs["Roughness"].default_value = 0.32
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.4
    for n in list(nt.nodes):
        if n.type == "TEX_IMAGE":
            linked_to_emission = any(l.to_socket.name.startswith("Emission") for o in n.outputs for l in o.links)
            if not linked_to_emission:
                nt.nodes.remove(n)
    for n in list(nt.nodes):
        if n.type == "TEX_IMAGE":
            nt.nodes.remove(n)
    if glow is not None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = glow
        uvn = None
        nt.links.new(t.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0
    for im in list(bpy.data.images):
        if im is not glow and im.users == 0:
            bpy.data.images.remove(im)

# Cap every image at 1024 px (512 for the flat variant) and pack.
cap = 512 if flat else 1024
for img in bpy.data.images:
    if img.size[0] > cap:
        img.scale(cap, cap)
    img.pack()

glb = os.path.join(out_dir, f"{key}_std.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=False,
                          export_image_format="AUTO")
stats["std_glb_mb"] = round(os.path.getsize(glb) / 1e6, 2)

# Front render at app-like size: camera on -Y looking +Y, soft key + fill, neutral grey world.
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE"
scn.render.resolution_x = scn.render.resolution_y = 512
scn.render.film_transparent = False
world = bpy.data.worlds.new("w"); scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.6, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scn.collection.objects.link(cam); scn.camera = cam
hgt = stats["height_m"]
cam.data.lens = 85
cam.location = (0, -hgt * 4.2, hgt * 0.55)
cam.rotation_euler = (math.radians(90), 0, 0)
for name, loc, e in (("key", (-1.5, -3, 3), 3.0), ("fill", (2, -2, 1.5), 1.2), ("rim", (0, 3, 3), 2.0)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    L.data.energy = e
    scn.collection.objects.link(L)
    L.location = loc
    d = Vector((0, 0, hgt / 2)) - Vector(loc)
    L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
scn.view_settings.view_transform = "Standard"
scn.render.filepath = os.path.join(out_dir, f"{key}_front.png")
bpy.ops.render.render(write_still=True)

json.dump(stats, open(os.path.join(out_dir, f"{key}_stats.json"), "w"), indent=1)
print("[std]", json.dumps(stats))

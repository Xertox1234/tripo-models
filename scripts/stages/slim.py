"""Stage 6, slim-mesh: tidy a Meshy GLB into work/<file>_slim.blend (+ .glb).

  Blender -b --factory-startup -P scripts/stages/slim.py -- --character NAME [--out DIR]

Config [slim]: source (GLB, relative to the character folder), height (metres; 0 keeps Meshy's size),
mirror ("-X" keeps the character's right half and copies it over, "+X" the other, "" none),
sharp_deg, texture (px), face_check (fraction of height above which the head must face -Y),
weld_relative (scale the 0.1 mm weld with the height change), and [slim.glow]: which painted pixels
become the emission map: one rule (value_min, sat_min, sat_max, blue_over_red_max, red_over_mingb_max,
red_ge_green) or `any = [rule, rule]` (OR), plus strength. Writes inspect/glow_mask.png.
No reduction here: decimation happens at export (stage 10), where the size budget is known.
"""
import math
import sys
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402  # pyright: ignore[reportMissingImports]
from mathutils import Matrix  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

from common import Ctx, log, tris  # noqa: E402

ctx = Ctx()
cfg = ctx.section("slim")
SRC = ctx.path(cfg.get("source", "work/v1.glb"))
HEIGHT = float(cfg.get("height", 0.0))
MIRROR = str(cfg.get("mirror", "-X"))
SHARP_DEG = float(cfg.get("sharp_deg", 20.0))
TEX = int(cfg.get("texture", 1024))
FACE_CHECK = float(cfg.get("face_check", 0.75))
glow_cfg = cast(dict[str, object], cfg.get("glow", {}))
WELD_RELATIVE = bool(cfg.get("weld_relative", False))  # weld distance scaled with the height change

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SRC))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert len(meshes) == 1, [o.name for o in meshes]
body = meshes[0]
mw = body.matrix_world.copy()
body.parent = None
for o in list(bpy.context.scene.objects):
    if o is not body:
        bpy.data.objects.remove(o, do_unlink=True)
mesh = cast(bpy.types.Mesh, body.data)
mesh.transform(mw)
body.matrix_world = Matrix.Identity(4)

xs = [v.co.x for v in mesh.vertices]; ys = [v.co.y for v in mesh.vertices]; zs = [v.co.z for v in mesh.vertices]
mesh.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
mesh.update()
H0 = max(v.co.z for v in mesh.vertices)
if HEIGHT > 0:
    mesh.transform(Matrix.Scale(HEIGHT / H0, 4))
    mesh.update()
H = max(v.co.z for v in mesh.vertices)
log("slim", f"height {H0:.3f} m -> {H:.3f} m")
head = [v.co.y for v in mesh.vertices if v.co.z > FACE_CHECK * H]
assert -min(head) > max(head), "the face is not toward -Y"

kd = KDTree(len(mesh.vertices))
for i, v in enumerate(mesh.vertices):
    kd.insert(v.co, i)  # pyright: ignore[reportArgumentType]
kd.balance()
err = sum(cast(float, kd.find((-v.co.x, v.co.y, v.co.z))[2]) for v in mesh.vertices) / len(mesh.vertices)
log("slim", f"mirror error before: {err / H * 100:.2f}% of height")

bm = bmesh.new()
bm.from_mesh(mesh)
before_v = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4 * (H / H0 if WELD_RELATIVE else 1.0))
welded_v = len(bm.verts)
if MIRROR:
    bmesh.ops.symmetrize(bm, input=list(bm.verts) + list(bm.edges) + list(bm.faces), direction=MIRROR, dist=1e-4)  # pyright: ignore[reportArgumentType]
    for v in bm.verts:
        if abs(v.co.x) < 1e-5:
            v.co.x = 0.0
sharp = 0
for e in bm.edges:
    if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(SHARP_DEG):
        e.smooth = False; sharp += 1
    else:
        e.smooth = True
for f in bm.faces:
    f.smooth = True
open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
multi = sum(1 for e in bm.edges if len(e.link_faces) > 2)
bm.to_mesh(mesh); bm.free()
if "custom_normal" in mesh.attributes:
    mesh.attributes.remove(mesh.attributes["custom_normal"])
mesh.update()
ys = [v.co.y for v in mesh.vertices]  # the mirror can drop a limb that swung back: centre depth again
mesh.transform(Matrix.Translation((0, -(min(ys) + max(ys)) / 2, 0)))
mesh.update()
log("slim", f"verts {before_v} -> welded {welded_v} -> {len(mesh.vertices)}, tris {tris(mesh)}, "
    f"sharp {sharp}, open edges {open_edges}, >2 faces {multi}")

P = ctx.prefix
body.name = mesh.name = f"{P}Body"
mat = body.active_material
assert mat is not None and mat.node_tree is not None
mat.name = f"{P}Body"
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
texn = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage")
img = texn.image
assert img is not None
img.scale(TEX, TEX)
img.name = f"{P}Base"
img.pack()

if glow_cfg:
    px = np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)
    rgb = px[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    v = rgb.max(axis=2); mn = rgb.min(axis=2)
    s = np.where(v > 1e-6, (v - mn) / np.maximum(v, 1e-6), 0)
    def rule_mask(rule: dict[str, object]) -> np.ndarray:
        m = np.ones_like(v, dtype=bool)
        if "value_min" in rule: m &= v > float(rule["value_min"])  # type: ignore[arg-type]
        if "sat_min" in rule: m &= s > float(rule["sat_min"])  # type: ignore[arg-type]
        if "sat_max" in rule: m &= s < float(rule["sat_max"])  # type: ignore[arg-type]
        if "blue_over_red_max" in rule: m &= b < float(rule["blue_over_red_max"]) * r  # type: ignore[arg-type]
        if "red_over_mingb_max" in rule: m &= r < float(rule["red_over_mingb_max"]) * np.minimum(g, b)  # type: ignore[arg-type]
        if rule.get("red_ge_green"): m &= r >= g
        return m

    rules = cast(list[dict[str, object]], glow_cfg.get("any", [glow_cfg]))  # [slim.glow] or any = [{..}, {..}] (OR)
    m = np.zeros_like(v, dtype=bool)
    for rule in rules:
        m |= rule_mask(rule)
    glow = m.astype(np.float32)
    mask = np.zeros_like(px); mask[..., 0] = mask[..., 1] = mask[..., 2] = glow; mask[..., 3] = 1
    mimg = bpy.data.images.new("glow_mask", TEX, TEX, alpha=False)
    mimg.pixels[:] = mask.ravel()
    (ctx.dir / "inspect").mkdir(exist_ok=True)
    mimg.filepath_raw = str((ctx.work if ctx.args.out else ctx.dir / "inspect") / "glow_mask.png")  # look at it
    mimg.file_format = "PNG"; mimg.save()
    bpy.data.images.remove(mimg)
    k = np.zeros_like(glow)  # 3x3 box blur: soft edges on seams
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            k += np.roll(np.roll(glow, dy, 0), dx, 1)
    glow = np.clip(k / 9.0 * 1.4, 0, 1)
    em = np.zeros_like(px); em[..., :3] = rgb * glow[..., None]; em[..., 3] = 1.0
    if glow_cfg.get("tint"):  # opt-in: painted glow is pale; tint it toward the brief's colour (glowtint.py)
        from glowtint import tint as tint_glow
        em[..., :3] = tint_glow(em[..., :3], str(glow_cfg["tint"]), float(cast(float, glow_cfg.get("tint_mix", 0.85))),
                                   float(cast(float, glow_cfg.get("tint_push", 1.0))))
        log("slim", f"glow tinted toward {glow_cfg['tint']}")
    emi = bpy.data.images.new(f"{P}Emissive", TEX, TEX, alpha=False)
    emi.pixels[:] = em.ravel()
    emi.pack()
    log("slim", f"glow share {float((glow > 0.5).mean()) * 100:.2f}% of the texture")
    en = nt.nodes.new("ShaderNodeTexImage"); en.image = emi
    en.location = (texn.location.x, texn.location.y - 320)
    nt.links.new(en.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = float(cast(float, glow_cfg.get("strength", 1.8)))

out = ctx.out("slim.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=str(ctx.out("slim.glb")), export_format="GLB")
log("slim", "saved", out)

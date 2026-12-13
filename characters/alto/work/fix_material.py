"""Stage 6 for Alto, step 2: bring the AltoBody material to the brief, baked into its textures.

Run from the repo root, after make_slim.py:
  Blender -b --factory-startup -P characters/alto/work/fix_material.py
Edits work/alto_slim.blend in place (re-run make_slim.py first to start again). Adapted from
characters/shard/work/fix_material.py; read that file's header for why the glow is a soft matte
smoothed in 3D with a baked halo. Everything is baked into images so it survives the glTF export:
- all four maps scaled to 1,024 px (the budget);
- base colour: darkened to smoky charcoal (#2B2F36 to #3A404A), mostly desaturated and with its
  contrast compressed, so the pale iridescent wash on the arms, head and back becomes faint;
  near-black under the glow, so the room does not shade the light;
- roughness raised to semi-gloss (0.35 to 0.6), metallic halved;
- a new emissive map wired to Emission, strength GLOW_STRENGTH.

What differs from Shard:
- the glow is amber (#FFB347), measured as warmth (red over blue). The wash is cool (blue over red,
  probe_slim.py), so it cannot be taken for glow;
- the eyes painted on the face plate are taken out of the glow and painted plate-dark: the tutor
  draws the eyes on a FaceScreen visor (stage 9), and painted ones would show beside them;
- the tail has no glow (the brief has none);
- large filled areas (chest core, wrist and ankle bands, paw pads) are far bigger than anything on
  Shard, so their core is turned down (FILL_GAIN) to keep them amber, not white, under tone mapping.
"""
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

ROOT = Path(__file__).resolve().parents[3]
BLEND = ROOT / "characters/alto/work/alto_slim.blend"
SIZE = 1024
TARGET_V = 0.215  # mean value of the body in sRGB, about #33373F
AMBER = np.array([1.0, 0.70, 0.28], dtype=np.float32)  # #FFB347, Alto's glow
GLOW_STRENGTH = 1.8  # emission strength (KHR_materials_emissive_strength): the hot core
HALO_MM = 6.0        # how far the light spills over the surface
HALO_GAIN = 1.0
FILL_GAIN = 0.75     # core level inside large filled areas (chest core, bands, pads)
CONTRAST = 0.55      # exponent on the body's brightness about its mean: under 1 flattens the wash
EAR_Z0 = 0.885       # the ears' insides are the large glow areas above this height (model is 0.994 m)
EAR_FILL = 0.30      # a large filled area, by the wide blur of the glow
EAR_EDGE = 0.70      # where the ear's light starts, by a 12 mm blur of the fill (0.5 is its edge)

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
mat = bpy.data.materials["AltoBody"]
tree = mat.node_tree
assert tree is not None
bsdf = cast(bpy.types.ShaderNodeBsdfPrincipled, tree.nodes["Principled BSDF"])
ins = cast(bpy.types.NodeInputs, bsdf.inputs)


def image_on(socket_name: str) -> bpy.types.Image:
    links = cast(bpy.types.NodeSocket, ins[socket_name]).links
    assert links is not None
    node = links[0].from_node
    if node.bl_idname == "ShaderNodeSeparateColor":  # a glTF ORM map: roughness in G, metallic in B
        sep_ins = node.inputs
        assert sep_ins is not None
        sep_links = cast(bpy.types.NodeSocket, sep_ins[0]).links
        assert sep_links is not None
        node = sep_links[0].from_node
    image = cast(bpy.types.ShaderNodeTexImage, node).image
    assert image is not None
    return image


def pixels(img: bpy.types.Image) -> np.ndarray:
    if img.size[0] != SIZE:
        img.scale(SIZE, SIZE)
    a = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(-1, 4)


def store(img: bpy.types.Image, a: np.ndarray) -> None:
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.update()
    img.pack()


def sstep(lo: float, hi: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


base_img = image_on("Base Color")
rough_img = image_on("Roughness")
metal_img = image_on("Metallic")
n_links = cast(bpy.types.NodeSocket, ins["Normal"]).links
assert n_links is not None
normal_node = n_links[0].from_node
normal_ins = normal_node.inputs
assert normal_ins is not None
c_links = cast(bpy.types.NodeSocket, normal_ins["Color"]).links
assert c_links is not None
normal_img = cast(bpy.types.ShaderNodeTexImage, c_links[0].from_node).image
assert normal_img is not None

# 1. Amber-ness on the full-size map, area-averaged to the budget size.
W0 = base_img.size[0]
k_ = W0 // SIZE
full = np.empty(W0 * W0 * 4, dtype=np.float32)
base_img.pixels.foreach_get(full)
full = full.reshape(W0, W0, 4)[..., :3]
r_, g_, b_ = full[..., 0], full[..., 1], full[..., 2]
mx_ = full.max(axis=2)
sat_ = (mx_ - full.min(axis=2)) / np.maximum(mx_, 1e-6)
# Warmth (red over blue) marks the painted amber: probe_slim.py found it at r-b 0.39 to 0.62,
# saturation above 0.55 and brightness above 0.7, while the body sits near r-b -0.04 and the pale
# wash at -0.09.
warm_ = r_ - b_
amberness = sstep(0.18, 0.36, warm_) * sstep(0.40, 0.58, mx_) * sstep(0.30, 0.46, sat_)
matte = amberness.reshape(SIZE, k_, SIZE, k_).mean(axis=(1, 3)).reshape(-1)
# A looser measure, used only for thin features (step 3): the seams are painted paler than the ears.
loose = sstep(0.10, 0.28, warm_) * sstep(0.35, 0.55, mx_)
matte_loose = loose.reshape(SIZE, k_, SIZE, k_).mean(axis=(1, 3)).reshape(-1)
del loose
rgb = full.reshape(SIZE, k_, SIZE, k_, 3).mean(axis=(1, 3)).reshape(-1, 3)
del full, r_, g_, b_, mx_, sat_, warm_, amberness

base = pixels(base_img)  # scales the image itself to SIZE

# 2. Rest position and normal of every covered texel.
obj = bpy.data.objects["AltoBody"]
mesh = cast(bpy.types.Mesh, obj.data)
mesh.calc_loop_triangles()
nt = len(mesh.loop_triangles)
tv = np.empty(nt * 3, dtype=np.int32)
mesh.loop_triangles.foreach_get("vertices", tv)
tv = tv.reshape(-1, 3)
tl = np.empty(nt * 3, dtype=np.int32)
mesh.loop_triangles.foreach_get("loops", tl)
tl = tl.reshape(-1, 3)
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
no = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("normal", no)
no = no.reshape(-1, 3)
uv_layer = mesh.uv_layers.active
assert uv_layer is not None
uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
uv_layer.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
P = np.zeros((SIZE * SIZE, 3), dtype=np.float32)
N = np.zeros((SIZE * SIZE, 3), dtype=np.float32)
V = np.zeros(SIZE * SIZE, dtype=bool)
for t in range(nt):
    p = uv[tl[t]] * SIZE
    lo = np.maximum(np.floor(p.min(axis=0)).astype(int) - 1, 0)
    hi = np.minimum(np.ceil(p.max(axis=0)).astype(int) + 1, SIZE)
    if hi[0] <= lo[0] or hi[1] <= lo[1]:
        continue
    xs, ys = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
    px, py = xs.ravel() + 0.5, ys.ravel() + 0.5
    a, b2, c = p
    den = (b2[1] - c[1]) * (a[0] - c[0]) + (c[0] - b2[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        continue
    l1 = ((b2[1] - c[1]) * (px - c[0]) + (c[0] - b2[0]) * (py - c[1])) / den
    l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
    l3 = 1 - l1 - l2
    inside = (l1 > -0.02) & (l2 > -0.02) & (l3 > -0.02)
    idx = ys.ravel()[inside] * SIZE + xs.ravel()[inside]
    w = np.stack([l1[inside], l2[inside], l3[inside]], axis=1).astype(np.float32)
    P[idx] = w @ co[tv[t]]
    N[idx] = w @ no[tv[t]]
    V[idx] = True
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
print(f"[mat] covered texels {V.mean() * 100:.1f}%, painted amber on {int(((matte > 0.5) & V).sum())}")


def blur3(a: np.ndarray, sigma: float) -> np.ndarray:
    rad = max(1, int(round(3 * sigma)))
    x = np.arange(-rad, rad + 1)
    w_ = np.exp(-0.5 * (x / sigma) ** 2)
    w_ /= w_.sum()
    for ax in range(3):
        pad: list[tuple[int, int]] = [(0, 0)] * 3
        pad[ax] = (rad, rad)
        ap = np.pad(a, pad)
        acc = np.zeros_like(a)
        for i, wi in enumerate(w_):
            sl: list[slice] = [slice(None)] * 3
            sl[ax] = slice(i, i + a.shape[ax])
            acc += wi * ap[tuple(sl)]
        a = acc
    return a


def surface_blur(values: np.ndarray, sigma_m: float, voxel: float, push: float) -> np.ndarray:
    """Mean of `values` over the nearby surface, in 3D, so it crosses UV seams. `push` moves each
    texel along its normal first, so the two sides of a thin part (an ear) do not mix."""
    q = P[V] + N[V] * push
    f = (q - (q.min(axis=0) - voxel * 2)) / voxel
    dims = tuple((np.ceil(f.max(axis=0)).astype(int) + 3).tolist())
    i0 = np.floor(f).astype(int)
    fr = (f - i0).astype(np.float32)
    total = np.zeros(dims, dtype=np.float32)
    weight = np.zeros(dims, dtype=np.float32)
    val = values[V].astype(np.float32)
    corners = []
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wgt = ((fr[:, 0] if dx else 1 - fr[:, 0]) * (fr[:, 1] if dy else 1 - fr[:, 1])
                       * (fr[:, 2] if dz else 1 - fr[:, 2]))
                ix = (i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz)
                np.add.at(total, ix, wgt * val)
                np.add.at(weight, ix, wgt)
                corners.append((ix, wgt))
    total = blur3(total, sigma_m / voxel)
    weight = blur3(weight, sigma_m / voxel)
    num = np.zeros(len(val), dtype=np.float32)
    den_ = np.zeros(len(val), dtype=np.float32)
    for ix, wgt in corners:
        num += wgt * total[ix]
        den_ += wgt * weight[ix]
    res = np.zeros(SIZE * SIZE, dtype=np.float32)
    res[V] = num / np.maximum(den_, 1e-6)
    return res


def pad_gutter(a: np.ndarray, rounds: int = 6) -> tuple[np.ndarray, np.ndarray]:
    """Spread covered texels into the gutter between charts, so filtering does not pull in the
    wrong colour at a chart's edge. Returns the padded values and which texels now hold one."""
    a = a.reshape(SIZE, SIZE, -1).copy()
    ok = V.reshape(SIZE, SIZE).copy()
    for _ in range(rounds):
        acc = np.zeros_like(a)
        cnt = np.zeros((SIZE, SIZE, 1), dtype=np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(a * ok[..., None], (dy, dx), (0, 1))
            cnt += np.roll(ok, (dy, dx), (0, 1))[..., None]
        new = (~ok) & (cnt[..., 0] > 0)
        a[new] = (acc / np.maximum(cnt, 1))[new]
        ok |= new
    return a.reshape(SIZE * SIZE, -1), ok.reshape(-1)


# 3. The light: a smoothed core and a halo around it.
# First the painted eyes: the large amber fills on the front of the head, inside the plate's rim.
# The rim itself is a thin line, so a wide blur of it stays low and it is kept.
height = float(co[:, 2].max())
face_box = ((P[:, 2] > 0.70 * height) & (P[:, 2] < 0.88 * height) & (P[:, 1] < -0.10)
            & (np.abs(P[:, 0]) < 0.10) & V)
eye_fill = sstep(0.22, 0.40, surface_blur(matte, 0.006, 0.003, 0.008)) * face_box
eyes = sstep(0.05, 0.20, surface_blur(eye_fill, 0.008, 0.004, 0.008)) * face_box  # with their halo
print(f"[mat] eye texels {int((eyes > 0.5).sum())}, |x| {np.percentile(np.abs(P[eyes > 0.5, 0]), [0, 50, 100]).round(3)}"
      f" z/h {(np.percentile(P[eyes > 0.5, 2], [0, 50, 100]) / height).round(3)}")
matte = matte * (1 - eyes)
matte_loose = matte_loose * (1 - eyes)
# Thin features take the looser measure, so the seams come through whole; large areas of it are
# left out unless the strict one has them.
large = sstep(0.25, 0.45, surface_blur(matte_loose, 0.010, 0.004, 0.008))
matte = np.maximum(matte, matte_loose * (1 - large))
soft = surface_blur(matte, 0.0022, 0.0022, 0.008)
core = sstep(0.22, 0.65, soft)  # tighter than Shard's 0.10 to 0.55: amber lines read thicker
# Large filled areas: a wide blur of the core is about 0.5 at a fill's edge and 1 deep inside;
# thin lines stay far below EAR_FILL.
fill = sstep(EAR_FILL, EAR_FILL + 0.2, surface_blur(core, 0.010, 0.004, 0.008))
# The ears (the brief, from Shard's rework: a hot core, but do not fill the whole ear): keep the
# light to the middle and let it fade out before the rim.
in_fill = fill * (P[:, 2] > EAR_Z0)
depth = sstep(EAR_EDGE, 0.97, surface_blur(core, 0.012, 0.004, 0.008))
print(f"[mat] ear fill texels {int((in_fill > 0.5).sum())}, other large fills "
      f"{int(((fill > 0.5) & (P[:, 2] <= EAR_Z0)).sum())}")
core = core * (1 - in_fill) + core * depth * in_fill
core = core * (1 - (1 - FILL_GAIN) * fill * (P[:, 2] <= EAR_Z0))
halo = np.clip(surface_blur(core, HALO_MM / 1000, max(0.004, HALO_MM / 2500), 0.02) * HALO_GAIN, 0, 1)
light = np.clip(core + 0.55 * halo * (1 - core), 0, 1)
print(f"[mat] glow core on {int((core > 0.5).sum())} texels ({(core > 0.5).mean() * 100:.2f}%), "
      f"halo mean {halo[V].mean():.3f}")

# Base colour: charcoal with a faint sheen; near-black amber under the light; plate-dark eyes.
grey = rgb.mean(axis=1, keepdims=True)
body = (grey + (rgb - grey) * 0.25) * np.array([0.93, 0.97, 1.06], dtype=np.float32)
plain = V & (matte < 0.05) & (eyes < 0.05)
mean_v = max(float(body[plain].mean()), 1e-6)
body = mean_v * (np.maximum(body, 1e-4) / mean_v) ** CONTRAST
body *= TARGET_V / max(float(body[plain].mean()), 1e-6)
body = np.minimum(body, 0.42)  # the pale paint the glow was cut from
body = body * (1 - eyes[:, None]) + np.array([0.05, 0.055, 0.065], dtype=np.float32) * eyes[:, None]
under = np.clip(core + 0.4 * halo, 0, 1)[:, None]
base_rgb, padded = pad_gutter(body * (1 - under) + AMBER * 0.10 * under)
base[:, :3] = body
base[padded, :3] = base_rgb[padded]
store(base_img, base)
print(f"[mat] body mean {body[plain].mean(0).round(3)}")

rough = pixels(rough_img)
if rough_img == metal_img:  # one ORM map (v3 is a GLB): G is roughness, B is metallic
    rough[:, 1] = 0.35 + rough[:, 1] * 0.5
    rough[:, 2] *= 0.5
    store(rough_img, rough)
    rough_mean, metal_mean = float(rough[:, 1].mean()), float(rough[:, 2].mean())
else:
    rough[:, :3] = 0.35 + rough[:, :3] * 0.5
    store(rough_img, rough)
    metal = pixels(metal_img)
    metal[:, :3] *= 0.5
    store(metal_img, metal)
    rough_mean, metal_mean = float(rough[:, 0].mean()), float(metal[:, 0].mean())
# The eye domes are also baked into the normal map: flatten it there (wider than the paint).
normal = pixels(normal_img)
eye_flat = np.clip(surface_blur(eyes, 0.006, 0.004, 0.008) * 2.5, 0, 1)[:, None]
normal[:, :3] = normal[:, :3] * (1 - eye_flat) + np.array([0.5, 0.5, 1.0], dtype=np.float32) * eye_flat
store(normal_img, normal)
print(f"[mat] roughness mean {rough_mean:.3f}, metallic mean {metal_mean:.3f}")

emit_img = bpy.data.images.get("AltoEmissive") or bpy.data.images.new("AltoEmissive", SIZE, SIZE)
emit = np.zeros((SIZE * SIZE, 4), dtype=np.float32)
emit[:, 3] = 1
emit[:, :3] = pad_gutter(AMBER * light[:, None])[0]
store(emit_img, emit)
emit_node = cast(bpy.types.ShaderNodeTexImage, tree.nodes.get("Emissive") or tree.nodes.new("ShaderNodeTexImage"))
emit_node.name = "Emissive"
emit_node.image = emit_img
emit_node.location = (-600, -600)
outs = emit_node.outputs
assert outs is not None
tree.links.new(cast(bpy.types.NodeSocket, outs["Color"]), cast(bpy.types.NodeSocket, ins["Emission Color"]))
cast(bpy.types.NodeSocketFloat, ins["Emission Strength"]).default_value = GLOW_STRENGTH

for img in bpy.data.images:
    print("[mat] image", img.name, (img.size[0], img.size[1]), "packed" if img.packed_file else "NOT packed")
bpy.ops.wm.save_mainfile()
print("[mat] saved", BLEND)

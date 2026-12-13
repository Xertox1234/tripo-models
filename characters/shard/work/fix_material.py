"""Stage 6 for Shard, step 2: bring the ShardBody material to the brief, baked into its textures.

Run from the repo root, after make_slim.py:
  Blender -b --factory-startup -P characters/shard/work/fix_material.py
Edits work/shard_slim.blend in place (re-run make_slim.py first to start again). Everything is baked
into images so it survives the glTF export:
- all four maps scaled to 1,024 px (the budget);
- base colour: darkened to smoky charcoal (#2B2F36 to #3A404A) and mostly desaturated, so the
  rainbow sheen becomes faint; near-black under the glow, so the room does not shade the light;
- roughness raised to semi-gloss (0.35 to 0.6), metallic halved;
- a new emissive map wired to Emission, strength GLOW_STRENGTH (above 1: a hot, near-white core
  under the app's ACES tone mapping, cyan where it fades).

The glow (brief: cyan #4FE3F0 along the facet seams, ear insides, tail tip and paw pads) is a soft
matte, not a threshold. Two earlier versions cut the painted cyan out with a hard threshold: the
first kept its pale colour over a bright base (white ears and lines in three.js), the second
flat-filled the cut-out with cyan (it read as chipped, pixelated paint, with no glow). Now:
1. cyan-ness is measured as a continuous value on the full-size (4,096 px) map and area-averaged
   down, so edges and one-pixel lines stay anti-aliased;
2. it is smoothed over the surface in 3D (a voxel grid over each texel's rest position), which
   fades specks and joins broken lines; the atlas is hundreds of small charts, so a blur in UV
   space would stop at every chart border;
3. a wider 3D blur of the result is added as a halo: light spilling onto the surface around it.
A baked halo cannot spill past the silhouette. Only bloom in the renderer does that, and Learning
Studio has none.
"""
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

ROOT = Path(__file__).resolve().parents[3]
BLEND = ROOT / "characters/shard/work/shard_slim.blend"
SIZE = 1024
TARGET_V = 0.215  # mean value of the body in sRGB, about #33373F
CYAN = np.array([0.31, 0.89, 0.94], dtype=np.float32)  # #4FE3F0, the brand cyan
GLOW_STRENGTH = 1.8  # emission strength (KHR_materials_emissive_strength): the hot core
HALO_MM = 8.0        # how far the light spills over the surface
HALO_GAIN = 1.4
TIP_LEN = 0.09       # the tail tip's glow, metres from the tip
EAR_Z0 = 0.70        # the ears' insides are the large glow areas above this height (model is 0.92 m)
EAR_FILL = 0.30      # a large filled area, by the wide blur of the glow
EAR_EDGE = 0.70      # where the ear's light starts, by a 12 mm blur of the fill (0.5 is its edge)

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
mat = bpy.data.materials["ShardBody"]
tree = mat.node_tree
assert tree is not None
bsdf = cast(bpy.types.ShaderNodeBsdfPrincipled, tree.nodes["Principled BSDF"])
ins = cast(bpy.types.NodeInputs, bsdf.inputs)


def image_on(socket_name: str) -> bpy.types.Image:
    links = cast(bpy.types.NodeSocket, ins[socket_name]).links
    assert links is not None
    node = cast(bpy.types.ShaderNodeTexImage, links[0].from_node)
    assert node.image is not None
    return node.image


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

# 1. Cyan-ness on the full-size map, area-averaged to the budget size.
W0 = base_img.size[0]
k_ = W0 // SIZE
full = np.empty(W0 * W0 * 4, dtype=np.float32)
base_img.pixels.foreach_get(full)
full = full.reshape(W0, W0, 4)[..., :3]
r_, g_, b_ = full[..., 0], full[..., 1], full[..., 2]
mx_ = full.max(axis=2)
sat_ = (mx_ - full.min(axis=2)) / np.maximum(mx_, 1e-6)
# Soft steps centred on the values that mark the painted glow (blue 0.15 and green 0.10 over red,
# brightness 0.45, saturation 0.35). Wider steps also took in the pale sheen on the back and head.
cyanness = (sstep(0.09, 0.21, np.minimum(g_ - r_ + 0.05, b_ - r_)) * sstep(0.38, 0.52, mx_)
            * sstep(0.28, 0.42, sat_))
matte = cyanness.reshape(SIZE, k_, SIZE, k_).mean(axis=(1, 3)).reshape(-1)
# A looser measure, used only for thin features (step 3): the seams are painted paler than the ears.
loose = sstep(0.05, 0.22, np.minimum(g_ - r_ + 0.05, b_ - r_)) * sstep(0.35, 0.6, mx_)
matte_loose = loose.reshape(SIZE, k_, SIZE, k_).mean(axis=(1, 3)).reshape(-1)
del loose
rgb = full.reshape(SIZE, k_, SIZE, k_, 3).mean(axis=(1, 3)).reshape(-1, 3)
del full, r_, g_, b_, mx_, sat_, cyanness

base = pixels(base_img)  # scales the image itself to SIZE

# 2. Rest position and normal of every covered texel.
obj = bpy.data.objects["ShardBody"]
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
print(f"[mat] covered texels {V.mean() * 100:.1f}%, painted cyan on {int(((matte > 0.5) & V).sum())}")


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


# 3. The light: a smoothed core, the tail tip (the generation had none), and a halo around both.
# Thin features take the looser measure, so the seams come through whole; large areas of it (the
# pale sheen on the back of the head and the upper back) are left out unless the strict one has them.
large = sstep(0.25, 0.45, surface_blur(matte_loose, 0.010, 0.004, 0.008))
matte = np.maximum(matte, matte_loose * (1 - large))
soft = surface_blur(matte, 0.0022, 0.0022, 0.008)
core = sstep(0.10, 0.55, soft)
# The ears (the person, 2026-12-12: hot core, but do not fill the whole ear): inside a large filled
# area above EAR_Z0, keep the light to the middle and let it fade out before the rim. A wide blur of
# the fill is about 0.5 at its edge and 1 deep inside; thin lines stay far below EAR_FILL, so the
# hood's rim line and the seams are left alone.
in_fill = sstep(EAR_FILL, EAR_FILL + 0.2, surface_blur(core, 0.010, 0.004, 0.008)) * (P[:, 2] > EAR_Z0)
depth = sstep(EAR_EDGE, 0.97, surface_blur(core, 0.012, 0.004, 0.008))
print(f"[mat] ear fill texels {int((in_fill > 0.5).sum())}, z of large fills "
      f"{np.percentile(P[(in_fill > 0.5), 2], [0, 50, 100]).round(3) if (in_fill > 0.5).any() else None}")
core = core * (1 - in_fill) + core * depth * in_fill
y_tip = float(co[:, 1].max())  # the tail points +Y
tip = sstep(0, 1, np.clip((P[:, 1] - (y_tip - TIP_LEN)) / TIP_LEN, 0, 1)) * V
core = np.maximum(core, tip)
halo = np.clip(surface_blur(core, HALO_MM / 1000, max(0.004, HALO_MM / 2500), 0.02) * HALO_GAIN, 0, 1)
light = np.clip(core + 0.55 * halo * (1 - core), 0, 1)
print(f"[mat] glow core on {int((core > 0.5).sum())} texels ({(core > 0.5).mean() * 100:.2f}%), "
      f"halo mean {halo[V].mean():.3f}")

# Base colour: charcoal with a faint sheen; near-black cyan under the light.
grey = rgb.mean(axis=1, keepdims=True)
body = (grey + (rgb - grey) * 0.25) * np.array([0.93, 0.97, 1.06], dtype=np.float32)
body *= TARGET_V / max(float(body[V & (matte < 0.05)].mean()), 1e-6)
body = np.minimum(body, 0.42)  # the pale paint the glow was cut from
under = np.clip(core + 0.4 * halo, 0, 1)[:, None]
base_rgb, padded = pad_gutter(body * (1 - under) + CYAN * 0.10 * under)
base[:, :3] = body
base[padded, :3] = base_rgb[padded]
store(base_img, base)
print(f"[mat] body mean {body[V & (matte < 0.05)].mean(0).round(3)}")

rough = pixels(rough_img)
rough[:, :3] = 0.35 + rough[:, :3] * 0.5
store(rough_img, rough)
metal = pixels(metal_img)
metal[:, :3] *= 0.5
store(metal_img, metal)
store(normal_img, pixels(normal_img))
print(f"[mat] roughness mean {rough[:, 0].mean():.3f}, metallic mean {metal[:, 0].mean():.3f}")

emit_img = bpy.data.images.get("ShardEmissive") or bpy.data.images.new("ShardEmissive", SIZE, SIZE)
emit = np.zeros((SIZE * SIZE, 4), dtype=np.float32)
emit[:, 3] = 1
emit[:, :3] = pad_gutter(CYAN * light[:, None])[0]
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

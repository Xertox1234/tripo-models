"""Stage 6 for Shard, step 2: bring the ShardBody material to the brief, baked into its textures.

Run from the repo root, after make_slim.py:
  Blender -b --factory-startup -P characters/shard/work/fix_material.py
Edits work/shard_slim.blend in place (re-run make_slim.py first to start again). Everything is baked
into images so it survives the glTF export:
- all four maps scaled to 1,024 px (the budget);
- base colour: non-glow pixels darkened to smoky charcoal (#2B2F36 to #3A404A) and mostly
  desaturated, so the rainbow sheen becomes faint; the cyan glow pixels are kept;
- roughness raised to semi-gloss (0.35 to 0.6), metallic halved;
- a new emissive map (the cyan glow pixels only) wired to Emission, strength 1. The glow is found
  at full size and pooled down, so one-pixel lines survive the scaling.
"""
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

ROOT = Path(__file__).resolve().parents[3]
BLEND = ROOT / "characters/shard/work/shard_slim.blend"
SIZE = 1024
TARGET_V = 0.215  # mean value of the body in sRGB, about #33373F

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

def glow_of(rgb: np.ndarray) -> np.ndarray:
    mx, mn = rgb.max(axis=1), rgb.min(axis=1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    return (b > r + 0.15) & (g > r + 0.10) & (mx > 0.45) & (sat > 0.35)


# The glow lines are often one pixel wide in the full-size (4,096 px) map. Find them there, before
# scaling, then pool each block of full-size pixels into one texel: a texel glows if its block holds
# enough line pixels, in the mean colour of those pixels. Averaging first (the old way) mixed thin
# lines with the dark body, so they fell under the threshold and were painted over as charcoal.
W0 = base_img.size[0]
full = np.empty(W0 * W0 * 4, dtype=np.float32)
base_img.pixels.foreach_get(full)
full_rgb = full.reshape(-1, 4)[:, :3]
k_ = W0 // SIZE
g_full = glow_of(full_rgb).reshape(SIZE, k_, SIZE, k_)
c_full = (full_rgb * glow_of(full_rgb)[:, None]).reshape(SIZE, k_, SIZE, k_, 3)
count = g_full.sum(axis=(1, 3)).reshape(-1)
line_rgb = (c_full.sum(axis=(1, 3)).reshape(-1, 3) / np.maximum(count, 1)[:, None]).astype(np.float32)
del full, full_rgb, g_full, c_full

base = pixels(base_img)
rgb = base[:, :3]
glow = count >= max(2, k_ * k_ // 8)  # 2 of 16 full-size pixels: a 1 px line crossing the block
# Thin lines (texels only partly covered) keep the anti-aliased, dimmer edge colour after pooling:
# lift them to the brand cyan's brightness (max channel 0.94) so they read crisp. Solid glow areas
# (fully covered texels, the ears) keep their own colour.
thin = glow & (count < k_ * k_)
peak = line_rgb.max(axis=1, keepdims=True)
line_rgb[thin] = line_rgb[thin] * (0.94 / np.maximum(peak[thin], 1e-6))
rgb[glow] = line_rgb[glow]
print(f"[mat] base mean {rgb.mean(0).round(3)}, glow texels {glow.mean() * 100:.2f}% "
      f"(was {glow_of(rgb).mean() * 100:.2f}% by the old scale-then-threshold)")

body = ~glow
grey = rgb[body].mean(axis=1, keepdims=True)
desat = grey + (rgb[body] - grey) * 0.25  # keep a quarter of the colour: a faint sheen
cool = desat * np.array([0.93, 0.97, 1.06], dtype=np.float32)  # a slightly cool charcoal
cool *= TARGET_V / max(float(cool.mean()), 1e-6)
rgb[body] = cool
base[:, :3] = rgb
store(base_img, base)
print(f"[mat] body mean now {rgb[body].mean(0).round(3)}, glow mean {rgb[glow].mean(0).round(3)}")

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
emit[glow, :3] = base[glow, :3]
store(emit_img, emit)
emit_node = cast(bpy.types.ShaderNodeTexImage, tree.nodes.get("Emissive") or tree.nodes.new("ShaderNodeTexImage"))
emit_node.name = "Emissive"
emit_node.image = emit_img
emit_node.location = (-600, -600)
outs = emit_node.outputs
assert outs is not None
tree.links.new(cast(bpy.types.NodeSocket, outs["Color"]), cast(bpy.types.NodeSocket, ins["Emission Color"]))
cast(bpy.types.NodeSocketFloat, ins["Emission Strength"]).default_value = 1.0

# Tail-tip glow (brief: cyan on the tail tip; the generation had none). The tail points +Y; paint
# the UV triangles of its last TIP_LEN metres, fading in toward the tip, into base and emissive.
TIP_LEN = 0.09
CYAN = np.array([0.31, 0.89, 0.94], dtype=np.float32)  # #4FE3F0
obj = bpy.data.objects["ShardBody"]
mesh = cast(bpy.types.Mesh, obj.data)
mesh.calc_loop_triangles()
uv_layer = mesh.uv_layers.active
assert uv_layer is not None
uvs = np.empty(len(mesh.loops) * 2, dtype=np.float32)
uv_layer.data.foreach_get("uv", uvs)
uvs = uvs.reshape(-1, 2)
ys = np.array([v.co.y for v in mesh.vertices], dtype=np.float32)
y_tip = float(ys.max())
y0 = y_tip - TIP_LEN
weight = np.zeros(SIZE * SIZE, dtype=np.float32)
painted = 0
for tri in mesh.loop_triangles:
    tv = [tri.vertices[i] for i in range(3)]
    vy = ys[tv]
    if vy.max() < y0:
        continue
    t = np.clip((vy - y0) / TIP_LEN, 0, 1)
    t = t * t * (3 - 2 * t)  # smoothstep
    p = uvs[[tri.loops[i] for i in range(3)]] * SIZE
    x_lo, y_lo = np.floor(p.min(axis=0)).astype(int) - 1
    x_hi, y_hi = np.ceil(p.max(axis=0)).astype(int) + 1
    xs_, ys_ = np.meshgrid(np.arange(max(x_lo, 0), min(x_hi, SIZE)), np.arange(max(y_lo, 0), min(y_hi, SIZE)))
    px = np.stack([xs_.ravel() + 0.5, ys_.ravel() + 0.5], axis=1)
    a, b2, c = p
    den = (b2[1] - c[1]) * (a[0] - c[0]) + (c[0] - b2[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        continue
    l1 = ((b2[1] - c[1]) * (px[:, 0] - c[0]) + (c[0] - b2[0]) * (px[:, 1] - c[1])) / den
    l2 = ((c[1] - a[1]) * (px[:, 0] - c[0]) + (a[0] - c[0]) * (px[:, 1] - c[1])) / den
    l3 = 1 - l1 - l2
    inside = (l1 > -0.05) & (l2 > -0.05) & (l3 > -0.05)  # a little past the edges: no seams
    w = np.clip(l1 * t[0] + l2 * t[1] + l3 * t[2], 0, 1)[inside]
    idx = (ys_.ravel()[inside]) * SIZE + xs_.ravel()[inside]
    weight[idx] = np.maximum(weight[idx], w)
    painted += 1
k = weight[:, None]
base[:, :3] = base[:, :3] * (1 - k) + CYAN * k
store(base_img, base)
emit[:, :3] = np.maximum(emit[:, :3], CYAN * k)
store(emit_img, emit)
print(f"[mat] tail tip: {painted} triangles past y={y0:.3f}, {np.count_nonzero(weight)} texels")

for img in bpy.data.images:
    print("[mat] image", img.name, (img.size[0], img.size[1]), "packed" if img.packed_file else "NOT packed")
bpy.ops.wm.save_mainfile()
print("[mat] saved", BLEND)

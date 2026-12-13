"""Prototype (saves no .blend): rebuild Shard's glow as a soft matte with a halo, export a test GLB.

Run from the repo root:
  Blender -b --factory-startup characters/shard/work/shard_face.blend -P characters/shard/work/glow/proto.py -- <out.glb> <strength> <halo_gain> <halo_mm>
"""
import sys
import bpy
import numpy as np

out, strength, halo_gain, halo_mm = sys.argv[sys.argv.index("--") + 1:][:4]
strength, halo_gain, halo_mm = float(strength), float(halo_gain), float(halo_mm)
SIZE = 1024
CYAN = np.array([0.31, 0.89, 0.94], dtype=np.float32)
TARGET_V = 0.215


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


mat = bpy.data.materials["ShardBody"]
bsdf = mat.node_tree.nodes["Principled BSDF"]
base_img = bsdf.inputs["Base Color"].links[0].from_node.image
emit_img = bsdf.inputs["Emission Color"].links[0].from_node.image
obj = bpy.data.objects["ShardBody"]
mesh = obj.data

# 4K source colour, from the generation
before = set(bpy.data.images)
bpy.ops.import_scene.fbx(filepath="characters/shard/work/v2.fbx")
src_img = next(im for im in bpy.data.images if im not in before and im.size[0] == 4096 and im.colorspace_settings.name == "sRGB")
W0 = src_img.size[0]; k_ = W0 // SIZE
full = np.empty(W0 * W0 * 4, dtype=np.float32); src_img.pixels.foreach_get(full)
full = full.reshape(W0, W0, 4)[..., :3]
r, g, b = full[..., 0], full[..., 1], full[..., 2]
mx = full.max(axis=2)
cy = sstep(0.05, 0.22, np.minimum(g - r + 0.05, b - r)) * sstep(0.35, 0.6, mx)   # continuous cyan-ness
m1 = cy.reshape(SIZE, k_, SIZE, k_).mean(axis=(1, 3)).reshape(-1)                 # area-averaged matte
rgb1 = full.reshape(SIZE, k_, SIZE, k_, 3).mean(axis=(1, 3)).reshape(-1, 3)
del full, r, g, b, mx, cy

# Position and normal of every covered texel (rest pose)
mesh.calc_loop_triangles()
nt = len(mesh.loop_triangles)
tv = np.empty(nt * 3, dtype=np.int32); mesh.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
tl = np.empty(nt * 3, dtype=np.int32); mesh.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32); mesh.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
no = np.empty(len(mesh.vertices) * 3, dtype=np.float32); mesh.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
uv = np.empty(len(mesh.loops) * 2, dtype=np.float32); mesh.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
P = np.zeros((SIZE * SIZE, 3), dtype=np.float32); N = np.zeros((SIZE * SIZE, 3), dtype=np.float32)
V = np.zeros(SIZE * SIZE, dtype=bool)
for t in range(nt):
    p = uv[tl[t]] * SIZE
    lo = np.maximum(np.floor(p.min(axis=0)).astype(int) - 1, 0); hi = np.minimum(np.ceil(p.max(axis=0)).astype(int) + 1, SIZE)
    if hi[0] <= lo[0] or hi[1] <= lo[1]:
        continue
    xs, ys = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
    px = xs.ravel() + 0.5; py = ys.ravel() + 0.5
    a, b2, c = p
    den = (b2[1] - c[1]) * (a[0] - c[0]) + (c[0] - b2[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        continue
    l1 = ((b2[1] - c[1]) * (px - c[0]) + (c[0] - b2[0]) * (py - c[1])) / den
    l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
    l3 = 1 - l1 - l2
    ins = (l1 > -0.02) & (l2 > -0.02) & (l3 > -0.02)
    idx = ys.ravel()[ins] * SIZE + xs.ravel()[ins]
    w = np.stack([l1[ins], l2[ins], l3[ins]], axis=1).astype(np.float32)
    P[idx] = w @ co[tv[t]]; N[idx] = w @ no[tv[t]]; V[idx] = True
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
print(f"[proto] covered texels {V.mean() * 100:.1f}%, matte>0.5 on {((m1 > 0.5) & V).sum()} texels")


def blur3(a, sigma):
    rad = max(1, int(round(3 * sigma))); x = np.arange(-rad, rad + 1); w = np.exp(-0.5 * (x / sigma) ** 2); w /= w.sum()
    for ax in range(3):
        pad = [(0, 0)] * 3; pad[ax] = (rad, rad)
        ap = np.pad(a, pad); acc = np.zeros_like(a)
        for i, wi in enumerate(w):
            sl = [slice(None)] * 3; sl[ax] = slice(i, i + a.shape[ax]); acc += wi * ap[tuple(sl)]
        a = acc
    return a


def surface_blur(values, sigma_m, voxel, push):
    """Mean of `values` over nearby surface, in 3D (so it crosses UV seams). `push` moves each texel
    along its normal first, so the two sides of a thin part (an ear) do not mix."""
    Q = P[V] + N[V] * push
    q0 = Q.min(axis=0) - voxel * 2
    f = (Q - q0) / voxel
    dims = tuple((np.ceil(f.max(axis=0)).astype(int) + 3).tolist())
    i0 = np.floor(f).astype(int); fr = (f - i0).astype(np.float32)
    S = np.zeros(dims, dtype=np.float32); C = np.zeros(dims, dtype=np.float32)
    val = values[V].astype(np.float32)
    corners = []
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wgt = (fr[:, 0] if dx else 1 - fr[:, 0]) * (fr[:, 1] if dy else 1 - fr[:, 1]) * (fr[:, 2] if dz else 1 - fr[:, 2])
                ix = (i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz)
                np.add.at(S, ix, wgt * val); np.add.at(C, ix, wgt); corners.append((ix, wgt))
    S = blur3(S, sigma_m / voxel); C = blur3(C, sigma_m / voxel)
    num = np.zeros(len(val), dtype=np.float32); den = np.zeros(len(val), dtype=np.float32)
    for ix, wgt in corners:
        num += wgt * S[ix]; den += wgt * C[ix]
    res = np.zeros(SIZE * SIZE, dtype=np.float32); res[V] = num / np.maximum(den, 1e-6)
    return res


soft = surface_blur(m1, 0.0022, 0.0022, 0.008)          # denoise: specks fade, broken lines join
core = sstep(0.10, 0.55, soft)
halo = np.clip(surface_blur(core, halo_mm / 1000, max(0.004, halo_mm / 2500), 0.02) * halo_gain, 0, 1)
# Tail tip (brief), from the texel's own position: the tail points +Y
y_tip = float(co[:, 1].max()); tip = sstep(0, 1, np.clip((P[:, 1] - (y_tip - 0.09)) / 0.09, 0, 1)) * V
core = np.maximum(core, tip)
light = np.clip(core + 0.55 * halo * (1 - core), 0, 1)
print(f"[proto] core>0.5 {int((core > 0.5).sum())} texels, halo mean on covered {halo[V].mean():.4f}")

# Base: charcoal everywhere, fading to near-black under the light so the room does not shade it
grey = rgb1.mean(axis=1, keepdims=True)
body = (grey + (rgb1 - grey) * 0.25) * np.array([0.93, 0.97, 1.06], dtype=np.float32)
dark = body * (1 - m1[:, None])                           # take the painted cyan's brightness out
body = body * (TARGET_V / max(float(body[V & (m1 < 0.05)].mean()), 1e-6))
body = np.minimum(body, 0.42)                             # pale paint left over from the glow
kb = np.clip(core + 0.4 * halo, 0, 1)[:, None]
base_rgb = body * (1 - kb) + CYAN * 0.10 * kb
emit_rgb = CYAN * light[:, None]


def pad_gutter(a, n=6):
    a = a.reshape(SIZE, SIZE, -1).copy(); ok = V.reshape(SIZE, SIZE).copy()
    for _ in range(n):
        acc = np.zeros_like(a); cnt = np.zeros((SIZE, SIZE, 1), dtype=np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(a * ok[..., None], (dy, dx), (0, 1)); cnt += np.roll(ok, (dy, dx), (0, 1))[..., None]
        new = (~ok) & (cnt[..., 0] > 0)
        a[new] = (acc / np.maximum(cnt, 1))[new]; ok |= new
    return a.reshape(SIZE * SIZE, -1), ok.reshape(-1)


emit_rgb, _ = pad_gutter(emit_rgb)
base_pad, okb = pad_gutter(base_rgb)
old = np.empty(SIZE * SIZE * 4, dtype=np.float32); base_img.pixels.foreach_get(old); old = old.reshape(-1, 4)
old[okb, :3] = base_pad[okb]
base_img.pixels.foreach_set(np.clip(old, 0, 1).ravel()); base_img.update(); base_img.pack()
e = np.ones((SIZE * SIZE, 4), dtype=np.float32); e[:, :3] = np.clip(emit_rgb, 0, 1)
emit_img.pixels.foreach_set(e.ravel()); emit_img.update(); emit_img.pack()
bsdf.inputs["Emission Strength"].default_value = strength

for o in list(bpy.data.objects):          # the fbx import, only there for its 4K image
    if o.name not in ("ShardBody", "FaceScreen", "ShardRig"):
        bpy.data.objects.remove(o)
print("[proto] objects", [o.name for o in bpy.data.objects])
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_animations=True,
                          export_animation_mode="ACTIONS", use_visible=True)
if out.endswith("v1.glb"):
    emit_img.filepath_raw = out.replace(".glb", "_emis.png"); emit_img.file_format = "PNG"; emit_img.save()
print("[proto] wrote", out)

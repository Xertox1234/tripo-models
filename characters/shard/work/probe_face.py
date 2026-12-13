"""Map Shard's painted face plate: plot head-front vertices (x, z), coloured by the base-colour texture
at their UVs, and print the glow clusters (rim and eyes).

Run: Blender -b --factory-startup characters/shard/work/shard_clips.blend -P characters/shard/work/probe_face.py -- <out.png>
"""
import sys
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

OUT = sys.argv[sys.argv.index("--") + 1]
obj = bpy.data.objects["ShardBody"]
mesh = cast(bpy.types.Mesh, obj.data)
img = bpy.data.images["tripo_image_4f78392a_0"]
W, H = img.size
tex = np.empty(W * H * 4, dtype=np.float32)
img.pixels.foreach_get(tex)
tex = tex.reshape(H, W, 4)

uv = mesh.uv_layers.active
assert uv is not None
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
vuv = np.zeros((len(mesh.vertices), 2), dtype=np.float32)
for loop in mesh.loops:
    vuv[loop.vertex_index] = uv.data[loop.index].uv
nrm = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("normal", nrm)
nrm = nrm.reshape(-1, 3)

front = (co[:, 1] < -0.28) & (co[:, 2] > 0.52) & (nrm[:, 1] < -0.2)
px = np.clip((vuv[:, 0] * W).astype(int), 0, W - 1)
py = np.clip((vuv[:, 1] * H).astype(int), 0, H - 1)
col = tex[py, px, :3]
r, g, b = col[:, 0], col[:, 1], col[:, 2]
glow = (b > r + 0.15) & (g > r + 0.10) & (col.max(axis=1) > 0.45)

# Scatter image: x from -0.2..0.2, z from 0.5..0.95, 4 px per mm.
S = 4000
x0, z0 = -0.2, 0.5
img_w, img_h = int(0.4 * S / 4), int(0.45 * S / 4)
canvas = np.full((img_h, img_w, 4), (0.75, 0.75, 0.75, 1.0), dtype=np.float32)
for i in np.where(front)[0]:
    cx = int((co[i, 0] - x0) * S / 4)
    cz = int((co[i, 2] - z0) * S / 4)
    if 0 <= cx < img_w - 2 and 0 <= cz < img_h - 2:
        canvas[cz:cz + 3, cx:cx + 3, :3] = col[i]
out = bpy.data.images.new("probe", img_w, img_h)
out.pixels.foreach_set(canvas.ravel())
out.filepath_raw = OUT
out.file_format = "PNG"
out.save()

gi = np.where(front & glow)[0]
print(f"[face] head-front verts {front.sum()}, glow {len(gi)}")
for lo, hi in ((-0.2, -0.0), (0.0, 0.2)):
    m = gi[(co[gi, 0] > lo) & (co[gi, 0] < hi)]
    if len(m):
        print(f"[face] glow x in ({lo},{hi}): x {co[m,0].min():.3f}..{co[m,0].max():.3f} "
              f"z {co[m,2].min():.3f}..{co[m,2].max():.3f} y {co[m,1].min():.3f}..{co[m,1].max():.3f}")
print(f"[face] image {img_w}x{img_h}: x = -0.2 + px/{S//4/1:.0f}*... (1 px = 1 mm), z = 0.5 + row mm")

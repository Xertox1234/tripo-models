"""Print Shard's anatomy landmarks from the mesh (slices), to place the rig's joints.

Run: Blender -b characters/shard2/work/shard_slim.blend -P characters/shard2/work/probe_landmarks.py
"""
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

obj = bpy.data.objects["ShardBody"]
mesh = cast(bpy.types.Mesh, obj.data)
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
x, y, z = co[:, 0], co[:, 1], co[:, 2]
print(f"[lm] bounds x {x.min():.3f}..{x.max():.3f} y {y.min():.3f}..{y.max():.3f} z {z.min():.3f}..{z.max():.3f}")

# Leg columns: vertices in thin horizontal slices, split by x sign and by y (front/back).
for h in (0.02, 0.08, 0.15, 0.22, 0.28, 0.34):
    s = np.abs(z - h) < 0.01
    for side, sx in (("L", x > 0), ("R", x < 0)):
        for end, sy in (("front", y < 0), ("back", y > 0)):
            m = s & sx & sy
            if m.sum() > 3:
                print(f"[lm] z={h:.2f} {end:5s} {side}: x {x[m].mean():+.3f} y {y[m].min():+.3f}..{y[m].max():+.3f} n={m.sum()}")

# Profile along Y: z range of the mesh near the centreline (|x| < 0.03).
c = np.abs(x) < 0.03
for yy in np.arange(-0.50, 0.50, 0.05):
    m = c & (np.abs(y - yy) < 0.02)
    if m.sum():
        print(f"[lm] y={yy:+.2f}: z {z[m].min():.3f}..{z[m].max():.3f}")

# Ears: the vertices above the head top.
for side, sx in (("L", x > 0), ("R", x < 0)):
    m = sx & (z > 0.75)
    tip = co[m][np.argmax(z[m])]
    print(f"[lm] ear {side}: tip {tip.round(3)}, base (z 0.75 slice) x {x[m & (z < 0.78)].mean():+.3f} y {y[m & (z < 0.78)].mean():+.3f}")
# Nose: most negative y.
print(f"[lm] nose {co[np.argmin(y)].round(3)}; tail tip {co[np.argmax(y)].round(3)}")

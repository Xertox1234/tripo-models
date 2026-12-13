"""Crop the same patch of seam lines from each variant's textures, enlarged 3x, for comparison.

Run: Blender -b --factory-startup -P sharp/crops.py -- <tex dir> <out.png>
Rows: emissive, base colour. Columns: src (PNG/JPEG before WebP), cur (shipped), a, c.
"""
import sys
from pathlib import Path

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

tex, out = Path(sys.argv[-2]), sys.argv[-1]
COLS = ["src", "cur", "a", "c"]
W, Z = 160, 3


def load(name: str) -> np.ndarray:
    f = next(tex.glob(name + ".*"))
    im = bpy.data.images.load(str(f))
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


src = load("src_emis")
# Pick the window with the most thin-line pixels: bright but with a dark neighbourhood.
lum = src[..., :3].max(axis=2)
h, w = lum.shape
best, at = -1.0, (0, 0)
for y in range(0, h - W, 32):
    for x in range(0, w - W, 32):
        win = lum[y:y + W, x:x + W]
        score = float(((win > 0.25) & (win < 0.95)).mean()) if win.mean() < 0.15 else 0.0
        if score > best:
            best, at = score, (y, x)
y, x = at
print(f"[crops] window at x {x}, y {y}, line fraction {best:.3f}")
rows = []
for kind in ("emis", "base"):
    tiles = []
    for c in COLS:
        crop = load(f"{c}_{kind}")[y:y + W, x:x + W]
        if kind == "emis":
            crop = crop.copy()
            crop[..., :3] = np.clip(crop[..., :3] * 1.0, 0, 1)
        big = np.repeat(np.repeat(crop, Z, axis=0), Z, axis=1)
        pad = np.ones((W * Z, 6, 4), dtype=np.float32)
        tiles += [big, pad]
    rows.append(np.concatenate(tiles[:-1], axis=1))
sheet = np.concatenate([rows[1], np.ones((6, rows[0].shape[1], 4), dtype=np.float32), rows[0]], axis=0)
o = bpy.data.images.new("crops", sheet.shape[1], sheet.shape[0])
o.pixels.foreach_set(sheet.ravel())
o.filepath_raw = out
o.file_format = "PNG"
o.save()

"""Tile images side by side. Run: Blender -b -P tile.py -- <out.png> [--crop x0,x1,top,bottom] <img> ..."""
import sys
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
a = sys.argv[sys.argv.index("--") + 1:]
out, rest = a[0], a[1:]
crop = None
if rest and rest[0] == "--crop":
    crop = [int(v) for v in rest[1].split(",")]; rest = rest[2:]
tiles = []
for f in rest:
    im = bpy.data.images.load(f); w, h = im.size
    p = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)
    if crop:
        x0, x1, top, bottom = crop; p = p[h - bottom:h - top, x0:x1]
    tiles += [p, np.ones((p.shape[0], 6, 4), dtype=np.float32)]
s = np.concatenate(tiles[:-1], axis=1)
o = bpy.data.images.new("t", s.shape[1], s.shape[0]); o.pixels.foreach_set(s.ravel())
o.filepath_raw = out; o.file_format = "PNG"; o.save()

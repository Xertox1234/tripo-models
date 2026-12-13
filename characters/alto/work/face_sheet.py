"""Tile the viewer's expression screenshots into one sheet, cropped to the head.

Run: Blender -b --factory-startup -P characters/alto/work/face_sheet.py -- <dir> <out.png> <name> [<name> ...]
Reads <dir>/<name>.png (2,100 px viewer shots: 700 px at 3x, bust framing), crops the head, tiles 6 per row in the
order given (left to right, top to bottom).
"""
import sys
from pathlib import Path

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

args = sys.argv[sys.argv.index("--") + 1:]
folder, out, names = Path(args[0]), args[1], args[2:]
X0, X1, TOP, BOTTOM = 390, 870, 500, 880  # crop, in screenshot pixels from the top-left
COLS = 6


def crop(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path))
    w, h = img.size[0], img.size[1]
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(h, w, 4)  # bottom row first
    return a[h - BOTTOM:h - TOP, X0:X1]


tiles = [crop(folder / f"{n}.png") for n in names]
th, tw = tiles[0].shape[:2]
rows = (len(tiles) + COLS - 1) // COLS
pad = 6
sheet = np.ones(((th + pad) * rows + pad, (tw + pad) * COLS + pad, 4), dtype=np.float32)
sheet[..., :3] = 0.85
for i, t in enumerate(tiles):
    r, c = divmod(i, COLS)
    y = sheet.shape[0] - (r + 1) * (th + pad)  # first row at the top
    x = pad + c * (tw + pad)
    sheet[y:y + th, x:x + tw] = t
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = out
img.file_format = "PNG"
img.save()
print(f"[sheet] {out}: {len(tiles)} tiles")

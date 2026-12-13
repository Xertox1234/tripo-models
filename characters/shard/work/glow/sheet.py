"""Comparison sheet: one column per variant; top row close-up, bottom row at about tutor size (2x down)."""
import sys
import bpy
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
out, dirs = args[0], args[1:]
def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1, :, :3]          # top row first
cols = []
for d in dirs:
    bust = load(f"{d}/neutral.png")[40:570, 30:340]              # 530 x 310
    full = load(f"{d}/full.png")[30:530, 90:310]                 # 500 x 220
    small = full.reshape(250, 2, 110, 2, 3).mean(axis=(1, 3))    # about 225 px tall, as in the app
    pad = np.tile(bust[0:1, 0:1], (250, 310, 1)); pad[:, 100:210] = small
    cols.append(np.concatenate([bust, pad], axis=0))
    cols.append(np.ones((780, 6, 3), dtype=np.float32) * 0.5)
sheet = np.concatenate(cols[:-1], axis=1)[::-1]
h, w, _ = sheet.shape
img = bpy.data.images.new("sheet", w, h); rgba = np.ones((h, w, 4), dtype=np.float32); rgba[..., :3] = sheet
img.pixels.foreach_set(rgba.ravel()); img.filepath_raw = out; img.file_format = "PNG"; img.save()
print("[sheet]", out, w, h)

"""Old vs new emissive map: whole map, and a 4x crop where they differ most.
Run: Blender -b --factory-startup -P diffcrop.py -- <old.png> <new.png> <out.png>"""
import sys
import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
old_p, new_p, out = sys.argv[sys.argv.index("--") + 1:][:3]
def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)
o, n = load(old_p), load(new_p)
d = np.abs(n[..., :3] - o[..., :3]).sum(axis=2)
W = 128; best, at = -1.0, (0, 0)
for y in range(0, 1024 - W, 16):
    for x in range(0, 1024 - W, 16):
        s = float(d[y:y+W, x:x+W].sum())
        if s > best: best, at = s, (y, x)
y, x = at
print(f"[diff] changed texels {(d > 0.1).mean()*100:.2f}%, new glow {(n[...,:3].max(2) > 0.2).mean()*100:.2f}% vs old {(o[...,:3].max(2) > 0.2).mean()*100:.2f}%; window {x},{y}")
def big(a): return np.repeat(np.repeat(a[y:y+W, x:x+W], 4, 0), 4, 1)
def half(a): return a[::2, ::2]
pad = np.ones((512, 8, 4), dtype=np.float32)
row = np.concatenate([half(o), pad, half(n), pad, big(o), pad, big(n)], axis=1)
img = bpy.data.images.new("d", row.shape[1], row.shape[0]); img.pixels.foreach_set(row.ravel())
img.filepath_raw = out; img.file_format = "PNG"; img.save()

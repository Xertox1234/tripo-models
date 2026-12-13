import sys, bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
out, files = a[0], a[1:]
# left (side) column, textured row of the 2560x1024 contact sheet: body area
X0, X1, T, B = 1110, 1460, 120, 420
tiles = []
for f in files:
    im = bpy.data.images.load(f); w, h = im.size
    p = np.empty(w*h*4, dtype=np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)
    c = p[h-B:h-T, X0:X1]
    tiles += [np.repeat(np.repeat(c, 2, 0), 2, 1), np.ones((2*(B-T), 8, 4), dtype=np.float32)]
s = np.concatenate(tiles[:-1], axis=1)
o = bpy.data.images.new("x", s.shape[1], s.shape[0]); o.pixels.foreach_set(s.ravel()); o.filepath_raw = out; o.file_format = "PNG"; o.save()

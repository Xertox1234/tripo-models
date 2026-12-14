import bpy
from pathlib import Path
W = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(W / "orb_slim_v1.blend"))
for o in bpy.data.objects:
    if o.type == 'MESH': print("OBJ", o.name, len(o.data.vertices))
b = bpy.data.objects["OrbBody"]
import collections
bins = collections.defaultdict(list)
for v in b.data.vertices:
    x, y, z = v.co
    if y > 0.0 and abs(x) < 0.15:
        bins[round(z, 2)].append(y)
for z in sorted(bins):
    if 0.45 <= z <= 0.70:
        ys = bins[z]; print(f"z {z:.2f} n {len(ys):4d} ymax {max(ys):.3f}")

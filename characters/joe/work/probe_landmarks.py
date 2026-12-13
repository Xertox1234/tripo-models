import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "characters/joe/work/joe_slim.blend"))
me = bpy.data.objects["JoeBody"].data
vs = [v.co.copy() for v in me.vertices]
H = max(v.z for v in vs)
print("H", round(H,3))
print("z-slices: z | x extent | y extent (all), torso |x|<0.3 y-range")
for i in range(0, 36):
    z = i*0.05
    s = [v for v in vs if z <= v.z < z+0.05]
    if not s: continue
    t = [v for v in s if abs(v.x) < 0.3]
    print(f"z {z:.2f} n{len(s):4d} x {min(v.x for v in s):+.2f}..{max(v.x for v in s):+.2f} y {min(v.y for v in s):+.2f}..{max(v.y for v in s):+.2f}" + (f" | torso y {min(v.y for v in t):+.2f}..{max(v.y for v in t):+.2f}" if t else ""))
print("arm path (+X, z>0.45): x | z range | y range")
for i in range(6, 20):
    x = i*0.05
    s = [v for v in vs if x <= v.x < x+0.05 and v.z > 0.45]
    if s: print(f"x {x:.2f} n{len(s):4d} z {min(v.z for v in s):.2f}..{max(v.z for v in s):.2f} y {min(v.y for v in s):+.2f}..{max(v.y for v in s):+.2f}")
print("leg (+X, z<0.6): z | x range | y range")
for i in range(0, 12):
    z = i*0.05
    s = [v for v in vs if z <= v.z < z+0.05 and 0.0 < v.x < 0.5]
    if s: print(f"z {z:.2f} x {min(v.x for v in s):+.2f}..{max(v.x for v in s):+.2f} y {min(v.y for v in s):+.2f}..{max(v.y for v in s):+.2f}")

"""Print slice data of AltoBody (alto_slim.blend) to place rig joints. Run headless."""
from pathlib import Path
import bpy
ROOT = Path(__file__).resolve().parents[3]
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "characters/alto2/work/alto_slim.blend"))
me = bpy.data.objects["AltoBody"].data
V = [v.co.copy() for v in me.vertices]
H = max(v.z for v in V)
print("H", round(H, 3))
for i in range(0, 101, 2):
    z0 = i / 100 * H; band = [v for v in V if abs(v.z - z0) < 0.01]
    if not band: continue
    xs = sorted(v.x for v in band if v.x >= 0)
    # find gaps along +x (arm separate from body)
    gaps = [(round(a, 3), round(b, 3)) for a, b in zip(xs, xs[1:]) if b - a > 0.02]
    ys = [v.y for v in band]
    print(f"z {z0:.2f}: x+ max {max(xs) if xs else 0:.3f} gaps {gaps} y {min(ys):.3f}..{max(ys):.3f}")
# legs: gap at x=0 near bottom
for i in range(0, 40, 2):
    z0 = i / 100 * H; band = [v for v in V if abs(v.z - z0) < 0.008]
    xs = [abs(v.x) for v in band]
    print(f"leg z {z0:.2f}: min|x| {min(xs):.3f} max|x| {max(xs):.3f}")
# muzzle tip / face front
front = min(V, key=lambda v: v.y); print("front-most", [round(c, 3) for c in front])
back = max(V, key=lambda v: v.y); print("back-most", [round(c, 3) for c in back])

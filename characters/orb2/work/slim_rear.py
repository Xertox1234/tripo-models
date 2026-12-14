"""Will 2026-12-13: the torso is too wide toward the rear. Pull the back half of the torso (and the
backpack with it) toward the body's mid-plane. Reads work/orb_slim_v1.blend, writes work/orb_slim.blend.
  Blender -b --factory-startup -P characters/orb2/work/slim_rear.py -- K
K = how much of the rear depth to keep (default 0.75)."""
import bpy, sys
from pathlib import Path
W = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
K = float(args[0]) if args else 0.75
Y0 = -0.02            # mid-plane of the torso; only y above it (the rear) moves
Z_LO, Z_HI, FZ = 0.20, 0.578, 0.035   # torso band: soft edge at the hips; hard cut at the neck gap
                                      # (torso+backpack end at z 0.575, head starts at 0.58)
X_MAX, FX = 0.15, 0.03                # arms (|x| > 0.18) stay put
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
bpy.ops.wm.open_mainfile(filepath=str(W / "orb_slim_v1.blend"))
body = bpy.data.objects["OrbBody"]
n = 0
for v in body.data.vertices:
    x, y, z = v.co
    if y <= Y0: continue
    wz = smooth((z - Z_LO) / FZ) * (1.0 if z <= Z_HI else 0.0)
    wx = smooth((X_MAX + FX - abs(x)) / FX)
    w = wz * wx
    if w <= 0: continue
    v.co.y = Y0 + (y - Y0) * (1 - w * (1 - K)); n += 1
body.data.update()
print(f"[rear] K {K}: moved {n} verts")
bpy.ops.wm.save_as_mainfile(filepath=str(W / "orb_slim.blend"))
bpy.ops.export_scene.gltf(filepath=str(W / "orb_slim.glb"), use_selection=False, export_apply=True)

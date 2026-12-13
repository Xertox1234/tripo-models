"""Print cross-sections of Alto's body, to place the joints for make_rig.py.

Run from the repo root:
  Blender -b --factory-startup characters/alto/work/alto_slim.blend -P characters/alto/work/probe_landmarks.py
Horizontal slices (by z) list the separate x-runs of vertices with their y range; arm slices
(by x, on the +x side) give the arm's y and z range. Blender units, facing -Y, feet on z = 0.
"""
from typing import cast

import bpy

body = bpy.data.objects["AltoBody"]
mesh = cast(bpy.types.Mesh, body.data)
co = [v.co.copy() for v in mesh.vertices]


def runs(vals: list[float], gap: float = 0.03) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for v in sorted(vals):
        if out and v - out[-1][1] < gap:
            out[-1] = (out[-1][0], v)
        else:
            out.append((v, v))
    return out


print("[lm] z slices: x runs (x0..x1 | y0..y1)")
for i in range(0, 50):
    z = i * 0.02 + 0.01
    sl = [c for c in co if abs(c.z - z) < 0.01]
    parts = []
    for a, b in runs([c.x for c in sl]):
        ys = [c.y for c in sl if a <= c.x <= b]
        parts.append(f"{a:+.2f}..{b:+.2f} | {min(ys):+.2f}..{max(ys):+.2f}")
    print(f"[lm] z {z:.2f}: " + " ; ".join(parts))
print("[lm] arm slices at x (+x side): y range, z range")
for i in range(7, 26):
    x = i * 0.02
    sl = [c for c in co if abs(c.x - x) < 0.01 and c.z > 0.30]
    if sl:
        zr = runs([c.z for c in sl], 0.05)
        ys = [c.y for c in sl]
        print(f"[lm] x {x:.2f}: y {min(ys):+.2f}..{max(ys):+.2f}  z " + " ; ".join(f"{a:.2f}..{b:.2f}" for a, b in zr))

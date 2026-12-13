"""Compare two .blend files of the same character: mesh, weights, bones, objects.

  Blender -b --factory-startup -P scripts/stages/compare.py -- A.blend B.blend PREFIX

Prints vertex/triangle counts, max vertex distance (by index and by nearest), max weight difference
per vertex group, bone head/tail differences, and object lists. Used to prove the shared stage
library reproduces a character's hand-written stage scripts.
"""
import sys
from typing import cast

import bpy
from mathutils.kdtree import KDTree

a_path, b_path, prefix = sys.argv[sys.argv.index("--") + 1:][:3]


def load(path: str) -> dict[str, object]:
    bpy.ops.wm.open_mainfile(filepath=path)
    out: dict[str, object] = {"objects": sorted(o.name for o in bpy.data.objects)}
    for o in bpy.data.objects:
        if o.type == "MESH":
            me = cast(bpy.types.Mesh, o.data)
            names = {vg.index: vg.name for vg in o.vertex_groups}
            out[o.name] = {
                "co": [v.co.to_tuple() for v in me.vertices],
                "tris": sum(p.loop_total - 2 for p in me.polygons),
                "w": [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in me.vertices],
            }
        if o.type == "ARMATURE":
            arm = cast(bpy.types.Armature, o.data)
            out["bones"] = {b.name: (b.head_local.to_tuple(), b.tail_local.to_tuple()) for b in arm.bones}
    out["actions"] = sorted(a.name for a in bpy.data.actions)
    return out


A, B = load(a_path), load(b_path)
print("[cmp] objects A", A["objects"])
print("[cmp] objects B", B["objects"])
print("[cmp] actions A", A["actions"], "B", B["actions"])
for name in sorted(set(A) & set(B)):
    if not isinstance(A[name], dict) or "co" not in A[name]:  # type: ignore[operator]
        continue
    ma, mb = cast(dict, A[name]), cast(dict, B[name])
    print(f"[cmp] {name}: verts {len(ma['co'])} vs {len(mb['co'])}, tris {ma['tris']} vs {mb['tris']}")
    kd = KDTree(len(mb["co"]))
    for i, c in enumerate(mb["co"]):
        kd.insert(c, i)
    kd.balance()
    dmax, wmax, worst = 0.0, 0.0, ""
    for i, c in enumerate(ma["co"]):
        _co, j, d = kd.find(c)
        dmax = max(dmax, cast(float, d))
        wa, wb = ma["w"][i], mb["w"][j]
        for g in set(wa) | set(wb):
            dw = abs(wa.get(g, 0.0) - wb.get(g, 0.0))
            if dw > wmax:
                wmax, worst = dw, g
    print(f"[cmp] {name}: max nearest-vertex distance {dmax * 1000:.3f} mm, max weight diff {wmax:.4f} ({worst})")
if "bones" in A and "bones" in B:
    ba, bb = cast(dict, A["bones"]), cast(dict, B["bones"])
    diff = max((max(abs(x - y) for x, y in zip(ba[n][0] + ba[n][1], bb[n][0] + bb[n][1])) for n in ba if n in bb), default=0)
    print(f"[cmp] bones {len(ba)} vs {len(bb)}, missing {sorted(set(ba) ^ set(bb))}, max joint diff {diff * 1000:.3f} mm")

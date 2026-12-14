"""Compare the clips of two .blend files of the same character, frame by frame.

  Blender -b --factory-startup -P scripts/stages/compare_clips.py -- A.blend B.blend PREFIX

For every action in both: frame ranges, and over every frame the largest bone rotation difference
(degrees) and root location difference (mm). Used to prove the clip templates reproduce a
character's hand-written make_clips.py.
"""
import math
import sys

import bpy
from mathutils import Quaternion, Vector

a_path, b_path, prefix = sys.argv[sys.argv.index("--") + 1:][:3]


def quat(q: "Quaternion") -> tuple[float, ...]:
    return (q.w, q.x, q.y, q.z)


def vec(v: "Vector") -> tuple[float, ...]:
    return (v.x, v.y, v.z)


def load(path: str) -> dict[str, tuple[tuple[int, int], list[tuple[dict[str, tuple[float, ...]], tuple[float, ...]]]]]:
    bpy.ops.wm.open_mainfile(filepath=path)
    scene = bpy.context.scene
    assert scene is not None
    rig = bpy.data.objects[f"{prefix}Rig"]
    assert rig.pose is not None
    anim = rig.animation_data_create()
    for tr in anim.nla_tracks:
        tr.mute = True
    out = {}
    for action in bpy.data.actions:
        anim.action = action
        f0, f1 = (int(v) for v in action.frame_range)
        frames = []
        for f in range(f0, f1 + 1):
            scene.frame_set(f)
            frames.append(({pb.name: quat(pb.matrix_basis.to_quaternion()) for pb in rig.pose.bones},
                           vec(rig.pose.bones["root"].location)))
        out[action.name] = ((f0, f1), frames)
    return out


A, B = load(a_path), load(b_path)
print("[cmpclips] only in A", sorted(set(A) - set(B)), "only in B", sorted(set(B) - set(A)))
worst = 0.0
for name in sorted(set(A) & set(B)):
    (ra, fa), (rb, fb) = A[name], B[name]
    dq, dl = 0.0, 0.0
    for (pa, la), (pb, lb) in zip(fa, fb):
        for bone in pa:
            if bone in pb:
                d = math.degrees(Quaternion(pa[bone]).rotation_difference(Quaternion(pb[bone])).angle)
                dq = max(dq, min(d, 360 - d))
        dl = max(dl, (Vector(la) - Vector(lb)).length)
    worst = max(worst, dq)
    print(f"[cmpclips] {name}: frames {ra} vs {rb}, max rotation diff {dq:.4f} deg, max root diff {dl * 1000:.3f} mm")
print(f"[cmpclips] worst {worst:.4f} deg")

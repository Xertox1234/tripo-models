import sys, bpy
sys.path.insert(0, "/tmp/addon_probe/pkg_wiggle_2")
import wiggle_2; wiggle_2.register()
from wiggle_2 import wiggle_2 as W
scene = bpy.context.scene; rig = bpy.data.objects["ShardRig"]
bpy.context.view_layer.objects.active = rig
names = [f"tail_{i:02d}" for i in range(1, 7)] + ["ear_01.L","ear_02.L"]
for n in names:
    pb = rig.pose.bones[n]; pb.wiggle_tail = True; pb.wiggle_gravity = 0.0; pb.wiggle_stiff = 1400; pb.wiggle_damp = 4
W.build_list()
ad = rig.animation_data
for t in ad.nla_tracks: t.mute = True
act = bpy.data.actions["idle"]; ad.action = act
if ad.action_slot is None: ad.action_slot = act.slots[0]
scene.frame_start, scene.frame_end = 1, 97
def run(on):
    scene.wiggle_enable = on; scene.wiggle.lastframe = -10; res = {}
    for f in range(1, 98):
        scene.frame_set(f); bpy.context.view_layer.update()
        res[f] = {n: (rig.pose.bones[n].rotation_quaternion.copy(), rig.pose.bones[n].matrix.copy()) for n in names}
    return res
o = run(False); s = run(True)
from mathutils import Vector
def dirs(m):
    return Vector(m.col[1][:3]).normalized(), Vector(m.col[2][:3]).normalized(), m.col[1].to_3d().length
for f in (2, 5, 10, 60, 97):
    out=[]
    for n in names:
        yo, zo, lo = dirs(o[f][n][1]); ys, zs, ls = dirs(s[f][n][1])
        out.append(f"{n}:dir{yo.angle(ys)*57.3:.1f} z{zo.angle(zs)*57.3:.0f} len{ls/lo:.2f}")
    print(f, " ".join(out))
print("evaluated?", scene.wiggle_enable, rig.wiggle_enable, [rig.pose.bones[n].wiggle_enable for n in names][:2])

import sys, bpy
from mathutils import Vector
ST = float(sys.argv[sys.argv.index("--")+1]); DA = float(sys.argv[sys.argv.index("--")+2])
sys.path.insert(0, "/tmp/addon_probe/pkg_wiggle_bones")
import wiggle_bones; wiggle_bones.register()
from wiggle_bones import wiggle_core as C
scene = bpy.context.scene; rig = bpy.data.objects["ShardRig"]
bpy.context.view_layer.objects.active = rig
names = [f"tail_{i:02d}" for i in range(1, 7)] + ["ear_01.L","ear_02.L"]
for n in names:
    w = rig.pose.bones[n].wiggle; w.tail = True; w.gravity = 0.0; w.stiff = ST; w.damp = DA
scene.wiggle.enable = True
C.build_list()
ad = rig.animation_data
for t in ad.nla_tracks: t.mute = True
act = bpy.data.actions["idle"]; ad.action = act
if ad.action_slot is None: ad.action_slot = act.slots[0]
scene.frame_start, scene.frame_end = 1, 97
def run(on):
    scene.wiggle.enable = on; scene.wiggle.lastframe = -10; res = {}
    for f in range(1, 98):
        scene.frame_set(f); bpy.context.view_layer.update()
        res[f] = {n: rig.pose.bones[n].matrix.copy() for n in names}
    return res
o = run(False); s = run(True)
def dirs(m): return Vector(m.col[1][:3]).normalized(), Vector(m.col[2][:3]).normalized()
for f in (5, 10, 30, 60, 97):
    out=[]
    for n in names:
        yo, zo = dirs(o[f][n]); ys, zs = dirs(s[f][n])
        out.append(f"{n}:{yo.angle(ys)*57.3:.1f}/{zo.angle(zs)*57.3:.0f}")
    print(f, " ".join(out))

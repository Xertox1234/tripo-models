import bpy
rig = bpy.data.objects["ShardRig"]
print("objects", [o.name for o in bpy.data.objects])
ad = rig.animation_data
print("active", ad.action.name if ad.action else None)
for t in ad.nla_tracks:
    s = t.strips[0] if t.strips else None
    print("track", t.name, t.mute, s.action.name if s else None, s.frame_start if s else None, s.frame_end if s else None)
for b in rig.pose.bones:
    if b.name.startswith(("tail", "ear")):
        print(b.name, b.rotation_mode)
a = bpy.data.actions[0]
print("fps", bpy.context.scene.render.fps, bpy.context.scene.frame_start, bpy.context.scene.frame_end)
for a in bpy.data.actions:
    names=set()
    for lay in a.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    names.add(fc.data_path.split('"')[1] if '"' in fc.data_path else fc.data_path)
    print(a.name, tuple(int(x) for x in a.frame_range), sorted(n for n in names if n.startswith(("tail","ear"))))

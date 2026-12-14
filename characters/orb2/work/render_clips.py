import bpy, sys, mathutils
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); out=a[1]
frames={"idle":[1,145,185],"wave":[11,19,27],"think":[16,40],"point":[14,30],"nod":[9,17],"happy_hop":[8,17,23],
 "turn_point_up":[12,25,39],"cheer":[6,12,24],"spin":[17,22,27],"no":[8,15]}
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=sc.render.resolution_y=360
w=sc.world or bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.8,0.8,0.82,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.5
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=1.35
loc=mathutils.Vector((1.1,-2.8,0.75)); cam.location=loc; cam.rotation_euler=(mathutils.Vector((0,0,0.55))-loc).to_track_quat('-Z','Y').to_euler()
rig=bpy.data.objects["OrbRig"]; ad=rig.animation_data
for name,fs in frames.items():
    ad.action=bpy.data.actions[name]
    for t in ad.nla_tracks: t.mute=True
    for f in fs:
        sc.frame_set(f); sc.render.filepath=f"{out}/{name}_{f:03d}.png"; bpy.ops.render.render(write_still=True)

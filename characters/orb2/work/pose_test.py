import bpy, sys, math, mathutils
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); out=sys.argv[sys.argv.index("--")+2]
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
pb=rig.pose.bones
def rot(n,x=0,y=0,z=0):
    b=pb[n]; b.rotation_mode='XYZ'; b.rotation_euler=(math.radians(x),math.radians(y),math.radians(z))
rot("head",x=15,z=25); rot("chest",x=5)
rot("upper_arm.L",x=-70,z=0); rot("forearm.L",x=-40)
rot("upper_arm.R",z=40); rot("thigh.L",x=-35); rot("shin.L",x=40)
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x=sc.render.resolution_y=600
w=sc.world or bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.8,0.8,0.82,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.5
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=1.25
for name,loc in {"front":(0.5,-3,0.5),"side":(3,-0.6,0.5)}.items():
    cam.location=loc; d=mathutils.Vector((0,0,0.5))-mathutils.Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f"{out}_{name}.png"; bpy.ops.render.render(write_still=True)

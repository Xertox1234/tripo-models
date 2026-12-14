import bpy, sys, mathutils
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=sc.render.resolution_y=500
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.8,0.8,0.82,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.5
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=float(a[2])
loc=mathutils.Vector((2.2*float(a[3]),2.2,0.9*float(a[3])+0.5)); cam.location=loc; cam.rotation_euler=(mathutils.Vector((0,0,0.5*float(a[3])))-loc).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=a[1]; bpy.ops.render.render(write_still=True)

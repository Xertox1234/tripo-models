import bpy, sys, math, mathutils
a=sys.argv[sys.argv.index("--")+1:]; glb, out = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
pts=[o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
ctr=(mn+mx)/2; size=max(mx-mn)*1.1
tris=sum(len(o.data.polygons) for o in objs)
print("TRIS",tris,"DIMS",tuple(round(v,3) for v in (mx-mn)))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=640; sc.render.film_transparent=False
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.85,0.86,0.88,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.6
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=size
# glTF import: model faces -Y in Blender (glTF +Z). Views by direction the camera sits.
views={"front":(0,-1),"left":(1,0),"back":(0,1),"right":(-1,0)}
for name,(dx,dy) in views.items():
    loc=ctr+mathutils.Vector((dx,dy,0))*size*3
    cam.location=loc
    d=ctr-loc; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f"{out}_{name}.png"; bpy.ops.render.render(write_still=True)

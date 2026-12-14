import bpy, sys, numpy as np
def l2s(c):
    c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)
def hx(c): return "#"+"".join(f"{int(round(x*255)):02X}" for x in c)
p=sys.argv[sys.argv.index("--")+1]
if p.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=p)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p)
for im in bpy.data.images:
    if im.size[0]==0: continue
    px=np.array(im.pixels[:],dtype=np.float32).reshape(-1,4)[:,:3]
    on=px[px.max(1)>0.2]
    print("IMG",p.split('/')[-1],im.name,im.colorspace_settings.name,tuple(im.size),"median-on",hx(np.median(on,0)) if len(on) else "-",len(on))
for m in bpy.data.materials:
    if m.node_tree:
        b=[n for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled"]
        if b: print("MAT",m.name,"emission strength",round(b[0].inputs["Emission Strength"].default_value,3))

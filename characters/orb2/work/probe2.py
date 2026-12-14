import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
b=[o for o in bpy.data.objects if o.type=='MESH'][0]
vs=[b.matrix_world@v.co for v in b.data.vertices]
def box(f,label):
    s=[v for v in vs if f(v)]
    if not s: print(label,"none"); return
    c=[sum(v[i] for v in s)/len(s) for i in range(3)]
    print(label,len(s),"mean",[round(x,3) for x in c],"x",round(min(v.x for v in s),3),round(max(v.x for v in s),3),"y",round(min(v.y for v in s),3),round(max(v.y for v in s),3),"z",round(min(v.z for v in s),3),round(max(v.z for v in s),3))
for z in [0.02,0.08,0.14,0.20]:
    s=sorted(round(v.x,2) for v in vs if abs(v.z-z)<0.01 and v.x>=0)
    print("leg z",z,"x min>=0",s[:3],"max",s[-1])
box(lambda v: v.x>0.2 and 0.2<v.z<0.55,"arm all")
for z0 in [0.25,0.30,0.35,0.40,0.45,0.50]:
    box(lambda v,z0=z0: v.x>0.15 and abs(v.z-z0)<0.02 and v.y<0.12,f"arm slice {z0}")
box(lambda v: v.y>0.16 and 0.25<v.z<0.55,"backpack")
box(lambda v: abs(v.x)<0.03 and 0.5<v.z<0.6,"neck")

import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
b=[o for o in bpy.data.objects if o.type=='MESH'][0]
vs=[b.matrix_world@v.co for v in b.data.vertices]
print("OBJ",b.name,len(vs))
for i in range(0,101,3):
    z=i/100; s=[v for v in vs if abs(v.z-z)<0.012]
    if not s: continue
    xs=[v.x for v in s]; ys=[v.y for v in s]
    # left side (x>0) clusters: find gaps in x
    px=sorted(set(round(v.x,2) for v in s if v.x>0))
    gaps=[(px[j],px[j+1]) for j in range(len(px)-1) if px[j+1]-px[j]>0.025]
    print(f"z{z:.2f} x[{min(xs):+.3f},{max(xs):+.3f}] y[{min(ys):+.3f},{max(ys):+.3f}] gaps+x {gaps}")

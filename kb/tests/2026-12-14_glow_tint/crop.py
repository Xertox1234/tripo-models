import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; paths=a[1:]
tiles=[]
for p in paths:
    im=bpy.data.images.load(p); W,H=im.size; k=W/1464.0
    px=np.array(im.pixels[:],dtype=np.float32).reshape(H,W,4)
    y0=H-int(380*k); y1=H-int(82*k)   # pixels are bottom-up
    tiles.append(px[y0:y1, int(12*k):int(232*k)])
h=min(t.shape[0] for t in tiles); w=min(t.shape[1] for t in tiles)
row=np.concatenate([t[:h,:w] for t in tiles],axis=1)
img=bpy.data.images.new("c",row.shape[1],row.shape[0]); img.pixels[:]=row.ravel()
img.filepath_raw=out; img.file_format="PNG"; img.save()

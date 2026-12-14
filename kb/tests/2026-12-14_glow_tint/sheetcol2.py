import bpy, sys, numpy as np
# 8-bit PNG pixels come back from Blender already sRGB-encoded: no conversion

def l2s(c):
    c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)
def hx(c): return "#"+"".join(f"{int(round(x*255)):02X}" for x in c)
for path in sys.argv[sys.argv.index("--")+1:]:
    im=bpy.data.images.load(path); W,H=im.size
    px=np.array(im.pixels[:],dtype=np.float32).reshape(H,W,4)[::-1,:,:3]; k=W/1464.0
    for lab,x0,x1 in (("bloom0",12,232),("bloom0.4",244,464)):
        t=px[int(82*k):int(380*k), int(x0*k):int(x1*k)].reshape(-1,3)
        v=t.max(1); s=(v-t.min(1))/np.maximum(v,1e-6)
        hot=t[v>np.percentile(v,99)]; col=t[(v>np.percentile(v,95))&(s>0.25)]
        bg=px[int(90*k), int(16*k)]
        print(f"SHEET {path.split('/')[-3]}/{path.split('/')[-2]} {lab}: cores {hx(np.median(hot,0))} seams {hx(np.median(col,0)) if len(col) else '-'} (n={len(col)}) page {hx(bg)}")

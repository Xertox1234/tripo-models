import bpy, numpy as np
M="/Users/williamtower/projects/tripo-models/characters/"
def l2s(c):
    c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)
def hx(c): return "#"+"".join(f"{int(round(x*255)):02X}" for x in c)
for name,f,brief in [("alto2","alto2/export/app/robot-emissive.webp","#FFB347"),("orb2","orb2/export/app/orb-emissive.webp","#C41E3A"),("shard2","shard2/export/app/shard-emissive.webp","cyan"),("joe","joe/export/app/joe-emissive.webp","silver")]:
    im=bpy.data.images.load(M+f); px=np.array(im.pixels[:],dtype=np.float32).reshape(-1,4)[:,:3]  # linear
    on=px[px.max(1)>0.2]; med=np.median(on,0)
    print(f"GLOW {name}: brief {brief}; texture {hx(l2s(med))}; x1.8 clipped {hx(l2s(med*1.8))}; brightest-quartile {hx(l2s(np.percentile(on,75,axis=0)*1.8))}; n={len(on)}")

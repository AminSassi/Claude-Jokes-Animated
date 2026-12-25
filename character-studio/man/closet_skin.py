"""Adds the skin that shows at wide collars and long sleeves to the man's closet: python closet_skin.py  (run in old/ : needs neck.py, glbio.py)"""
import sys,io; sys.path.insert(0,'.'); import neck,json,numpy as np; from glbio import *; from PIL import Image
J=json.load(open('../build/joints.json'))['J']; B=Glb('../models/man.glb'); c=[]
for t in 'RL':
    p=next(p for n,m,p in B.prims() if m=='Skin_Face'+t); P=B.acc(p['attributes']['POSITION']); u=B.acc(p['attributes']['TEXCOORD_0'])[(P[:,1]<1.44)]; i=next(i for i in B.j['images'] if i.get('name')=='Face'+t+'_Color'); I=np.asarray(Image.open(io.BytesIO(bytes(B.bv(i['bufferView'])))).convert('RGB'),np.float32)/255; h,w=I.shape[:2]; c.append(I[(u[:,1]*(h-1)).astype(int).clip(0,h-1),(u[:,0]*(w-1)).astype(int).clip(0,w-1)])
tone=((np.r_[*c]+.055)/1.055)**2.4; print('neck tone',tone.mean(0).round(3),'spread',tone.std(0).round(3))
G=Glb('orig/closet_man_before.glb'); assert not any(n.get('name')=='Skin_Neck' for n in G.N); neck.go(G,tone=tone.mean(0).tolist()); neck.wrists(G,J); print('MB',round(G.save('closet_man_new.glb'),1))

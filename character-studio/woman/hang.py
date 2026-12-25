# locks that do not hang like hair: a link pointing up, or a sharp kink between two links
import numpy as np
z=np.load('pony.npz'); P=np.load('pony_rest.npz')['P']; r=(P[:,1:]-P[:,:-1]).reshape(20,3); r/=np.linalg.norm(r,axis=1)[:,None]; o=[]
for n in z.files:
    if n=='_names': continue
    d=np.einsum('fkij,kj->fki',z[n][:,:,:3,:3],r).reshape(-1,5,4,3); up=d[...,2]; k=np.degrees(np.arccos(np.clip((d[:,:,1:]*d[:,:,:-1]).sum(-1),-1,1))).max(-1); q=np.unravel_index(up.argmax(),up.shape); kk=np.unravel_index(k.argmax(),k.shape); o.append((np.degrees(np.arcsin(up.max())),n,q,round(float((up.max((1,2))>.1).mean()),2),round(float(k.max())),kk))
for a in sorted(o,reverse=True): print(f'{a[1]:11s} highest link {a[0]:4.0f} deg up at frame {a[2][0]} lock {a[2][1]} link {a[2][2]} | frames with a rising lock {a[3]:.0%} | sharpest kink {a[4]} at frame {a[5][0]} lock {a[5][1]}')

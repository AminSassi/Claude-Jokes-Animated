import sys,numpy as np,glob; sys.argv=['x']
import w5_hair as h
from scipy.spatial import cKDTree
h.setup()
for n,f in (('Stand',30),('Sit',30),('Phone',60)):
    for q in glob.glob('moves_*.npz'):
        z=np.load(q)
        if n in z.files: A=z[n][f]
    S=h.surf(A); h.BV=(cKDTree(S[0]),S[0],S[0],S[1],1.); p=h.ap(A[h.H],h.P0.reshape(-1,3)).reshape(h.P0.shape); tw=np.zeros(20); R,u=h.frames(p,A,tw); o=h.P0[:,:-1].reshape(-1,3); c=p[:,:-1].reshape(-1,3)
    X=np.einsum('bij,nbj->nbi',R,h.HV[:,None]-o[None])+c[None]; x=(X*h.HW[:,:20,None]).sum(1)+h.HW[:,20:]*h.ap(A[h.H],h.HV); e,nn=h.sd(x,h.BV); dh,g=h.GH.at((x-A[h.H][:3,3])@A[h.H][:3,:3]); a=np.maximum(h.HL-e,0); b=np.maximum(h.HH-dh,0)
    print(n,'rest-shaped hair'); 
    for i in np.argsort(-np.maximum(a,b))[:6]: print('  lock',h.HK[i],'bone',h.HW[i,:20].argmax(),'head share %.2f'%h.HW[i,20],'rest pos',h.HV[i].round(3),'now',x[i].round(3),'body mm %.1f (wants %.1f has %.1f)'%(a[i]*1000,h.HL[i]*1000,e[i]*1000),'head mm %.1f'%(b[i]*1000), 'normal',nn[i].round(2))

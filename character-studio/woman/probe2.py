import sys,time,numpy as np,glob; sys.argv=['x']
import w5_hair as h
from multiprocessing import Pool
T_=[('ArmsFolded',30),('Talk',30),('Sit',30),('Stand',30),('Sneak',6),('Run',7),('Phone',60),('Kneel',100)]
def one(a):
    n,f=a; h.setup() if hasattr(h,'setup') else None; from scipy.spatial import cKDTree
    for q in glob.glob('moves_*.npz'):
        z=np.load(q)
        if n in z.files: A=z[n][min(f,len(z[n])-1)]
    S=h.surf(A); h.BV=(cKDTree(S[0]),S[0],S[0],S[1],1.); Rh=A[h.H][:3,:3]; r=[]
    for fw in (0,):
        p=h.ap(A[h.H],h.P0.reshape(-1,3)).reshape(h.P0.shape); G=np.tile([0,0,-1.],(5,1)); Fc=A[h.U][:3,:3]@np.array([0,-1.,0]); Lc=A[h.U][:3,:3]@np.array([1.,0,0])
        G[[0,4]]+=fw*Fc; G/=np.linalg.norm(G,axis=1)[:,None]; w=[.1,.26,.42,.52] if not fw else [.3,.6,.7,.7]
        for i in range(1,5):
            ww=np.full(5,[.1,.26,.42,.52][i-1]); ww[[0,4]]=w[i-1]; d=h.RU[:,i-1]@Rh.T*(1-ww)[:,None]+G*ww[:,None]; p[:,i]=p[:,i-1]+d/np.linalg.norm(d,axis=1)[:,None]*h.L[:,i-1][:,None]
        t=time.time(); q,tw,e=h.clear(p,A,np.zeros(20),40,.003); J=A[h.U]; c=(q[:,4]-J[:3,3])@J[:3,:3]
        r.append(f'{n:10s} fwd {fw} err {(e*1000).round(1).tolist()} s {time.time()-t:4.1f} | tips side/front(-)/up cm '+' '.join(f'{x*100:.0f}/{y*100:.0f}/{z_*100:.0f}' for x,y,z_ in c))
    return r
if __name__=='__main__':
    print('roots',np.round(h.P0[:,0],3).tolist(),'len',h.L.sum(1).round(3).tolist(),h.names[:20:4]); 
    with Pool(8) as p: [print('\n'.join(r)) for r in p.imap(one,T_)]

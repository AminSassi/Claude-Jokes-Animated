import sys,time,numpy as np,glob; sys.argv=['x']; t0=time.time()
import w5_hair as h
if __name__=='__main__':
    h.setup() if hasattr(h,'setup') else None; print('setup',round(time.time()-t0,1)); from scipy.spatial import cKDTree
    mv={}
    for f in glob.glob('moves_*.npz'):
        q=np.load(f); mv.update({n:q[n] for n in q.files if n in('Stand','ArmsFolded','Run','Sit','Push')})
    for n,f in (('Stand',97),('ArmsFolded',30),('Run',7),('Sit',22),('Push',35)):
        A=mv[n][f]; S=h.surf(A); h.BV=(cKDTree(S[0]),S[0],S[0],S[1],1.); Rh=A[h.H][:3,:3]; p=h.ap(A[h.H],h.P0.reshape(-1,3)).reshape(h.P0.shape); g=np.array([0,0,-1.])
        for i in range(1,5): d=h.RU[:,i-1]@Rh.T*(1-[.1,.26,.42,.52][i-1])+g*[.1,.26,.42,.52][i-1]; p[:,i]=p[:,i-1]+d/np.linalg.norm(d,axis=1)[:,None]*h.L[:,i-1][:,None]
        _,_,e0=h.strands(p,A,np.zeros(20)); t=time.time(); q,tw,e=h.clear(p,A,np.zeros(20),60,.003); dt=time.time()-t; d=np.diff(q,axis=1); d/=np.linalg.norm(d,axis=2)[...,None]
        X=h.strands(q,A,tw); ks=[]
        R,u_=h.frames(q,A,tw); print(n,'start err mm',round(e0*1000,1),'after',round(e*1000,1),'s',round(dt,2),'| kinks',np.degrees(np.arccos((d[:,1:]*d[:,:-1]).sum(2))).max(1).round(),'| up',d[...,2].max(1).round(2))
    import cProfile,pstats; pr=cProfile.Profile(); pr.enable(); h.clear(p,A,np.zeros(20),20,.0001); pr.disable(); pstats.Stats(pr).sort_stats('tottime').print_stats(9)

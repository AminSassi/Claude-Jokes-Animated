import sys,numpy as np; sys.path.insert(0,'../build'); import contact_audit as A
from scipy.spatial import cKDTree
mv,fr=sys.argv[1],int(sys.argv[2])
if __name__=='__main__':
    class NP:
        def __init__(s,*a): pass
        def __enter__(s): return s
        def __exit__(s,*a): pass
        def map(s,f,x,chunksize=1): return [None]*len(x)
    A.Pool=NP; A.load(sys.argv[3],sys.argv[6],sys.argv[7].split(',')); A.self_masks(); G=A.G; an=next(a for a in G.j['animations'] if a['name']==mv); t=fr/30; ov={}
    for c in an['channels']:
        if c['target']['path']=='weights': continue
        s=an['samplers'][c['sampler']]; ti=G.acc(s['input'])[:,0]; v=G.acc(s['output']); i=min(np.searchsorted(ti,t-1e-4),len(ti)-1); ov.setdefault(c['target']['node'],{})[c['target']['path']]=v[i]
    R=A.pose(A.world(ov)); P=np.concatenate([p for p,_ in R]); N=np.concatenate([n for _,n in R]); N/=np.linalg.norm(N,axis=1)[:,None]; L=np.concatenate([m['lab'] for m in A.MESH]); nm=np.concatenate([[m['name']]*len(m['lab']) for m in A.MESH]); jn=np.concatenate([m['jn'] for m in A.MESH]); RP=np.concatenate([p for p,_ in A.REST]); RN=np.concatenate([n for _,n in A.REST])
    ia,ib=np.nonzero(L==sys.argv[4])[0],np.nonzero(L==sys.argv[5])[0]; d,i=cKDTree(P[ib]).query(P[ia],k=3,distance_upper_bound=.05); ok=np.isfinite(d).all(1); ia,d,i=ia[ok],d[ok],i[ok]; e=((P[ia][:,None]-P[ib][i])*N[ib][i]).sum(2); dp=np.where((e<0).all(1)&(np.abs(e[:,0])>.6*d[:,0]),-e.max(1),0)*1000; o=np.argsort(-dp)[:14]
    print('deep points',(dp>8).sum(),'of',len(dp))
    for q in o: j=ib[i[q,0]]; print(round(dp[q],1),'hair bone',jn[ia[q]],'rest',RP[ia[q]].round(3),'| nearest',nm[j],jn[j],'rest',RP[j].round(3),'normal now',N[j].round(2),'dist mm',round(d[q,0]*1000,1),'pos',P[ia[q]].round(3))

"""Cloth that folds over itself: triangles whose outside turns inward in a move. python folds.py who [closet] ; prints per garment and move"""
import sys,numpy as np; sys.path.insert(0,'../build')
import contact_audit as A
from rayhit import meshes
from multiprocessing import Pool
def init(g): globals().update(g)
def nrm(V,F): return np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
MV=('Run','Jog','Push','Throw','Dance','ArmsFolded','Walk')
def clip(ai):
    A.G=G; an=G.j['animations'][ai]; ch=[(c['target']['node'],c['target']['path'],G.acc(an['samplers'][c['sampler']]['input'])[:,0],G.acc(an['samplers'][c['sampler']]['output']).astype(float)) for c in an['channels'] if c['target']['path']!='weights']; nf=int(round(max(t[-1] for *_,t,_ in ch)*30))+1; r={}
    for f in range(0,nf,3):
        ov={}
        for n,p,ti,v in ch: ov.setdefault(n,{})[p]=v[min(np.searchsorted(ti,f/30-1e-4),len(ti)-1)]
        W=A.world(ov)
        for k,(n,V,J,w,F,jj,ib) in enumerate(M):
            B=np.array([W[q] for q in jj])@ib; P=np.zeros_like(V); Q=np.zeros_like(V)
            for c in range(4): X=B[J[:,c]]; P+=w[:,c,None]*(np.einsum('nij,nj->ni',X[:,:3,:3],V)+X[:,:3,3]); Q+=w[:,c,None]*np.einsum('nij,nj->ni',X[:,:3,:3],VN[k])
            a=nrm(P,F); s=(a*Q[F].sum(1)).sum(1); bad=(s<0)&OK[k]; ar=np.linalg.norm(a,axis=1)/2*1e6*bad; o=r.setdefault(k,[0,0,np.zeros(len(F))]); o[2]=np.maximum(o[2],ar)
            if ar.sum()>o[0]: o[0],o[1]=ar.sum(),f
    return an['name'],r
def run(model,files):
    G=A.Glb(model); M=[m for m in meshes(G,G) if m[0].startswith(('Shirt','Trousers'))]
    for c in files: M+=[m for m in meshes(A.Glb(c),G) if m[0].startswith(('Top_','Bottom_'))]
    VN=[];OK=[]
    for n,V,J,w,F,jj,ib in M:
        k=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel(); a=nrm(V,F); q=np.zeros((k.max()+1,3)); [np.add.at(q,k[F[:,c]],a) for c in range(3)]; q=q[k]; VN.append(q/np.maximum(np.linalg.norm(q,axis=1),1e-12)[:,None]); OK.append((a*VN[-1][F].sum(1)).sum(1)>0)
    g=dict(G=G,M=M,VN=VN,OK=OK); R={}
    with Pool(min(5,A.workers(32)),initializer=init,initargs=(g,)) as P:
        for n,r in P.imap_unordered(clip,[i for i,a in enumerate(G.j['animations']) if a['name'] in MV]): R[n]=r
    return M,VN,R
if __name__=='__main__':
    M,VN,R=run(sys.argv[1],sys.argv[2:])
    for k,m in enumerate(M):
        T=np.max([r[k][2] for r in R.values()],0); c=m[1][m[4]].mean(1); top=sorted(((r[k][0],n,r[k][1]) for n,r in R.items()),reverse=True)[:4]
        ch=(c[:,1]>1.15)&(c[:,1]<1.4)&(np.abs(c[:,0])<.10)&(c[:,2]>.05); print(m[0],'| worst mm2:',[(round(float(a),1),n,f) for a,n,f in top],'| on the chest',round(float(T[ch].sum()),1),'mm2')

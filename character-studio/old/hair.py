"""White hair grown strand by strand: full at the sides and back, a few thin ones combed over the top. Longer, wilder brows. Returns arrays in glTF axes."""
import numpy as np; from scipy.spatial import cKDTree; from age import ss,ez
def grow(V,N,F,isear,seed=8):   # V,N in Blender axes: his aged skin
    rng=np.random.default_rng(seed); c=V[F].mean(1); ear=isear[F].any(1); et=cKDTree(V[isear]); ear|=et.query(c)[0]<.0035
    y,z=c[:,1],c[:,2]; ax=np.abs(c[:,0]); top=1.694-.95*np.clip(-y-.012,0,.1)+.008*np.sin(y*90)+rng.normal(0,.0045,len(y)); low=np.where(y>.045,1.560,np.where(y>-.02,1.585+(.045-y)*.35,1.612+(-.02-y)*.9))      # hairline above, nape and sideburn below
    side=ss(top-z,-.010,.022)*ss(z,low-.004,low+.012)*ss(y,-.062,-.040)*(~ear)*(z>1.54); thin=.055*ss(z,1.690,1.705)*ss(y,-.085,-.05)*(1-side)
    ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; w=ar*(side+thin); n=11500; f=rng.choice(len(F),n,p=w/w.sum()); b=rng.dirichlet([1,1,1],n); P=(V[F[f]]*b[:,:,None]).sum(1); Q=(N[F[f]]*b[:,:,None]).sum(1); Q/=np.linalg.norm(Q,axis=1)[:,None]; tp=thin[f]>side[f]
    d=np.where(tp[:,None],np.c_[.25*np.sign(P[:,0])+rng.normal(0,.35,n),.9+0*P[:,1],-.05+0*P[:,1]],np.c_[rng.normal(0,.16,n),.55+rng.normal(0,.15,n),-.85+0*P[:,1]]); d-=Q*(d*Q).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]
    ln=np.where(tp,rng.uniform(.022,.045,n),rng.uniform(.014,.027,n)*(.62+.38*ss(P[:,2],1.58,1.66))); lift=np.where(tp,rng.uniform(.0004,.0014,n),rng.uniform(.0018,.0068,n)*(.45+.55*ss(P[:,2],1.57,1.64))); K=6; V0,N0=V,N; V=V[~isear]; N=N[~isear]; t=cKDTree(V); pts=[P-Q*.0008]; dr=d*np.where(tp,1.,.45)[:,None]+Q*np.where(tp,.12,.9)[:,None]; dr/=np.linalg.norm(dr,axis=1)[:,None]; q=P.copy(); curl=rng.normal(0,.22,(n,3))
    for k in range(1,K):
        q=q+dr*(ln/(K-1))[:,None]; _,i=t.query(q,k=4); s=V[i].mean(1); m=N[i].mean(1); m/=np.linalg.norm(m,axis=1)[:,None]; hgt=((q-s)*m).sum(1); goal=lift*np.sin(np.pi*min(1,k/(K-1)*.62+.18)); q=q+m*((goal-hgt)*(.75 if k>1 else .3))[:,None]; pts.append(q.copy()); g=d-m*(d*m).sum(1)[:,None]+curl*(k/(K-1)); dr=.35*dr+.65*g/np.linalg.norm(g,axis=1)[:,None]; dr/=np.linalg.norm(dr,axis=1)[:,None]
    pts=np.array(pts); wd=np.where(tp,rng.uniform(.00022,.00036,n),rng.uniform(.00034,.00062,n)); VV=np.empty((n,K,2,3)); NN=np.empty_like(VV); CC=np.empty((n,K,2,4)); g0=np.where(tp,.93,rng.uniform(.62,.96,n)*(.86+.14*rng.random(n))); warm=rng.uniform(0,.05,n)
    for k in range(K):
        tg=pts[min(k+1,K-1)]-pts[max(k-1,0)]; _,i=t.query(pts[k]); m=N[i]; sd=np.cross(tg,m); sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-12; ww=(wd*(1-.8*(k/(K-1))**2))[:,None]
        for j,s_ in ((0,-1),(1,1)): VV[:,k,j]=pts[k]+sd*ww*s_/2; e=m+.55*sd*s_; NN[:,k,j]=e/np.linalg.norm(e,axis=1)[:,None]
        sh=(.62+.38*k/(K-1)); CC[:,k,:]=np.c_[g0*sh,g0*sh*(1-warm*.6),g0*sh*(1-warm*1.6),np.ones(n)][:,None,:]
    o=np.arange(n)[:,None,None]*K*2; k=np.arange(K-1)[None,:,None]*2; T=(o+k+np.array([0,1,3,0,3,2])[None,None]).reshape(-1,3); keep=np.array([et.query(pts[k])[0] for k in range(K)]).min(0)>.0022; T=T.reshape(n,-1,3)[keep].reshape(-1,3); _,iv=np.unique(T,return_inverse=True); us=np.unique(T); T=iv.reshape(-1,3); return VV.reshape(-1,3)[us],NN.reshape(-1,3)[us],CC.reshape(-1,4)[us],T
def brows(P,seed=4):   # 12 points a hair, root first
    rng=np.random.default_rng(seed); h=P.reshape(-1,12,3).copy(); r=h[:,:2].mean(1); k=rng.uniform(1.15,1.75,len(h)); e=(np.arange(12)//2/5.)[None,:,None]; h=r[:,None]+(h-r[:,None])*k[:,None,None]; h[:,:,2]+=0; h+=e**1.5*np.c_[np.zeros(len(h)),-rng.uniform(.0006,.0032,len(h)),-rng.uniform(-.0004,.0022,len(h))][:,None]; mid=(h[:,::2]+h[:,1::2])/2; w=(h[:,1::2]-h[:,::2])/2*1.25; h[:,::2]=mid-w; h[:,1::2]=mid+w; return h.reshape(-1,3)

"""Short white set curls, grown strand by strand: every curl is a small roll that rises from the scalp, goes over and tucks under. Thin old brows. Blender axes."""
import numpy as np; from scipy.spatial import cKDTree; from age import ss,ez,hairline
def grow(V,N,F,isear,V0,seed=21):   # V,N: her aged skin; V0: the same points before ageing (the hairline is drawn there)
    rng=np.random.default_rng(seed); c=V[F].mean(1); c0=V0[F].mean(1); ear=isear[F].any(1); et=cKDTree(V[isear]); ed=et.query(c)[0]; hl=hairline(c0)
    ok=(hl>.001)&(~ear)&(ed>.004)&(c0[:,2]>1.585); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2*ok
    cand=rng.choice(len(F),16000,p=ar/ar.sum()); P=c[cand]; keep=[]; T=None   # roots spread evenly
    gap=.0098; grid={}
    for i,p in enumerate(P):
        k=tuple((p//gap).astype(int)); 
        if any(np.linalg.norm(P[j]-p)<gap for a in (-1,0,1) for b in (-1,0,1) for d in (-1,0,1) for j in grid.get((k[0]+a,k[1]+b,k[2]+d),())): continue
        grid.setdefault(k,[]).append(i); keep.append(i)
    R=cand[np.array(keep)]; nc=len(R); sk=~isear; t=cKDTree(V[sk]); VS,NS=V[sk],N[sk]; sm=lambda q,k=24:(lambda n:n/np.linalg.norm(n,axis=-1)[...,None])(NS[t.query(q,k=k)[1]].mean(-2))
    p=c[R]; n=sm(p,60); crown=np.array([0,.020,1.775]); f=p-crown+np.c_[np.zeros(nc),-.012*ss(-p[:,1],.02,.10),np.zeros(nc)]; f-=n*(f*n).sum(1)[:,None]; f/=np.linalg.norm(f,axis=1)[:,None]+1e-9
    a=np.cross(n,f); w=rng.normal(0,.62,nc); f=f*np.cos(w)[:,None]+a*np.sin(w)[:,None]; a=np.cross(n,f)
    edge=ss(hairline(c0[R]),.004,.030); near=ss(ed[R],.006,.030); low=ss(p[:,2],1.60,1.66); back=ss(p[:,1],.045,.070); r=(.0046+.0050*edge*near*(.50+.50*low))*rng.uniform(.88,1.14,nc)*(1-.30*back); wid=(.0072+.0045*edge)*rng.uniform(.85,1.2,nc); tone=rng.uniform(.80,1.,nc); ph=rng.uniform(-.25,.25,nc); lay=rng.uniform(.0004,.0026,nc)
    S=66; K=10; m=nc*S; g=np.repeat(np.arange(nc),S); u=np.tile(np.linspace(-1,1,S),nc)+rng.normal(0,.11,m); root=p[g]+a[g]*(u*wid[g])[:,None]; _,i=t.query(root); root=VS[i]+NS[i]*-.0006; rr=r[g]*(1-.10*u**2)*rng.uniform(.76,1.06,m); end=rng.uniform(4.2,6.3,m); drift=rng.normal(0,.0021,m); C0=root+n[g]*(rr+lay[g])[:,None]; pts=[];nor=[]
    for k in range(K):
        q=k/(K-1); th=q*end+ph[g]*q; sh=rr*(1-.42*q**1.6); d=-n[g]*np.cos(th)[:,None]-f[g]*np.sin(th)[:,None]*-1.   # rises on the far side, falls toward the face and neck
        x=C0+d*sh[:,None]+f[g]*(.0030*q)+a[g]*(np.sin(th*1.0+u*2)*.0009+drift*q)[:,None]; x[:]=x if k else root; dd,ii=t.query(x); s=((x-VS[ii])*NS[ii]).sum(1); x=x+NS[ii]*np.maximum(0,.0008-s)[:,None]*(k>0); pts.append(x); e=.80*d+.30*n[g]; nor.append(e/np.linalg.norm(e,axis=1)[:,None])
    pts=np.array(pts); nor=np.array(nor); wd=rng.uniform(.00030,.00056,m); VV=np.empty((m,K,2,3)); NN=np.empty_like(VV); CC=np.empty((m,K,2,4)); base=tone[g]*rng.uniform(.93,1.03,m)*(1-.10*np.abs(u)**3); warm=rng.uniform(0,.045,m)
    for k in range(K):
        tg=pts[min(k+1,K-1)]-pts[max(k-1,0)]; sd=np.cross(tg,nor[k]); sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-12; ww=(wd*(1-.75*(k/(K-1))**3))[:,None]
        for j,s_ in ((0,-1),(1,1)): VV[:,k,j]=pts[k]+sd*ww*s_/2; e=nor[k]+.35*sd*s_; NN[:,k,j]=e/np.linalg.norm(e,axis=1)[:,None]
        q=k/(K-1); hgt=np.clip(((pts[k]-root)*n[g]).sum(1)/(2*r[g]),0,1); sh=base*(.68+.32*hgt**.7)*(1-.16*ss(q,.7,1.)); CC[:,k,:]=np.c_[sh*.95,sh*(.95-warm*.5),sh*(.94-warm*1.3),np.ones(m)][:,None,:]
    good=np.array([et.query(pts[k])[0] for k in range(K)]).min(0)>.0022; o=np.arange(m)[:,None,None]*K*2; k=np.arange(K-1)[None,:,None]*2; T=(o+k+np.array([0,1,3,0,3,2])[None,None])[good].reshape(-1,3); us,iv=np.unique(T,return_inverse=True); print('curls',nc,'hairs',int(good.sum()),'triangles',len(T)); return VV.reshape(-1,3)[us],NN.reshape(-1,3)[us],CC.reshape(-1,4)[us].clip(0,1),iv.reshape(-1,3)
def brows(P,seed=4):   # thinner, a little shorter
    rng=np.random.default_rng(seed); h=P.reshape(-1,12,3).copy(); gone=rng.random(len(h))<.34; mid=(h[:,::2]+h[:,1::2])/2; w=(h[:,1::2]-h[:,::2])/2*.9; r=mid[:,:1]; mid=r+(mid-r)*rng.uniform(.75,1.05,len(h))[:,None,None]; mid[gone]=mid[gone][:,:1]; w[gone]=0; h[:,::2]=mid-w; h[:,1::2]=mid+w; return h.reshape(-1,3)

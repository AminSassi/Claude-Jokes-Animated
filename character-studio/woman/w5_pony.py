# Swings the ponytail through every move: a hanging chain of five points tied to the head, kept out of her back, head and the floor.
import numpy as np,glob
z=np.load('pony_rest.npz'); P0,C=z['P'],z['C']; c=np.load('collider.npz'); order=[str(b) for b in c['order']]; H,U=order.index('head'),order.index('upperchest'); L=np.linalg.norm(np.diff(P0,axis=0),axis=1); co=c['co']
# her back as a height profile (rest pose), 12 mm of cloth and collar on top
zz=np.arange(1.10,1.62,.01); m=np.abs(co[:,0])<.06; yb=np.array([co[m&(np.abs(co[:,2]-q)<.012)&(co[:,1]<.2),1].max() for q in zz])+.012; RAD=np.array([0,.020,.022,.017,.008])
ap=lambda M,p:M[:3,:3]@p+M[:3,3]
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); k=a@b
    if k<-.9999: return np.diag([1,-1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+k)
def collide(p,Mu,Mh,rep=None):
    Iu=np.linalg.inv(Mu)
    for i in range(2,5):
        q=ap(Iu,p[i]); lim=np.interp(q[2],zz,yb)+RAD[i]
        if 1.10<q[2]<1.60 and abs(q[0])<.17 and q[1]<lim and q[1]>-.12: q[1]=lim; p[i]=ap(Mu,q)
        d=p[i]-ap(Mh,C); n=np.linalg.norm(d); R=.098+RAD[i]
        if n<R: p[i]=ap(Mh,C)+d/n*R
        p[i,2]=max(p[i,2],.004+RAD[i])
def sim(A,loop):
    T=len(A); sub=8; dt=1/30/sub; g=np.array([0,0,-9.8]); p=np.array([ap(A[0,H],q) for q in P0]); v0=p.copy(); out=[]; seq=[('w',0)]*40+[('m',f) for _ in range(3 if loop else 1) for f in range(T-(1 if loop else 0))]+([('m',0)] if loop else [])
    prev=A[0]
    for kind,f in seq:
        for s in range(sub):
            t=(s+1)/sub; Mh=prev[H]*(1-t)+A[f,H]*t; Mu=prev[U]*(1-t)+A[f,U]*t; tgt=np.array([ap(Mh,q) for q in P0]); n=p+(p-v0)*.985+g*dt*dt; v0=p.copy(); p=n; stiff=np.array([1,1,.030,.012,.006]); rel=tgt-tgt[0]
            p=p+(tgt-p)*stiff[:,None]; p[0],p[1]=tgt[0],p[1]
            for _ in range(6):
                for i in range(1,5):
                    d=p[i]-p[i-1]; l=np.linalg.norm(d); e=(l-L[i-1])/l
                    if i==1: p[1]-=d*e
                    else: p[i-1]+=d*e*(.5 if i>2 else 0); p[i]-=d*e*(.5 if i>2 else 1)
                collide(p,Mu,Mh)
            for i in range(1,5): d=p[i]-p[i-1]; p[i]=p[i-1]+d/np.linalg.norm(d)*L[i-1]
        prev=A[f]
        if kind=='m': out.append(p.copy())
    if loop:
        Q=np.array(out[-T:]); a=out[-T-(T-1):-(T-1)] if len(out)>=2*T else None; w=np.clip((np.arange(T)-(T-9))/8,0,1)[:,None,None]; Q=Q*(1-w)+w*(Q[0][None]+(Q-Q[-1][None])*0+(np.zeros_like(Q))) if False else Q-(np.linspace(0,1,T)[:,None,None]*(Q[-1]-Q[0])[None]); return Q
    return np.array(out[-T:])
def mats(A,Q):
    T=len(A); M=np.zeros((T,4,4,4)); M[...,3,3]=1
    for f in range(T):
        Rh=A[f,H][:3,:3]
        for i in range(4): d0=Rh@(P0[i+1]-P0[i]); R=rot(d0,Q[f,i+1]-Q[f,i])@Rh; M[f,i,:3,:3]=R; M[f,i,:3,3]=Q[f,i]-R@P0[i]
    return M
if __name__=='__main__':
    import json; meta={}; [meta.update(json.load(open(f))['meta']) for f in sorted(glob.glob('moves_*.json'))]; res={}; bad=[]; clips={}
    for f in sorted(glob.glob('moves_*.npz')):
        q=np.load(f); clips.update({n:q[n] for n in q.files if '|' not in n})
    from concurrent.futures import ThreadPoolExecutor
    for n,A in clips.items():
        Q=sim(A,meta[n]['loop']); res[n]=mats(A,Q); worst=0; 
        for t in range(len(A)):
            Iu=np.linalg.inv(A[t,U])
            for i in range(2,5):
                r=ap(Iu,Q[t,i])
                if 1.10<r[2]<1.60 and abs(r[0])<.17 and r[1]>-.12: worst=max(worst,np.interp(r[2],zz,yb)+RAD[i]*.6-r[1])
        tip=Q[:,4]-np.array([ap(M,P0[4]) for M in A[:,H]]); bad.append((n,round(worst*1000,1),round(np.linalg.norm(tip,axis=1).max()*100,1),round(np.abs(np.diff(Q[:,4],axis=0)).max()*100,1),round(float(Q[...,2].min())*100,1),round(np.abs(Q[0]-Q[-1]).max()*1000,1) if meta[n]['loop'] else '-'))
    np.savez_compressed('pony.npz',**res); print('move, into back mm, tip swing cm, fastest cm/frame, lowest cm, loop seam mm')
    for b in bad: print(*b)

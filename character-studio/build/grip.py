# Grip solver. Works in the hand's rest space, so whatever it solves stays exact in any arm pose.
# Each finger joint closes until the finger's own skin touches the object, then stops there.
from common import *
def T(v): m=np.eye(4); m[:3,3]=v; return m
def Rv(ax,deg):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); m=np.eye(4); m[:3,:3]=np.array(Matrix.Rotation(math.radians(deg),3,Vector(ax))); return m
def about(h,ax,deg): return T(h)@Rv(ax,deg)@T(-np.asarray(h))
def ap(M,p): return p@M[:3,:3].T+M[:3,3]
unit=lambda v:np.asarray(v)/np.linalg.norm(v)
class Obj:
    """union of primitives in a local frame F (4x4): ('cyl',r0,r1,z0,z1) ('box',c,half,round) ('ell',rx,ry,z0,z1)"""
    def __init__(s,F,prims): s.F=F; s.Fi=np.linalg.inv(F); s.pr=prims
    def d(s,p):
        q=ap(s.Fi,p); o=np.full(len(q),9.)
        for k in s.pr:
            if k[0]=='cyl':
                _,r0,r1,z0,z1=k; t=np.clip((q[:,2]-z0)/(z1-z0),0,1); a=np.hypot(q[:,0],q[:,1])-(r0+(r1-r0)*t); b=np.maximum(z0-q[:,2],q[:,2]-z1); v=np.where((a>0)&(b>0),np.hypot(a,b),np.maximum(a,b))
            elif k[0]=='tor': _,Rm,rm=k; v=np.hypot(np.hypot(q[:,0],q[:,1])-Rm,q[:,2])-rm
            elif k[0]=='ell':
                _,rx,ry,z0,z1=k; rho=np.hypot(q[:,0]/rx,q[:,1]/ry); a=(rho-1)*np.hypot(q[:,0],q[:,1])/np.maximum(rho,1e-6); a=np.where(rho<1e-3,-min(rx,ry),a); b=np.maximum(z0-q[:,2],q[:,2]-z1); v=np.where((a>0)&(b>0),np.hypot(a,b),np.maximum(a,b))
            else:
                _,c,h,rd=k; e=np.abs(q-np.array(c))-(np.array(h)-rd); v=np.linalg.norm(np.maximum(e,0),axis=1)+np.minimum(e.max(1),0)-rd
            o=np.minimum(o,v)
        return o
class Hand:
    def __init__(s,side,J,co,W,G,nailn):
        s.s=side; s.J=J; s.G=G; j=lambda n:J[n+side]; s.W0=j('wrist'); mc=np.mean([j(n+'1') for n in FING[1:]],0); s.mc=mc
        s.f=unit(mc-s.W0); a=j('index1')-j('pinky1'); s.a=unit(a-s.f*(a@s.f))         # a: towards the thumb side
        pn=np.cross(s.f,s.a); s.p=pn if pn@np.mean([-nailn[n+side] for n in FING[1:]],0)>0 else -pn   # p: out of the palm
        names=['hand.'+side]+[f'{n}{i}.{side}' for n in FING for i in (1,2,3)]; s.names=names; w=W[:,[G[n] for n in names]]; keep=w.sum(1)>.5; s.co=co[keep]; w=w[keep]; s.w=w/w.sum(1)[:,None]; s.dom=s.w.argmax(1); s.ax={}; s.nail={n:nailn[n+side] for n in FING}
        for n in FING:
            for i in (1,2,3):
                d=unit(j(f'{n}{i+1}')-j(f'{n}{i}')); s.ax[n,i]=unit(np.cross(d,-nailn[n+side]))
            if n!='thumb': m=unit(sum(s.ax[n,i] for i in (1,2,3))); s.ax.update({(n,i):m for i in (1,2,3)})
        s.R={}   # local rotations (4x4 about the joint) per bone
    def D(s,R=None):
        R=s.R if R is None else R; M={'hand.'+s.s:np.eye(4)}
        for n in FING:
            m=np.eye(4)
            for i in (1,2,3):
                b=f'{n}{i}.{s.s}'; m=m@R.get(b,np.eye(4)); M[b]=m
        return M
    def skin(s,idx,R=None):
        M=s.D(R); p=np.c_[s.co[idx],np.ones(len(idx))]; o=np.zeros((len(idx),3))
        for k,n in enumerate(s.names):
            w=s.w[idx,k]
            if w.any(): o+=w[:,None]*(p@M[n][:3].T)
        return o
    def bone(s,n,i): return f'{n}{i}.{s.s}'
    def flex(s,n,i,deg): s.R[s.bone(n,i)]=about(s.J[f'{n}{i}{s.s}'],s.ax[n,i],deg)
    def ids(s,n,i): ks=[s.names.index(s.bone(n,k)) for k in range(i,4)]; return np.nonzero(np.isin(s.dom,ks))[0]
    def seat(s,make,lo=0,hi=.09,tol=.0004):   # move the object along the palm normal until it rests on the palm
        for n in FING[1:]:
            for i,q in ((1,-6),(2,-8),(3,-3)): s.flex(n,i,q)
        th=[s.names.index(s.bone('thumb',i)) for i in (1,2,3)]; free=s.w[:,th].sum(1)<.12   # palm and the finger roots, not the thumb
        p=s.skin(np.nonzero(free)[0])
        for _ in range(22):
            m=(lo+hi)/2
            if make(m).d(p).min()<-tol: lo=m
            else: hi=m
        return make(hi)
    def close(s,obj,fingers=FING[1:],lim=(80,95,60),start=(-6,-8,-3),tol=.0004,only=None):
        ang={}
        for n in fingers:
            for i in (1,2,3): s.flex(n,i,start[i-1]); ang[n,i]=start[i-1]
            for i in (1,2,3):
                idx=s.ids(n,i); idx=idx[::max(1,len(idx)//700)]; a=start[i-1]; mx=(only or {}).get(n,lim)[i-1]
                for st in (6,2,.5):
                    while a+st<=mx:
                        s.flex(n,i,a+st)
                        if obj.d(s.skin(idx)).min()<-tol: break
                        a+=st
                    s.flex(n,i,a)
                ang[n,i]=a
        return ang
    def thumb(s,obj,seed=1,want=None,n_iter=2600):  # search thumb pose: pad pressed flat on the object, nothing inside it, nothing inside other fingers
        n='thumb'; j=[s.J[f'thumb{i}{s.s}'] for i in (1,2,3,4)]; idx=s.ids(n,1); idx=idx[::max(1,len(idx)//420)]; tipn=s.names.index(s.bone(n,3)); tip=np.nonzero(s.dom==tipn)[0]; nl=s.nail[n]; pad=tip[((s.co[tip]-s.co[tip].mean(0))@nl)<-.0035]; pad=pad[::max(1,len(pad)//60)]
        d0=unit(j[1]-j[0]); e1=s.ax[n,1]; e2=unit(np.cross(d0,e1)); rng=np.random.default_rng(seed); oth=np.concatenate([s.ids(m,1) for m in ('index','middle')]); oth=s.skin(oth[::12])
        def build(x):
            R=dict(s.R); R[s.bone(n,1)]=T(j[0])@Rv(e1,x[0])@Rv(e2,x[1])@Rv(d0,x[2])@T(-j[0]); R[s.bone(n,2)]=about(j[1],s.ax[n,2],x[3]); R[s.bone(n,3)]=about(j[2],s.ax[n,3],x[4]); return R
        def cost(x):
            R=build(x); d=obj.d(s.skin(idx,R)); P=s.skin(pad,R); dp=obj.d(P); c=P.mean(0); eps=1e-3; g=np.array([(obj.d((c+e)[None])-obj.d((c-e)[None]))[0] for e in np.eye(3)*eps])/(2*eps); nn=s.D(R)[s.bone(n,3)][:3,:3]@nl
            pen=max(0,-d.min()-.0004); t_=s.skin(tip[::9],R); gap=np.sqrt(((t_[:,None]-oth[None])**2).sum(-1)).min(); cst=pen*9000+abs(dp.min())*900+max(0,np.median(dp)-.0015)*500+(1-g@nn)*1.4+max(0,.0025-gap)*1500+.00035*(x[0]**2*.6+x[1]**2+x[2]**2+x[3]**2*.6+x[4]**2*.6)
            if want is not None: cst+=np.linalg.norm(c-want)*60
            return cst
        lo=np.array([-35,-45,-35,-10,-10]); hi=np.array([50,45,45,55,60]); X=rng.uniform(lo,hi,(n_iter//2,5)); C=np.array([cost(x) for x in X]); o=np.argsort(C)[:6]; best=(9e9,None)
        for k in o:
            x=X[k].copy(); c=C[k]; sg=10.
            for _ in range(n_iter//12):
                y=np.clip(x+rng.normal(0,sg,5),lo,hi); cy=cost(y)
                if cy<c: x,c=y,cy
                else: sg=max(.25,sg*.985)
            if c<best[0]: best=(c,x)
        s.R=build(best[1]); return best

# Swings her loose hair through every move: five hanging chains tied to the head, kept out of her shoulders, back, chest, head, arms and the floor.
import os; [os.environ.setdefault(k,"1") for k in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS")]   # one thread per move
import sys as _s; _s.path.insert(0,'../build'); import fullspeed
import numpy as np,glob,json,sys,math
EFF=float(os.environ.get('EFFORT','1'))
from multiprocessing import Pool
z=np.load('pony_rest.npz'); P0,C,names=z['P'],z['C'],[str(n) for n in z['names']]; c=np.load('collider.npz'); order=[str(b) for b in c['order']]; H,U=order.index('head'),order.index('upperchest'); UA=[order.index('upperarm.'+q) for q in 'LR']; J={k:np.array(v) for k,v in json.load(open('joints.json'))['J'].items()}; co,W,F=c['co'],c['W'],c['F']; _s=np.load('cloth_Shirt.npz'); _i=[[str(q) for q in _s['order']].index(b) for b in order]; F=np.r_[np.asarray(F),_s['F']+len(co)]; NB=len(co); co=np.r_[co,_s['V']]; W=np.r_[W,_s['W'][:,_i]]; L=np.linalg.norm(np.diff(P0,axis=1),axis=2)
STIFF=np.array([1,.14,.045,.018,.009])[None,:,None]
class Grid:   # signed distance to a rigid part of the body
    def __init__(s,sel,lo,hi,h=.008):
        from scipy.spatial import cKDTree
        n=np.zeros_like(co); Q=np.asarray(F); t=np.cross(co[Q[:,1]]-co[Q[:,0]],co[Q[:,2]]-co[Q[:,0]]); [np.add.at(n,Q[:,k],t) for k in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; P,N=co[sel],n[sel]; s.lo,s.h=np.array(lo),h; s.n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; g=np.stack(np.meshgrid(*[np.arange(k) for k in s.n],indexing='ij'),-1).reshape(-1,3)*h+s.lo; d,i=cKDTree(P).query(g,k=4,workers=1); w=1/(d+1e-4); e=((g[:,None]-P[i])*N[i]).sum(2); sg=(e*w).sum(1)/w.sum(1); s.D=np.where(sg<0,np.maximum(sg,-d[:,0]),np.maximum(sg,d[:,0]*.9)).reshape(s.n)
    def at(s,p):   # value and gradient
        q=(p-s.lo)/s.h; ins=((q>=1)&(q<s.n-2)).all(-1); q=np.clip(q,1,s.n-2.001); i=q.astype(int); f=q-i; v=0; g=np.zeros(p.shape)
        for a in (0,1):
            for b in (0,1):
                for e in (0,1):
                    x=s.D[i[...,0]+a,i[...,1]+b,i[...,2]+e]; wx,wy,wz=[(f[...,k] if t else 1-f[...,k]) for k,t in enumerate((a,b,e))]; v=v+x*wx*wy*wz; g[...,0]+=x*(1 if a else -1)*wy*wz; g[...,1]+=x*wx*(1 if b else -1)*wz; g[...,2]+=x*wx*wy*(1 if e else -1)
        return np.where(ins,v,1.),g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
arm=W[:,[i for i,b in enumerate(order) if b[:-2] in ('upperarm','forearm','hand','twist') or b[:-3] in ('thumb','index','middle','ring','pinky')]].sum(1); hd=W[:,H]
def rest_hair():   # real strands from the finished hair: a spread of points per bone, taken from the side that faces her body
    import struct
    b=open('rest.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(k):
        a=g['accessors'][k]; v=g['bufferViews'][a['bufferView']]; d=np.dtype({5121:np.uint8,5123:np.uint16,5126:np.float32}[a['componentType']]); c=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c; x=np.ndarray((a['count'],c),d,B,o,(st,d.itemsize)).astype(float); return x/np.iinfo(d).max if a.get('normalized') else x
    V=[];Wt=[]
    for nd in g['nodes']:
        if nd.get('name')=='Hair' and 'skin' in nd:
            jn=[g['nodes'][k]['name'].replace('.','') for k in g['skins'][nd['skin']]['joints']]; key=[q.replace('.','') for q in names]
            for p in g['meshes'][nd['mesh']]['primitives']:
                v=acc(p['attributes']['POSITION']); jt=acc(p['attributes']['JOINTS_0']).astype(int); w=acc(p['attributes']['WEIGHTS_0']); w4=np.zeros((len(v),21))
                for c in range(4): np.add.at(w4,(np.arange(len(v)),np.array([key.index(jn[q]) if jn[q] in key else 20 for q in jt[:,c]])),w[:,c])
                V.append(np.c_[v[:,0],-v[:,2],v[:,1]]); Wt.append(w4)
    return np.concatenate(V),np.concatenate(Wt)
def surf(A):   # her real clothes and skin in this pose
    M=A[SO]; P=np.einsum('nk,nkij,nj->ni',SW,M,SV); N=np.einsum('nk,nkij,nj->ni',SW,M[:,:,:3,:3],SN); return P[:,:3],N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def sd(p,B):   # signed distance to the posed surface, B=(tree, points before, points now, normals, share)
    T_,P0_,P1_,N_,t=B; sh=p.shape[:-1]; q=p.reshape(-1,3); d,i=T_.query(q,k=4,distance_upper_bound=.12); ok=np.isfinite(d).all(1); i=np.where(ok[:,None],i,0); d=np.where(ok[:,None],d,1.); d0=d[:,0]; w=1/(d+1e-3); w/=w.sum(1)[:,None]; X=P0_[i]*(1-t)+P1_[i]*t; e=(((q[:,None]-X)*N_[i]).sum(2)*w).sum(1); n=(N_[i]*w[:,:,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; e=np.where(ok&np.where(e<0,d0<-2.*e+.014,(e<.012)|(d0<.03)),e,1.); return e.reshape(sh),n.reshape(p.shape)
def setup():
    global GH,LT,LH,SV,SN,SW,SO,HV,HW,HL,HH,HK
    from scipy.spatial import cKDTree
    n=np.zeros_like(co); Q=np.asarray(F); t=np.cross(co[Q[:,1]]-co[Q[:,0]],co[Q[:,2]]-co[Q[:,0]]); [np.add.at(n,Q[:,k],t) for k in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
    sh=np.arange(len(co))>=NB; un_=cKDTree(co[sh]).query(co)[0]<.030; b_=np.nonzero(~sh)[0]; same=(n*n[b_][cKDTree(co[b_]).query(co)[1]]).sum(1)>.35; k=np.nonzero((sh&same|~sh&~un_)&(hd<.5)&(co[:,2]>.95)&(co[:,2]<1.54))[0]; _,u=np.unique(np.round(co[k]/.007).astype(int),axis=0,return_index=True); k=k[u]
    o=np.argsort(-W[k],axis=1)[:,:4]; w=np.take_along_axis(W[k],o,1); SW=w/w.sum(1)[:,None]; SO=o; SV=np.c_[co[k],np.ones(len(k))]; SN=n[k]
    GH=Grid(np.nonzero(hd>.4)[0],(-.16,-.24,1.46),(.16,.14,1.84)); B0=(cKDTree(co[k]),co[k],co[k],n[k],1.); LT=np.clip(sd(P0,B0)[0]-.001,.010,.024); LH=np.clip(GH.at(P0)[0]-.002,.003,.020)
    V,Wt=rest_hair(); e=sd(V,B0)[0]; rng=np.random.default_rng(3); pick=[]
    for b in range(20):
        c=np.nonzero(Wt.argmax(1)==b)[0]; c=c[rng.permutation(len(c))][:2500]; ch=[0]   # spread out
        d=np.linalg.norm(V[c]-V[c[0]],axis=1)
        for _ in range(min(47 if b%4==3 else 27,len(c)-1)): m=int(d.argmax()); ch.append(m); d=np.minimum(d,np.linalg.norm(V[c]-V[c[m]],axis=1))
        pick+=list(c[ch])
    pick=np.array(pick); HV=V[pick]; HW=Wt[pick]; HK=HW[:,:20].argmax(1)//4; HL=np.minimum(np.where(e[pick]>.9,.004,e[pick]-.0005),.004); HH=np.minimum(GH.at(HV)[0]-.001,.002)
ap=lambda M,p:p@M[:3,:3].T+M[:3,3]
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); k=a@b
    if k<-.9999: return np.diag([1,-1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+k)
def rots(a,b):   # shortest turns, many at once
    a=a/np.linalg.norm(a,axis=-1,keepdims=True); b=b/np.linalg.norm(b,axis=-1,keepdims=True); v=np.cross(a,b); k=np.maximum((a*b).sum(-1),-.999); K=np.zeros((len(a),3,3)); K[:,0,1]=-v[:,2];K[:,0,2]=v[:,1];K[:,1,0]=v[:,2];K[:,1,2]=-v[:,0];K[:,2,0]=-v[:,1];K[:,2,1]=v[:,0]; return np.eye(3)+K+K@K/(1+k)[:,None,None]
def axrot(u,a):   # turns about many axes
    K=np.zeros((len(u),3,3)); K[:,0,1]=-u[:,2];K[:,0,2]=u[:,1];K[:,1,0]=u[:,2];K[:,1,2]=-u[:,0];K[:,2,0]=-u[:,1];K[:,2,1]=u[:,0]; return np.eye(3)+np.sin(a)[:,None,None]*K+(1-np.cos(a))[:,None,None]*(K@K)
def frames(p,A,tw):
    Rh=A[H][:3,:3]; r=(P0[:,1:]-P0[:,:-1]).reshape(-1,3); d=(p[:,1:]-p[:,:-1]).reshape(-1,3); u=d/np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; return axrot(u,tw)@rots(r@Rh.T,d)@Rh,u
def strands(p,A,tw):   # push the chains until the real strands are clear too
    R,u_=frames(p,A,tw); o=P0[:,:-1].reshape(-1,3); c=p[:,:-1].reshape(-1,3)
    X=np.einsum('bij,nbj->nbi',R,HV[:,None]-o[None])+c[None]; x=(X*HW[:,:20,None]).sum(1)+HW[:,20:]*ap(A[H],HV); e,n=sd(x,BV); v=np.maximum(HL-e,0)[:,None]*n; M=A[H]; q=(x-M[:3,3])@M[:3,:3]; dh,g=GH.at(q); v=v+np.maximum(HH-dh,0)[:,None]*(g@M[:3,:3].T); v[:,2]=np.maximum(v[:,2],np.maximum(.005-x[:,2],0)); m=np.linalg.norm(v,axis=1); p=p.copy(); tw=tw.copy(); w0=HW[:,:20]
    for b in range(20):   # each bone answers for its own strands; the push goes to its lower end, a little to the upper
        k=np.nonzero((m>2e-4)&(w0[:,b]>.3))[0]
        if len(k): k=k[np.argsort(-m[k])[:3]]; u=v[k].mean(0); p[b//4,b%4+1]+=u*.8; p[b//4,b%4]+=u*(.35 if b%4 else 0)
        k=np.nonzero((m>2e-4)&(w0[:,b]>.3))[0]
        if len(k): a=u_[b]; q_=x[k]-c[b]; q_=q_-(q_@a)[:,None]*a; tw[b]=np.clip(tw[b]+.6*float((np.cross(q_,v[k])@a).sum()/max((q_**2).sum(),2e-4)),-1.4,1.4)   # and it rolls, so the lock lies flat on what it touches
    t=tw.reshape(5,4); t=t+.15*(np.c_[t[:,1:],t[:,-1:]]+np.c_[np.zeros(5),t[:,:-1]]-2*t); return p,t.reshape(-1),np.array([m[HK==k].max() for k in range(5)])
def collide(p,A):
    e,n=sd(p,BV); f=np.maximum(LT-e,0); f[:,0]=0; p=p+n*f[...,None]; M=A[H]; q=(p-M[:3,3])@M[:3,:3]; d,g=GH.at(q); f=np.maximum(LH-d,0); f[:,0]=0; p=p+(g*f[...,None])@M[:3,:3].T; p[...,2]=np.maximum(p[...,2],.016); return p
def lengths(p):
    for i in range(1,5): d=p[:,i]-p[:,i-1]; p[:,i]=p[:,i-1]+d/np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]*L[:,i-1][:,None]
    return p
BL=np.radians([62,26,26,26]); RU=(P0[:,1:]-P0[:,:-1])/L[...,None]
def bend(p,A):   # hair swings from the root and curves softly, it never folds
    for k in range(3):
        R=np.repeat(A[H][:3,:3][None],5,0); q=p.copy()
        for i in range(4):
            t=np.einsum('nij,nj->ni',R,RU[:,i]); d=p[:,i+1]-q[:,i]; d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; c=(t*d).sum(1); o=d-c[:,None]*t; ol=np.linalg.norm(o,axis=1); m=c<np.cos(BL[i]); d=np.where(m[:,None],np.cos(BL[i])*t+np.sin(BL[i])*o/np.maximum(ol,1e-9)[:,None],d); q[:,i+1]=q[:,i]+d*L[:,i][:,None]; R=rots(t,d)@R
        if k==2: return q
        a,b=p[:,4]-p[:,0],q[:,4]-q[:,0]; a=a/np.linalg.norm(a,axis=1)[:,None]; b=b/np.linalg.norm(b,axis=1)[:,None]; T_=rots(b,b+.7*(a-b)); p=q[:,:1]+np.einsum('nij,nkj->nki',T_,q-q[:,:1])   # what a fold wanted, the whole lock does
def clear(p,A,tw,n=40,tol=.004):   # out of her, strands included, keeping the lengths; every lock keeps its own best try
    be=np.full(5,9.); bp=p.copy(); bt=tw.copy().reshape(5,4); r=p[:,0].copy(); up=np.ones(5); last=0; bm=9.
    for it in range(n):
        q=p
        for _ in range(2): q=bend(lengths(collide(q.copy(),A)),A)
        q2,t2,e=strands(q,A,tw); b=e<be-1e-5; be=np.where(b,e,be); bp[b]=q[b]; bt[b]=tw.reshape(5,4)[b]
        if it>8: up=np.where(b,up,np.minimum(2.5,up*1.12))   # stuck: push harder
        s_=np.maximum(be,tol).sum()
        if s_<bm-.0002: bm=s_; last=it
        if be.max()<tol or it-last>9: break
        p=q+(q2-q)*up[:,None,None]; p[:,0]=r; p=lengths(p); tw=t2
    return bp,bt.reshape(-1),be
SIDE=np.array([-1,1,1,1,-1.])   # the front locks belong in front of the shoulders, the others behind
def ways(f,A,P0_,RD,g):   # five ways her hair could hang in this moment
    Rh=A[H][:3,:3]; U_=A[U][:3,:3]; fw=U_@np.array([0,1.,0]); dn=U_@np.array([0,0,-1.]); out=[]
    for w,bias,body in (((.10,.26,.42,.52),0,0),((.3,.6,.7,.7),.7,0),((0,0,0,0),0,0),((.3,.6,.8,.8),.35,1.5),((.2,.5,.75,.9),0,0)):
        G=np.tile(g,(5,1))+bias*SIDE[:,None]*fw+body*dn; G/=np.linalg.norm(G,axis=1)[:,None]; p=ap(A[H],P0.reshape(-1,3)).reshape(P0.shape)
        for i in range(1,5): d=RD[:,i-1]@Rh.T*(1-w[i-1])+G*w[i-1]; p[:,i]=p[:,i-1]+d/np.linalg.norm(d,axis=1)[:,None]*L[:,i-1][:,None]
        out.append(p)
    return out
def ugly(p,A,e):   # what a lock should not do, per lock: touch her, stick out sideways, lie on the wrong side of the shoulder, rise
    M=A[U]; c=(p-M[:3,3])@M[:3,:3]; h=A[H]; up=(np.diff(p,axis=1)[...,2]/L).max(1); lean=max(0.,-float(M[2,2])+.0)
    return np.maximum(e-.004,0)*1000+np.maximum(np.abs(c[:,2:,0]).max(1)-.155,0)*100+np.maximum(-c[:,4,1]*SIDE-.0,0)*40+np.maximum(up-.15,0)*6
def sim(a):   # no free physics: each frame she gets the shape her hair would hang in, then it follows through softly
    global BV
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter1d as g1
    n,A,loop=a; T=len(A); SF=[surf(m) for m in A]; TR=[cKDTree(q[0]) for q in SF]; md='wrap' if loop else 'nearest'; N=T-1 if loop else T
    c=np.array([ap(m,np.array([0,.02,1.62])) for m in A[:,H]])[:N]; c=g1(c,1.6,axis=0,mode=md); ac=(np.roll(c,-1,0)-2*c+np.roll(c,1,0))*900
    if not loop: ac[[0,-1]]=0
    ac=g1(ac,1.0,axis=0,mode=md); g=np.array([0,0,-9.8])-.25*ac; m_=np.linalg.norm(g,axis=1)[:,None]; g=g/np.maximum(m_,1e-6); g[:,2]=np.minimum(g[:,2],-.35); g/=np.linalg.norm(g,axis=1)[:,None]   # quick moves swing it, never lift it over her head
    SW_=np.array([.10,.26,.42,.52]); Q=np.zeros((T,)+P0.shape); TW=np.zeros((T,20)); left=np.zeros(T); RD=(P0[:,1:]-P0[:,:-1])/L[...,None]
    loc=lambda k,f:ap(A[f,H],((Q[k].reshape(-1,3)-A[k,H][:3,3])@A[k,H][:3,:3])).reshape(P0.shape); step=1 if N<40 else 2 if N<100 else 3; slow=False; ks=sorted(set(range(0,N,step))|{N-1}); C=[]
    look=lambda f:(TR[f],SF[f][0],SF[f][0],SF[f][1],1.)
    for f in ks:
        BV=look(f); c=[]
        for p in ways(f,A[f],P0,RD,g[f]): q,t,e=clear(p,A[f],np.zeros(20),30); c.append((q,t.reshape(5,4),e,ugly(q,A[f],e),((q.reshape(-1,3)-A[f,H][:3,3])@A[f,H][:3,:3]).reshape(q.shape)))
        C.append(c)
    nc=len(C[0]); order_=list(range(len(ks)))*(3 if loop else 1)   # for every lock the smoothest way through the good shapes
    for l in range(5):
        D=np.array([C[0][c][3][l] for c in range(nc)]); back=[]
        for a_,b_ in zip(order_[:-1],order_[1:]):
            X=np.array([C[a_][c][4][l,2:] for c in range(nc)]); Y=np.array([C[b_][c][4][l,2:] for c in range(nc)]); m=np.linalg.norm(X[:,None]-Y[None],axis=-1).max(-1)*100; T_=D[:,None]+np.maximum(m-1.2*step,0)*1.5+m*.15; back.append(T_.argmin(0)); D=T_.min(0)+np.array([C[b_][c][3][l] for c in range(nc)])
        w=[int(D.argmin())]
        for b_ in back[::-1]: w.append(int(b_[w[-1]]))
        w=w[::-1]; w=w[len(ks):2*len(ks)] if loop else w
        for k,(f,c) in enumerate(zip(ks,w)): Q[f][l]=C[k][c][0][l]; TW[f].reshape(5,4)[l]=C[k][c][1][l]
    RH,TH=A[:N,H,:3,:3],A[:N,H,:3,3]
    qk=np.einsum('tki,tnk->tni',RH[ks],Q[ks].reshape(len(ks),-1,3)-TH[ks][:,None]); a=np.searchsorted(ks,np.arange(N),'right')-1; a=np.clip(a,0,max(0,len(ks)-2)); k_=np.array(ks); w_=((np.arange(N)-k_[a])/np.maximum(k_[np.minimum(a+1,len(ks)-1)]-k_[a],1))[:,None]; b_=np.minimum(a+1,len(ks)-1); Q[:N]=(np.einsum('tij,tnj->tni',RH,qk[a]*(1-w_[...,None])+qk[b_]*w_[...,None])+TH[:,None]).reshape(Q[:N].shape); TW[:N]=TW[k_[a]]*(1-w_)+TW[k_[b_]]*w_
    for rnd,(s1,lag) in ((0,(1.4,.55)),(1,(.7,0.))):
        if slow and not rnd: continue   # follow through as seen from the head, smooth, and clear again
        q=np.einsum('tki,tnk->tni',RH,Q[:N].reshape(N,-1,3)-TH[:,None]); 
        if lag:
            y=q[-1 if loop else 0].copy(); o=np.zeros_like(q); w=np.repeat(np.array([0,.25,.6,.85,1.])[None],5,0).reshape(-1)[:,None]*lag
            for _ in range(2 if loop else 1):
                for f in range(N): y=y*w+q[f]*(1-w); o[f]=y
            q=o
        q=g1(q,s1,axis=0,mode=md); Q[:N]=(np.einsum('tij,tnj->tni',RH,q)+TH[:,None]).reshape(Q[:N].shape)
        TW[:N]=g1(TW[:N],1.5 if lag else .8,axis=0,mode=md)
        for f in range(N):
            if not rnd and f%2: continue   # only a rough pass, the next one looks at every frame
            BV=(TR[f],SF[f][0],SF[f][0],SF[f][1],1.); p=Q[f]; p[:,0]=ap(A[f,H],P0[:,0]); p=bend(lengths(p),A[f]); e_=strands(p,A[f],TW[f])[2]
            if e_.max()<.004: Q[f],left[f]=p,e_.max()
            else: Q[f],TW[f],e_=clear(p,A[f],TW[f],int((40 if rnd else 10)*EFF)); left[f]=e_.max()
            if rnd and left[f]>.0055:   # a lock is stuck: start it again from the frames around it
                for k_ in (max(f-1,0),min(f+1,N-1),max(f-3,0),min(f+3,N-1)):
                    q_,t_,e2=clear(lengths(loc(k_,f)),A[f],TW[k_]*.9,40); b=(e2<e_-.0008)&(e_>.0055); Q[f][b]=q_[b]; TW[f].reshape(5,4)[b]=t_.reshape(5,4)[b]; e_=np.where(b,e2,e_)
                left[f]=e_.max()
    if loop: Q[-1]=Q[0]; TW[-1]=TW[0]
    tg=lambda Mh:ap(Mh,P0.reshape(-1,3)).reshape(P0.shape); bad=0
    M=np.zeros((T,20,4,4)); M[...,3,3]=1
    for f in range(T):
        RR=frames(Q[f],A[f],TW[f])[0]; bad=max(bad,left[f])
        for k in range(5):
            for i in range(4): R=RR[4*k+i]; m=M[f,4*k+i]; m[:3,:3]=R; m[:3,3]=Q[f,k,i]-R@P0[k,i]
    return n,M,(n,round(float(bad)*1000,1),round(float(np.linalg.norm(Q[:,:,4]-np.array([tg(m) for m in A[:,H]])[:,:,4],axis=-1).max())*100,1),round(float(np.abs(np.diff(Q[:,:,4],axis=0)).max())*100,1))
if __name__=='__main__':
    meta={}; [meta.update(json.load(open(f))['meta']) for f in glob.glob('moves_*.json')]; job=[]; only=sys.argv[1].split(',') if len(sys.argv)>1 else None
    for f in glob.glob('moves_*.npz'):
        q=np.load(f); job+=[(n,q[n],meta[n]['loop']) for n in q.files if '|' not in n and (only is None or n in only)]
    job.sort(key=lambda a:-len(a[1])*(2 if a[2] else 1)); res={}; print('move | closer to body than wanted mm | tip swing cm | fastest cm/frame')
    with Pool(min(int(os.environ.get('JOBS','8')),len(job)),initializer=setup) as P:
        for n,M,r in P.imap_unordered(sim,job): res[n]=M; print(*r)
    np.savez_compressed('pony.npz',_names=np.array(names),**res)

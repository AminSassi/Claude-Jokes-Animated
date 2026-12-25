# Draws the fabric for every texel from its real 3D position: threads, seams, puckers, stitches, pockets. Also the tiling weave and leather normals.
import numpy as np,sys,time
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf, zoom
from PIL import Image
import os; HER=os.path.exists('tune.json'); nm=sys.argv[1]; t0=time.time(); rng=np.random.default_rng({'Shirt':3,'Trousers':4}.get(nm,5)); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def nrmmap(h,scale):   # h in "pixels of height"
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*scale; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*scale; n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2)[:,:,None]; return ((n*.5+.5)*255).round().astype(np.uint8)
if nm=='tiles':
    N=1024
    for name,K,rule,sc in (('weave',32,lambda i,j:(i+j)%2==0,1.0),('twill',32,lambda i,j:(i-j)%4<3,1.0)):
        p=N/K; y,x=np.mgrid[0:N,0:N].astype(float); jx=g1(rng.normal(0,1,(N,K)),40,axis=0,mode='wrap')*9; jy=g1(rng.normal(0,1,(N,K)),40,axis=0,mode='wrap')*9; H=np.zeros((N,N))-9
        i0=np.floor(x/p).astype(int); j0=np.floor(y/p).astype(int); tw=rng.normal(1,.10,K); tf=rng.normal(1,.10,K)
        # warp thread i runs along y, weft thread j along x; whichever is on top at (i,j) wins
        dx=(x-(i0+.5)*p-jx[y.astype(int),i0])/(p*.5*tw[i0]); dy=(y-(j0+.5)*p-jy[x.astype(int),j0])/(p*.5*tf[j0]); over=rule(i0,j0); a=np.sqrt(np.maximum(0,1-(dx*.96)**2)); b=np.sqrt(np.maximum(0,1-(dy*.96)**2)); la=np.sqrt(np.maximum(0,1-(dy*.80)**2)); lb=np.sqrt(np.maximum(0,1-(dx*.80)**2)); h=np.where(over,a*(.45+.55*la)+.12,b*(.45+.55*lb)); fib=gf(rng.normal(0,1,(N,N)),(.8,.8),mode='wrap')*.10; h=gf(h+fib,1.1,mode='wrap'); Image.fromarray(nrmmap(h,9.*sc)[::-1]).save(f'tex/{name}_Normal.png'); print(name,round(h.std(),3))
    pts=rng.random((2600,2))*N; P=np.concatenate([pts+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)]); yy,xx=np.mgrid[0:N,0:N]; d,_=cKDTree(P).query(np.c_[xx.ravel(),yy.ravel()],k=2,workers=-1); e=(d[:,1]-d[:,0]).reshape(N,N); h=ss(e,0,5)+gf(rng.normal(0,1,(N,N)),2,mode='wrap')*.6; Image.fromarray(nrmmap(gf(h,1,mode='wrap'),3.2)[::-1]).save('tex/leather_Normal.png')
    # belt: leather with an edge line and stitches, 0.10 m x full height
    W,Hh=2048,512; mm=W/100.; y,x=np.mgrid[0:Hh,0:W].astype(float); v=y/Hh; c=np.array([92,52,33.])[None,None]*(1+.055*zoom(gf(rng.normal(0,1,(128,512)),2,mode='wrap'),4,order=1)[:,:,None]/.14*.5+.03*rng.normal(0,1,(Hh,W,1))); vm=Hh/33.   # belt is ~33 mm high
    e=np.minimum(y,Hh-1-y)/vm; c*=(1-.35*(1-ss(e,0,1.6)))[:,:,None]; c*=(1-.35*np.exp(-((e-3.4)/.55)**2))[:,:,None]; ph=(x/mm)%4.; st=(np.abs(e-3.4)<.42)&(ph<2.9); c[st]=np.array([176,128,88])*(1-.25*(np.abs(ph[st]-1.45)/1.45)**2)[:,None]; Image.fromarray(np.clip(c,0,255).astype(np.uint8)[::-1]).save('tex/belt_Color.png'); print('sec',round(time.time()-t0,1)); sys.exit()
z=np.load(f'clothmap_{nm}.npz'); pos,has,ao,old,E,co,nr=[z[k] for k in ('pos','has','ao','old','E','co','nr')]; R=pos.shape[0]; iy,ix=np.nonzero(has); P=pos[iy,ix]
# seams as ordered chains with a running length
adj={}
for a,b,k in E.tolist(): adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
used=set(); chains=[]
def walk(a,b):
    c=[a,b]; used.add(frozenset((a,b)))
    while len(adj[c[-1]])==2:
        n=[q for q in adj[c[-1]] if q!=c[-2]]
        if not n or frozenset((c[-1],n[0])) in used: break
        used.add(frozenset((c[-1],n[0]))); c.append(n[0])
    return c
for a in [v for v in adj if len(adj[v])!=2]+list(adj):
    for b in list(adj[a]):
        if frozenset((a,b)) not in used: chains.append(co[walk(a,b)])
ln=lambda c:np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); comp=[c for c in chains if ln(c)>.10]; print(nm,'chains',len(comp),'metres',round(sum(map(ln,comp)),2))
def smooth(c,step=.0004,s=.0025):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.arange(0,d[-1],step); q=np.stack([np.interp(t,d,c[:,k]) for k in range(3)],1); k=s/step; return g1(q,k,axis=0,mode='nearest') if len(q)>30 else q
S=[(smooth(c,s=.0012),0) for c in comp]; S2=[smooth(c,s=.010) for c in comp]
sub=rng.choice(len(P),min(len(P),900000),replace=False); Q=P[sub]; _,vi=cKDTree(co).query(Q,workers=-1); QN=nr[vi]
def draw(pts,back=False,kind=1,close=False):   # a line drawn on the cloth, seen from front or back
    f=(QN[:,1]>.15) if back else (QN[:,1]<-.15); f&=(Q[:,1]>-.02) if back else (Q[:,1]<.05); c=np.array(pts+[pts[0]] if close else pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.arange(0,d[-1],.0004); q=np.stack([np.interp(t,d,c[:,k]) for k in (0,1)],1); q3=Q[f]; dd,ii=cKDTree(q3[:,[0,2]]).query(q,k=6); y=np.array([(q3[i,1].max() if back else q3[i,1].min()) for i in ii]); S.append((np.c_[q[:,0],g1(y,8,mode='nearest'),q[:,1]],kind)); print('  line',kind,'miss mm',round(dd[:,0].max()*1000,1))
if nm=='Shirt':
    ev=co[np.unique(np.concatenate([E[:,0],E[:,1]]))]; ev=ev[(np.abs(ev[:,0])<.03)&(ev[:,1]<-.07)&(ev[:,2]>.98)&(ev[:,2]<1.40)]; zb=np.arange(1.0,1.40,.01); ex=np.array([ev[np.abs(ev[:,2]-q)<.008,0].min() if (np.abs(ev[:,2]-q)<.008).any() else np.nan for q in zb]); g=np.isfinite(ex); ex=np.interp(zb,zb[g],ex[g]); ex=g1(np.clip(ex,np.median(ex)-.006,np.median(ex)+.006),4,mode='nearest'); print('  button strip edge x',ex.round(3)[::6])
    draw([(a,b) for a,b in zip(ex+.0042,zb)],kind=4); draw([(a,b) for a,b in zip(ex+.0300,zb)],kind=4)
    PK=(.062,.160,1.205,1.325); a,b,c_,d_=PK; m=(a+b)/2
    if not HER: draw([(a,d_),(b,d_),(b,c_+.018),(m,c_),(a,c_+.018)],kind=2,close=True); draw([(a,d_-.024),(b,d_-.024)],kind=3)
    draw([(-.176,1.403),(-.08,1.415),(0,1.418),(.08,1.415),(.176,1.403)],back=True,kind=1)
else:
    for q in (-1,1): draw([(q*.118,.985),(q*.150,.905),(q*.178,.845)],kind=1)
SP=np.concatenate([s for s,_ in S]); SL=np.concatenate([np.arange(len(s))*.0004 for s,_ in S]); SI=np.concatenate([np.full(len(s),i) for i,(s,_) in enumerate(S)]); SK=np.array([k for _,k in S]); d,i=cKDTree(SP).query(P,distance_upper_bound=.014,workers=-1); ok=np.isfinite(d); i[~ok]=0; d=np.where(ok,d,.05); s=SL[i]; kd=SK[SI[i]]; print('  nearest',round(time.time()-t0,1))
end=np.array([len(q)*.0004 for q,_ in S])[SI[i]]; 
def streak(l,w): a=rng.normal(0,1,(R,R)).astype(np.float32); a=g1(g1(a,l,axis=0,mode='wrap'),w,axis=1,mode='wrap'); return a/a.std()
A=streak(5,.40); B=streak(5,.40).T; big=zoom(gf(rng.normal(0,1,(256,256)),3,mode='wrap'),R//256,order=1); big/=big.std(); C=srgb((old[iy,ix]/255.).astype(np.float32)); a_,b_,g_=A[iy,ix],B[iy,ix],big[iy,ix]
if nm=='Shirt':   # chambray: blue one way, nearly white the other way
    C=C.mean(0,dtype=np.float64)[None]*np.array([.93,.975,1.03]) if not HER else np.tile([[.680,.715,.625]],(len(C),1)); f=np.clip(.5+.09*(a_-b_),0,1)[:,None]; C=C*(.94*(1-f)+1.06*f)+(f-.5)*np.array([.04,.02,.0]); C*=(1+.012*a_+.012*b_+.016*g_)[:,None]; TH=np.array([.84,.87,.79]) if HER else np.array([.90,.94,.97]); off_,pitch,duty,wd=.0032,.0034,.72,.00040
else:
    C=C*1.08+np.array([.006,.007,.012]) if not HER else C.mean(1)[:,None]*np.array([.92,.84,.84])+np.array([.004,.004,.004]); dg=(ix+iy)%6<3; C*=(1+.05*a_+.04*b_+.02*g_+.05*(dg-.5))[:,None]; TH=np.array([.47,.48,.53]); off_,pitch,duty,wd=.0028,.0034,.72,.00036
pk=g1(rng.normal(0,1,40000),4,mode='wrap'); pk/=pk.std(); pu=pk[(s/.0006+SI[i]*997).astype(int)%40000]
d=np.where(kd==4,.05,d); strip=np.zeros(len(d),bool)
if nm=='Shirt':   # old tears in the button strip stay unmarked, only its real edge is drawn
    ez_=np.interp(P[:,2],zb,ex); strip=(np.abs(P[:,0]-.008)<.034)&(P[:,1]<-.07)&(P[:,2]<1.415); d=np.where(strip&(P[:,0]>ez_+.0035),.05,d)
C*=(1-.42*np.exp(-(d/.00042)**2)-.10*np.exp(-(d/.0020)**2)+pu*.050*np.exp(-(d/.0065)**2)+.05*np.exp(-((d-.0016)/.0008)**2))[:,None]
ins=np.ones(len(d),bool)
if nm=='Shirt': ins=~((kd==2)&~((P[:,0]>PK[0])&(P[:,0]<PK[1])&(P[:,2]<PK[3])&(P[:,2]-PK[2]>.018*np.minimum(1,np.abs(P[:,0]-(PK[0]+PK[1])/2)/((PK[1]-PK[0])/2)))))&~(kd==3); inp=(kd==2)&ins; out_=(kd==2)&~ins; C[out_]*=(1-.20*np.exp(-(d[out_]/.0022)**2))[:,None]
main=np.array([k!=4 for _,k in S]); 
# stitches run along a smoothed line, so they stay straight where the cloth edge is ragged
T_=[(q if j>=len(S2) else S2[j]) for j,(q,_) in enumerate(S)]; TP=np.concatenate(T_); TL=np.concatenate([np.arange(len(q))*.0004 for q in T_]); TI=np.concatenate([np.full(len(q),j) for j,q in enumerate(T_)]); TK=np.array([k for _,k in S])[TI]; keep=TK!=3
if nm=='Shirt': keep&=~((TK==0)&(np.abs(TP[:,0])<.045)&(TP[:,1]<-.07)&(TP[:,2]<1.405))
TP,TL,TI,TK=TP[keep],TL[keep],TI[keep],TK[keep]; d,i=cKDTree(TP).query(P,distance_upper_bound=.014,workers=-1); ok=np.isfinite(d); i[~ok]=0; s=TL[i]; end=np.array([len(q)*.0004 for q in T_])[TI[i]]; kd=TK[i]; d=np.where(ok,d,.05); d=np.where(kd==4,d+off_,d)
if nm=='Shirt': ins=~((kd==2)&~((P[:,0]>PK[0])&(P[:,0]<PK[1])&(P[:,2]<PK[3])&(P[:,2]-PK[2]>.018*np.minimum(1,np.abs(P[:,0]-(PK[0]+PK[1])/2)/((PK[1]-PK[0])/2)))))
ph=(s/pitch)%1; al=(ph-duty/2)/(duty/2); prof=np.clip(1-al**2,0,1)**.35; sh=np.exp(-((d-off_)/.00075)**2)*ins*ok; C*=(1-.27*sh)[:,None]; st=np.clip((wd*prof-np.abs(d-off_))/.00016+.5,0,1)*(ph<duty)*ins*ok*(end>.02); C=C*(1-st[:,None]*.92)+TH*(st*.92*(.90+.10*prof))[:,None]
aa=ss(ao[iy,ix]/255.,.05,.95)
if nm=='Shirt': aa=np.where(strip,1.,aa)
C*=(1-.42*(1-aa))[:,None]
I=np.zeros((R,R,3),np.float32); I[iy,ix]=np.clip(C,0,1); from scipy.ndimage import distance_transform_edt as edt; q=edt(~has,return_distances=False,return_indices=True); I=I[q[0],q[1]]; Image.fromarray((I*255).round().astype(np.uint8)[::-1]).save(f'tex/{nm}_Color.png',compress_level=3); print(nm,'mean',(C.mean(0,dtype=np.float64)*255).round(),'sec',round(time.time()-t0,1))

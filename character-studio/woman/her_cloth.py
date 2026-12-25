# Paints her fabrics from the real position of every texel. python her_cloth.py Shirt|Trousers|tiles
import numpy as np,sys,json,time
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, zoom, distance_transform_edt as edt
from PIL import Image
nm=sys.argv[1]; t0=time.time(); rng=np.random.default_rng(5); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
if nm=='tiles':   # knitted stitches: columns of V's
    N=1024; K=8; R_=12; y,x=np.mgrid[0:N,0:N].astype(float)/N; jit=zoom(rng.normal(0,1,(16,16)),64,order=1)*.03; u=(x*K)%1; a=np.abs(u-.5)*2; v=(y*R_+.62*a+jit)%1; leg=np.sqrt(np.clip(1-((a-.48)/.50)**2,0,1)); h=leg*(.55+.45*np.sqrt(np.clip(1-((v-.5)/.52)**2,0,1))); fib=gf(rng.normal(0,1,(N,N)),(2.2,.7),mode='wrap')*.22; h=gf(h+fib,1.4,mode='wrap'); s_=11.; gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*s_; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*s_; n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2)[:,:,None]; Image.fromarray(((n*.5+.5)*255).round().astype(np.uint8)[::-1]).save('tex/knit_Normal.png'); sys.exit()
WAIST=1.090; z=np.load(f'clothmap_{nm}.npz'); pos,has,ao,co,nr=[z[k] for k in ('pos','has','ao','co','nr')]; R=pos.shape[0]; iy,ix=np.nonzero(has); P=pos[iy,ix].astype(np.float64); J={k:np.array(v) for k,v in json.load(open('joints.json'))['J'].items()}; A=ao[iy,ix]/255.
big=zoom(gf(rng.normal(0,1,(256,256)),3,mode='wrap'),R//256,order=1); big/=big.std(); fine=gf(rng.normal(0,1,(R,R)).astype(np.float32),.7); fine/=fine.std(); B_,F_=big[iy,ix],fine[iy,ix]; rim=np.load(f'rim_{nm}.npz')['P']
def loop(m):   # rim points in order round the loop, with running length
    q=rim[m]; c=q.mean(0); e=np.linalg.svd(q-c)[2][:2]; o=np.argsort(np.arctan2((q-c)@e[1],(q-c)@e[0])); q=q[o]; q=np.r_[q,q[:1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.arange(0,l[-1],.0005); return np.stack([np.interp(t,l,q[:,k]) for k in range(3)],1),t
def line(C,d,dark=.45,w=.0005,groove=.10): C*=(1-dark*np.exp(-(d/w)**2)-groove*np.exp(-(d/.0028)**2))[:,None]
if nm=='Shirt':
    C=np.tile([[.720,.415,.400]],(len(P),1)); C*=(1+.018*B_+.030*F_)[:,None]
    for m,wd in ((rim[:,2]>1.35,.0125),((rim[:,0]>.30)&(rim[:,2]<1.2),.030),((rim[:,0]<-.30)&(rim[:,2]<1.2),.030)):   # ribbed edges
        q,t=loop(m); d,i=cKDTree(q).query(P,distance_upper_bound=.05,workers=-1); ok=np.isfinite(d); i[~ok]=0; s=t[i]; per=t[-1]/round(t[-1]/.0036); r=.5+.5*np.cos(2*np.pi*s/per); inb=ok&(d<wd); C[inb]*=(.80+.24*r[inb]**.7)[:,None]; line(C,np.where(ok,np.abs(d-wd),.05),.30,.0006,.10)
    for q,g in (('L',1),('R',-1)):   # where the sleeve is linked on
        S=J['shoulder'+q]; ax=np.array([g*.93,0,-.36]); d=np.abs((P-S)@ax+.018-.10*np.clip(S[2]-P[:,2],0,.2)*0); d=np.where((np.abs(P[:,0])>.06)&(P[:,2]>1.33)&(np.linalg.norm(P-S,axis=1)<.12),d,.05); line(C,d,.20,.0007,.07)
else:
    C=np.tile([[.185,.205,.285]],(len(P),1)); tw=((ix+iy)%6<3)-.5; C*=(1+.03*B_+.05*F_+.05*tw)[:,None]; _,vi=cKDTree(co).query(P,workers=-1); n=nr[vi]; x,y,zz=P.T; f=n[:,1]<-.2; b=n[:,1]>.2
    line(C,np.abs(zz-(WAIST-.0375)),.55,.0007,.16); line(C,np.where(np.abs(zz-(WAIST-.0030))<.02,np.abs(zz-(WAIST-.0030)),.05),.22,.0004,0)
    line(C,np.where((zz<WAIST-.0375)&(zz>.70),np.abs(x),.05),.45,.0006,.12)   # centre seam
    fly=np.where(f&(zz<WAIST-.0375)&(zz>.93),np.abs(x-.026+.026*np.clip((.965-zz)/.035,0,1)**2),.05); line(C,fly,.22,.0004,.03)
    cy=np.interp(zz,[J['ankleL'][2],J['kneeL'][2],J['hipL'][2],1.09],[J['ankleL'][1]-.008,J['kneeL'][1],J['hipL'][1],0.]); cx=np.interp(zz,[J['ankleL'][2],J['kneeL'][2],J['hipL'][2]],[J['ankleL'][0],J['kneeL'][0],J['hipL'][0]]); line(C,np.where((np.abs(n[:,0])>.5)&(zz<WAIST-.0375),np.abs(y-cy),.05),.42,.0006,.12)
    a,b_=np.array([.082,WAIST-.0375]),np.array([.150,.925]); q=np.c_[np.abs(x),zz]; t=np.clip(((q-a)@(b_-a))/((b_-a)@(b_-a)),0,1); d=np.linalg.norm(q-(a+(b_-a)*t[:,None]),axis=1); line(C,np.where(f|((y<.0)&(np.abs(n[:,1])<.9)),np.where(y<cy,d,.05),.05),.50,.0007,.16)   # slant pockets
    d=np.where(f&(zz<WAIST-.0375),np.abs(np.abs(x)-np.where(zz>.93,.074+(cx-.074)*ss(-zz,-1.0,-.85),cx)),.05); C*=(1+.16*np.exp(-(d/.0009)**2)-.07*np.exp(-((d-.003)/.003)**2))[:,None]   # pressed crease
    d=np.where(b&(zz<WAIST-.0375)&(zz>.965),np.abs(np.abs(x)-.062),.05); line(C,d,.35,.0005,.10)   # back darts
    w=np.where(b&(np.abs(np.abs(x)-.078)<.052),np.abs(zz-.945),.05); line(C,w,.50,.0008,.10)   # back pocket openings
C*=(1-.40*(1-ss(A,.05,.95)))[:,None]; I=np.zeros((R,R,3),np.float32); I[iy,ix]=np.clip(C,0,1); q=edt(~has,return_distances=False,return_indices=True); I=I[q[0],q[1]]; Image.fromarray((I*255).round().astype(np.uint8)[::-1]).save(f'tex/{nm}_Color.png',compress_level=3); print(nm,'mean',(C.mean(0)*255).round(),'sec',round(time.time()-t0,1))

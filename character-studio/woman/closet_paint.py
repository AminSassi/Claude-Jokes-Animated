# Paints each garment in white cloth with its seams, ribs and shadows; the page multiplies it by the chosen colour. python closet_paint.py [names]
import numpy as np,sys,json,time,os
from multiprocessing import Pool
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, zoom, distance_transform_edt as edt
from PIL import Image
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); J={k:np.array(v) for k,v in json.load(open('joints.json'))['J'].items()}; WAIST=float(os.environ.get('WAIST',1.090))
def line(C,d,dark=.45,w=.0007,groove=.10): C*=1-dark*np.exp(-(d/w)**2)-groove*np.exp(-(d/.0030)**2)
def loops(rim):   # every open edge as its own ring of points
    T=cKDTree(rim); n=len(rim); g=np.arange(n)
    def r(i):
        while g[i]!=i: g[i]=g[g[i]]; i=g[i]
        return i
    for a,b in T.query_pairs(.012): g[r(a)]=r(b)
    k=np.array([r(i) for i in range(n)]); out=[]
    for u in np.unique(k):
        q=rim[k==u]
        if len(q)<20: continue
        c=q.mean(0); e=np.linalg.svd(q-c,full_matrices=False)[2][:2]; q=q[np.argsort(np.arctan2((q-c)@e[1],(q-c)@e[0]))]; q=np.r_[q,q[:1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.arange(0,l[-1],.0006); out.append((np.stack([np.interp(t,l,q[:,i]) for i in range(3)],1),t))
    return out
def run(nm):
    t0=time.time(); z=np.load(f'closet/{nm}.npz'); pos,has,ao,co,nr=[z[k] for k in ('pos','has','ao','co','nr')]; R=pos.shape[0]; iy,ix=np.nonzero(has); P=pos[iy,ix].astype(float); A=ao[iy,ix]/255.; rng=np.random.default_rng(5); big=zoom(gf(rng.normal(0,1,(128,128)),3,mode='wrap'),R//128,order=1); big/=big.std(); fine=gf(rng.normal(0,1,(R,R)).astype(np.float32),.7); fine/=fine.std(); B_,F_=big[iy,ix],fine[iy,ix]; _,vi=cKDTree(co).query(P,workers=2); n=nr[vi]; x,y,zz=P.T; C=np.full(len(P),.93); rough=np.full(len(P),.9)
    f=n[:,1]<-.2; b=n[:,1]>.2
    if nm.startswith('Top'):
        C*=1+.012*B_+.022*F_; knit=nm in('Top_Knit','Top_Jumper','Top_Turtleneck'); rib=dict(Top_Knit=(.0125,.030,.0),Top_Jumper=(.022,.045,.045),Top_Turtleneck=(.050,.028,.0),Top_Tee=(.016,.014,.014),Top_Blouse=(.010,.040,.0)).get(nm,(.015,.03,.03))
        for q,t in loops(np.load(f'rim_{nm}.npz')['P']):
            c=q.mean(0); wd=rib[0] if c[2]>1.36 and abs(c[0])<.05 else rib[2] if abs(c[0])<.05 else rib[1]
            if wd<=0: continue
            d,i=cKDTree(q).query(P,distance_upper_bound=.07,workers=2); ok=np.isfinite(d); i[~ok]=0; inb=ok&(d<wd)
            if knit: per=t[-1]/round(t[-1]/.0040); r=.5+.5*np.cos(2*np.pi*t[i]/per); C[inb]*=(.84+.18*r[inb]**.7)
            line(C,np.where(ok,np.abs(d-wd),.05),.30,.0009,.08)
        for q,g in (('L',1),('R',-1)): S=J['shoulder'+q]; ax=np.array([g*.93,0,-.36]); d=np.where((np.abs(x)>.06)&(zz>1.33)&(np.linalg.norm(P-S,axis=1)<.12),np.abs((P-S)@ax+.018),.05); line(C,d,.22,.0009,.07)
        if nm=='Top_Blouse':   # button band and buttons
            fr=n[:,1]<-.35
            for s in (-1,1): line(C,np.where(fr,np.abs(x-s*.013),.05),.26,.0008,.05)
            for zb in np.arange(1.135,1.37,.052): r=np.where(fr,np.hypot(x,zz-zb),.05); C=np.where(r<.0052,.80-.10*(np.abs(np.hypot(np.abs(x)-.0014,zz-zb))<.0008),C); line(C,np.abs(r-.0054),.45,.0006,.10)
    elif nm.startswith('Bottom'):
        jean=nm=='Bottom_Jeans'; tw=((ix+iy)%4<2)-.5; C*=1+.02*B_+(.075 if jean else .035)*F_+(.06 if jean else .04)*tw; low=P[:,2]<WAIST-.0375; hem=np.load(f'rim_{nm}.npz')['P']; hem=hem[hem[:,2]<.4][:,2].mean() if (hem[:,2]<.4).any() else 0
        line(C,np.abs(zz-(WAIST-.0375)),.55,.0009,.14); line(C,np.where(low&(zz>.70),np.abs(x),.05),.45,.0008,.12); line(C,np.where(f&low&(zz>.93),np.abs(x-.026+.026*np.clip((.965-zz)/.035,0,1)**2),.05),.25,.0006,.03)
        cy=np.interp(zz,[J['ankleL'][2],J['kneeL'][2],J['hipL'][2],1.09],[J['ankleL'][1]-.008,J['kneeL'][1],J['hipL'][1],0.]); cx=np.interp(zz,[J['ankleL'][2],J['kneeL'][2],J['hipL'][2]],[J['ankleL'][0],J['kneeL'][0],J['hipL'][0]]); line(C,np.where((np.abs(n[:,0])>.5)&low,np.abs(y-cy),.05),.42,.0008,.12); line(C,np.abs(zz-hem-.022),.30,.0007,.05)
        if jean:   # worn thighs and knees, stitched pockets
            wear=ss(-n[:,1],.3,.9)*(np.exp(-((zz-.74)/.16)**2)+.55*np.exp(-((zz-J['kneeL'][2])/.08)**2))+.5*ss(n[:,1],.4,.9)*np.exp(-((zz-.90)/.07)**2); C*=.80+.26*np.clip(wear,0,1); q=np.where(f|((y<0)&(np.abs(n[:,1])<.9)),np.abs(np.hypot((np.abs(x)-.150)/.062,(zz-(WAIST-.0375))/.070)-1)*.064,.05); line(C,np.where(low,q,.05),.50,.0009,.14)
            px,pz=np.abs(np.abs(x)-.078),zz-.925; d=np.where(b,np.abs(np.maximum(px-.047,np.abs(pz)-.058+np.where(pz<0,px*.35,0))),.05); line(C,d,.42,.0009,.10); line(C,np.where(b&(px<.047),np.abs(pz-.042),.05),.30,.0007,.04)
        else:
            a,b_=np.array([.082,WAIST-.0375]),np.array([.150,.925]); q=np.c_[np.abs(x),zz]; t=np.clip(((q-a)@(b_-a))/((b_-a)@(b_-a)),0,1); d=np.linalg.norm(q-(a+(b_-a)*t[:,None]),axis=1); line(C,np.where((f|((y<0)&(np.abs(n[:,1])<.9)))&(y<cy),d,.05),.50,.0009,.16); d=np.where(f&low,np.abs(np.abs(x)-np.where(zz>.93,.074+(cx-.074)*ss(-zz,-1.0,-.85),cx)),.05); C*=1+.07*np.exp(-(d/.0012)**2)-.06*np.exp(-((d-.003)/.003)**2); line(C,np.where(b&(np.abs(np.abs(x)-.078)<.052),np.abs(zz-.945),.05),.50,.0010,.10)
    else:   # shoes: G and B carry the sole, which keeps its own colour
        C*=1+.015*B_+.02*F_; tr=nm=='Shoes_Sneakers'; so=.0215 if tr else .0085
        if tr:
            A_=J['ankleL']; T=J['toeL']; d_=T-A_; d_[2]=0; d_/=np.linalg.norm(d_); l=np.where(x>0,(P-A_*[1,1,1])@d_,(P*[-1,1,1]-A_)@d_); w=np.where(x>0,(P-A_)@np.array([-d_[1],d_[0],0]),(P*[-1,1,1]-A_)@np.array([-d_[1],d_[0],0])); L=l.max(); up=n[:,2]>.15
            line(C,np.where(zz>so,np.abs(l-(L-.055)-.9*w**2/.04),.05),.40,.0010,.12); line(C,np.where(up,np.abs(np.abs(w)-.017),np.where((l>.02)&(l<L-.06),np.abs(np.abs(w)-.017),.05)),.35,.0010,.10); lace=(np.abs(w)<.021)&(l>.035)&(l<L-.068)&(n[:,2]>.1); k=((l+.28*np.abs(w))%.0125)/.0125; C=np.where(lace,np.where(k<.55,1.02-.25*np.abs(k-.275),.62),C); line(C,np.where(l<-.005,np.abs(zz-.055),.05),.30,.0009,.08)
        line(C,np.abs(zz-so),.15 if tr else .40,.0012,.06)
    C*=1-.42*(1-ss(A,.05,.95)); I=np.zeros((R,R),np.float32); I[iy,ix]=np.clip(C,0,1); q=edt(~has,return_distances=False,return_indices=True); I=I[q[0],q[1]]; Image.fromarray((I*255).round().astype(np.uint8)[::-1]).convert('RGB').save(f'closet/{nm}.png',compress_level=3); return f'{nm} painted, mean {C.mean():.2f}, {time.time()-t0:.0f} s'
if __name__=='__main__':
    names=sys.argv[1:] or [f[:-4] for f in os.listdir('closet') if f.endswith('.npz')]
    with Pool(5) as p: [print(r) for r in p.imap(run,names)]

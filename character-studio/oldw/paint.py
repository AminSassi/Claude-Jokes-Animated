"""Old skin: forehead lines, crow's feet, bags, cheek folds, neck rings, spots, veins; white stubble. python paint.py FaceR|FaceL|HandR|HandL  -> tex/<tile>_{Color,Normal,Rough}.webp"""
import sys,os; from glbio import *; from age import *
from PIL import Image; from scipy.ndimage import gaussian_filter as gf
Image.MAX_IMAGE_PIXELS=None; T=sys.argv[1]; hand='Hand' in T; R=2048 if hand else 4096; rng=np.random.default_rng(dict(FaceR=13,FaceL=14,HandR=15,HandL=16)[T])
G=Glb('../models/woman.glb'); p=next(p for n,m,p in G.prims() if m=='Skin_'+T); P=G.acc(p['attributes']['POSITION']); N=G.acc(p['attributes']['NORMAL']); uv=G.acc(p['attributes']['TEXCOORD_0'])*R-.5; F=G.acc(p['indices']).ravel().astype(int).reshape(-1,3)
P=np.c_[P[:,0],-P[:,2],P[:,1]].astype(np.float32); N=np.c_[N[:,0],-N[:,2],N[:,1]].astype(np.float32); A=np.c_[P,N]
M=np.zeros((R,R,6),np.float32); ok=np.zeros((R,R),bool)
for a,b,c in F:   # where on his head is every dot of the picture
    u=uv[[a,b,c]]; x0,y0=np.floor(u.min(0)).astype(int); x1,y1=np.ceil(u.max(0)).astype(int)+1; X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); d=(u[1,0]-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(u[1,1]-u[0,1])
    if abs(d)<1e-9: continue
    l1=((X-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(Y-u[0,1]))/d; l2=((u[1,0]-u[0,0])*(Y-u[0,1])-(X-u[0,0])*(u[1,1]-u[0,1]))/d; k=(l1>=-.02)&(l2>=-.02)&(l1+l2<=1.02); y,x=Y[k],X[k]; M[y,x]=A[a]+l1[k][:,None]*(A[b]-A[a])+l2[k][:,None]*(A[c]-A[a]); ok[y,x]=True
x,y,z=M[...,0],M[...,1],M[...,2]; ax=np.abs(x); dc=np.linalg.norm(np.diff(M[...,:3],axis=1),axis=2)[:,:-1]; mm=float(np.median(dc[ok[:,:-2]&ok[:,1:-1]]))*1000; print(T,'mm per dot',round(mm,4),'covered',round(ok.mean(),2))
def noise(s,seed):   # soft noise, s in mm, about -1..1
    f=max(1,int(s/mm/3)); n=np.random.default_rng(seed).standard_normal((R//f+2,R//f+2)).astype(np.float32); n=gf(n,s/mm/f); n/=n.std()*2; return n[:R,:R] if f==1 else np.asarray(Image.fromarray(n).resize((n.shape[1]*f,n.shape[0]*f),Image.BICUBIC))[:R,:R]
def aniso(sx,sy,seed): n=gf(np.random.default_rng(seed).standard_normal((R,R)).astype(np.float32),(sy/mm,sx/mm)); return n/(n.std()*2)
h=np.zeros((R,R),np.float32); rd=lambda im,c=3:np.asarray(im.convert('RGB').resize((R,R)),np.float32)/255
C=rd(Image.open(f'tex/src_{T}_Color.webp')); L=np.where(C<=.04045,C/12.92,((C+.055)/1.055)**2.4); Nm=rd(Image.open(f'tex/src_{T}_Normal.webp'))*2-1; Ro=rd(Image.open(f'tex/src_{T}_Rough.webp'))[...,1]
lin=lambda *c:(lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))(np.array(c,np.float32)); mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None]
wob=noise(9,11)*1.0+noise(3.5,12)*.5; brk=noise(7,13)+.5*noise(2.5,14); side=lambda q:ss(-q,.050,.078)   # lines fade before the ear, and are broken, not drawn
def groove(px,pz,w,d,front=.05,ridge=.45,ends=.6,q=None):   # a line on the face seen from the front; w, d in mm; skin swells a little on both sides
    d=d*.80; w=w*1.08; q=ax if q is None else q; px=np.array(px)*1000; pz=np.array(pz)*1000; m=ok&(q*1000>px.min()-6*w)&(q*1000<px.max()+6*w)&(z*1000>pz.min()-6*w-2)&(z*1000<pz.max()+6*w+2)&(y<-front); i=np.nonzero(m)
    if not len(i[0]): return
    s=np.linspace(0,1,70); t=np.linspace(0,1,len(px)); sm=lambda v:np.interp(s,t,v); X=gf(sm(px),2,mode='nearest'); Z=gf(sm(pz),2,mode='nearest'); a=q[i]*1000+wob[i]*.35; b=z[i]*1000+wob[i]*.55; best=np.full(len(a),1e9,np.float32); bs=np.zeros(len(a),np.float32)
    for k in range(70): e=(a-X[k])**2+(b-Z[k])**2; g=e<best; best[g]=e[g]; bs[g]=s[k]
    r=np.sqrt(best); e=np.sin(np.pi*np.clip(bs,.02,.98))**ends*side(y[i]); h[i]+=(-.80*d*np.exp(-(r/w)**2)+ridge*d*np.exp(-((r-2.1*w)/(1.1*w))**2))*e*(.80+.62*brk[i]).clip(.12,1.35)
if not hand:
    E=ez
    for j,(dz,d,w) in enumerate(((.034,.55,.75),(.0445,.75,.85),(.056,.70,.85),(.068,.50,.8),(.079,.30,.7))): groove([-.002,.012,.026,.040,.054],[E+dz-.0012,E+dz+.0010,E+dz+.0028,E+dz+.0010,E+dz-.0045],w,d,.03,ends=.35)
    groove([.0052,.0070,.0062],[E+.004,E+.017,E+.031],.7,.70); groove([.0105,.0112,.0098],[E+.010,E+.021,E+.030],.6,.35); groove([-.001,.006,.012],[E-.004,E-.0025,E-.0045],.6,.40)
    for a,b,l,d in ((.010,.0165,.024,.45),(.004,.0075,.027,.60),(-.002,-.0015,.028,.65),(-.0075,-.0105,.026,.55),(-.012,-.0190,.022,.38)): groove([.0525,.0525+l*.5,.0525+l],[E+a,E+(a+b)/2+.0006,E+b],.6,d*.62,-.02)
    groove([.016,.024,.034,.045,.052],[E-.0125,E-.0185,E-.0200,E-.0165,E-.0115],.6,.45); groove([.015,.024,.036,.047],[E-.0190,E-.0265,E-.0290,E-.0245],.75,.60); groove([.020,.030,.041],[E-.0300,E-.0350,E-.0345],.6,.28); groove([.018,.028,.038],[E-.0155,E-.0225,E-.0235],.45,.25)
    groove([.020,.034,.047],[E+.0135,E+.0165,E+.0105],.45,.30)
    groove([.0180,.0265,.0335,.0375,.0385],[E-.034,E-.046,E-.060,E-.076,E-.086],2.3,.72,ridge=.2); groove([.0420,.0465,.0475],[E-.054,E-.070,E-.086],.9,.26); groove([.0520,.0560,.0560],[E-.050,E-.068,E-.088],.8,.18); groove([.0610,.0640,.0635],[E-.045,E-.066,E-.090],.8,.12,.02)
    groove([.0300,.0335,.0350,.0340],[MZ-.004,MZ-.014,MZ-.027,MZ-.038],1.6,.55,ridge=.25); groove([-.001,.012,.023],[MZ-.0225,MZ-.0220,MZ-.0190],1.0,.55); groove([.000,.010,.018],[MZ-.036,MZ-.0375,MZ-.041],.7,.25)
    for i in range(9): q=-.024+.006*i+rng.normal(0,.0006); s_=1 if T=='FaceL' else -1; groove([q,q*1.08],[MZ+.0085,MZ+.0190+rng.normal(0,.001)],.35,.34,.1,.3,.8,q=x*s_ if i>=4 else -x*s_)      # over the lip
    for i in range(6): q=.004+.0045*i; groove([q,q*1.05],[MZ-.0085,MZ-.0160],.35,.26,.1,.3,.8)
    neck=ss(1.535-z-.25*np.clip(-y-.03,0,.09)*0,0.,.02)*ok
    for zz,d in ((1.512,.45),(1.497,.65),(1.482,.60),(1.468,.55),(1.455,.4)): r=(z*1000-zz*1000-3.2*np.sin(x*46+zz*90)+140*ax*np.abs(ax)*4)+wob*2.6*ss(ax,0.,.014); h-=(.72+.6*brk).clip(.1,1.3)*.72*(.75*d*np.exp(-(r/.9)**2)-.4*d*np.exp(-((np.abs(r)-2)/1.)**2))*neck*ss(-y,-.05,.0)
    # small lines everywhere the skin is thin
    c1=aniso(.55,2.6,21)*np.exp(-(((ax-.052)/.020)**2+((z-(E-.062))/.030)**2)); c2=aniso(2.6,.5,22)*ss(z,E+.028,E+.040)*(1-ss(z,E+.082,E+.095))*(ax<.06)*(y<-.03); c3=(aniso(.5,3.,23)+aniso(2.4,.5,24))*neck*.9; c4=aniso(1.6,.35,25)*np.exp(-(((ax-.034)/.020)**2+((z-(E-.017))/.012)**2)); c5=(aniso(.9,.35,26)+aniso(.35,.9,27))*.5
    fold=lambda q:-np.maximum(0,.55-np.abs(q))**1.3   # noise turned into thin creases
    fr=ss(-y,.050,.080); c1*=fr; c4*=fr; h+=.12*fold(c1)*(np.abs(c1)>.02)+.20*fold(c2)*(np.abs(c2)>.02)+.17*fold(c3)*(neck>.05)+.22*fold(c4)*(np.abs(c4)>.02)+.022*c5*ok
else:
    s=T[-1]; w=J['wrist'+s]; up=ss(M[...,5],.05,.45)
    q0=ok&(up>.02)
    def vein(a,b,d,wd,ph):
        i=np.nonzero(q0); a,b=a*1000,b*1000; v=b-a; l=np.linalg.norm(v); v/=l; r=M[i][:,:3]*1000-a; t=r@v; o=np.cross(v,[0,0,1.]); u=r@o+2.4*np.sin(t*.13+ph)+1.2*np.sin(t*.31+ph*2); m=ss(t,-4,6)*(1-ss(t,l-6,l+4)); h[i]+=(d*np.exp(-(u/wd)**2)*m*up[i]).astype(np.float32)
    K={f:J[f'{f}1{s}'] for f in ('index','middle','ring','pinky')}; mid=lambda a,b:(K[a]+K[b])/2
    vein(mid('index','middle'),w+(K['index']-w)*.12,.55,1.5,.3); vein(mid('middle','ring'),w+(K['middle']-w)*.10,.65,1.6,1.4); vein(mid('ring','pinky'),w+(K['pinky']-w)*.15,.55,1.5,2.6); vein(mid('middle','ring')*.5+w*.5,mid('index','middle')*.75+w*.25,.45,1.3,.9)
    for f in ('index','middle','ring','pinky'): vein(K[f],K[f]*.35+w*.65,.35,1.1,5.) if f!='pinky' else None
    f1=(aniso(1.6,.45,31)+aniso(.45,1.6,32))*.7; h+=-.20*np.maximum(0,.5-np.abs(f1))**1.3*(.35+.65*up)*ok
    for f in ('thumb','index','middle','ring','pinky'):   # loose skin over the finger joints
        for k in ((2,3) if f!='thumb' else (3,)):
            j=J[f'{f}{k}{s}']; d=unit=J[f'{f}{k+1}{s}']-J[f'{f}{k-1}{s}']; d=d/np.linalg.norm(d); r=M[...,:3]-j; near=ok&(np.abs(r).max(2)<.018); i=np.nonzero(near); t=(r[i]@d)*1000+.5*wob[i]
            for o in (-5.5,-3.4,-1.6,.2,2.,3.9,5.8): h[i]-=(.24*np.exp(-((t-o)/.45)**2)*up[i]).astype(np.float32)
h=np.where(ok,h,0).astype(np.float32)
k=gf(ok.astype(np.float32),1.2); hs=gf(h,.8)/np.maximum(k,.3); gx=np.gradient(hs,axis=1)/mm; gy=np.gradient(hs,axis=0)/mm; inner=gf(ok.astype(np.float32),3)>.98; gx*=inner; gy*=inner
S=.95; n=np.stack([Nm[...,0]-S*gx,Nm[...,1]+S*gy,np.maximum(Nm[...,2],.2)],2); n/=np.linalg.norm(n,axis=2)[...,None]; Nn=np.where(ok[...,None],n,Nm)
deep=np.clip(-gf(h,1.0)/.75,0,1); tone=lin(.850,.680,.590); O=L.copy()
def spots(num,where,lo,hi,seed):
    r=np.random.default_rng(seed); i=np.argwhere(where); m=np.zeros((R,R),np.float32); e=noise(1.1,seed+1)*.35
    for a,b in i[r.integers(0,len(i),num)]:
        q=(lo+(hi-lo)*r.random()**2.2)/mm; k=int(q*1.8)+2; ya,yb,xa,xb=max(0,a-k),min(R,a+k),max(0,b-k),min(R,b+k); Y,X=np.mgrid[ya:yb,xa:xb]; an=r.random()*3; u=(X-b)*np.cos(an)+(Y-a)*np.sin(an); v=-(X-b)*np.sin(an)+(Y-a)*np.cos(an); d=np.hypot(u,v*(1+.7*r.random()))/q+e[ya:yb,xa:xb]; m[ya:yb,xa:xb]=np.maximum(m[ya:yb,xa:xb],(1-ss(d,.72,1.05))*(.35+.6*r.random()))
    return m
if not hand:
    g0=L@np.array([.3,.59,.11],np.float32); k0=ok.astype(np.float32); q0=lambda I,s:np.asarray(Image.fromarray(gf(I[::4,::4],s/mm/4).astype(np.float32)).resize((R,R),Image.BICUBIC)); kk=np.maximum(q0(k0,.8),.05); m1=q0(g0*k0,.8)/kk; dev=np.sqrt(np.maximum(q0(g0*g0*k0,.8)/kk-m1**2,0))/np.maximum(m1,.02)
    hl=hairline(M[...,:3].reshape(-1,3)).reshape(R,R); earuv0=np.zeros((R,R),bool); earuv0[:int(.27*R),int(.70*R):]=True; zone=ok&(~earuv0)&(hl>-.050)&(((y>-.075)|(z>E+.040))); stub=np.clip(q0(ss(dev,.10,.20).astype(np.float32)*zone,1.6)*1.8,0,1)*zone; stub=np.maximum(stub,ss(hl,.0,.012)*zone); w0=k0*(stub<.05)*(~earuv0); ww=q0(w0,9.); fill=np.stack([q0(L[...,c]*w0,9.) for c in range(3)],2)/np.maximum(ww,1e-3)[...,None]; print(T,'stubble zone',round(float(stub[ok].mean()),3))
    fill=np.where((ww>.02)[...,None],fill,np.median(L[w0>0],axis=0)); L=mix(L,fill*(1+.05*noise(1.6,43))[...,None],stub); O=L.copy()   # the young woman's shaved scalp and hairline become plain skin first
    lum=L@np.array([.3,.59,.11],np.float32); t2=tone*(1+.05*noise(6,41)+.04*noise(1.6,42))[...,None]; earuv=np.zeros((R,R),bool); earuv[:int(.27*R),int(.70*R):]=True
    scalp=ss(z+.35*np.clip(-y-.05,0,1)*-1,1.655,1.680)*(~earuv); back=np.maximum(ss(y,-.005,.03)*ss(z,1.50,1.53),ss(y,-.075,-.045)*ss(z,1.585,1.615))*(~earuv); O=mix(O,t2,.90*np.maximum(scalp,back*.85)); bt=(ax-.0125)/.0435; bz=E+.0152+.0042*np.sin(np.clip(bt/.68,0,1)*np.pi/2)-.0068*np.maximum(0,(np.clip(bt,0,1)-.68)/.32)**1.4; bed=np.exp(-((z-bz)/.0062)**2)*ss(bt,-.15,.05)*(1-ss(bt,.95,1.12))*(y<-.055); O=mix(O,t2*.97,.85*bed)
    st=ss(z,1.488,1.520)*(1-ss(z,E-.072,E-.050))*(ax<.090)*(y<.03)*(~earuv); lip=np.exp(-((z-MZ)/.0125)**4)*(ax<.030)*(y<-.10); st*=1-lip; O=mix(O,t2*np.array([1.,.97,.96]),.0*st)
    g_=O@np.array([.3,.59,.11],np.float32); O=mix(O,np.repeat(g_[...,None],3,2)*np.array([1.10,.98,.86]),np.full((R,R),.16)); O*=.965
    nl=np.exp(-(((ax-(.0265+.18*np.clip(E-.040-z,-.012,.05)))/.0055)**2))*ss(z,E-.075,E-.060)*(1-ss(z,E-.036,E-.026))*(y<-.09); O=mix(O,t2*.96,.45*nl)   # the red crease that is baked beside the nose
    red=np.exp(-((ax/.013)**2+((z-(E-.043))/.014)**2))*(y<-.13)+.65*np.exp(-(((ax-.046)/.018)**2+((z-(E-.046))/.018)**2))*(y<-.06); cap=np.maximum(0,.16-np.abs(noise(.9,51)))/.16; O=mix(O,lin(.73,.40,.35),red*(.12+.22*cap*(noise(4,52)>0)))
    eyeb=np.exp(-(((ax-.034)/.017)**2+((z-(E-.017))/.0085)**2))*(y<-.06)+.7*np.exp(-(((ax-.034)/.019)**2+((z-(E+.009))/.0065)**2))*(y<-.06); O=mix(O,lin(.60,.42,.40),.34*eyeb); O=mix(O,lin(.76,.55,.50),.62*lip); hl=hairline(M[...,:3].reshape(-1,3)).reshape(R,R); hz=ss(hl,.001,.014)*(~earuv)*ok; O=mix(O,lin(.80,.76,.72)*(1+.10*noise(1.2,91))[...,None],.80*hz)
    dots=gf(np.random.default_rng(61).standard_normal((R,R)).astype(np.float32),.85); dots/=dots.std(); O=mix(O,lin(.90,.89,.86),st*0.); h_st=np.clip((dots-1.25)/.5,0,1)*st
    O=mix(O,lin(.50,.33,.23),.62*spots(30,ok&(z>1.60)&(y<.06)&((ax>.040)|(z>1.70))&~earuv,.7,3.4,71)); O=mix(O,lin(.56,.38,.28),.45*spots(90,ok&(z>1.56),.35,1.0,72))
    hr=ss(1.695-.55*np.clip(y,-.06,.0)*-1-z,0.,.012)*ss(y,-.045,-.020)*(~earuv)*ss(z,1.555,1.60)*ok; O=mix(O,lin(.80,.77,.73),.0*hr)
    Ro2=np.clip(Ro+.05+.10*deep-.12*scalp,.32,.85)
else:
    v=np.clip(gf(h,2)/.5,0,1)*up; O=mix(O,lin(.55,.47,.50),.30*v); O=mix(O,lin(.52,.35,.25),.60*spots(26,ok&(up>.5),.6,2.8,81)); g_=O@np.array([.3,.59,.11],np.float32); O=mix(O,np.repeat(g_[...,None],3,2)*np.array([1.10,.98,.86]),.12*up); Ro2=np.clip(Ro+.06,0,.9)
O=mix(O,O*np.array([.76,.64,.58]),.55*deep**.8); O=np.where(ok[...,None],O,L).clip(0,1); sr=np.where(O<=.0031308,O*12.92,1.055*O**(1/2.4)-.055)
def grow(I,n=10):   # carry the colours a little past the edge, no dark seams
    m=ok.copy(); I=I.copy()
    for _ in range(n):
        for ay,sh in ((0,1),(0,-1),(1,1),(1,-1)): r=np.roll(m,sh,ay)&~m; I[r]=np.roll(I,sh,ay)[r]; m|=r
    return I
sv=lambda I,n,q,rs=None:(lambda im:(im if rs is None else im.resize((rs,rs),Image.LANCZOS)).save(f'tex/{T}_{n}.webp',quality=q,method=4))(Image.fromarray((I.clip(0,1)*255+.5).astype(np.uint8)))
sv(grow(sr),'Color',90); sv(grow(Nn*.5+.5),'Normal',90); r3=np.zeros((R,R,3),np.float32); r3[...,0]=1; r3[...,1]=grow(Ro2[...,None])[...,0]; sv(r3,'Rough',88,R//2); print(T,'height mm',round(float(h.min()),2),round(float(h.max()),2))

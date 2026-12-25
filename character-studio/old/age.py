"""What age does to his shape: one smooth push of space, so skin, clothes, brows and lashes all move together. Metres, Blender axes (-y is his front, z up)."""
import json,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D_=json.load(open(H+'/joints.json')); J={k:np.array(v) for k,v in D_['J'].items()}; EY={k:np.array(v) for k,v in D_['eyes'].items()}; ez=EY['L'][2]; MZ=1.567; ER=.0125
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def line(P,px,pz,w,both=True):   # closeness to a curve drawn on the face as seen from the front
    ax=np.abs(P[:,0]); s=np.linspace(0,1,50); X=np.interp(s,np.linspace(0,1,len(px)),px); Z=np.interp(s,np.linspace(0,1,len(pz)),pz); d=np.hypot(ax[:,None]-X,P[:,2][:,None]-Z); k=d.argmin(1); return np.exp(-(d.min(1)/w)**2)*np.sin(np.pi*np.clip(s[k],.04,.96))**.6*ss(-P[:,1],.05,.075)
ID=dict(long=5,head=-.015,jaw=-.045,chin=3,chinD=2,bone=2.5,noseW=.17,noseL=3.5,noseP=3.5,hump=3.5,ridge=2.5,eyeX=-1.2,eyeS=-.02,tilt=-3.5,mouthW=.07,ear=.13)   # his own bones (same measures as faces.js), so he is not the first man grown old
def ident(P,brow=False):
    P=np.asarray(P,float); f=ID; x=P[:,0]; y=P[:,2]; z=-P[:,1]; s=np.sign(x); a=np.abs(x); m=.001; ex,ey,ec=.0343,1.6428,.1209; ti=np.radians(f['tilt']); g=lambda dx,dy,dz,sx,sy,sz:np.exp(-((dx/sx)**2+(dy/sy)**2+(dz/sz)**2)); up=ss(y+np.maximum(0,z-.07)*.8,1.475,1.525); w=1-ss(np.sqrt((a-ex)**2+(y-ey)**2+(z-ec)**2),.0195,.038); q=1-w; ny=ey-.043
    low=1-ss(y,MZ+.016,ey-.020); X=a*f['head']+a*f['jaw']*(1-ss(y,MZ-.012,ey-.025))*ss(a,.012,.05)*ss(z,-.05,.02); Y=-f['long']*m*low*ss(z,-.03,.05); Z=0*a
    c=g(a,y-(MZ-.042),z-.125,.024,.018,.04); Z=Z+f['chin']*m*c; Y=Y-f['chinD']*m*c; c=g(a-.056,y-(ey-.030),z-.098,.017,.014,.03); X=X+f['bone']*m*c*.8; Z=Z+f['bone']*m*c*.6
    X=X+a*f['noseW']*g(0,y-ny,z-.158,1,.019,.03)*(1-ss(a,.019,.030))*1.15; Y=Y-f['noseL']*m*g(a,y-ny,z-.165,.017,.017,.026); Z=Z+f['noseP']*m*g(a,y-(ny+.004),z-.168,.014,.018,.024)+f['hump']*m*g(a,y-(ey-.014),z-.15,.009,.012,.03)+f['ridge']*m*g(a-.024,y-(ey+.018),z-.135,.026,.008,.03)*q
    X=X+a*f['mouthW']*g(0,y-MZ,z-.135,1,.016,.035)*(1-ss(a,.030,.050)); c=ss(a,.073,.083)*(1-ss(np.hypot((y-1.625)/.046,(z-.004)/.046),.8,1.2)); X=X+(a-.068)*f['ear']*2*c; Y=Y+(y-1.628)*f['ear']*c; Z=Z+(z-.012)*f['ear']*c
    dx,dy,dz=a-ex,y-ey,z-ec; X=X*q+w*(ex*f['head']+f['eyeX']*m+dx*f['eyeS']-dy*np.sin(ti)); Y=Y*q+w*(dy*f['eyeS']+dx*np.sin(ti)); Z=Z*q+w*dz*f['eyeS']; return np.c_[X*s*up,-Z*up,Y*up]
def field(P,face=True,body=True):
    P=np.asarray(P,float); x,y,z=P.T; sg=np.sign(x); ax=np.abs(x); D=np.zeros_like(P); Q=np.c_[ax,y,z]
    def b(c,s,d):   # soft push, mirrored
        w=np.exp(-(((Q-np.array(c))/np.array(s))**2).sum(1)); D[:,0]+=w*d[0]*sg; D[:,1]+=w*d[1]; D[:,2]+=w*d[2]
    if face:
        k=(z>1.40)&(ax<.13)
        b((.066,-.078,ez+.030),(.018,.030,.024),(-.0050,0,0)); b((.052,-.095,ez-.060),(.019,.030,.020),(-.0060,.0035,0))      # temples, cheeks
        b((.045,-.090,1.541),(.015,.028,.014),(.0040,-.0015,-.0085)); b((.020,-.125,1.520),(.018,.03,.012),(0,0,-.0030))                   # jowls
        b((0,-.165,ez-.044),(.016,.022,.015),(0,-.0020,-.0055)); b((.013,-.150,ez-.044),(.008,.02,.010),(.0016,0,-.0015))                      # nose
        b((0,-.140,MZ),(.026,.030,.013),(0,.0030,0)); b((.030,-.125,MZ-.004),(.010,.03,.010),(0,0,-.0034))                                        # lips
        b((.040,-.110,ez+.020),(.018,.030,.010),(0,-.0004,-.0040)); b((.030,-.120,ez-.021),(.013,.030,.0052),(0,-.0026,-.0012))                       # brow edge, bags
        f=lambda px,pz,w,d:D.__setitem__((slice(None),1),D[:,1]+line(P,px,pz,w)*d)
        f([.0185,.027,.0335,.037],[ez-.036,ez-.046,ez-.060,ez-.076],.0030,.0026); f([.024,.0335,.041,.045],[ez-.034,ez-.044,ez-.058,ez-.074],.0060,-.0026)  # nose to mouth: the fold and the cheek over it
        f([.034,.0365,.037],[MZ-.010,MZ-.024,MZ-.038],.0028,.0020); f([.016,.027,.038,.045],[ez-.0275,ez-.0320,ez-.0320,ez-.0250],.0024,.0014)                  # mouth corner down to the jaw, under the bags
        e=np.minimum(*[np.linalg.norm(P-EY[s],axis=1) for s in 'LR']); D*=(ss(e,ER+.0022,ER+.0070)*k)[:,None]                                             # lids stay on the eyeball
        r=ss(ax,.070,.078)*ss(z,1.555,1.575)*(1-ss(z,1.675,1.690))*ss(y,-.060,-.035)*(1-ss(y,.03,.05)); c=np.array([.070,-.012,1.628]); D+=(r[:,None]*np.c_[(ax-c[0])*.10*sg,(y-c[1])*.12,(z-c[2])*.13-.0035*(1-ss(z,1.585,1.615))])   # ears
        n=ss(z,1.440,1.475)*(1-ss(z,1.500,1.530))*(1-ss(ax,.060,.115)); D[:,0]-=n*x*.07; D[:,1]-=n*(y+.02)*.05                                                 # neck: thinner, cords, loose skin
        g=ss(z,1.445,1.470)*(1-ss(z,1.505,1.520))*ss(-y,.02,.05)*(ax<.05); D[:,1]-=g*(.0048*np.exp(-((ax-.013)/.0050)**2)-.0020*np.exp(-(ax/.006)**2)); b((0,-.075,1.512),(.020,.028,.012),(0,-.002,-.0075))
    if body:
        t=1-ss(z,1.435,1.515); D0=D.copy(); D[:]=0
        b((0,-.13,1.065),(.125,.11,.090),(0,-.044,-.006)); b((.085,-.14,1.315),(.065,.07,.055),(0,.013,-.008)); b((0,.10,1.37),(.13,.07,.10),(0,.013,0)); b((.08,.13,.93),(.08,.07,.07),(0,-.017,-.006)); b((.185,0,1.44),(.055,.09,.05),(-.004,0,-.011)); D*=t[:,None]; D+=D0
        # thinner limbs: every point moves toward the nearest place on the bone line, so nothing tears at the joints
        for ch,ks,lo,far in ((('shoulder','elbow','wrist'),((0,1),(.10,.94),(.24,.87),(.5,.89),(.72,.88),(.90,.95),(.98,1),(1,1)),(.150,.200),(.095,.150)),(('hip','knee','ankle'),((0,1),(.12,1),(.26,.94),(.5,.95),(.72,.92),(.92,.98),(1,1)),(.004,.05),(.13,.19))):
            for q,g_ in (('L',1),('R',-1)):
                K=[J[c+q] for c in ch]; l=[np.linalg.norm(K[1]-K[0]),np.linalg.norm(K[2]-K[1])]; best=np.full(len(P),9.); O_=np.zeros_like(P); u=np.zeros(len(P))
                for i in (0,1): v=K[i+1]-K[i]; t_=np.clip(((P-K[i])@v)/(v@v),0,1); r=P-K[i]-t_[:,None]*v; d=np.linalg.norm(r,axis=1); w=1/(1+np.exp(-(best-d)/.004)); O_=O_*(1-w)[:,None]+r*w[:,None]; u=u*(1-w)+((t_*l[0]) if i==0 else (l[0]+t_*l[1]))/sum(l)*w; best=np.minimum(best,d)
                sc=np.interp(u,*zip(*ks)); k_=ss(g_*x,*lo)*(1-ss(best,*far))*((1-ss(z,.86,.97)) if ch[0]=='hip' else 1); D+=O_*((sc-1)*k_)[:,None]
    return D+ident(P) if face else D
def bend(P,N,**k):   # how surface directions turn with it
    e=4e-4; F0=field(P,**k); Jm=np.stack([(field(P+np.eye(3)[i]*e,**k)-field(P-np.eye(3)[i]*e,**k))/(2*e) for i in range(3)],2)+np.eye(3); n=np.linalg.solve(np.swapaxes(Jm,1,2),N[:,:,None])[:,:,0]; return P+F0,n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]

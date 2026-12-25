"""What age does to her shape: one smooth push of space, so skin, clothes, brows and lashes all move together. Metres, Blender axes (-y is his front, z up)."""
import json,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D_=json.load(open(H+'/joints.json')); J={k:np.array(v) for k,v in D_['J'].items()}; EY={k:np.array(v) for k,v in D_['eyes'].items()}; ez=EY['L'][2]; MZ=1.574; ER=.0138
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def line(P,px,pz,w,both=True):   # closeness to a curve drawn on the face as seen from the front
    ax=np.abs(P[:,0]); s=np.linspace(0,1,50); X=np.interp(s,np.linspace(0,1,len(px)),px); Z=np.interp(s,np.linspace(0,1,len(pz)),pz); d=np.hypot(ax[:,None]-X,P[:,2][:,None]-Z); k=d.argmin(1); return np.exp(-(d.min(1)/w)**2)*np.sin(np.pi*np.clip(s[k],.04,.96))**.6*ss(-P[:,1],.05,.075)
ID=dict(long=-3,head=.022,jaw=-.045,chin=-.5,chinD=-1.5,bone=2.2,noseW=.15,noseL=2.2,noseP=1.2,hump=.6,ridge=-.5,eyeX=.8,eyeS=-.055,tilt=-4.5,mouthW=-.02,ear=.10)   # her own bones: a rounder, shorter face than the young woman's
def ident(P,brow=False):
    P=np.asarray(P,float); f=ID; x=P[:,0]; y=P[:,2]; z=-P[:,1]; s=np.sign(x); a=np.abs(x); m=.001; ex,ey,ec=.0353,1.6452,.1235; ti=np.radians(f['tilt']); g=lambda dx,dy,dz,sx,sy,sz:np.exp(-((dx/sx)**2+(dy/sy)**2+(dz/sz)**2)); up=ss(y+np.maximum(0,z-.07)*.8,1.475,1.525); w=1-ss(np.sqrt((a-ex)**2+(y-ey)**2+(z-ec)**2),.0195,.038); q=1-w; ny=ey-.043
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
        b((.066,-.078,ez+.028),(.018,.030,.024),(-.0032,0,0)); b((.052,-.100,ez-.052),(.018,.028,.018),(-.0022,.0020,-.0030))              # temples, cheekbone
        b((.046,-.095,1.560),(.018,.030,.018),(.0030,-.0022,-.0075)); b((.022,-.125,1.528),(.018,.03,.012),(.001,0,-.0042))                 # soft full cheeks that hang, jowls
        b((0,-.165,ez-.044),(.016,.022,.015),(0,-.0010,-.0035)); b((.013,-.150,ez-.044),(.008,.02,.010),(.0014,0,-.0010))                   # nose
        b((0,-.140,MZ),(.026,.030,.014),(0,.0062,0)); b((0,-.150,MZ+.008),(.024,.03,.0065),(0,.0016,-.0030)); b((0,-.150,MZ-.010),(.024,.03,.0075),(0,.0022,.0036)); b((.030,-.125,MZ-.003),(.010,.03,.010),(0,0,-.0016))   # thin lips
        b((.040,-.110,ez+.020),(.018,.030,.011),(0,-.0010,-.0062)); b((.030,-.120,ez-.021),(.013,.030,.0055),(0,-.0024,-.0014))             # brow edge, bags
        f=lambda px,pz,w,d:D.__setitem__((slice(None),1),D[:,1]+line(P,px,pz,w)*d)
        f([.0185,.027,.0335,.037],[ez-.036,ez-.046,ez-.060,ez-.074],.0036,.0022); f([.024,.0335,.041,.045],[ez-.034,ez-.044,ez-.058,ez-.072],.0070,-.0030)
        f([.034,.0365,.037],[MZ-.010,MZ-.024,MZ-.036],.0030,.0015); f([.016,.027,.038,.045],[ez-.0285,ez-.0325,ez-.0325,ez-.0260],.0026,.0012)
        e=np.minimum(*[np.linalg.norm(P-EY[s],axis=1) for s in 'LR']); D*=(ss(e,ER+.0022,ER+.0070)*k)[:,None]
        r=ss(ax,.070,.078)*ss(z,1.555,1.575)*(1-ss(z,1.675,1.690))*ss(y,-.060,-.035)*(1-ss(y,.03,.05)); c=np.array([.070,-.012,1.628]); D+=(r[:,None]*np.c_[(ax-c[0])*.06*sg,(y-c[1])*.08,(z-c[2])*.10-.0030*(1-ss(z,1.585,1.615))])
        n=ss(z,1.440,1.475)*(1-ss(z,1.500,1.530))*(1-ss(ax,.060,.115)); D[:,0]+=n*x*.03; b((0,-.080,1.520),(.026,.030,.014),(0,-.004,-.0080)); g=ss(z,1.445,1.470)*(1-ss(z,1.505,1.520))*ss(-y,.02,.05)*(ax<.05); D[:,1]-=g*(.0026*np.exp(-((ax-.013)/.0055)**2)-.0010*np.exp(-(ax/.006)**2))   # fuller neck, soft under the chin
    if body:
        t=1-ss(z,1.435,1.515); D0=D.copy(); D[:]=0
        K_=[J[c+'L'] for c in ('shoulder','elbow','wrist')]; da=np.full(len(P),9.)
        for i in (0,1): v=K_[i+1]-K_[i]; t_=np.clip(((Q-K_[i])@v)/(v@v),0,1); da=np.minimum(da,np.linalg.norm(Q-K_[i]-t_[:,None]*v,axis=1))
        torso=np.maximum(ss(da,.050,.078),1-ss(ax,.13,.17))      # the arms stay out of it
        b((.085,-.150,1.310),(.060,.065,.050),(0,.014,-.030)); b((.080,-.150,1.215),(.065,.070,.050),(0,-.012,-.014))              # bust sits lower
        b((0,-.13,1.080),(.14,.10,.090),(0,-.037,-.004)); b((0,-.12,1.185),(.12,.10,.060),(0,-.012,0)); b((.150,-.01,1.105),(.070,.12,.085),(.031,0,0)); b((.140,0,1.205),(.060,.11,.055),(.009,0,0)); b((0,.075,1.10),(.15,.06,.09),(0,.020,0))   # soft belly, fuller waist
        b((.17,0,.965),(.07,.12,.07),(.014,0,0)); b((0,.095,1.385),(.13,.07,.09),(0,.013,0)); b((.08,.14,.935),(.085,.07,.075),(0,-.043,-.012)); b((.130,.030,1.165),(.055,.085,.060),(.011,.006,0)); b((0,.070,1.17),(.12,.05,.06),(0,.010,0))   # flatter seat, no young waist
        D*=torso[:,None]
        b((.180,0,1.44),(.055,.09,.05),(-.004,0,-.004)); D*=t[:,None]; D+=D0
        # thinner limbs: every point moves toward the nearest place on the bone line, so nothing tears at the joints
        for ch,ks,lo,far in ((('shoulder','elbow','wrist'),((0,1),(.10,1.01),(.24,1.03),(.5,.97),(.72,.94),(.90,.97),(.98,1),(1,1)),(.150,.200),(.095,.150)),(('hip','knee','ankle'),((0,1),(.12,1),(.26,1.),(.5,1.),(.72,.95),(.92,1.),(1,1)),(.004,.05),(.13,.19))):
            for q,g_ in (('L',1),('R',-1)):
                K=[J[c+q] for c in ch]; l=[np.linalg.norm(K[1]-K[0]),np.linalg.norm(K[2]-K[1])]; best=np.full(len(P),9.); O_=np.zeros_like(P); u=np.zeros(len(P))
                for i in (0,1): v=K[i+1]-K[i]; t_=np.clip(((P-K[i])@v)/(v@v),0,1); r=P-K[i]-t_[:,None]*v; d=np.linalg.norm(r,axis=1); w=1/(1+np.exp(-(best-d)/.004)); O_=O_*(1-w)[:,None]+r*w[:,None]; u=u*(1-w)+((t_*l[0]) if i==0 else (l[0]+t_*l[1]))/sum(l)*w; best=np.minimum(best,d)
                sc=np.interp(u,*zip(*ks)); k_=ss(g_*x,*lo)*(1-ss(best,*far))*((1-ss(z,.86,.97)) if ch[0]=='hip' else 1); D+=O_*((sc-1)*k_)[:,None]
    return D+ident(P) if face else D
def bend(P,N,**k):   # how surface directions turn with it
    e=4e-4; F0=field(P,**k); Jm=np.stack([(field(P+np.eye(3)[i]*e,**k)-field(P-np.eye(3)[i]*e,**k))/(2*e) for i in range(3)],2)+np.eye(3); n=np.linalg.solve(np.swapaxes(Jm,1,2),N[:,:,None])[:,:,0]; return P+F0,n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]

def hairline(P):   # above 0: hair grows here (metres inside the edge)
    x,y,z=P.T; low=np.interp(y,[-.150,-.133,-.115,-.095,-.075,-.063,-.045,0,.030,.060,.09],[1.715,1.706,1.698,1.682,1.660,1.640,1.632,1.628,1.606,1.592,1.590]); return z-low

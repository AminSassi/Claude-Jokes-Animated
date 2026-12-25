# Stage 5: every move, as local bone transforms per frame, plus props in world space. Contact is checked and corrected on the skinned mesh.
import sys,os,json,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stance import *
from types import SimpleNamespace as NS
from mathutils.bvhtree import BVHTree
out=sys.argv[-1]; ONLY=os.environ.get('MOVES','').split(',') if os.environ.get('MOVES') else None; S_='C:/Users/me/AppData/Local/Temp/claude/s/885726633797/scratchpad'
J={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}; g=pickle.load(open(out+'/grips.pkl','rb')); Hd={k:NS(**v) for k,v in g['H'].items()}; GR,REL=g['GR'],g['REL']
rig=bpy.data.objects['Rig']; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}
rt=Retarget([S_+'/ual1.npz',S_+'/ual2.npz'],J,par,order); TN=next((json.load(open(out+q)) for q in ('/tune.json','/gait.json') if os.path.exists(out+q)),{}); st=Stand(rt,Hd,REL,TN.get('stance')); TW=['twist.L','twist.R']
class Skin:
    def __init__(s,name,keep=None):
        o=bpy.data.objects[name]; me=o.data; s.co=vco(me); G={x.index:x.name for x in o.vertex_groups}; s.W=np.zeros((len(s.co),len(order)))
        for v in me.vertices:
            for e in v.groups:
                if G[e.group] in rest: s.W[v.index,order.index(G[e.group])]=e.weight
        s.W/=np.maximum(s.W.sum(1),1e-9)[:,None]; s.F=[tuple(p.vertices) for p in me.polygons]; s.h=np.c_[s.co,np.ones(len(s.co))]
    def w(s,names): return s.W[:,[order.index(n) for n in names]].sum(1)
    def pose(s,M,idx=None):
        A=np.array([M[b] for b in order]).reshape(len(order),16); W=s.W if idx is None else s.W[idx]; h=s.h if idx is None else s.h[idx]; return np.einsum('nij,nj->ni',(W@A).reshape(-1,4,4),h)[:,:3]
body,shirt,trous,shoes=[Skin(n) for n in ('Body','Shirt','Trousers','Shoes')]
AX=['hips','spine','chest','upperchest']; tw=shirt.w(AX+['clavicle.L','clavicle.R']); TF=[f for f in shirt.F if min(tw[list(f)])>.6]
hb=body.w(['head','neck']); HF=[f for f in body.F if min(hb[list(f)])>.9][::1]; hv=sorted({i for f in HF for i in f}); hm={v:k for k,v in enumerate(hv)}; HF=[tuple(hm[i] for i in f) for f in HF]; hv=np.array(hv)
HN={s:[f'hand.{s}']+[f'{n}{i}.{s}' for n in FING for i in (1,2,3)] for s in 'LR'}; hi={s:np.nonzero(body.w(HN[s])>.5)[0][::14] for s in 'LR'}; fi={s:(lambda q:q[::max(3,len(q)//350)])(np.nonzero(shirt.w([f'forearm.{s}',f'twist.{s}',f'hand.{s}'])>.85)[0]) for s in 'LR'}
sfoot={s:np.nonzero(shoes.w([f'foot.{s}',f'toe.{s}'])>.5)[0][::3] for s in 'LR'}
col=Skin.__new__(Skin); _z=np.load(out+'/collider.npz'); assert _z['order'].tolist()==order; col.co=_z['co']; col.W=_z['W']; col.h=np.c_[col.co,np.ones(len(col.co))]; CF=_z['F'].tolist()
clothed=col.W[:,[order.index(b) for b in ('head','neck')]].sum(1)<.5; CLOTH=.007   # his real closed body; cloth thickness is added as a margin
_sa=shirt.w([f'{b}.{q}' for q in 'LR' for b in ('upperarm','forearm','twist','hand')]); _sf=[f for f in shirt.F if max(_sa[list(f)])<.30]; _tf=list(trous.F)
def colliders(M): return [BVHTree.FromPolygons(col.pose(M).tolist(),CF)]+[(BVHTree.FromPolygons(o.pose(M).tolist(),F_),) for o,F_ in ((shirt,_sf),(trous,_tf))]   # his body and the clothes as they really hang
def depth(P,cs):   # deepest point inside any collider and the way out
    best=(0,None)
    for c in cs:
        worn=isinstance(c,tuple); c=c[0] if worn else c
        for p in P:
            q,n,fi_,d=c.find_nearest(Vector(p),.035 if worn else .09)
            if q is not None:
                e=(Vector(p)-q).dot(n); mg=.0015 if worn else CLOTH if clothed[CF[fi_][0]] else 0.
                if e<mg and abs(e)>.6*d and mg-e>best[0]: best=(mg-e,np.array(n))
    return best
_hf={s:(lambda hs:[f for f in body.F if all(i in hs for i in f)])(set(np.nonzero(body.w(HN[s])>.6)[0].tolist())) for s in 'LR'}
def clearhands(M,sides='LR',gap=.002,fix=True):
    res={}; cs0=colliders(M)
    for s in sides:
        o_='R' if s=='L' else 'L'; cs=cs0+[(BVHTree.FromPolygons(body.pose(M).tolist(),_hf[o_]),)]
        dd=np.zeros(3); d0=None
        for it in range(14 if fix else 1):
            P=np.r_[body.pose(M,hi[s]),shirt.pose(M,fi[s])]; d,n=depth(P,cs); d0=d if d0 is None else d0
            if n is None or d<.0015 or not fix: break
            dd+=n*(d+gap); shift(M,s,n*(d+gap))
        res[s]=(d0,d,dd)
    return res
def shift(M,s,v,pole=None):
    w=ap(M['hand.'+s],J['wrist'+s][None])[0]; E=ap(M['forearm.'+s],J['elbow'+s][None])[0]; S=ap(M['clavicle.'+s],J['shoulder'+s][None])[0]; Rh=M['hand.'+s][:3,:3]; loc={b:np.linalg.inv(M[par[b]])@M[b] for b in HN[s][1:]}
    pl=E-(S+w)/2; pl=pl if np.linalg.norm(pl)>.02 else np.array([0,1.,0]); pl=pl if pole is None else np.asarray(pole,float); rt.arm(M,s,Rh,w+v,pl)
    for b in HN[s][1:]: M[b]=M[par[b]]@loc[b]
def shiftall(M,v):
    T_=T(v)
    for b in M: M[b]=T_@M[b]
_cap=np.nonzero((body.w(['head'])>.6)&((body.co[:,1]>-.02)|(body.co[:,2]>1.70)))[0][::5] if os.path.exists(out+'/pony_rest.npz') else None   # long hair is thicker than skin
def floor(M):   # nothing goes under the floor: lift the body if it lies on it, else lift just the foot
    lo=min(trous.pose(M)[:,2].min(),shirt.pose(M)[:,2].min(),body.pose(M,slice(None,None,9))[:,2].min()); lo=lo if _cap is None else min(lo,body.pose(M,_cap)[:,2].min()-.034); up=max(0,-lo); 
    if up: shiftall(M,[0,0,up])
    for s in 'LR':
        for _ in range(3):
            z=shoes.pose(M,sfoot[s])[:,2].min()
            if z>-.002: break
            a=ap(M['foot.'+s],J['ankle'+s][None])[0]; rt.leg(M,s,a+np.array([0,0,-z]),M['foot.'+s][:3,:3],M['toe.'+s][:3,:3])
    return up
ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def seg(t,keys):   # smooth keyed value: [(time,value),...]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b: return np.asarray(va,float)+(np.asarray(vb,float)-np.asarray(va,float))*ss((t-a)/(b-a) if b>a else 1)
    return np.asarray(keys[-1][1],float)
def blendF(A,B,k):   # blend two finger poses
    o={}
    for b in set(A)|set(B):
        a,c=Matrix(A.get(b,np.eye(4))),Matrix(B.get(b,np.eye(4))); q=a.to_quaternion().slerp(c.to_quaternion(),float(k)); n=b[:-2]; h=J[n+b[-1]]; o[b]=T(h)@np.array(q.to_matrix().to_4x4())@T(-h)
    return o
def lean(deg,neck=.35):
    def f(R):
        for k,w in (('spine',.35),('chest',.7),('upperchest',1)): R[k]=rotv([1,0,0],-deg*w)@R[k]
        for k in list(R):
            if k in('neck',): R[k]=rotv([1,0,0],-deg*neck)@R[k]
            elif k[:-2] in ('clavicle','upperarm','forearm','hand') or k[:-3] in FING: R[k]=rotv([1,0,0],-deg)@R[k]
    return f
def resample(C,n):   # same motion over n frames
    o=[]
    for x in np.linspace(0,len(C)-1,n):
        i=int(x); j=min(i+1,len(C)-1); k=x-i; S=C[i]*(1-k)+C[j]*k
        U,_,Vt=np.linalg.svd(S[:,:3,:3]); S[:,:3,:3]=U@Vt; o.append(S)
    return np.array(o)
def calm(C,k):   # smaller arm swing: each arm bone stays nearer its average
    H=[]
    for S in C: rt.frame(S); H.append({b:rt.R[b].copy() for b in rt.R if b[:-2] in('upperarm','forearm','hand')})
    o=[{} for _ in H]
    for b in H[0]:
        U,_,Vt=np.linalg.svd(np.mean([h[b] for h in H],0)); m=Matrix((U@Vt).tolist()).to_quaternion()
        for i,h in enumerate(H): o[i][b]=np.array(m.slerp(Matrix(h[b].tolist()).to_quaternion(),k).to_matrix())
    return o
STP=TN.get('stance',{}).get('stoop',0); HOLD=np.array(TN.get('hold',[0,0,0.]))
def front(M,p):   # a point carried in front of the chest, level even when the back is bent
    h=J['upper']; return ap(M['upperchest'],h[None])[0]+euler(-STP,0,0)@M['upperchest'][:3,:3]@(np.asarray(p,float)-h)+HOLD
def fromclip(name,fing=REL,mod=None,side='LR',n=0):
    n=TN.get('frames',{}).get(name,n); C=rt.clip(name); C=resample(C,n) if n else C; F=[]; g_=TN.get('gait',{}).get(name); amp=None
    if g_:   # her own way of moving: feet closer to one line, more hip, elbows nearer
        rt.narrow=g_.get('narrow',1.); rt.stride=g_.get('stride',1.); rt.lift=g_.get('lift',1.); rt.rise=g_.get('rise',0.); arms_=calm(C,g_['calm']) if 'calm' in g_ else None
        if 'knee' in g_: rt.kneedir={'L':np.array([g_['knee'],-1,.25]),'R':np.array([-g_['knee'],-1,.25])}
        if g_.get('sway'):
            H=[]
            for S in C: rt.frame(S); H.append(rt.R['hips'].copy())
            U_,_,Vt=np.linalg.svd(np.mean(H,0)); Hm=U_@Vt; amp=[]
            for R0 in H: e=Matrix((R0@Hm.T).tolist()).to_euler('XYZ'); amp.append(np.array(__import__('mathutils').Euler((e.x,e.y*g_['sway'],e.z*g_.get('turn',1.2)),'XYZ').to_matrix())@Hm)
    for i_,S in enumerate(C):
        def md(R,i_=i_):
            if mod: mod(R)
            if amp is not None: R['hips']=amp[i_]
            if g_ and arms_: R.update(arms_[i_])
            stoop(R,STP*(g_ or {}).get('stoop',1.),True)
        M=rt.frame(S,arms_out=(g_ or {}).get('arms',0),mod=md)
        if fing:
            for s in side: rt.fingers(M,s,fing[s])
        F.append(M)
    rt.narrow=1.; rt.stride=1.; rt.lift=1.; rt.rise=0.; rt.kneedir={}; return F
def overstand(name,fing=REL,keep='LR'):   # his own legs and stance, the clip's upper body
    C=rt.clip(name); n=len(C); F=[]
    for i,S in enumerate(C):
        rt.frame(S); Rc={k:v.copy() for k,v in rt.R.items()}; I=Rc['hips'].T; ph=i/(n-1)
        def ex(R):
            for k in ('spine','chest','upperchest','neck','head'): R[k]=R[k]@I@Rc[k]
        M=st.frame(ph,extra=ex,arms=False); R_,_,_=st.torso(ph); A=R_['upperchest']@I; Ac=A; A=euler(-.85*STP,0,0)@A if STP else A
        for s in 'LR':
            for b in ['clavicle.'+s,'upperarm.'+s,'forearm.'+s]+HN[s]:
                h=J[rt.head(b)]; R=(Ac if b[:4]=='clav' else A)@Rc[b]
                if b[:-2]=='forearm': d0=J['wrist'+s]-J['elbow'+s]; Ru=M['upperarm.'+s][:3,:3]; R=swing(Ru@d0,R@d0)@Ru
                M[b]=mat(R,h,ap(M[par[b]] if b[:-2]!='hand' else M['forearm.'+s],h[None])[0])
            rt.twist(M,s)
            if fing and s in keep: rt.fingers(M,s,fing[s])
        F.append(M)
    return F
def hold(M,s,grip,Fw,pole,fing=None):   # hand placed so that its solved grip matches the object frame Fw
    Rl,F=GR[grip,s]; Rh=Fw[:3,:3]@F[:3,:3].T; w=Fw[:3,3]+Rh@(J['wrist'+s]-F[:3,3]); miss=rt.arm(M,s,Rh,w,pole); rt.fingers(M,s,fing or Rl); return miss
def cupF(c,tilt=0,yaw=0):   # upright cup in his right hand
    f=unit([.38,-.92,0]); p=unit([.92,.38,0]); Rh=euler(-tilt,0,yaw)@handR(Hd['R'],f,p); F=GR['cup','R'][1]; o=np.eye(4); o[:3,:3]=Rh@F[:3,:3]; o[:3,3]=c; return o
POLE=(-.55,.45,-1)
mv={}; props={}   # places that differ per character
def add(n,F,loop=True,pr=None,src=None,fix=True,speed=0,cam=None): mv[n]=dict(F=F,loop=loop,pr=pr or {},fix=fix,speed=speed)
def want(n): return ONLY is None or n in ONLY
def standing(n,fn,N=120,ex=None):
    F=[];P=[]
    for i in range(N+1):
        ph=i/N; M=st.frame(ph,extra=(lambda R:ex(R,ph)) if ex else None); P.append(fn(M,ph)); F.append(M)
    return F,P
if want('Stand'): add('Stand',standing('',lambda M,ph:None)[0])
if want('Talk'): add('Talk',overstand('Idle_Talking_Loop'))
if want('ArmsFolded'):   # solved in fold.py: both hands lie flat on the opposite arm, and stay there while he breathes
    _f=np.load(out+'/fold.npz'); _k=[k for k in _f.files if k not in ('cost','x')]
    def af(M,ph):
        for b in _k: M[b]=M['upperchest']@_f[b]
        if 'fold' in TN: shift(M,'R',np.array(TN['fold']))
        if 'fold2' in TN: [shift(M,s,np.array(TN['fold2'])) for s in 'LR']   # both arms forward together, the hands keep their places on each other
    add('ArmsFolded',standing('',af)[0],fix=False)
if want('Point'): add('Point',overstand('Interact',fing=None),loop=False)
if want('ThumbsUp'): add('ThumbsUp',overstand('Yes',fing=REL,keep='R'),loop=False)
if want('No'): add('No',overstand('Idle_No_Loop'))
if want('Wave'):
    def wv(M,ph):
        k=float(seg(ph,[(0,0),(.16,1),(.82,1),(1,0)])); a=math.sin(ph*2*math.pi*5)*k; w0=ap(M['hand.R'],J['wristR'][None])[0]; R0=M['hand.R'][:3,:3]; f=unit(np.array([-.18+.42*a,-.10,1])); R1=handR(Hd['R'],f,[.10,-1,.0]); q=Matrix(R0.tolist()).to_quaternion().slerp(Matrix(R1.tolist()).to_quaternion(),k); w1=np.array([-.40+.035*a,-.17,1.50]); w=w0+(w1-w0)*k+np.array([-.10,-.16,0])*math.sin(math.pi*k)
        rt.arm(M,'R',np.array(q.to_matrix()),w,np.array([-.62,1,0])*(1-k)+np.array([-.75,.25,-1])*k); rt.fingers(M,'R',blendF(REL['R'],g['OPEN']['R'],k))
    add('Wave',standing('',wv,105,lambda R,ph:R.update(head=R['head']@euler(0,-3*math.sin(math.pi*ph),0)))[0],loop=False)
hold0=np.array([-.165,-.345,1.185])
def follow(M,p): B=st.frame(0,arms=False); return ap(M['upperchest']@np.linalg.inv(B['upperchest']),(np.asarray(p)+HOLD)[None])[0]
if want('Cup'):
    F,P=standing('',lambda M,ph:(lambda W:(hold(M,'R','cup',W,POLE),W)[1])(cupF(follow(M,hold0)))); add('Cup',F,pr={'Cup':P})
if want('Drink'):
    lipR=np.array(TN.get('lip',[0,-.1630,1.5700]))
    def dk(M,ph):
        t=ph*4.6; k=float(seg(t,[(0,0),(.5,0),(1.5,1),(3.0,1),(4.0,0),(4.6,0)])); tl=float(seg(t,[(0,0),(1.15,2),(1.7,24),(2.6,38),(3.0,24),(3.5,2),(4.6,0)])); lip=ap(M['head'],lipR[None])[0]; YW=46*k; rim=euler(-tl,0,0)@np.array([0,.0400,.0550]); W=np.eye(4)
        c=lip-rim+np.array([0,-.0015,-.0005]); arc=np.array([-.015,-.045,0])*math.sin(math.pi*k); W[:3,3]=follow(M,hold0)*(1-k)+c*k+arc; W[:3,:3]=euler(-tl,0,0)@euler(0,0,YW)@cupF([0,0,0])[:3,:3]; hold(M,'R','cup',W,np.array(POLE)*(1-k)+np.array([-.60,-.10,-1.5])*k); return W
    F,P=standing('',dk,138,lambda R,ph:R.update(head=R['head']@euler(float(seg(ph*4.6,[(0,0),(1.4,3),(1.9,-7),(2.6,-12),(3.1,0),(4.6,0)])),0,0))); add('Drink',F,pr={'Cup':P})
if want('Drill'):
    def dl(M,ph): F=GR['drill','R'][1]; Rh=handR(Hd['R'],[.06,-1,-.02],[1,.06,0]); W=np.eye(4); W[:3,:3]=Rh@F[:3,:3]; W[:3,3]=follow(M,[-.21,-.41,1.17]); hold(M,'R','drill',W,POLE); return W
    F,P=standing('',dl,120,lambda R,ph:R.update(head=R['head']@euler(9,0,-6))); add('Drill',F,pr={'Drill':P})
if want('Paper'):
    for s,q in (('L',1),('R',-1)):   # a sheet has no thickness to push back: the thumb stays in front of it, the fingers behind
        Rl,F=GR['paper',s]; iF=np.linalg.inv(F); grp={'thumb':(('thumb',),1),'fingers':(FING[1:],-1)}
        def side(R,ns,sg):
            M={b:np.eye(4) for b in order}; rt.fingers(M,s,R); ix=np.nonzero(body.w([f'{n}{i}.{s}' for n in ns for i in ((2,3) if ns==('thumb',) else (1,2,3))])>.5)[0]; P=ap(iF,body.pose(M,ix)); k=(np.abs(P[:,0])<.0985)&(np.abs(P[:,1])<.1485); return float((P[k,2]*sg).min()) if k.any() else 1.
        for ns,sg in grp.values():
            for n in ns:
                ax=[unit(np.cross(J[f'{n}3{s}']-J[f'{n}2{s}'],Hd[s].p))]; d0=side(Rl,(n,),sg); best=(d0,0)
                if d0>=-.0004: continue
                R0=Rl.get(f'{n}1.{s}',np.eye(4)); tr=[]
                for a in range(-30,31):
                    Rl[f'{n}1.{s}']=about(J[f'{n}1{s}'],ax[0],a)@R0; tr.append((abs(a),a,side(Rl,(n,),sg)))
                ok=[t for t in sorted(tr) if t[2]>=-.0004]; a=ok[0][1] if ok else max(tr,key=lambda t:t[2])[1]; Rl[f'{n}1.{s}']=about(J[f'{n}1{s}'],ax[0],a)@R0; print('INFO x paper',s,n,'side mm',round(d0*1000,1),'->',round(side(Rl,(n,),sg)*1000,1),'turn',a)
    def pp(M,ph):
        n=unit([0,.64,.77]); C=follow(M,[-.01,-.405,1.275]); W=None
        for s,q in (('L',1),('R',-1)):
            x=np.array([-q,0,0.]); Fw=np.eye(4); Fw[:3,:3]=np.array([x,np.cross(n,x),n]).T; Fw[:3,3]=C; hold(M,s,'paper',Fw,(q*.70,.35,-1))
        W=np.eye(4); x=np.array([1.,0,0]); W[:3,:3]=np.array([x,np.cross(n,x),n]).T; W[:3,3]=C; return W
    F,P=standing('',pp,120,lambda R,ph:R.update(neck=R['neck']@euler(7,0,-2),head=R['head']@euler(13+1.0*math.sin(ph*2*math.pi*3),0,-6+3.5*math.sin(ph*2*math.pi*3+1.3)))); add('Paper',F,pr={'Paper':P})
if want('Phone'):
    ear=np.array(TN.get('ear',[-.0965,-.034,1.622]))
    def ph_(M,ph):
        F=GR['phone','R'][1]; Hh=M['head']; f0=unit([.05,.34,.94]); p=unit(np.array([1,.14,-.10])); p=unit(p-f0*(p@f0)); h_=np.array([Hd['R'].f,Hd['R'].a,Hd['R'].p]).T; a=np.cross(f0,p)*(1 if np.linalg.det(h_)*np.linalg.det(np.array([f0,np.cross(f0,p),p]).T)>0 else -1); u_=unit(f0+a*.95); f=f0 if True else np.cross(a,p) if np.linalg.det(np.array([Hd['R'].f,Hd['R'].a,Hd['R'].p]).T)<0 else np.cross(p,a); f=-f if (np.linalg.det(np.array([f,a,p]).T)>0)!=(np.linalg.det(np.array([Hd['R'].f,Hd['R'].a,Hd['R'].p]).T)>0) else f
        Rr=np.array([f,a,p]).T@np.linalg.inv(np.array([Hd['R'].f,Hd['R'].a,Hd['R'].p]).T); W=np.eye(4); W[:3,:3]=Rr@F[:3,:3]; W[:3,3]=ear-p*.0065-u_*.045; W=Hh@W; hold(M,'R','phone',W,(-.55,-.35,-1)); return W
    F,P=standing('',ph_,150,lambda R,ph:R.update(head=R['head']@euler(2+1.5*math.sin(ph*2*math.pi*2),4,3+4*math.sin(ph*2*math.pi)))); add('Phone',F,pr={'Phone':P})
TAB=.86; cT=np.array(TN.get('cup_table',[-.18,-.420,TAB+.0555])); LEAN=TN.get('lean',1.)
if want('PickUp'):
    def pu(M,ph):
        t=ph*6.0; k=float(seg(t,[(0,0),(.4,0),(1.45,1),(4.55,1),(5.6,0),(6,0)])); gr=float(seg(t,[(0,0),(1.3,0),(1.75,1),(4.25,1),(4.7,0),(6,0)])); up=float(seg(t,[(0,0),(1.8,0),(2.7,1),(3.4,1),(4.2,0),(6,0)]))
        c=cT*(1-up)+follow(M,hold0)*up; Wc=cupF(c); away=(1-gr)*np.array([-.075,.02,.012]); Wh=cupF(cT+away) if gr<1 else Wc; w0=ap(M['hand.R'],J['wristR'][None])[0]; R0=M['hand.R'][:3,:3]; F=GR['cup','R'][1]; R1=Wh[:3,:3]@F[:3,:3].T; w1=Wh[:3,3]+R1@(J['wristR']-F[:3,3]); q=Matrix(R0.tolist()).to_quaternion().slerp(Matrix(R1.tolist()).to_quaternion(),k)
        w=w0+(w1-w0)*k+np.array([-.05,-.02,.13])*math.sin(math.pi*k); rt.arm(M,'R',np.array(q.to_matrix()),w,np.array([-.62,1,0])*(1-k)+np.array(POLE)*k); of=blendF(REL['R'],g['OPEN']['R'],min(1,k*1.2)); rt.fingers(M,'R',blendF(of,GR['cup','R'][0],gr)); return Wc
    def px(R,ph):
        k=float(seg(ph*6,[(0,0),(.4,0),(1.4,1),(1.8,1),(2.7,.0),(3.4,.0),(4.2,1),(4.6,1),(5.6,0),(6,0)])); l=float(seg(ph*6,[(0,0),(.35,1),(5.2,1),(6,0)]))
        for n,w in (('spine',9),('chest',16),('upperchest',22),('neck',12),('head',8)): R[n]=euler(w*k*LEAN,0,0)@R[n]
        R['head']=R['head']@euler(12*l,0,-9*l)
    F,P=standing('',pu,180,px); tb=np.eye(4); tb[:3,3]=[-.12,-.585,0]; add('PickUp',F,pr={'Cup':P,'Table':[tb]*len(F)})
if want('Walk'): add('Walk',fromclip('Walk_Formal_Loop',mod=lean(4,.6)))
if want('WalkFast'): add('WalkFast',fromclip('Walk_Loop',mod=lean(3),n=31))
if want('WalkCup'):
    F=fromclip('Walk_Formal_Loop',mod=lean(4,.6)); P=[]; pc=[front(M,[-.15,-.345,1.19]) for M in F]; pm=np.mean(pc,0)
    for M,p in zip(F,pc): W=cupF(pm*.45+p*.55); hold(M,'R','cup',W,POLE); P.append(W)
    add('WalkCup',F,pr={'Cup':P})
if want('CarryBox'):
    F=fromclip('Walk_Formal_Loop',mod=lean(5,.8)); P=[]; pc=[front(M,[0,-.345,1.13]) for M in F]; pm=np.mean(pc,0)
    for M,p in zip(F,pc):
        W=np.eye(4); W[:3,:3]=euler(3,0,0); W[:3,3]=pm*.5+p*.5-np.array([0,TN.get('box',[0,0])[1],0])
        for s in 'LR':
            q=1 if s=='L' else -1; F1=GR['box',s][1]; Fr=F1[:3,:3]; tilt=rotv([1,0,0],0); # palm on the side face, fingers forward and slightly down
            Rh=euler(3,0,0)@rotv([1,0,0],14)@handR(Hd[s],[0,-1,0],[-q,0,0]); w=W[:3,3]+Rh@(J['wrist'+s]-Hd[s].mc)+W[:3,:3]@np.array([q*(np.linalg.norm((F1[:3,3]-Hd[s].mc)@Hd[s].p)+TN.get('box',[0,0])[0]),.02,-.045]); rt.arm(M,s,Rh,w,(q*.9,.5,-1)); rt.fingers(M,s,GR['box',s][0])
        P.append(W)
    add('CarryBox',F,pr={'Box':P})
if want('Jog'): add('Jog',fromclip('Jog_Fwd_Loop',fing=g['LOOSE'],mod=lean(9)))
if want('Run'): add('Run',fromclip('Sprint_Loop',fing=g['LOOSE'],mod=lean(9)))
if want('Sneak'): add('Sneak',fromclip('Crouch_Fwd_Loop'))
FW=TN.get('sit_feet',.150); FY=-.135; HS=(None,None)
def chairbv():   # the real chair, where it stands
    import props as pr_; keep=set(bpy.data.objects); pr_.build(back=.418); o=next(q for q in bpy.data.objects if q not in keep and q.name.startswith('Prop_Chair')); me=o.data; v=np.array([x.co[:] for x in me.vertices])+[0,.30,0]; f=[tuple(p.vertices) for p in me.polygons]; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q not in keep]; return v,BVHTree.FromPolygons(v.tolist(),f)
def rest_on(M,s,to):   # let the hand sink until the skin just touches the cloth
    ix=hi[s]; bv=BVHTree.FromPolygons(trous.pose(M).tolist(),_tf)
    for _ in range(5):
        P=body.pose(M,ix); d=9
        for p in P:
            h=bv.ray_cast(Vector(p)+Vector((0,0,.10)),Vector((0,0,-1)),.40)
            if h[0] is not None: d=min(d,p[2]-h[0].z)
        if d==9 or abs(d-.001)<.0006: break
        shift(M,s,np.array([0,0,-(d-.001)]),pole=to)
AX_=[float(v) for v in os.environ.get('ARC',','.join(map(str,TN.get('arc',(0,0,0))))).split(',')]
def seated(F,n,arms=True):   # the recording had no chair and stepped back into it: both feet stay planted in front of the seat, the hips swing up and over them
    CV,CB=chairbv(); h=np.array([ap(M['hips'],J['hips'][None])[0] for M in F]); z0=ap(rt.frame(rt.clip('Sitting_Idle_Loop')[0])['hips'],J['hips'][None])[0]; z1=h[:,2].max() if n in('SitDown','StandUp') else z0[2]; out_=[]; tv=np.nonzero(trous.co[:,2]>.40)[0][::2]; up_=None
    stand=st.frame(0); iu=np.linalg.inv(stand['upperchest'])
    for M,p in zip(F,h):
        s_=np.clip((p[2]-z0[2])/max(z1-z0[2],1e-6),0,1); y_=FY+.005+(z0[1]-FY-.005)*math.sqrt(max(0,1-s_**2)); shiftall(M,[-p[0],y_-p[1],0]); top_=J['ankleL'][2]+(np.linalg.norm(J['kneeL']-J['hipL'])+np.linalg.norm(J['ankleL']-J['kneeL']))*.992+(J['hips'][2]-J['hipL'][2]); shiftall(M,[0,0,min(0,top_-p[2])])
        for it in range(7):   # sit on the seat, not in it
            for s,g_ in (('L',1),('R',-1)): Fo=euler(0,0,g_*7); rt.leg(M,s,np.array([g_*FW,FY,J['ankle'+s][2]]),Fo,Fo,np.array([g_*.10,-1,.25]))
            P=trous.pose(M,tv); k=(np.abs(P[:,0])<.215)&(P[:,1]>.035)&(P[:,1]<.45)&(P[:,2]<.62)&(P[:,2]>.36); d=0.
            for q in P[k]:
                r=CB.ray_cast(Vector((q[0],q[1],.56)),Vector((0,0,-1)),.2)
                if r[0] is not None: d=max(d,r[0].z-q[2])
            if d<.0012: break
            shiftall(M,[0,0,d*(.7 if it<5 else 1)])
        if arms:   # hands rest on the thighs while sitting, hang as when standing otherwise
            w_=float(1-ss((s_-.06)/.84))
            for s,g_ in (('L',1),('R',-1)):
                for b in ['clavicle.'+s,'upperarm.'+s,'forearm.'+s,'twist.'+s]+HN[s]: M[b]=M['upperchest']@iu@stand[b]
                H_=ap(M['thigh.'+s],J['hip'+s][None])[0]; K_=ap(M['thigh.'+s],J['knee'+s][None])[0]; t=unit(K_-H_); f=unit(t+np.array([-g_*.30,0,-.05])); R1=handR(Hd[s],f,[0,0,-1]); wl=H_+(K_-H_)*.50+np.array([g_*.018,0,.115]); SH=lambda Q:ap(Q['clavicle.'+s],J['shoulder'+s][None])[0]; w0=SH(M)+(ap(stand['hand.'+s],J['wrist'+s][None])[0]-SH(stand))*[1.12,1,1]+np.array([g_*AX_[0],AX_[1],AX_[2]])*math.sin(math.pi*w_); R0=stand['hand.'+s][:3,:3]   # arms hang straight down however far she leans
                po=np.array([g_*.55,.55,-.6]); lc={b:np.linalg.inv(M[par[b]])@M[b] for b in HN[s][1:]}
                e0=ap(stand['forearm.'+s],J['elbow'+s][None])[0]-(SH(stand)+ap(stand['hand.'+s],J['wrist'+s][None])[0])/2; e0=e0/max(np.linalg.norm(e0),1e-6)
                def put(R_,w,pl=None):
                    rt.arm(M,s,R_,w,po if pl is None else pl)
                    for b in HN[s][1:]: M[b]=M[par[b]]@lc[b]
                if w_<=.01: put(R0,w0,e0)
                else:   # where the hand will lie on this thigh, then the way there: out to the side, over, and down
                    put(R1,wl); rest_on(M,s,po); wl=ap(M['hand.'+s],J['wrist'+s][None])[0]; q=Matrix(R0.tolist()).to_quaternion().slerp(Matrix(R1.tolist()).to_quaternion(),w_); put(np.array(q.to_matrix()),w0+(wl-w0)*w_,unit(e0*(1-w_)+unit(po)*w_))
        out_.append(M)
    return out_
SEAT=.500; chair=np.eye(4); chair[:3,3]=[0,.30,0]
for n,c,l in (('SitDown','Sitting_Enter',0),('Sit','Sitting_Idle_Loop',1),('SitTalk','Sitting_Talking_Loop',1),('StandUp','Sitting_Exit',0)):
    if want(n): F=seated(fromclip(c),n,n!='SitTalk'); add(n,F,loop=bool(l),pr={'Chair':[chair]*len(F)})
if want('Drive'):
    F=seated(fromclip('Sitting_Idle_Loop',mod=lean(4)),'Drive',False); F=[{k:v.copy() for k,v in F[int(round(i/120*(len(F)-1)))].items()} for i in range(121)]; P=[]; nz=unit([0,-1,-.42]); xw=np.array([-1.,0,0]); Cw=np.array([0,-.205,.845])
    for i,M in enumerate(F):
        a=16*math.sin(i/120*2*math.pi)+5*math.sin(i/120*4*math.pi); 
        for s in 'LR':
            q=1 if s=='L' else -1; F1=GR['wheel',s][1]; r0=F1[:3,0]; ro=np.array([q*math.cos(math.radians(28)),0,0.])+unit(np.cross(nz,[1.,0,0])*np.sign(np.cross(nz,[1.,0,0])[2]))*math.sin(math.radians(28)); ro=rotv(nz,a)@unit(ro); Fw=np.eye(4); Fw[:3,:3]=np.array([ro,np.cross(nz,ro),nz]).T; Fw[:3,3]=Cw; hold(M,s,'wheel',Fw,(q*.8,.25,-1))
        W=np.eye(4); x=rotv(nz,a)@np.array([1.,0,0]); W[:3,:3]=np.array([x,np.cross(nz,x),nz]).T; W[:3,3]=Cw; P.append(W)
    add('Drive',F,pr={'Wheel':P,'Chair':[chair]*len(F)})
if want('Kneel'): add('Kneel',fromclip('Fixing_Kneeling',fing=REL),loop=False)
if want('Push'):
    F=fromclip('Push_Loop',fing=g['OPEN']); cr=np.eye(4); cr[:3,3]=[0,-.6765,0]
    for M in F:
        for s in 'LR': shift(M,s,np.array([0,-.676-body.pose(M,hi[s])[:,1].min(),0]))
    add('Push',F,fix=False,pr={'Crate':[cr]*len(F)}); y=np.array([[body.pose(M,hi[s])[:,1].min() for s in 'LR'] for M in F]); print('INFO x push palm to crate mm',((y+.6765)*1000).min().round(2),((y+.6765)*1000).max().round(2))
if want('Fall'): add('Fall',fromclip('Death01'),loop=False)
if want('GetUp'): add('GetUp',fromclip('LayToIdle'),loop=False)
if want('Throw'): add('Throw',fromclip('OverhandThrow',fing=None),loop=False)
if want('Dance'): add('Dance',fromclip('Dance_Loop',fing=g['LOOSE']))
if want('Jump'): add('Jump',fromclip('Jump_Start')+fromclip('Jump_Land'),loop=False)
for n,q in TN.get('nudge',{}).items():   # a hand carried a little to one side for a while: [side, middle frame, half width, x, y, z]
    if n in mv:
        for s,c,h,*d in q:
            for i,M in enumerate(mv[n]['F']):
                w=.5+.5*np.cos(np.pi*min(1,abs(i-c)/h))
                if w>1e-3:   # the last three numbers turn the elbow that way
                    pl=None
                    if len(d)>3: E_=ap(M['forearm.'+s],J['elbow'+s][None])[0]; pl=E_-(ap(M['clavicle.'+s],J['shoulder'+s][None])[0]+ap(M['hand.'+s],J['wrist'+s][None])[0])/2+np.array(d[3:])*w
                    shift(M,s,np.array(d[:3])*w,pl)
# ---- contact pass --------------------------------------------------
gripped={'Cup':'R','Drink':'R','Drill':'R','Paper':'LR','Phone':'R','WalkCup':'R','CarryBox':'LR','Drive':'LR','PickUp':'R'}
rep={}; DBG={}; SPEED=json.load(open(out+'/speed.json'))
for n,m in mv.items():
    F=m['F']; N=len(F); up=[]
    a0=np.array([[ap(M['foot.'+s],J['ankle'+s][None])[0] for s in 'LR'] for M in F]); 
    for i,M in enumerate(F): up.append(floor(M))
    if n in ('Fall','GetUp'):   # lifted smoothly, never in one frame
        u=np.array(up); w=np.array([u[max(0,i-3):i+4].max() for i in range(N)]); w=np.convolve(np.pad(w,3,'edge'),np.array([1,2,3,4,3,2,1])/16,'valid'); [shiftall(M,[0,0,max(0,b-a)]) for M,a,b in zip(F,u,w)]
        if n=='Fall' and 'fall_up' in TN:   # thick clothes: a few mm higher once the body is down
            for i,M in enumerate(F): c_=min(1,max(0,(i/(N-1)-.36)/.14)); shiftall(M,[0,0,TN['fall_up']*c_*c_*(3-2*c_)])
    if m['pr'] and max(up)>.0: 
        for k in m['pr']:
            if k in ('Cup','Box','Phone','Paper','Drill'): m['pr'][k]=[T([0,0,u])@W for u,W in zip(up,m['pr'][k])]
    free=[s for s in 'LR' if s not in gripped.get(n,'')]; stp=3; ks=sorted(set(list(range(0,N,stp))+[N-1])); D={s:np.zeros((N,3)) for s in 'LR'}; worst0=worst1=0
    for stp in ((3,1) if free and m['fix'] else ()):
        ks=sorted(set(list(range(0,N,stp))+[N-1]))
        V={s:[] for s in free}
        for i in ks:
            M={k:v.copy() for k,v in F[i].items()}; r=clearhands(M,free); DBG.setdefault(n,{})[i]=max(r[s][0] for s in free); worst0=max([worst0]+[r[s][0] for s in free])
            for s in free: V[s].append(r[s][2])
        for s in free:
            v=np.array(V[s]); mg=np.linalg.norm(v,axis=1); v2=np.array([v[max(0,i-1):i+2][np.argmax(mg[max(0,i-1):i+2])] for i in range(len(v))])   # hold corrections a little either side, so it never pops
            d=np.array([np.interp(range(N),ks,v2[:,c]) for c in range(3)]).T; 
            if m['loop']: d[-1]=d[0]
            for i,M in enumerate(F):
                if np.linalg.norm(d[i])>1e-5: shift(M,s,d[i])
    pen=0; far=-9; wi=0
    for i in range(1,N,max(1,N//9)):
        for k_,pr_,sd_ in (('Cup','CUP','R'),('Drill','DRL','R'),('Phone','PHN','R'),('Paper','PAP','LR'),('Wheel','WHL','LR'),('Box','BOX','LR')):
            if k_ in m['pr'] and not (n=='PickUp' and not .3<i/N<.7):
                for q_ in sd_: dd_=Obj(m['pr'][k_][i],g[pr_]).d(body.pose(F[i],np.nonzero(body.w(HN[q_])>.5)[0][::3])); pen=max(pen,-dd_.min()); far=max(far,dd_.min())
        r=clearhands(F[i],'LR',fix=False); w_=max(r['L'][0],r['R'][0]); wi=i if w_>worst1 else (wi if worst1 else 0); worst1=max(worst1,w_)
    if n in ('Jog','Run'):   # the pushing foot must really reach the floor
        z=min(shoes.pose(F[i],slice(None,None,2))[:,2].min() for i in range(N)); print('INFO x',n,'lowered mm',round(float(z)*1000,1))
        for M in F:
            for b in order: M[b]=M[b].copy(); M[b][2,3]-=z
    z=min(shoes.pose(F[i],slice(None,None,4))[:,2].min() for i in (range(N) if n in ('Jog','Run') else range(0,N,3))); lo=min(trous.pose(F[i],slice(None,None,6))[:,2].min() for i in range(0,N,3))
    m['speed']=0
    if n in ('Walk','WalkFast','WalkCup','CarryBox','Jog','Run','Sneak'):
        m['speed']=SPEED[n]
    seam=max(np.abs(F[0][b]-F[-1][b])[:3].max() for b in order) if m['loop'] else 0
    rep[n]=dict(frames=N,prop_in_mm=round(float(pen)*1000,1),prop_gap_mm=round(float(far)*1000,1) if far>-9 else 0,at=wi,hand_before_mm=round(worst0*1000,1),hand_after_mm=round(worst1*1000,1),shoe_floor_mm=round(z*1000,1),speed=round(m['speed'],2),seam=round(float(seam),4)); print('INFO x',n,rep[n],flush=True)
np.savez_compressed(out+f'/moves_{os.environ.get("PART","0")}.npz',**{n:np.array([[M[b] for b in order] for M in m['F']]) for n,m in mv.items()},**{f'{n}|{k}':np.array(v) for n,m in mv.items() for k,v in m['pr'].items()})
json.dump({'rep':rep,'meta':{n:dict(loop=m['loop'],speed=m['speed'],props=list(m['pr'])) for n,m in mv.items()}},open(out+f'/moves_{os.environ.get("PART","0")}.json','w'))

if 'Sit' in mv:
    for i in (0,25): M=mv['Sit']['F'][i]; t=trous.pose(M); h=ap(M['hips'],J['hips'][None])[0]; q=t[(np.abs(t[:,1]-h[1])<.12)&(t[:,2]<h[2])]; sh=shirt.pose(M); print('INFO x seat under him z',q[:,2].min().round(4),'back y',max(t[:,1].max(),sh[:,1].max()).round(3),'shirt back at z>.8',sh[sh[:,2]>.8][:,1].max().round(3),'thigh low z',t[(t[:,1]<h[1]-.15)&(t[:,2]>.35)][:,2].min().round(3))
if os.environ.get('DBG'): [print('INFO x dbg',n,{i:round(v*1000) for i,v in d.items() if v>.004}) for n,d in DBG.items()]
if os.environ.get('DBG'):
    for n in mv:
        for i in range(8,24):
            if i<len(mv[n]['F']) and i in DBG[n]:
                M=mv[n]['F'][i]; print('INFO x at',n,i,round(DBG[n][i]*1000),{s:[ap(M['hand.'+s],J['wrist'+s][None])[0].round(3).tolist(),ap(M['forearm.'+s],J['elbow'+s][None])[0].round(3).tolist()] for s in 'LR'},'hip',ap(M['thigh.L'],J['hipL'][None])[0].round(3).tolist(),'knee',ap(M['thigh.L'],J['kneeL'][None])[0].round(3).tolist())

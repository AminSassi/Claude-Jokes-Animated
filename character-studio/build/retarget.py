# Puts a motion clip from the CC0 mannequin onto our man. Returns, per frame, a dict bone -> world transform (rest -> posed).
from grip import *
S2T=dict(hips='pelvis',spine='spine_01',chest='spine_02',upperchest='spine_03',neck='neck_01',head='Head')
for s in 'LR':
    q='_'+s.lower(); S2T.update({f'clavicle.{s}':'clavicle'+q,f'upperarm.{s}':'upperarm'+q,f'forearm.{s}':'lowerarm'+q,f'hand.{s}':'hand'+q,f'thigh.{s}':'thigh'+q,f'shin.{s}':'calf'+q,f'foot.{s}':'foot'+q,f'toe.{s}':'ball'+q})
    for n in FING:
        for i in (1,2,3): S2T[f'{n}{i}.{s}']=f'{n}_0{i}{q}'
def fr2(d,h): d=unit(d); h=np.asarray(h,float); h=unit(h-d*(h@d)); return np.array([d,h,np.cross(d,h)]).T
def swing(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return Rv(np.cross(a,[.3,.5,.8]),180)[:3,:3]
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def mat(R,a,b): m=np.eye(4); m[:3,:3]=R; m[:3,3]=np.asarray(b)-R@np.asarray(a); return m
def rotv(ax,deg): return Rv(ax,deg)[:3,:3]
class Retarget:
    def __init__(s,npz,J,par,order):
        s.J=J; s.par=par; s.order=order; s.src=[np.load(f,allow_pickle=False) for f in npz]; z=s.src[0]; s.i={n:k for k,n in enumerate(z['names'].tolist())}; s.S0=z['rest']; p0=lambda n:s.S0[s.i[n],:3,3]; s.p0=p0; C={}
        for b in S2T: C[b]=np.eye(3)
        for sd in 'LR':
            q='_'+sd.lower(); g=lambda n:p0(n+q)
            mcs=np.mean([g(n+'_01') for n in FING[1:]],0); mct=np.mean([J[n+'1'+sd] for n in FING[1:]],0); fs=unit(mcs-g('hand')); ft=unit(mct-J['wrist'+sd]); as_=g('index_01')-g('pinky_01'); at=J['index1'+sd]-J['pinky1'+sd]; Fs=fr2(fs,as_); Ft=fr2(ft,at); C['hand.'+sd]=Fs@Ft.T; ns,nt=Fs[:,2],Ft[:,2]
            # arm roll: same anatomical frame in both rests (hinge axis across, from the palm plane)
            for b,a0,a1,j0,j1 in (('upperarm.','upperarm','lowerarm','shoulder','elbow'),('forearm.','lowerarm','hand','elbow','wrist')):
                ds=g(a1)-g(a0); dt=J[j1+sd]-J[j0+sd]; C[b+sd]=swing(dt,ds)      # shortest swing T-pose <- our A-pose
            for b,a0,a1,j0,j1 in (('thigh.','thigh','calf','hip','knee'),('shin.','calf','foot','knee','ankle')): C[b+sd]=fr2(g(a1)-g(a0),[1,0,0])@fr2(J[j1+sd]-J[j0+sd],[1,0,0]).T
            for n in FING:
                for i in (1,2,3):
                    a=f'{n}_0{i}'; b='%s_0%d%s'%(n,i+1,'' if i<3 else '_leaf'); C[f'{n}{i}.{sd}']=fr2(g(b)-g(a),ns)@fr2(J[f'{n}{i+1}{sd}']-J[f'{n}{i}{sd}'],nt).T
        s.C=C; hc=lambda f:(f('L')+f('R'))/2; s.hs=hc(lambda q:p0('thigh_'+q.lower())); s.ht=hc(lambda q:J['hip'+q]); ln=lambda a,b,c:np.linalg.norm(b-a)+np.linalg.norm(c-b)
        s.k=ln(J['hipL'],J['kneeL'],J['ankleL'])/ln(p0('thigh_l'),p0('calf_l'),p0('foot_l'))
    def clip(s,name):
        for z in s.src:
            if 'clip_'+name in z: return z['clip_'+name]
        raise KeyError(name)
    def frame(s,S,arms_out=0,arm_fwd=0,feet=True,mod=None):
        J=s.J; D={b:S[s.i[n],:3,:3]@s.S0[s.i[n],:3,:3].T for b,n in S2T.items()}; R={b:D[b]@s.C[b] for b in D}
        if mod: mod(R)
        sp=lambda n:S[s.i[n],:3,3]
        for sd,q in (('L',1),('R',-1)):
            if arms_out: A=rotv(R['upperchest']@np.array([0,1,0.]),-arms_out*q); 
            else: A=np.eye(3)
            for b in ('upperarm.','forearm.','hand.'): R[b+sd]=A@R[b+sd]
            for n in FING:
                for i in (1,2,3): R[f'{n}{i}.{sd}']=A@R[f'{n}{i}.{sd}']
        hc=(sp('thigh_l')+sp('thigh_r'))/2; tgt=s.ht+s.k*(hc-s.hs); tgt=tgt+np.array([0,0,getattr(s,'rise',0.)*max(0.,s.ht[2]-tgt[2])]); M={'hips':mat(R['hips'],s.ht,tgt)}
        head=lambda b:{'hips':'hips','spine':'spine','chest':'chest','upperchest':'upper','neck':'neck','head':'head'}.get(b) or {'clavicle':'clav','upperarm':'shoulder','forearm':'elbow','hand':'wrist','thigh':'hip','shin':'knee','foot':'ankle','toe':'ball'}.get(b[:-2],b[:-2])+b[-1]
        s.head=head; s.R=R
        for b in s.order:
            if b=='hips' or b[:5]=='twist': continue
            if b[:-2]=='forearm':   # hinge from the upper arm, no roll of its own
                sd=b[-1]; d0=J['wrist'+sd]-J['elbow'+sd]; Ru=R['upperarm.'+sd]; R[b]=swing(Ru@d0,R[b]@d0)@Ru
            h=J[head(b)]; M[b]=mat(R[b],h,ap(M[s.par[b]],h[None])[0])
        if feet:
            for sd in 'LR':
                a0=s.p0('foot_'+sd.lower()); a=sp('foot_'+sd.lower()); s.leg(M,sd,(J['ankle'+sd]+s.k*(a-a0)*[1,1,getattr(s,'lift',1.)])*np.array([getattr(s,'narrow',1.),getattr(s,'stride',1.),1]),R['foot.'+sd],R['toe.'+sd],getattr(s,'kneedir',{}).get(sd))
        for sd in 'LR': s.twist(M,sd)
        return M
    def leg(s,M,sd,ank,Rf,Rt,knee=None):
        J=s.J; H=ap(M['hips'],J['hip'+sd][None])[0]; K0=ap(M['thigh.'+sd],J['knee'+sd][None])[0]; a=np.linalg.norm(J['knee'+sd]-J['hip'+sd]); b=np.linalg.norm(J['ankle'+sd]-J['knee'+sd]); v=ank-H; L=min(np.linalg.norm(v),(a+b)*.9985); v=unit(v); w=H+v*L; c=(a*a+L*L-b*b)/(2*a*L); pl=K0-H; fwd=M['hips'][:3,:3]@np.array([0,-1,0.]); pl=pl-v*(pl@v)+fwd*.02; pl=unit(pl-v*(pl@v)) if knee is None else unit(knee-v*(knee@v)); K=H+v*a*c+pl*a*math.sqrt(max(0,1-c*c))
        for b_,p,q,P,Q in (('thigh.','hip','knee',H,K),('shin.','knee','ankle',K,w)):
            R0=M[b_+sd][:3,:3]; R1=swing(R0@(J[q+sd]-J[p+sd]),Q-P)@R0
            if knee is not None: R1=fr2(Q-P,np.cross(Q-P,knee))@fr2(J[q+sd]-J[p+sd],np.cross(J[q+sd]-J[p+sd],[0,-1,0.])).T   # kneecap follows the foot
            M[b_+sd]=mat(R1,J[p+sd],P)
        M['foot.'+sd]=mat(Rf,J['ankle'+sd],w); M['toe.'+sd]=mat(Rt,J['ball'+sd],ap(M['foot.'+sd],J['ball'+sd][None])[0])
    def twist(s,M,sd):   # share the wrist roll along the forearm
        J=s.J; Rf=M['forearm.'+sd][:3,:3]; Rh=M['hand.'+sd][:3,:3]; fd=unit(Rf@(J['wrist'+sd]-J['elbow'+sd])); rel=Rh@Rf.T; rel=swing(rel@fd,fd)@rel; ph=math.degrees(math.atan2(unit(np.cross(fd,[.3,.2,.9]))@np.cross(rel.T@fd*0+unit(np.cross(fd,[.3,.2,.9])),0*fd),1)) if 0 else 0
        x=unit(np.cross(fd,[.3,.2,.9])); y=rel@x; ph=math.degrees(math.atan2(np.cross(x,y)@fd,x@y)); s.roll=ph
        E=ap(M['forearm.'+sd],J['elbow'+sd][None])[0]; M['forearm.'+sd]=mat(rotv(fd,ph*.40)@Rf,J['elbow'+sd],E); M['twist.'+sd]=mat(rotv(fd,ph*.92)@Rf,J['elbow'+sd],E)
    def fingers(s,M,sd,Rl):   # replace the fingers with solved ones (local to the hand's rest space)
        for n in FING:
            m=M['hand.'+sd]
            for i in (1,2,3): m=m@Rl.get(f'{n}{i}.{sd}',np.eye(4)); M[f'{n}{i}.{sd}']=m
    def arm(s,M,sd,Rh,wrist,pole):   # two-bone reach with the elbow kept towards pole; hand orientation exact
        J=s.J; S0,E0,W0=J['shoulder'+sd],J['elbow'+sd],J['wrist'+sd]; S=ap(M['clavicle.'+sd],S0[None])[0]; a=np.linalg.norm(E0-S0); b=np.linalg.norm(W0-E0); v=np.asarray(wrist,float)-S; L=min(np.linalg.norm(v),(a+b)*.995); v=unit(v); w=S+v*L; c=(a*a+L*L-b*b)/(2*a*L); pl=np.array(pole,float); pl=unit(pl-v*(pl@v)); E=S+v*a*c+pl*a*math.sqrt(max(0,1-c*c))
        fw=np.array([0,-1,0.]); h1=np.cross(E-S,w-E); Ru=fr2(E-S,h1)@fr2(E0-S0,np.cross(E0-S0,fw)).T; Rf=fr2(w-E,h1)@fr2(W0-E0,np.cross(W0-E0,fw)).T
        M['upperarm.'+sd]=mat(Ru,S0,S); M['forearm.'+sd]=mat(Rf,E0,E); M['hand.'+sd]=mat(Rh,W0,w); s.twist(M,sd); return np.linalg.norm(np.asarray(wrist)-w)

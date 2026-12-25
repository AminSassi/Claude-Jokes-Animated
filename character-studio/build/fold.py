# Arms folded, solved: his right hand lies on his left upper arm, his left hand is tucked between right arm and ribs. Every surface against every other.
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'s5_moves.py'),encoding='utf-8').read().split("mv={}; props={}")[0])
import time; t0=time.time(); rng=np.random.default_rng(int(os.environ.get('SEED','1'))); FAall=_z['FA']
aw={s:col.W[:,[order.index(b) for b in (f'upperarm.{s}',f'forearm.{s}',f'twist.{s}')]].sum(1) for s in 'LR'}; AF={s:FAall[(aw[s][FAall]>.55).all(1)] for s in 'LR'}
sw={s:shirt.w([f'upperarm.{s}',f'forearm.{s}',f'twist.{s}']) for s in 'LR'}; SFA=np.array([tuple(f)+(f[-1],)*(6-len(f)) for f in shirt.F]); SL={s:[shirt.F[i] for i in np.nonzero((sw[s][SFA]>.5).all(1))[0]] for s in 'LR'}; TFF=[shirt.F[i] for i in np.nonzero(((sw['L'][SFA]<.35)&(sw['R'][SFA]<.35)).all(1))[0]]
def sd(P,bv,mx=.16):   # signed distance, + outside
    o=np.full(len(P),mx)
    for i,p in enumerate(P):
        q,n,_,d=bv.find_nearest(Vector(p),mx)
        if q is not None:
            e=(Vector(p)-q).dot(n); o[i]=d if e>=0 else (-d if -e>.75*d and d<.035 else d)   # behind an open sleeve edge does not count as inside
    return o
AXF={}
for s in 'LR':
    for n in FING:
        for i in (1,2,3): d=unit(J[f'{n}{min(i+1,4)}{s}']-J[f'{n}{i}{s}']); AXF[n,i,s]=unit(np.cross(d,Hd[s].p)) if n!='thumb' else None
ADD={}
for s in 'LR':
    H_=Hd[s]; dr={n:(lambda d:unit(d-H_.p*(d@H_.p)))(J[f'{n}4{s}']-J[f'{n}1{s}'] if f'{n}4{s}' in J else J[f'{n}3{s}']-J[f'{n}1{s}']) for n in FING[1:]}
    for n in FING[1:]: ADD[n,s]=math.degrees(math.atan2(np.cross(dr[n],dr['middle'])@H_.p,dr[n]@dr['middle']))*float(os.environ.get('ADDK','.72'))
def fingers(s,A,spread=0):   # A[n]=(a1,a2,a3); thumb keeps its relaxed shape
    R={k:v.copy() for k,v in REL[s].items()}
    for n in FING[1:]:
        for i in (1,2,3): b=f'{n}{i}.{s}'; R[b]=about(J[f'{n}{i}{s}'],AXF[n,i,s],A[n][i-1])
        R[f'{n}1.{s}']=about(J[f'{n}1{s}'],Hd[s].p,ADD[n,s])@R[f'{n}1.{s}']
    return R
base=st.frame(0,arms=False)
for s_q,g_q in (('L',-1),('R',1)):   # shoulders come forward when arms are folded
    b_q='clavicle.'+s_q; S0q=ap(base[b_q],J['clav'+s_q][None])[0]; base[b_q]=mat(rotv([0,0,1],g_q*float(os.environ.get('CLAV','13')))@base[b_q][:3,:3],J['clav'+s_q],S0q)
hidx={s:np.nonzero(body.w(HN[s])>.5)[0] for s in 'LR'}; hs={s:hidx[s][::45] for s in 'LR'}; fs_={s:np.nonzero(shirt.w([f'forearm.{s}',f'twist.{s}'])>.8)[0][::60] for s in 'LR'}
M=st.frame(0); TB=BVHTree.FromPolygons(shirt.pose(M).tolist(),TFF); SLEEVE=.007
palmv={s:np.array([i for i in hidx[s][::9] if body.W[i,order.index(f'hand.{s}')]>.6 and (body.co[i]-Hd[s].mc)@Hd[s].p>.004]) for s in 'LR'}
_n=np.empty(len(body.co)*3); bpy.data.objects['Body'].data.vertices.foreach_get('normal',_n); _n=_n.reshape(-1,3)
padv={s:np.concatenate([(lambda q:q[::max(1,len(q)//14)])(np.array([i for i in hidx[s] if body.W[i,[order.index(f'{n}{k}.{s}') for k in (2,3)]].sum()>.6 and _n[i]@Hd[s].p>.6])) for n in FING[1:]]) for s in 'LR'}
def build(x,full=None):
    M=dict(base); 
    for k,s in enumerate('RL'):
        v=x[7*k:7*k+7]; f0,p0=DIR[s]; Rh=rotv([1,0,0],v[3]*30)@rotv([0,1,0],v[4]*30)@rotv([0,0,1],v[5]*30)@handR(Hd[s],f0,p0); rt.arm(M,s,Rh,W0[s]+v[:3]*.05,np.array([(-1 if s=='R' else 1)*(.55+.5*v[6]),.10,-1])); A={n:(8,14,8) for n in FING[1:]} if s=='L' else {n:(4,8,5) for n in FING[1:]}; rt.fingers(M,s,(full or {}).get(s) or fingers(s,A))
    return M
TUCK=os.environ.get('TUCK','1')=='1'
DIR={'L':([-.88,.30,.22],[-.25,1,-.10]),'R':([.78,.60,.12],[-.62,.78,.05]) if TUCK else ([.80,.18,.57],[-.05,1,-.25])}; W0={'L':np.array([-.105,-.275,1.245]),'R':np.array([.085,-.205,1.235]) if TUCK else np.array([.085,-.250,1.225])}
def bend(M,s): a=unit(M['forearm.'+s][:3,:3]@(J['wrist'+s]-J['elbow'+s])); b=unit(M['hand.'+s][:3,:3]@Hd[s].f); return math.degrees(math.acos(np.clip(a@b,-1,1)))
X0=np.load(out+'/fold_good.npz')['x']; print('INFO x adduct',{k:round(v) for k,v in ADD.items()}); print('INFO x sleeve faces',{s:len(SL[s]) for s in 'LR'},'torso',len(TFF))
def cost(x,rep=False):
    M=build(x); P=col.pose(M); bv={s:BVHTree.FromPolygons(P.tolist(),AF[s].tolist()) for s in 'LR'}; c=0; R={}
    for s,o in (('R','L'),('L','R')):
        H=body.pose(M,hs[s]); S=shirt.pose(M,fs_[s]); eH=np.minimum(sd(H,TB)-.002,sd(H,bv[o])-SLEEVE); eS=np.minimum(sd(S,TB)+.002,sd(S,bv[o])-SLEEVE+.004); c+=(np.maximum(0,-eH)**2).sum()*4e4+(np.maximum(0,-eS)**2).sum()*4e4
        pv=body.pose(M,palmv[s]); ep=np.minimum(sd(pv,TB)-.002,sd(pv,bv[o])-SLEEVE); c+=np.mean(np.clip(ep-.002,0,.16))*900+np.mean(np.clip(eH,0,.16))*250+(lambda q:np.mean(np.clip(np.minimum(sd(q,TB)-.002,sd(q,bv[o])-SLEEVE)-.004,0,.16)))(body.pose(M,padv[s]))*1500; b=bend(M,s); c+=max(0,b-28)**2*.02; rl=abs(getattr(rt,'roll',0)); R[s]=(eH.min()*1000,eS.min()*1000,ep.mean()*1000,b)
    c+=.35*((x-X0)**2).sum(); return (c,R) if rep else c
x=X0.copy() if 1 else np.load(out+'/fold_'+os.environ['FROM']+'.npz')['x']; best=cost(x); s_=.25; n=0
while time.time()-t0<float(os.environ.get('SEC','34')):
    y=x+rng.normal(0,s_,14)*(rng.random(14)<.4); v=cost(y); n+=1
    if v<best: x,best=y,v; s_=min(.45,s_*1.2)
    else: s_=max(.02,s_*.985)
c,R=cost(x,True); print('INFO x evals',n,'cost',round(c,3),{k:[round(float(a),1) for a in v] for k,v in R.items()},'x',x.round(2).tolist())
# close the fingers on the real sleeve / shirt
M=build(x); SP=shirt.pose(M); real={s:BVHTree.FromPolygons(SP.tolist(),SL[o]+TFF) for s,o in (('R','L'),('L','R'))}; full={}
dom=body.W.argmax(1)
for s in 'RL':
    A={n:[-6,-4,-2] for n in FING[1:]}; lim=(55,60,35) if s=='L' or not TUCK else (22,24,14)
    for n in FING[1:]:
        for i in (1,2,3):
            ks=[order.index(f'{n}{k}.{s}') for k in range(i,4)]; idx=hidx[s][np.isin(dom[hidx[s]],ks)][::8]
            while A[n][i-1]<lim[i-1]:
                A[n][i-1]+=2; rt.fingers(M,s,fingers(s,A))
                if sd(body.pose(M,idx),real[s]).min()<.0004: A[n][i-1]-=2; break
        rt.fingers(M,s,fingers(s,A))
    for n in FING[1:]:   # a finger that found nothing to rest on just hangs relaxed
        idx=hidx[s][np.isin(dom[hidx[s]],[order.index(f'{n}{k}.{s}') for k in (1,2,3)])][::8]
        if sd(body.pose(M,idx),real[s]).min()>.004: A[n]=[8,14,10]
    if os.environ.get('TIGHT'):   # bring every finger against its neighbour, one degree at a time
        from mathutils.kdtree import KDTree as _KT
        seg=lambda n:body.pose(M,hidx[s][np.isin(dom[hidx[s]],[order.index(f'{n}{k}.{s}') for k in (2,3)])])
        for n,ref in (('index','middle'),('ring','middle'),('pinky','ring')):
            sg_=1 if ADD[n,s]>0 else -1
            for _ in range(22):
                rt.fingers(M,s,fingers(s,A)); q_=seg(ref); k_=_KT(len(q_)); [k_.insert(Vector(v),i) for i,v in enumerate(q_)]; k_.balance(); gp=min(k_.find(Vector(v))[2] for v in seg(n))
                if gp<.0016: break
                ADD[n,s]+=sg_
            print('INFO x tight',s,n,'gap mm',round(gp*1000,1),'turn',round(ADD[n,s],1))
        for n in FING[1:]:   # turning may press a finger into the sleeve: lift it back out
            ix_=hidx[s][np.isin(dom[hidx[s]],[order.index(f'{n}{k}.{s}') for k in (1,2,3)])][::4]
            for _ in range(20):
                rt.fingers(M,s,fingers(s,A))
                if sd(body.pose(M,ix_),real[s]).min()>-.0008: break
                A[n][0]-=1.5
    rt.fingers(M,s,fingers(s,A)); full[s]=fingers(s,A); print('INFO x fingers',s,A); e=sd(body.pose(M,hidx[s][::3]),real[s]); print('INFO x hand',s,'deepest mm',round(e.min()*1000,1),'closest per finger',{n:round(1000*sd(body.pose(M,hidx[s][np.isin(dom[hidx[s]],[order.index(f"{n}{k}.{s}") for k in (1,2,3)])][::4]),real[s]).min(),1) for n in FING})

# thumbs: solved against his closed body (sleeve thickness added), never through anything, close to a natural shape
P=col.pose(M); hw_={s:col.W[:,[order.index(b) for b in [f'upperarm.{s}',f'forearm.{s}',f'twist.{s}']+HN[s]]].sum(1) for s in 'LR'}
oth={s:BVHTree.FromPolygons(P.tolist(),FAall[(hw_[s][FAall]<.3).all(1)].tolist()) for s in 'LR'}
def clear(p,s):   # + = free space left to cloth or skin
    return sd(p,oth[s],.12)-CLOTH
for s in 'RL':
    ti=hidx[s][np.isin(dom[hidx[s]],[order.index(f'thumb{k}.{s}') for k in (1,2,3)])]; tq=ti[::12]; base_=full[s]; J1=[J[f'thumb{k}{s}'] for k in (1,2,3)]; ax1=unit(np.cross(unit(J[f'thumb3{s}']-J[f'thumb2{s}']),Hd[s].p)); ax2=Hd[s].p
    def th(v): R={k:q.copy() for k,q in base_.items()}; R[f'thumb1.{s}']=about(J1[0],ax1,v[0])@about(J1[0],ax2,v[1])@base_.get(f'thumb1.{s}',np.eye(4)); R[f'thumb2.{s}']=about(J1[1],ax1,v[2])@base_.get(f'thumb2.{s}',np.eye(4)); R[f'thumb3.{s}']=about(J1[2],ax1,v[3])@base_.get(f'thumb3.{s}',np.eye(4)); return R
    ii=hidx[s][np.isin(dom[hidx[s]],[order.index(f'{n}{k}.{s}') for n in ('index','middle') for k in (1,2,3)])][::10]
    def tc(v):
        rt.fingers(M,s,th(v)); p=body.pose(M,tq); e=clear(p,s); q=body.pose(M,ii); dd=np.linalg.norm(p[:,None]-q[None],axis=2).min(); return 3e5*(np.maximum(0,.001-e)**2).sum()+40*max(0,e.min()-.001)+3e4*max(0,.004-dd)**2*100+.0025*(np.asarray(v)**2).sum()+(np.mean(np.clip(e,0,.1))*300)
    v=np.zeros(4); bc=tc(v); c0=bc; sg=14
    for _ in range(420):
        w=np.clip(v+rng.normal(0,sg,4)*(rng.random(4)<.6),[-35,-35,-25,-25],[35,35,40,45]); q_=tc(w)
        if q_<bc: v,bc=w,q_
        else: sg=max(2,sg*.992)
    full[s]=th(v); rt.fingers(M,s,full[s]); print('INFO x thumb',s,v.round(),'cost',round(c0,2),'->',round(bc,2),{n:round(1000*clear(body.pose(M,hidx[s][np.isin(dom[hidx[s]],[order.index(f"{n}{k}.{s}") for k in (1,2,3)])][::4]),s).min(),1) for n in FING},'palm',round(1000*clear(body.pose(M,hidx[s][dom[hidx[s]]==order.index('hand.'+s)][::4]),s).min(),1))
from mathutils.kdtree import KDTree as _KT
for s in 'LR':
    pf={n:body.pose(M,hidx[s][np.isin(dom[hidx[s]],[order.index(f'{n}{k}.{s}') for k in (2,3)])]) for n in FING[1:]}; g_=[]
    for a_,b_ in zip(FING[1:],FING[2:]):
        k_=_KT(len(pf[b_])); [k_.insert(Vector(q),i) for i,q in enumerate(pf[b_])]; k_.balance(); g_.append(round(min(k_.find(Vector(q))[2] for q in pf[a_])*1000,1))
    print('INFO x finger gaps mm',s,g_)
up=np.linalg.inv(M['upperchest']); arms=[b for s in 'LR' for b in ['clavicle.'+s,'upperarm.'+s,'forearm.'+s,'twist.'+s]+HN[s]]; tag=os.environ.get('SEED','1'); np.savez(out+f'/fold_{tag}.npz',cost=c,x=x,**{b:up@M[b] for b in arms})
def apply(M):
    for b in order: P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; rig.pose.bones[b].rotation_mode='QUATERNION'; rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
    bpy.context.view_layer.update()
if rig.animation_data: rig.animation_data_clear()
apply(M); cm=studio((560,560),10)
for o in bpy.data.objects:
    if o.name.startswith('Prop_'): o.hide_render=True
for i,(p,t,l) in enumerate([((-.1,-1.6,1.4),(0,-.1,1.25),75),((1.1,-1.2,1.75),(.05,-.1,1.25),75),((-1.2,-1.1,1.75),(-.05,-.1,1.25),75)]): shoot(cm,p,t,f'{out}/fo_{tag}{i}.png',l)

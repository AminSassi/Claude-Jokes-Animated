import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# The approved man reshaped into a woman: same mesh, new body, joints, eyes, mouth; clothes follow the body, then relax.
# Built at the man's height so every move and prop fits; scaled to her real height (1.66 m) when exported.
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','build'))
from common import *
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import bmesh
out=sys.argv[-1]; Z=np.load(out+'/bodies.npz'); src=json.load(open(H+'/../build/joints.json')); ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
rig=bpy.data.objects['Rig']; rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
with bpy.data.libraries.load(H+'/../build/s1.blend') as (a,b): b.objects=['Body']
S1=b.objects[0]; Mh=vco(S1.data); MF=[tuple(p.vertices) for p in S1.data.polygons]; fl=Z['f_lo']; Kf=1.76/np.ptp(fl[:,2]); fz=fl[:,2].min(); Fh=(Z['f_hi']-[0,0,fz])*Kf
# do the fine points correspond? each man point's neighbour lengths must look like hers
e=np.array([(f[0],f[1]) for f in MF[::7]]); lm=np.linalg.norm(Mh[e[:,0]]-Mh[e[:,1]],axis=1); 
# symmetrise nothing, keep her natural; feet flat: ankles as the man's
D=Fh-Mh
EE=np.unique(np.sort(np.concatenate([np.array(MF)[:,[i,(i+1)%4]] for i in range(4)]),axis=1),axis=0); NV=len(Mh); cnt=np.bincount(EE.ravel(),minlength=NV)[:,None]
def avg(V,w): s_=np.zeros((NV,V.shape[1])); np.add.at(s_,EE[:,0],V[EE[:,1]]*w[EE[:,1]]); np.add.at(s_,EE[:,1],V[EE[:,0]]*w[EE[:,0]]); q_=np.zeros((NV,1)); np.add.at(q_,EE[:,0],w[EE[:,1]]); np.add.at(q_,EE[:,1],w[EE[:,0]]); return s_,q_
# a few points are stored in another order in her mesh: whole patches of the grid. Find them by comparing with the coarse body, refill, then lay them on her surface
ok=np.ones((NV,1))
for th in (.004,.0025,.0015,.0010,.0008):
    S_=D*ok; Q_=ok.copy()
    for _ in range(4): a_,b_=avg(S_/np.maximum(Q_,1e-9),(Q_>0)*1.); S_=.0*S_+a_/np.maximum(b_,1e-9); Q_=(b_>0)*1.
    far=np.linalg.norm(D-S_,axis=1)>th; f2=far.copy(); ok=(~f2)[:,None]*1.
bad_=ok[:,0]<.5; D0=D.copy(); D[bad_]=S_[bad_]
for _ in range(400): a_,b_=avg(D,np.ones((NV,1))); D[bad_]=(a_/b_)[bad_]
print('INFO x reordered points refilled',int(bad_.sum()),'of',NV) ; Fh=Mh+D
order=[b.name for b in rig.data.bones]; gn={g.index:g.name for g in S1.vertex_groups}; WS=np.zeros((NV,len(order)))
for v in S1.data.vertices:
    for g in v.groups:
        if gn[g.group] in order: WS[v.index,order.index(gn[g.group])]=g.weight
WS/=np.maximum(WS.sum(1),1e-9)[:,None]; WG=lambda *n:WS[:,[order.index(k) for k in n]].sum(1)
eye0={k:((Z['f_eye'][i]-[0,0,fz])*Kf) for i,k in enumerate('LR')}; EYS=1.075
def feminine(P):   # her own design: softer face, slimmer neck and arms, narrower shoulders, a clear waist
    P=P.copy(); G=lambda c,s_:np.exp(-(((P-np.array(c))/np.array(s_))**2).sum(1)); G2=lambda c,s_:G(c,s_)+G((-c[0],c[1],c[2]),s_); head=ss(P[:,2],1.49,1.53)
    # neck, then jaw: narrower towards the chin, corners rounded off
    x,y,z=P.T; n=ss(z,1.43,1.475)*(1-ss(z,1.535,1.56))*(1-ss(-y,.075,.105))*(1-ss(np.abs(x),.070,.095)); P[:,0]*=1-.135*n; P[:,1]+=(-.004-P[:,1])*.10*n
    x,y,z=P.T; fr=ss(-y,-.005,.045)*head; jaw=.150*(1-ss(z,1.530,1.618))*fr; P[:,0]*=1-jaw; chin=(1-ss(z,1.535,1.562))*ss(-y,.085,.12)*head; P[:,0]*=1-.10*chin; P[:,2]+=.0055*(1-ss(z,1.530,1.572))*ss(-y,.06,.11)*head; P[:,1]+=.0025*chin
    # nose: narrower, shorter, tip slightly up
    x,y,z=P.T; w=np.exp(-(x/.024)**2-((z-1.609)/.021)**2)*ss(-y,.130,.152); P[:,0]*=1-.33*w; P[:,1]+=.0078*w; P[:,2]+=.0010*w*np.exp(-(x/.010)**2); br=np.exp(-(x/.011)**2-((z-1.640)/.016)**2)*ss(-y,.125,.145); P[:,0]*=1-.18*br; P[:,1]+=.0018*br
    # fuller lips, slightly narrower mouth
    x,y,z=P.T; w=np.exp(-(np.abs(x)/.026)**3-((z-1.5715)/.0125)**2)*ss(-y,.115,.140); P[:,2]=1.5715+(z-1.5715)*(1+.09*w); P[:,1]-=.0004*w; P[:,0]*=1+.03*w; cu=np.exp(-((np.abs(x)-.0265)/.0085)**2-((z-1.5715)/.011)**2)*ss(-y,.10,.125); P[:,2]+=.0021*cu; P[:,1]+=.0006*cu
    # bigger eyes, smoother brow bone, higher and softer cheeks
    for k,e in eye0.items(): d=P-e; q=np.linalg.norm(d*[1,1,1.05],axis=1); P+=d*((EYS-1)*np.exp(-(np.maximum(q-.013,0)/.012)**2))[:,None]
    P[:,1]+=.0030*np.exp(-((P[:,2]-1.669)/.012)**2)*np.exp(-(P[:,0]/.050)**4)*ss(-P[:,1],.09,.12)
    w=G2((.050,-.118,1.612),(.017,.03,.014)); P[:,0]+=np.sign(P[:,0])*.0022*w; P[:,1]-=.0022*w; w=G2((.050,-.105,1.578),(.018,.035,.018)); P[:,0]+=np.sign(P[:,0])*.0026*w; P[:,1]-=.0026*w
    x,y,z=P.T; w=np.exp(-((np.abs(x)-.075)/.058)**2-((z-1.262)/.060)**2)*ss(-y,.060,.125); P[:,1]-=.007*w; P[:,2]+=.003*w
    # shoulders in, arms slimmer
    x,y,z=P.T
    for q,g in (('L',1),('R',-1)):
        a=WG(*[f'{k}.{q}' for k in ('upperarm','forearm','twist','hand')],*[f'{f}{i}.{q}' for f in FING for i in (1,2,3)]); rp=ss(x*g,.05,.150)*ss(z,1.22,1.36); m=np.maximum(a,rp*(x*g>0)); P[:,0]-=g*.0165*m; P[:,2]-=.004*m*ss(z,1.38,1.44)
        for b0,b1,bn,k in (('shoulder','elbow','upperarm',.12),('elbow','wrist','forearm',.08)):
            A,B_=JH[b0+q]-np.array([g*.0165,0,0]),JH[b1+q]-np.array([g*.0165,0,0]); d=B_-A; L=np.linalg.norm(d); d=d/L; t=(P-A)@d; c=A+d*t[:,None]; w=WG(f'{bn}.{q}')*ss(t,.02,.09)*(1-ss(t,L-.03,L)*(bn=='forearm')); P+=(c-P)*(k*w)[:,None]
    x,y,z=P.T; tr=1-np.clip(WG(*[f'{k}.{q}' for q in 'LR' for k in ('upperarm','forearm','twist','hand')]),0,1); w=np.exp(-((z-1.125)/.062)**2)*tr*(np.abs(x)<.2); P[:,0]*=1-.115*w; P[:,1]*=1-.07*w; w=np.exp(-((z-.905)/.085)**2)*tr*(np.abs(x)<.24); P[:,0]*=1+.070*w; w=np.exp(-((z-.915)/.070)**2-((np.abs(x)-.080)/.075)**2)*ss(y,.02,.09)*tr; P[:,1]+=.020*w; P[:,2]+=.005*w; w=np.exp(-((z-.780)/.10)**2)*tr*(np.abs(x)<.25); P[:,0]*=1+.030*w
    return P
JH={k:np.array(v)+(D*(lambda d:(lambda w:w/w.sum())(np.exp(-((d-d.min())/max(d.min()*.55,.004))**2)))(np.linalg.norm(Mh-np.array(v),axis=1))[:,None]).sum(0) for k,v in src['J'].items() if k[:-1] in ('shoulder','elbow','wrist')}
Fh=feminine(Fh); D=Fh-Mh
def soften(P,it=60):   # young smooth skin on cheeks, forehead and beside the nose; eyelids, lips, nostrils and ears keep their shape
    x,y,z=P.T; keep=np.zeros(NV)
    for k,e in eye0.items(): keep=np.maximum(keep,1-ss(np.linalg.norm((P-e)*[.80,1,1.25],axis=1),.015,.024))
    keep=np.maximum(keep,1-ss(np.sqrt((x/1.55)**2+(z-1.5715)**2),.012,.019)); keep=np.maximum(keep,1-ss(np.sqrt((x/.95)**2+((z-1.607)/1.0)**2),.015,.023)); w=((1-keep)*ss(-y,.055,.085)*ss(z,1.525,1.55)*(1-ss(z,1.70,1.73)))[:,None]; Q=P.copy(); o_=np.ones((NV,1))
    for _ in range(it): a_,b_=avg(Q,o_); Q=Q+.6*w*(a_/b_-Q)
    return P+(Q-P)*.8
Fh=soften(Fh); D=Fh-Mh; print('INFO x shift mm mean/max',(np.linalg.norm(D,axis=1).mean()*1000).round(),(np.linalg.norm(D,axis=1).max()*1000).round())
lf=np.linalg.norm(Fh[e[:,0]]-Fh[e[:,1]],axis=1); q=lf/np.maximum(lm,1e-6); print('INFO x edge ratio .1/50/99.9 %',np.percentile(q,[.1,50,99.9]).round(2),'Kf',round(Kf,3)); np.savez(out+'/her.npz',F=Fh,M=Mh,quads=np.array(MF))
MB=BVHTree.FromPolygons(Mh.tolist(),MF); FB=BVHTree.FromPolygons(Fh.tolist(),MF); kd=KDTree(len(Mh)); [kd.insert(Vector(c),i) for i,c in enumerate(Mh)]; kd.balance()
def field(P,k=48,s=.012):
    o=np.zeros((len(P),3))
    for i,p in enumerate(P):
        n=kd.find_n(Vector(p),k); d=np.array([a[2] for a in n]); sg=max(s,d[0]*.7); w=np.exp(-((d-d[0])/sg)**2); o[i]=(D[[a[1] for a in n]]*w[:,None]).sum(0)/w.sum()
    return o
def jointmap(p):   # inside points: average of the whole ring of skin around them
    d=np.linalg.norm(Mh-p,axis=1); s=max(d.min()*.55,.004); w=np.exp(-((d-d.min())/s)**2); return p+(D*w[:,None]).sum(0)/w.sum()
J={k:jointmap(np.array(v)) for k,v in src['J'].items()}
for k in ('hips','spine','chest','upper','neck','head','top'): J[k][0]=0
bpy.context.view_layer.objects.active=rig; [o.select_set(o==rig) for o in bpy.context.view_layer.objects]; bpy.ops.object.mode_set(mode='EDIT'); inv={tuple(np.round(v,4)):k for k,v in src['J'].items()}
for b_ in rig.data.edit_bones:
    for t in ('head','tail'):
        v=np.array(getattr(b_,t)); k=min(src['J'],key=lambda k:np.linalg.norm(np.array(src['J'][k])-v)); dd=np.linalg.norm(np.array(src['J'][k])-v); setattr(b_,t,Vector(J[k] if dd<1e-3 else jointmap(v)))
bpy.ops.object.mode_set(mode='OBJECT')
eyes={k:((Z['f_eye'][i]-[0,0,fz])*Kf) for i,k in enumerate('LR')}; json.dump({'J':{k:list(map(float,v)) for k,v in J.items()},'eyes':{k:list(map(float,v)) for k,v in eyes.items()},'K':Kf},open(out+'/joints.json','w'),indent=1); print('INFO x eyes',{k:v.round(3).tolist() for k,v in eyes.items()},'was',src['eyes'])
def rekey(o,new):   # new rest shape, expressions carried over
    me=o.data
    if me.shape_keys:
        kb=me.shape_keys.key_blocks; a=np.empty(len(me.vertices)*3); kb[0].data.foreach_get('co',a); base=a.reshape(-1,3).copy()
        for k in list(kb)[1:]: k.data.foreach_get('co',a); k.data.foreach_set('co',(new+(a.reshape(-1,3)-base)).ravel()); k.value=0
        kb[0].data.foreach_set('co',new.ravel())
    setco(me,new)
def rest(o):
    if o.data.shape_keys: a=np.empty(len(o.data.vertices)*3); o.data.shape_keys.key_blocks[0].data.foreach_get('co',a); return a.reshape(-1,3)
    return vco(o.data)
B=bpy.data.objects['Body']; co=rest(B); hit=[kd.find(Vector(c)) for c in co]; ds=np.array([h[2] for h in hit]); idx=np.array([h[1] for h in hit]); print('INFO x body points matched exactly',(ds<1e-5).mean().round(4),'worst mm',(ds.max()*1000).round(2)); new=np.where((ds<2e-4)[:,None],Fh[idx],co+field(co)); rekey(B,new)
for s in 'LR':
    o=bpy.data.objects['Eye_'+s]; c=vco(o.data); e0=np.array(src['eyes'][s]); setco(o.data,(c-e0)*(Kf/src['K']*EYS)+eyes[s])
lips=np.nonzero((np.abs(Mh[:,0])<.03)&(np.abs(Mh[:,2]-1.567)<.02)&(Mh[:,1]<-.12))[0]; dm=D[lips].mean(0); print('INFO x mouth shift',dm.round(4))
for n in ('Teeth','Tongue'): o=bpy.data.objects[n]; c=rest(o); m=np.array([0,c[:,1].min(),1.567]); rekey(o,(c-m)*[.95,.95,.95]+m+dm)
for n in ('Lashes','Brows'): o=bpy.data.objects[n]; c=rest(o); rekey(o,c+field(c,24,.004))
bpy.data.objects.remove(bpy.data.objects['Hair'])
import garments
for n in ('Belt','Buckle'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
uvs=np.empty(len(S1.data.loops)*2); S1.data.uv_layers[0].data.foreach_get('uv',uvs); lv=np.empty(len(S1.data.loops),int); S1.data.loops.foreach_get('vertex_index',lv); garments.make(garments.Cutter(Fh,MF,WS,order,J,uvs.reshape(-1,2),lv))
tn={'lip':(np.array([0,-.1630,1.5700])+field(np.array([[0,-.1630,1.5700]]))[0]).tolist(),'ear':(np.array([-.0965,-.034,1.622])+field(np.array([[-.0965,-.034,1.622]]))[0]).tolist()}; tn['ear'][0]-=.0135; tn['ear'][1]+=.012; tn['cup_table']=[-.165,-.385,.86+.0555]; tn['lean']=1.12; tn['height_scale']=.943; tn['sit_feet']=.100; tn['stance']=dict(hips=(5.2,-6),sp=1.6,ch=-2.6,up=-3.8,neck=.4,head=(2.4,5),R=(-.066,.020,-6),L=(.100,-.060,15),kneeL=2,off=-.050,hang=.190,hangR=.275,hangL=.230); tn['gait']={'Walk_Formal_Loop':{'narrow':.62,'sway':2.0,'turn':1.25,'arms':-2},'Walk_Loop':{'narrow':.62,'sway':2.0,'turn':1.25,'arms':-2},'Jog_Fwd_Loop':{'narrow':.70,'sway':1.4,'turn':1.1},'Sprint_Loop':{'narrow':.75},'Sitting_Idle_Loop':{'narrow':.60,'knee':.0},'Sitting_Talking_Loop':{'narrow':.60,'knee':.0},'Sitting_Enter':{'narrow':.60},'Sitting_Exit':{'narrow':.60},'Jump_Start':{'arms':5},'Jump_Land':{'arms':9}}; json.dump(tn,open(out+'/tune.json','w')); print('INFO x lip, ear',tn)
for o in [o for o in bpy.data.objects if o.name.startswith('Prop_')]: bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
setco(S1.data,Fh); S1.name='Body_full'; bpy.context.scene.collection.objects.link(S1); S1.hide_render=True
for o in ('Body','Body_full'): pass
bpy.data.objects['Body'].name='Body_keep'; S1.name='Body'; bpy.ops.wm.save_as_mainfile(filepath=out+'/w1c.blend',compress=True); S1.name='x'; bpy.data.objects['Body_keep'].name='Body'
bpy.data.objects.remove(S1); bpy.ops.wm.save_as_mainfile(filepath=out+'/w1.blend',compress=True)
for o in bpy.data.objects:
    if o.name in('Brows',) : pass
    if o.name.startswith('Prop_'): o.hide_render=True
c=studio((620,900),12)
for i,(p,t,l) in enumerate([((0,-1.25,1.61),(0,-.04,1.60),120),((0,-4.6,1.1),(0,0,.9),76),((3.4,-3.1,1.1),(0,0,.9),76),((0,4.6,1.1),(0,0,.9),76),((.25,-1.2,1.63),(0,-.04,1.56),85)]): shoot(c,p,t,f'{out}/w1_{i}.png',l)

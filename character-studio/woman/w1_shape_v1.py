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
print('INFO x reordered points refilled',int(bad_.sum()),'of',NV); Fh=Mh+D; print('INFO x shift mm mean/max',(np.linalg.norm(D,axis=1).mean()*1000).round(),(np.linalg.norm(D,axis=1).max()*1000).round())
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
    o=bpy.data.objects['Eye_'+s]; c=vco(o.data); e0=np.array(src['eyes'][s]); setco(o.data,(c-e0)*(Kf/src['K'])+eyes[s])
lips=np.nonzero((np.abs(Mh[:,0])<.03)&(np.abs(Mh[:,2]-1.567)<.02)&(Mh[:,1]<-.12))[0]; dm=D[lips].mean(0); print('INFO x mouth shift',dm.round(4))
for n in ('Teeth','Tongue'): o=bpy.data.objects[n]; c=rest(o); m=np.array([0,c[:,1].min(),1.567]); rekey(o,(c-m)*[.95,.95,.95]+m+dm)
for n in ('Lashes','Brows'): o=bpy.data.objects[n]; c=rest(o); rekey(o,c+field(c,24,.004))
bpy.data.objects.remove(bpy.data.objects['Hair'])
def relax(o,V,it,lam=.5,w=None):
    E=np.array([x.vertices[:] for x in o.data.edges]); n=len(V); cnt=np.bincount(E.ravel(),minlength=n)[:,None]; w=1 if w is None else w[:,None]
    g=sewn(o); m=np.bincount(g)[:,None]; tie=lambda X:(lambda q:np.stack([np.bincount(g,q[:,k]) for k in range(q.shape[1])],1)/m)(X)[g]
    for _ in range(it):   # panels that are sewn together count as one cloth
        s=np.zeros_like(V); np.add.at(s,E[:,0],V[E[:,1]]); np.add.at(s,E[:,1],V[E[:,0]]); s=tie(s)/np.maximum(tie(cnt.astype(float)),1e-9); V=V+lam*w*(s-V)
    return V
SEW={}
def sewn(o):   # one number per point; points of different panels that touch in the original get the same number
    if o.name in SEW: return SEW[o.name]
    from mathutils.kdtree import KDTree
    c=ORIG[o.name]; F_=[tuple(p.vertices) for p in o.data.polygons]; cnt_={}
    for f in F_:
        for a,b in zip(f,f[1:]+f[:1]): k=(min(a,b),max(a,b)); cnt_[k]=cnt_.get(k,0)+1
    bd=sorted({v for e,n in cnt_.items() if n==1 for v in e}); par=np.arange(len(c)); k=KDTree(len(bd)); [k.insert(Vector(c[i]),i) for i in bd]; k.balance()
    def r(i):
        while par[i]!=i: i=par[i]
        return i
    for i in bd:
        for _,j,d in k.find_range(Vector(c[i]),.0011): par[r(int(j))]=r(i)
    g=np.unique(np.array([r(i) for i in range(len(c))]),return_inverse=True)[1].ravel(); print('INFO x sewn',o.name,'edge points',len(bd),'joined',len(c)-g.max()-1); SEW[o.name]=g; return g
ORIG={}
for n,it in (('Shirt',40),('Trousers',14),('Belt',60),('Buckle',0),('Shoes',10)):
    o=bpy.data.objects[n]; c=vco(o.data); ORIG[n]=c; d=field(c,64,.018)
    if n=='Buckle': d[:]=d.mean(0)
    else: d=relax(o,d,it)
    v=c+d; gap0=np.array([MB.find_nearest(Vector(p))[3] for p in c]); bad=0
    for _ in range(3):   # never inside her: at least the man's own ease, up to 7 mm
        for i,p in enumerate(v):
            q,nn,_,dd=FB.find_nearest(Vector(p)); s_=(Vector(p)-q).dot(nn); need=min(gap0[i],.007 if n!='Shoes' else .002)
            if s_<need: v[i]=p+np.array(nn)*(need-s_); bad+=1
        if n in('Shirt','Trousers'): v=c+relax(o,v-c,3)
    if n=='Trousers':   # calm the ragged seam between the legs
        lowz=v[np.abs(v[:,0])<.012,2].min(); w_=np.clip((.060-np.abs(v[:,0]))/.03,0,1)*np.clip((lowz+.075-v[:,2])/.03,0,1); print('INFO x seam between legs z',round(float(lowz),3),'points',int((w_>0).sum())); v=relax(o,v,30,.5,w_)
        f_=np.clip((.085-np.abs(v[:,0]))/.045,0,1)*np.clip((v[:,2]-lowz+.03)/.03,0,1)*np.clip((.905-v[:,2])/.05,0,1)*np.clip((-.0-v[:,1])/.03,0,1); y0=v[:,1].copy(); v=relax(o,v,260,.5,f_)   # her own flat front, not the man's cut
        for i in np.nonzero(f_>0)[0]:
            q,nn,_,dd=FB.find_nearest(Vector(v[i])); s_=(Vector(v[i])-q).dot(nn)
            if s_<.004: v[i]+=np.array(nn)*(.004-s_)
        v=relax(o,v,6,.5,f_); b_=np.clip((v[:,1]+.01)/.03,0,1)*np.clip((v[:,2]-.68)/.04,0,1)*np.clip((.90-v[:,2])/.04,0,1); v=relax(o,v,70,.5,b_); print('INFO x front flattened mm',round(float(np.abs(v[:,1]-y0).max()*1000),1))
    if n=='Shirt':   # a woven shirt spans from high point to high point and hangs from there, it does not follow the body
        from scipy_free import hull_low, blur
        xs=np.arange(-.16,.1601,.004); zs=np.arange(1.04,1.44,.004); Y=np.full((len(zs),len(xs)),np.nan); fr=v[:,1]<.0; torso=np.abs(v[:,0])<.165
        ii=np.clip(((v[:,2]-zs[0])/.004).round().astype(int),0,len(zs)-1); jj=np.clip(((v[:,0]-xs[0])/.004).round().astype(int),0,len(xs)-1); okv=fr&torso&(v[:,2]>zs[0])&(v[:,2]<zs[-1])
        for a_,b_,y_ in zip(ii[okv],jj[okv],v[okv,1]): Y[a_,b_]=y_ if np.isnan(Y[a_,b_]) else min(Y[a_,b_],y_)
        for r in Y:
            g_=np.isfinite(r)
            if g_.any(): r[~g_]=np.interp(xs[~g_],xs[g_],r[g_])
        Y=blur(Y,1.5); H=np.array([hull_low(xs,r) for r in Y]); Hz=np.array([hull_low(zs,c_) for c_ in H.T]).T; edge=np.clip((.150-np.abs(xs))/.045,0,1)[None]; zw=np.clip((zs-1.045)/.05,0,1)*np.clip((1.40-zs)/.07,0,1); T_=Y+((H-Y)*.88+(Hz-H)*.62)*edge*zw[:,None]; dY=blur(np.minimum(T_-Y,0),2.2)
        fx=np.clip((v[:,0]-xs[0])/.004,0,len(xs)-1.001); fz=np.clip((v[:,2]-zs[0])/.004,0,len(zs)-1.001); a_,b_=fz.astype(int),fx.astype(int); p_,q_=fz-a_,fx-b_; dv=dY[a_,b_]*(1-p_)*(1-q_)+dY[a_+1,b_]*p_*(1-q_)+dY[a_,b_+1]*(1-p_)*q_+dY[a_+1,b_+1]*p_*q_
        fw=np.clip((-v[:,1]-.0)/.05,0,1)*okv; v=v.copy(); v[:,1]+=dv*fw; print('INFO x shirt spans up to mm',round(float(-dv.min())*1000,1))
    setco(o.data,v); print('INFO x',n,'pushed out',bad)
tn={'lip':(np.array([0,-.1630,1.5700])+field(np.array([[0,-.1630,1.5700]]))[0]).tolist(),'ear':(np.array([-.0965,-.034,1.622])+field(np.array([[-.0965,-.034,1.622]]))[0]).tolist()}; tn['ear'][0]-=.0045; tn['cup_table']=[-.165,-.385,.86+.0555]; tn['lean']=1.12; tn['height_scale']=.943; json.dump(tn,open(out+'/tune.json','w')); print('INFO x lip, ear',tn)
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
for i,(p,t,l) in enumerate([((0,-4.6,1.1),(0,0,.9),76),((3.4,-3.1,1.1),(0,0,.9),76),((0,4.6,1.1),(0,0,.9),76),((.25,-1.2,1.63),(0,-.04,1.59),105)]): shoot(c,p,t,f'{out}/w1_{i}.png',l)

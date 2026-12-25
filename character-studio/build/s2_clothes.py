# Stage 2: Jake's shirt, trousers, shoes, hair re-posed onto our skeleton, pushed clear of the body, skinned to our bones
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
out=sys.argv[-1]; D=json.load(open(out+'/joints.json')); J={k:np.array(v) for k,v in D['J'].items()}
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath="C:/Users/ma267/Downloads/Randoms/3D Assets/characters/Jake.glb"); new=[o for o in bpy.data.objects if o not in before]
ja=next(o for o in new if o.type=='ARMATURE'); ja.animation_data_clear()
H={b.name:np.array((ja.matrix_world@b.head_local)[:]) for b in ja.data.bones}
if '-list' in sys.argv: print('INFO',{k:v.round(3).tolist() for k,v in H.items() if 'CC' in k and not any(x in k for x in('Thumb','Index','Mid','Ring','Pinky','Tongue','Teeth'))})
h=lambda n:H['CC_Base_'+n]
SEG={}  # jake segment -> (src a, src b, dst a, dst b, radial scale)
SEG['hips']=(h('Hip'),h('Spine01'),J['hips']+[0,0,-.0],J['chest']*[1,1,.985],(1.10,1.14))
SEG['spine']=(h('Spine01'),h('NeckTwist01'),J['chest']*[1,1,.985],J['neck'],(1.10,1.16))
SEG['neck']=(h('NeckTwist01'),h('Head'),J['neck'],J['head'],(1.30,1.30))
for s in 'LR':
    SEG['clav'+s]=(h(s+'_Clavicle'),h(s+'_Upperarm'),J['clav'+s],J['shoulder'+s],(1.12,1.12)); SEG['up'+s]=(h(s+'_Upperarm'),h(s+'_Forearm'),J['shoulder'+s],J['elbow'+s],(1.14,1.14)); SEG['fo'+s]=(h(s+'_Forearm'),h(s+'_Hand'),J['elbow'+s],J['wrist'+s]+.09*(J['wrist'+s]-J['elbow'+s]),(1.16,1.16))
    SEG['th'+s]=(h(s+'_Thigh'),h(s+'_Calf'),J['hip'+s],J['knee'+s],(1.14,1.14)); SEG['sh'+s]=(h(s+'_Calf'),h(s+'_Foot'),J['knee'+s],J['ankle'+s],(1.12,1.12))
def mapping(k):
    a,b,c,d,r=SEG[k]; u=Vector(b-a).normalized(); v=Vector(d-c).normalized(); R=np.array(u.rotation_difference(v).to_matrix()); l=np.linalg.norm(d-c)/np.linalg.norm(b-a)
    u=np.array(u); side=np.array([1.,0,0]); side-=u*(side@u); side/=np.linalg.norm(side); fr=np.cross(u,side); S=l*np.outer(u,u)+r[0]*np.outer(side,side)+r[1]*np.outer(fr,fr); return R@S,a,c
MP={k:mapping(k) for k in SEG}
for k in ('hips','spine','neck'):   # torso: no rotation, just stretch, so the pieces join without a kink
    a_,b_,c_,d_,r_=SEG[k]; A=np.diag([r_[0],r_[1],1.]); v=b_-a_; A[:,2]=((d_-c_)-np.array([r_[0]*v[0],r_[1]*v[1],0]))/v[2]; MP[k]=(A,a_,c_)
def seg(n):
    n=n.replace('CC_Base_',''); s=n[0]
    if n.startswith(('L_','R_')):
        q=n[2:]
        if q.startswith('Clav'): return 'clav'+s
        if q.startswith(('Upperarm','UpperArm')): return 'up'+s
        if q.startswith(('Forearm','Elbow','Hand')): return 'fo'+s
        if q.startswith('Thigh'): return 'th'+s
        if q.startswith(('Calf','Knee','Foot','Toe')): return 'sh'+s
        if q.startswith(('Breast','Rib')): return 'spine'
        return 'fo'+s
    if n.startswith(('Hip','Pelvis','Waist')): return 'hips'
    if n.startswith(('Neck','Head','Facial','Jaw')): return 'neck'
    return 'spine'
def baked(o):
    me=o.data.copy(); me.transform(o.matrix_world); return me
def get(name): return next(o for o in new if o.type=='MESH' and name in o.name)
B=bpy.data.objects['Body']; rig=bpy.data.objects['Rig']; bv=vco(B.data); bvh=BVHTree.FromPolygons([Vector(x) for x in bv],[p.vertices[:] for p in B.data.polygons]); 
def neigh(me):
    e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def weld(co):  # glTF splits vertices on seams; treat equal positions as one
    _,inv=np.unique((co*1e5).round().astype(np.int64),axis=0,return_inverse=True); return inv.ravel()
def smooth(x,E,n,w=.5):
    for _ in range(n):
        s=np.stack([np.bincount(E[:,0],x[E[:,1],k],len(x))+np.bincount(E[:,1],x[E[:,0],k],len(x)) for k in range(x.shape[1])],1); c=np.bincount(E.ravel(),minlength=len(x)); x=x*(1-w)+w*s/np.maximum(c,1)[:,None]
    return x
def garment(o,name,margin,col,pre=None,post=None):
    me=baked(o); co=vco(me); names=[g.name for g in o.vertex_groups]; acc=np.zeros_like(co); tot=np.zeros(len(co))
    for v in me.vertices:
        for g in v.groups:
            if g.weight>1e-4:
                sg=seg(names[g.group]); A,a,c=MP[sg]; y=A@(co[v.index]-a)+c
                if name=='Shirt' and sg.startswith('clav'):  # the collar moves with the chest as one piece
                    A,a,c=MP['spine']; t=float(np.clip((abs(co[v.index,0])-.075)/.07,0,1)); t=t*t*(3-2*t); y=y*t+(A@(co[v.index]-a)+c)*(1-t)
                acc[v.index]+=g.weight*y; tot[v.index]+=g.weight
    x=acc/np.maximum(tot,1e-6)[:,None]; inv=weld(co); n=inv.max()+1; X=np.zeros((n,3)); X[inv]=x; E=inv[neigh(me)]; E=E[E[:,0]!=E[:,1]]
    if pre: X=pre(X)
    for it in range(7):
        d=np.zeros_like(X); bad=[]
        for i,p in enumerate(X):
            q,nn,_,dist=col.find_nearest(Vector(p)); sd=(Vector(p)-q).dot(nn); mg=margin(p) if callable(margin) else margin
            if sd<mg and dist<.09: d[i]=np.array(nn)*(mg-sd); bad.append(i)
        if not bad: break
        # a violation moves everything around it too, so double layers (collar, placket, pockets) keep their shape
        kd=KDTree(len(bad)); [kd.insert(Vector(X[i]),k) for k,i in enumerate(bad)]; kd.balance(); F=np.zeros_like(X)
        for i,p in enumerate(X):
            best=0; acc_=np.zeros(3); ws=0; R=.10 if name=='Shirt' and p[2]>1.40 and abs(p[0])<.12 else .03
            for _,k,ds in kd.find_range(Vector(p),R):
                w=(1-(ds/R)**2)**2; dd=d[bad[k]]; m_=np.linalg.norm(dd); acc_+=w*dd; ws+=w; best=max(best,w*m_)
            if ws>0: n_=np.linalg.norm(acc_); F[i]=acc_/max(n_,1e-9)*best
        X=X+F
    if post: X=post(X,E)
    print('INFO',name,'v',len(co),'still touching',len(bad)); setco(me,X[inv]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if me.has_custom_normals: 
        a=me.attributes.get('custom_normal'); 
        if a: me.attributes.remove(a)
    r=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(r); r.vertex_groups.clear(); return r
def bodyweights(o,drop=()):
    names=[g.name for g in B.vertex_groups]; vals=np.zeros((len(o.data.vertices),len(names)))
    for i,v in enumerate(o.data.vertices):
        q,nn,fi,dist=bvh.find_nearest(v.co); vs=B.data.polygons[fi].vertices; w=[1/((B.data.vertices[k].co-q).length+1e-5) for k in vs]; t=sum(w)
        for k,wk in zip(vs,w):
            for g in B.data.vertices[k].groups: vals[i,g.group]+=g.weight*wk/t
    for k,n in enumerate(names):
        if any(n.startswith(d) for d in drop): vals[:,k]=0
    inv=weld(vco(o.data)); n=inv.max()+1; W=np.zeros((n,vals.shape[1])); W[inv]=vals; E=inv[neigh(o.data)]; W=smooth(W,E,4); W/=np.maximum(W.sum(1),1e-6)[:,None]; vals=W[inv]
    o.vertex_groups.clear()
    for k,nm in enumerate(names):
        idx=np.nonzero(vals[:,k]>.004)[0]
        if len(idx):
            g=o.vertex_groups.new(name=nm)
            for i in idx: g.add([int(i)],float(vals[i,k]),'REPLACE')
def attach(o):
    o.parent=rig; m=o.modifiers.new('Armature','ARMATURE'); m.object=rig
finger=tuple(FING)
# loose collider for the shirt: the body with the hollows between chest, ribs and back filled in
BE=neigh(B.data); env=bv.copy(); nrm=np.empty(len(bv)*3); B.data.vertices.foreach_get('normal',nrm); nrm=nrm.reshape(-1,3); area=(bv[:,2]>.93)&(bv[:,2]<1.44)&(np.abs(bv[:,0])<.25)
for r in range(6):
    e2=smooth(env,BE,25); off=((e2-bv)*nrm).sum(1); e2=np.where(off[:,None]<0,bv,e2); env=np.where(area[:,None],e2,bv)
bvhS=BVHTree.FromPolygons([Vector(x) for x in env],[p.vertices[:] for p in B.data.polygons])
TOP=1.035; HZ=J['hips'][2]
ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
def edge(X,sel,fn):  # height of the garment edge all the way round the waist
    A=np.arctan2(X[:,1]-.0,X[:,0]); n=48; k=((A+np.pi)/(2*np.pi)*n).astype(int)%n; h_=np.array([fn(X[sel&(k==i),2]) if (sel&(k==i)).any() else np.nan for i in range(n)])
    ok=~np.isnan(h_); h_=np.interp(np.arange(n),np.nonzero(ok)[0],h_[ok]); h_=(np.roll(h_,1)+h_+np.roll(h_,-1))/3; f=(A+np.pi)/(2*np.pi)*n-.5; return np.interp(f,np.arange(-1,n+1),np.r_[h_[-1],h_,h_[0]])
def low(X):   # level waistband at a normal height
    X=X.copy(); t=edge(X,X[:,2]>HZ,np.max); m=X[:,2]>HZ; X[m,2]=HZ+(X[m,2]-HZ)*((TOP-HZ)/(t-HZ))[m]; X[:,2]=np.minimum(X[:,2],TOP-.007); return X
def tuck(X):  # shirt tail goes down inside the trousers, level all the way round
    X=X.copy(); torso=np.abs(X[:,0])<.21; h_=edge(X,torso&(X[:,2]<1.25),np.min); m=torso&(X[:,2]<1.26); X[m,2]=1.26-((1.26-X[m,2])*((1.26-(TOP-.06))/(1.26-h_))[m]); return X
def lowfreq(X,E,mask,its,R,outward=True):  # soften big shapes only; buttons and seams keep their detail
    d=smooth(X,E,its)-X; kd=KDTree(len(X)); [kd.insert(Vector(p),i) for i,p in enumerate(X)]; kd.balance(); o=X.copy()
    for i in np.nonzero(mask>0)[0]:
        w=0; a_=np.zeros(3)
        for _,k,ds in kd.find_range(Vector(X[i]),R): q=(1-(ds/R)**2); a_+=q*d[k]; w+=q
        o[i]=X[i]+a_/w*mask[i]
    if outward:
        n_=X*[1,1,0]-np.array([0,.01,0]); n_/=np.maximum(np.linalg.norm(n_,axis=1),1e-6)[:,None]; dd=o-X; c_=(dd*n_).sum(1); o=X+n_*np.maximum(c_,0)[:,None]
    return o
def soft(X,E):
    for its in (70,40,20): X=lowfreq(X,E,ss(X[:,2],1.03,1.09)*(1-ss(X[:,2],1.34,1.41))*(1-ss(np.abs(X[:,0]),.17,.21)),its,.04)
    return X
pants=garment(get('Pants'),'Trousers',lambda p:.006+.007*float(ss(p[2],.93,1.0)),bvh,pre=low,post=lambda X,E:np.where(((np.abs(X[:,0])<.10)&(X[:,2]<.94)&(X[:,2]>.70))[:,None],smooth(X,E,14),X)*[1,1,0]+np.minimum(np.where(((np.abs(X[:,0])<.10)&(X[:,2]<.94)&(X[:,2]>.70)),smooth(X,E,14)[:,2],X[:,2]),TOP-.007)[:,None]*[0,0,1])
shirt=garment(get('TrendyLong'),'Shirt',lambda p:.003 if p[2]>1.42 else .004+.010*float(ss(p[2],TOP+.004,TOP+.09))*(1 if abs(p[0])<.2 else .5),bvhS,pre=tuck,post=soft)
pb_=BVHTree.FromPolygons([v.co for v in pants.data.vertices],[p.vertices[:] for p in pants.data.polygons]); sx=vco(shirt.data)
for i,p in enumerate(sx):     # below the belt line the shirt stays between skin and trousers
    if p[2]<TOP-.004:
        q,nn,_,dist=bvh.find_nearest(Vector(p)); sx[i]=np.array(q)+np.array(nn)*.0045
setco(shirt.data,sx)
bodyweights(shirt,finger+('head','shin','foot','toe')); attach(shirt)
bodyweights(pants,finger+('hand','forearm','twist','upperarm','clavicle','foot','toe')); attach(pants)
# belt: a loop laid over the waistband, with a buckle
def belt():
    import bmesh
    pv=vco(pants.data); zc=TOP-.021; n=120; A=np.linspace(0,2*np.pi,n,endpoint=False); band=pv[(pv[:,2]>TOP-.05)]; k=((np.arctan2(band[:,1],band[:,0])%(2*np.pi))/(2*np.pi)*n).astype(int)%n; rad=np.linalg.norm(band[:,:2],axis=1)
    R=np.array([rad[(np.abs((k-i+n//2)%n-n//2)<=3)].max() for i in range(n)]); 
    for _ in range(6): R=np.maximum(R,(np.roll(R,1)+R+np.roll(R,-1))/3)
    R=(np.roll(R,1)+R+np.roll(R,-1))/3; prof=[(-.0185,.0005),(-.0175,.0036),(-.0150,.0044),(.0150,.0044),(.0175,.0036),(.0185,.0005)]
    v=[((R[i]+o)*np.cos(A[i]),(R[i]+o)*np.sin(A[i]),zc+z) for i in range(n) for z,o in prof]; m=len(prof); fcs=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1) for i in range(n) for j in range(m-1)]
    me=bpy.data.meshes.new('Belt'); me.from_pydata(v,[],fcs); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); o=bpy.data.objects.new('Belt',me); bpy.context.scene.collection.objects.link(o)
    y=-R[int(.75*n)]-.0062; bm=bmesh.new(); parts=[(0,.0185,.044,.0045),(0,-.0185,.044,.0045),(-.0215,0,.0045,.0415),(.0215,0,.0045,.0415),(.004,0,.034,.0035)]
    for x,z,w,h_ in parts: bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((x,y,zc+z))@Matrix.Diagonal((w,.0035,h_,1)))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.0009,segments=2,affect='EDGES'); mb=bpy.data.meshes.new('Buckle'); bm.to_mesh(mb); bm.free(); q=bpy.data.objects.new('Buckle',mb); bpy.context.scene.collection.objects.link(q); mb.polygons.foreach_set('use_smooth',[True]*len(mb.polygons))
    for w in (o,q):
        for nm,val in (('hips',.55),('spine',.45)): w.vertex_groups.new(name=nm).add(list(range(len(w.data.vertices))),val,'REPLACE')
        attach(w)
belt()
# shoes: split left/right, fit rigidly over the foot
so=get('hnsshoes'); me=baked(so); co=vco(me); fs=np.empty(len(B.data.polygons),int); B.data.attributes['fset'].data.foreach_get('value',fs)
left=co[:,0]>0; X=co.copy()
for s,mask in (('L',left),('R',~left)):
    sx=1 if s=='L' else -1; ids=set(); feet=([14]+list(range(46,64))+[25]) if s=='L' else ([13]+list(range(26,46)))
    for i in np.nonzero(np.isin(fs,feet))[0]: ids.update(B.data.polygons[i].vertices)
    F=bv[list(ids)]; F=F[F[:,2]<.075]; c0=F[:,:2].mean(0); u,sv,vt=np.linalg.svd(F[:,:2]-c0,full_matrices=False); ax=vt[0]; ax=ax if ax[1]<0 else -ax; pr=(F[:,:2]-c0)@ax; pw=(F[:,:2]-c0)@np.array([-ax[1],ax[0]])
    S=co[mask]; k0=S[:,:2].mean(0); u,sv,vt=np.linalg.svd(S[:,:2]-k0,full_matrices=False); sa=vt[0]; sa=sa if sa[1]<0 else -sa; sp=(S[:,:2]-k0)@sa; sw=(S[:,:2]-k0)@np.array([-sa[1],sa[0]])
    kl=(np.ptp(pr)+.026)/np.ptp(sp); kw=max((np.ptp(pw)+.008)/np.ptp(sw),kl*.95); mid=(pr.max()+pr.min())/2+.004; sm=(sp.max()+sp.min())/2; wm=(pw.max()+pw.min())/2; swm=(sw.max()+sw.min())/2
    l=(sp-sm)*kl+mid; w=(sw-swm)*kw+wm; Y=np.empty_like(S); Y[:,:2]=c0+l[:,None]*ax+w[:,None]*np.array([-ax[1],ax[0]]); Y[:,2]=(S[:,2]-co[:,2].min())*kl*1.04; X[mask]=Y; print('INFO shoe',s,'len',round(float(np.ptp(l)),3),'foot',round(float(np.ptp(pr)),3),'wide',round(kw/kl,2),'axis',ax.round(2))
lift=.018  # sole thickness: whole figure stands on it
setco(me,X); shoes=bpy.data.objects.new('Shoes',me); bpy.context.scene.collection.objects.link(shoes); shoes.vertex_groups.clear(); 
if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
for s,mask in (('L',left),('R',~left)):
    g=shoes.vertex_groups.new(name='foot.'+s); t=shoes.vertex_groups.new(name='toe.'+s); dirn=(J['toe'+s]-J['ball'+s])[:2]; dirn/=np.linalg.norm(dirn)
    for i in np.nonzero(mask)[0]: a=float(np.clip((((X[i,:2]-J['ball'+s][:2])@dirn)+.012)/.035,0,1)); g.add([int(i)],1-a,'REPLACE'); t.add([int(i)],a,'REPLACE')
attach(shoes)
# hair: per-axis fit of skull to skull, then clear of the scalp
ho=get('RL_HairMesh'); me=baked(ho); co=vco(me); jb=baked(get('CC_Base_Body')); jv=vco(jb); 
def skull(v,eyez):
    q=v[(v[:,2]>eyez+.035)&(np.abs(v[:,0])<.13)]; return q.min(0),q.max(0)
je=(h('L_Eye')+h('R_Eye'))/2; oe=(np.array(D['eyes']['L'])+np.array(D['eyes']['R']))/2
a0,a1=skull(jv,je[2]); b0,b1=skull(bv,oe[2]); k=np.array([(b1[0]-b0[0])/(a1[0]-a0[0]),(b1[1]-b0[1])/(a1[1]-a0[1]),(b1[2]-oe[2])/(a1[2]-je[2])]); ca=np.array([(a0[0]+a1[0])/2,(a0[1]+a1[1])/2,je[2]]); cb=np.array([(b0[0]+b1[0])/2,(b0[1]+b1[1])/2,oe[2]]); print('INFO hair scale',k.round(3))
X=(co-ca)*k*np.array([1.015,1.015,1.0])+cb; push=0
for i,p in enumerate(X):
    q,nn,_,dist=bvh.find_nearest(Vector(p)); sd=(Vector(p)-q).dot(nn)
    if sd<.0012 and dist<.05: X[i]=p+np.array(nn)*(.0012-sd); push+=1
print('INFO hair pushed',push,'of',len(X)); setco(me,X); hair=bpy.data.objects.new('Hair',me); bpy.context.scene.collection.objects.link(hair); hair.vertex_groups.clear(); g=hair.vertex_groups.new(name='head'); g.add(list(range(len(X))),1,'REPLACE'); attach(hair)
for o in new: bpy.data.objects.remove(o)
for m in bpy.data.materials: print('INFO mat',m.name,[(n.type,n.image.name if n.type=='TEX_IMAGE' and n.image else '',tuple(n.image.size) if n.type=='TEX_IMAGE' and n.image else '') for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
# skin fully covered by clothes is removed, so it can never poke through
import bmesh
bm=bmesh.new(); bm.from_mesh(B.data); fl=bm.faces.layers.int['fset']; hn=J['neck'][2]; dele=[]
for f in bm.faces:
    k=f[fl]; c=f.calc_center_median()
    if k in (18,23,24,15,16,13,14,19) or 25<=k<=63: dele.append(f); continue
    if k in (1,20,21,11,12,17):
        if k in (11,12): 
            s='L' if c.x>0 else 'R'; w=J['wrist'+s]; e=J['elbow'+s]; d=(w-e); t=((np.array(c)-e)@d)/(d@d)
            if t<.95: dele.append(f)
        elif k in (20,21): dele.append(f)
        elif c.z<1.36: dele.append(f)
bmesh.ops.delete(bm,geom=dele,context='FACES')
# skin just inside the cuff: drop what sits deep in the sleeve, tuck the rest in so a bent wrist can't show through
from mathutils.bvhtree import BVHTree as BT_
sb=BT_.FromPolygons([v.co[:] for v in shirt.data.vertices],[p.vertices[:] for p in shirt.data.polygons]); sleeve={}; NA=48
for s in 'LR':
    e=np.array(J['elbow'+s]); d=np.array(J['wrist'+s])-e; L2=d@d; ax=d/np.sqrt(L2); u=np.cross(ax,[0,1,0]); u/=np.linalg.norm(u); w_=np.cross(ax,u); T=np.arange(.7,1.25,.005); end=[]
    for i in range(NA):
        o=u*np.cos(2*np.pi*i/NA)+w_*np.sin(2*np.pi*i/NA); end.append(max(t for t in T if sb.ray_cast(Vector(e+d*t),Vector(o),.07)[0] is not None))
    end=np.array(end); end=np.min([np.roll(end,k) for k in (-1,0,1)],0); sleeve[s]=(e,d,L2,end,u,w_); print('INFO hold cuff edge',s,'t min/max',round(float(end.min()),3),round(float(end.max()),3),'forearm m',round(float(np.sqrt(L2)),3))
import json as js_; js_.dump({s:[float(x) for x in sleeve[s][3]] for s in 'LR'},open(out+'/cuff.json','w'))
def where(c):
    S=sleeve['L' if c[0]>0 else 'R']; r=np.array(c)-S[0]; t=(r@S[1])/S[2]; r=r-S[1]*t; k=int(round((np.arctan2(r@S[5],r@S[4])%(2*np.pi))/(2*np.pi)*NA))%NA; return t,S[3][k],r
gone=[]
for f in bm.faces:
    c=f.calc_center_median()
    if abs(c.x)>.2 and f[fl] in (9,10,11,12):
        t,en,r=where(c)
        if t<en-.085: gone.append(f)
bmesh.ops.delete(bm,geom=gone,context='FACES')
for v in bm.verts:
    if abs(v.co.x)<.2: continue
    t,en,r=where(v.co); k=float(np.clip((en-.008-t)/.045,0,1))
    if k>0: n_=np.linalg.norm(r); v.co=Vector(np.array(v.co)-r/n_*min(.0065*k,n_*.5))
bm.to_mesh(B.data); bm.free(); print('INFO body left',len(B.data.vertices))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out+'/s2.blend',compress=True)
c=studio((560,700),12); shoot(c,(1.5,-4.6,1.3),(0,0,.88),out+'/p2_a.png',90); shoot(c,(-1.5,4.6,1.3),(0,0,.88),out+'/p2_b.png',90); shoot(c,(.25,-1.0,1.52),(0,-.02,1.42),out+'/p2_c.png',85); shoot(c,(.4,-1.3,1.15),(0,-.02,1.0),out+'/p2_d.png',62)

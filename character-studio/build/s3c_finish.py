# Real cloth pass on the shirt: panels sewn, refined, draped on the body in his standing pose, then taken back to the rest pose.
import sys,os,json,pickle,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stance import *
from types import SimpleNamespace as NS
import bmesh
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
out=sys.argv[-1]; t0=time.time(); TOP=1.035; J={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}; g=pickle.load(open(out+'/grips.pkl','rb')); Hd={k:NS(**v) for k,v in g['H'].items()}
rig=bpy.data.objects['Rig']; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}
S_='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad'; st=Stand(Retarget([S_+'/ual1.npz',S_+'/ual2.npz'],J,par,order),Hd,g['REL']); M1=st.frame(0)
o=bpy.data.objects['Shirt']; 
t0=time.time(); trim=bpy.data.objects['ShirtTrim']; me=o.data; z_=np.load(out+'/cloth.npz'); X,X1,W,arm=[z_[k] for k in('X','X1','W','arm')]; z=np.load(out+'/collider.npz'); sc=bpy.context.scene
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
def setW(ob,W):
    ob.vertex_groups.clear()
    for j,n in enumerate(order):
        i=np.nonzero(W[:,j]>1e-4)[0]
        if len(i):
            gr=ob.vertex_groups.new(name=n)
            for a in i: gr.add([int(a)],float(W[a,j]),'REPLACE')
def basis(M,b): P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; return Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
# keep the folds, not the big sagging: large-scale drift is reduced, fine wrinkles stay
D=X1-X; ed=np.array([e.vertices[:] for e in me.edges]); dg_=np.maximum(np.bincount(ed.ravel(),minlength=len(X)),1).astype(float)
def lap(D,n):
    for _ in range(n):
        A=np.stack([np.bincount(ed[:,0],D[ed[:,1],k],len(X))+np.bincount(ed[:,1],D[ed[:,0],k],len(X)) for k in range(3)],1); D=.35*D+.65*A/dg_[:,None]
    return D
lowf=lap(D,120); hi_=lap(D,3)-lowf; pec=np.exp(-((X[:,2]-1.27)/.05)**2)*(X[:,1]<-.02)*(np.abs(X[:,0])<.17); gain=np.where(arm>.3,1.5,1.35); sm_=np.clip((np.abs(X[:,0])-.115)/.02,0,1)*np.clip((.25-np.abs(X[:,0]))/.02,0,1)*np.clip((X[:,2]-1.18)/.03,0,1); gain=gain*(1-.6*sm_); X1=X+lowf*(.45*(1-.8*pec))[:,None]+hi_*(gain*(1-.6*pec))[:,None]
print('INFO Sh after easing mm median/max',(np.median(np.linalg.norm(X1-X,axis=1))*1000).round(1),(np.linalg.norm(X1-X,axis=1).max()*1000).round(1)); setco(o.data,X1)
# never inside the body
bvh=BVHTree.FromPolygons(z['co'].tolist(),z['FA'].tolist()); n=0
for i,p in enumerate(X1):
    q,nn,_,d=bvh.find_nearest(Vector(p)); e=(Vector(p)-q).dot(nn)
    if e<.002 and d<.04: X1[i]=np.array(q)+np.array(nn)*.002; n+=1
# fabric spans the front: straight from the chest to the belt, and across the breastbone
NX,NZ=61,91; xb=np.linspace(-.180,.180,NX); zb=np.linspace(TOP,1.42,NZ); sb=BVHTree.FromPolygons(X1.tolist(),[tuple(p.vertices) for p in me.polygons]); Yg=np.full((NX,NZ),np.nan); Ys=Yg.copy()
for a_,x_ in enumerate(xb):
    for b_,zz in enumerate(zb):
        h=[t.ray_cast(Vector((x_,-.6,zz)),Vector((0,1,0)))[0] for t in (sb,bvh)]; h=[p.y+(0 if q_==0 else -.003) for q_,p in enumerate(h) if p and p.y<.03]
        if h: Yg[a_,b_]=min(h); Ys[a_,b_]=h[0]
def hull1(t,y):
    ok=np.nonzero(~np.isnan(y))[0]; H=[]
    for b_ in ok:
        while len(H)>1 and (y[H[-1]]-y[H[-2]])*(t[b_]-t[H[-2]])>=(y[b_]-y[H[-2]])*(t[H[-1]]-t[H[-2]]): H.pop()
        H.append(b_)
    r=y.copy(); 
    if len(ok)>2: r[ok]=np.interp(t[ok],t[H],y[H])
    return r
T=Yg.copy(); core=np.abs(xb)<.125
for _ in range(2):
    T=np.array([hull1(zb,T[a_]) for a_ in range(NX)]); R=np.array([hull1(xb[core],T[core,b_]) for b_ in range(NZ)]).T; T[core]=R
Dg=np.nan_to_num(np.minimum(T-Ys,0))
for _ in range(14): P_=np.pad(Dg,1,'edge'); Dg=(P_[:-2,1:-1]+P_[2:,1:-1]+P_[1:-1,:-2]+P_[1:-1,2:]+2*Dg)/6
fi=np.nonzero((np.abs(X1[:,0])<.18)&(X1[:,1]<.0)&(arm<.35)&(X1[:,2]>TOP)&(X1[:,2]<1.42))[0]; fx=np.clip((X1[fi,0]+.18)/.36*(NX-1),0,NX-1.001); fz=np.clip((X1[fi,2]-TOP)/(1.42-TOP)*(NZ-1),0,NZ-1.001); i0,j0=fx.astype(int),fz.astype(int); u,v=fx-i0,fz-j0
dy=(Dg[i0,j0]*(1-u)*(1-v)+Dg[i0+1,j0]*u*(1-v)+Dg[i0,j0+1]*(1-u)*v+Dg[i0+1,j0+1]*u*v)*np.clip((.178-np.abs(X1[fi,0]))/.035,0,1)*np.clip((X1[fi,2]-TOP-.004)/.03,0,1)*np.clip((1.41-X1[fi,2])/.05,0,1); X1[fi,1]+=.92*dy; print('INFO Sh fabric spans gaps up to mm',round(-dy.min()*1000,1))
tr=bpy.data.objects['Trousers']; tv=BVHTree.FromPolygons(vco(tr.data).tolist(),[tuple(p.vertices) for p in tr.data.polygons]); n2=0
for i in np.nonzero((X1[:,2]<TOP+.075)&(arm<.3)&(np.abs(X1[:,0])<.2))[0]:   # hem inside the trousers, no gap at the belt
    d=Vector((X1[i,0],X1[i,1]+.01,0)); L=d.length; d.normalize(); h=tv.ray_cast(Vector((0,-.01,min(X1[i,2],TOP-.012))),d)
    if h[0]:
        R_=(Vector((h[0].x,h[0].y+.01,0))).length; t=np.clip((X1[i,2]-TOP)/.075,0,1); w=1-t*t*(3-2*t); goal=R_-.0015-.0025*min(1,max(0,(TOP+.004-X1[i,2])/.012)); L2=L+w*(goal-L) if (L<goal or X1[i,2]<TOP+.004) else L
        X1[i,:2]=np.array([0,-.01])+np.array(d)[:2]*L2; n2+=1
setco(o.data,X1); print('INFO Sh kept outside body',n,'hem tucked',n2)
# the trouser waistband stays with the belt when the knees come up
tq=vco(tr.data); TW=np.zeros((len(tq),len(order))); tn={x.index:x.name for x in tr.vertex_groups}
for v in tr.data.vertices:
    for e in v.groups:
        if tn[e.group] in rest: TW[v.index,order.index(tn[e.group])]=e.weight
TW/=np.maximum(TW.sum(1),1e-9)[:,None]; kw=np.clip((tq[:,2]-(TOP-.130))/.075,0,1); kw=kw*kw*(3-2*kw); hj=order.index('hips'); print('INFO Sh waistband hips weight before',TW[tq[:,2]>TOP-.05][:,hj].min().round(2)); TW*=(1-kw)[:,None]; TW[:,hj]+=kw; setW(tr,TW)
# panels that touch must move together: share weights across the front overlap and round the armholes
def share(f,P,k,n):
    global W
    ii=np.nonzero(f>0)[0]; W0=W[ii].copy(); fw=np.clip(f[ii],0,1); fw=(fw*fw*(3-2*fw))[:,None]; kk=KDTree(len(ii)); [kk.insert(Vector(P[i]),a) for a,i in enumerate(ii)]; kk.balance(); nb=np.array([[q[1] for q in kk.find_n(Vector(P[i]),k)] for i in ii])
    for _ in range(n): W[ii]=W[ii][nb].mean(1)
    W[ii]=W0*(1-fw)+W[ii]*fw; print('INFO Sh shared weights',len(ii))
flat=X1.copy(); flat[:,1]=0
up=lambda v,a,b:np.clip((v-a)/(b-a),0,1); ax=np.abs(X1[:,0]); share(up(.085-np.abs(X1[:,0]+.004),0,.055)*(X1[:,1]<-.05)*up(X1[:,2],TOP+.01,TOP+.05)*up(1.45-X1[:,2],0,.04),flat,48,3); share(up(ax,.09,.145)*up(.30-ax,0,.06)*up(X1[:,2],1.12,1.20)*up(1.51-X1[:,2],0,.04),X1,40,4)
W/=W.sum(1)[:,None]; setW(o,W)
sf=BVHTree.FromPolygons(X1.tolist(),[tuple(p.vertices) for p in me.polygons]); un=0
for i in np.nonzero((np.abs(X1[:,0]+.004)<.045)&(X1[:,1]<-.05)&(X1[:,2]>TOP+.004)&(X1[:,2]<1.40))[0]:   # the lower layer of the button strip sits clearly behind the upper one
    p=X1[i]; h=sf.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]
    if h and .0004<p[1]-h.y<.02: X1[i,1]=max(p[1],h.y+.0045); un+=1
setco(o.data,X1); print('INFO Sh under layer moved back',un)
bq=bmesh.new(); bq.from_mesh(o.data); cut=[f for f in bq.faces if min(v.co.z for v in f.verts)<TOP-.034 and abs(f.calc_center_median().x)<.2]; bmesh.ops.delete(bq,geom=cut,context='FACES')
JJ={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}
def tarm(c): s_='L' if c[0]>0 else 'R'; e=JJ['elbow'+s_]; d=JJ['wrist'+s_]-e; return (np.array(c)-e)@d/(d@d) if abs(c[0])>.2 else -9
endt=max(tarm(v.co) for v in bq.verts); bv_=[v for v in bq.verts if v.is_boundary and .5<tarm(v.co)<endt-.035]; print('INFO Sh cuff seam open verts',len(bv_),'cuff end t',round(endt,3)); bmesh.ops.remove_doubles(bq,verts=bv_,dist=.006)
cz=[tarm(v.co) for v in bq.verts if v.is_boundary and .5<tarm(v.co)<endt-.035]; mid=float(np.median([tarm(v.co) for v in bv_ if v.is_valid])) if bv_ else endt-.1
ring=[v for v in bq.verts if abs(tarm(v.co)-mid)<.045 and not v.is_boundary]
for it in range(12):
    N_={v:v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),.5) for v in ring if v.link_edges}
    for v,c in N_.items(): v.co=c
print('INFO Sh cuff seam still open',len(cz),'smoothed',len(ring)); print('INFO Sh faces hidden under belt removed',len(cut))
# buttons and stitches ride on the cloth
kd=KDTree(len(X)); [kd.insert(Vector(p),i) for i,p in enumerate(X)]; kd.balance(); T_=vco(trim.data); b2=bmesh.new(); b2.from_mesh(trim.data); b2.verts.ensure_lookup_table(); seen=set(); WT=np.zeros((len(T_),len(order)))
for v in b2.verts:
    if v.index in seen: continue
    q=[v]; seen.add(v.index); c=[]
    while q:
        x=q.pop(); c.append(x.index)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); q.append(y)
    m_=T_[c].mean(0); nb=[j for _,j,_ in kd.find_n(Vector(m_),8)]; dv=(X1[nb]-X[nb]).mean(0); T_[c]+=dv; WT[c]=W[nb].mean(0)
b2.free(); setco(trim.data,T_); setW(trim,WT/WT.sum(1)[:,None])
b3=bmesh.new(); b3.from_mesh(trim.data); 
b3.verts.ensure_lookup_table(); seen=set(); low=[]; kept=0
for v in b3.verts:   # only real buttons stay; loose stitch strips go
    if v.index in seen: continue
    q=[v]; seen.add(v.index); c=[]
    while q:
        x=q.pop(); c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); q.append(y)
    P_=np.array([x.co for x in c]); size=np.linalg.norm(P_.max(0)-P_.min(0))
    if len(c)>100 and size<.022 and P_[:,2].min()>TOP+.004: kept+=1
    else: low+=c
print('INFO Sh buttons kept',kept); bmesh.ops.delete(b3,geom=low,context='VERTS'); b3.to_mesh(trim.data); b3.free(); print('INFO Sh loose trim under belt removed',len(low))
for ob in (o,trim): ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons)); ob.data.update()
bq.to_mesh(o.data); bq.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update()
if trim.data.attributes.get('custom_normal'): trim.data.attributes.remove(trim.data.attributes['custom_normal'])
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); trim.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.modifiers.clear(); a=o.modifiers.new('Armature','ARMATURE'); a.object=rig; o.parent=rig; sc.frame_set(1); bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=out+'/s3c.blend',compress=True)
for b in order: rig.pose.bones[b].matrix_basis=basis(M1,b)
bpy.context.view_layer.update(); c=studio((700,820),16)
for i,(p,t,l) in enumerate([((-.9,-2.6,1.35),(0,0,1.22),88),((1.6,-2.2,1.3),(0,0,1.22),88),((.6,2.7,1.35),(0,0,1.22),88),((-.35,-1.0,1.55),(0,-.02,1.42),95)]): shoot(c,p,t,f'{out}/cl_{i}.png',l)
print('INFO Sh done',round(time.time()-t0,1))

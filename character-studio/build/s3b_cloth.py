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
o=bpy.data.objects['Shirt']; co0=vco(o.data).copy()
# split: panels / trims (buttons, stitches)
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set(); big=set(); small=[]
for v in bm.verts:
    if v.index in seen: continue
    q=[v]; seen.add(v.index); c=[]
    while q:
        x=q.pop(); c.append(x.index)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); q.append(y)
    (big.update(c) if len(c)>240 else small.append(c))
trim=o.copy(); trim.data=o.data.copy(); bpy.context.scene.collection.objects.link(trim); trim.name='ShirtTrim'
b2=bmesh.new(); b2.from_mesh(trim.data); b2.verts.ensure_lookup_table(); bmesh.ops.delete(b2,geom=[b2.verts[i] for i in big],context='VERTS'); b2.to_mesh(trim.data); b2.free()
bmesh.ops.delete(bm,geom=[bm.verts[i] for c in small for i in c],context='VERTS'); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0012); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.is_boundary and abs(v.co.x)>.05 and v.co.z>TOP+.02],dist=.0045); print('INFO Sh open edges above waist',sum(e.is_boundary and abs(e.verts[0].co.x)>.05 and e.verts[0].co.z>TOP+.02 for e in bm.edges)); bmesh.ops.delete(bm,geom=[f for f in bm.faces if max(v.co.z for v in f.verts)<TOP-.030 and abs(f.calc_center_median().x)<.2],context='FACES'); 
# iron out ragged seams, collar tips and open edges on the coarse mesh
bm.verts.ensure_lookup_table(); bm.verts.index_update()
for it in range(18):
    N_={}
    for v in bm.verts:
        if v.is_boundary and ((v.co.z>1.36 and abs(v.co.x)<.125) or (v.co.z>1.0 and abs(v.co.x)<.035 and v.co.y<-.06)):
            nb=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb)==2 and (nb[0]-v.co).angle(nb[1]-v.co,3)>.35: N_[v]=v.co.lerp((nb[0]+nb[1])/2,.45)
    for v,c in N_.items(): v.co=c
seam=set(v for v in bm.verts if .125<abs(v.co.x)<.235 and v.co.z>1.20)
for it in range(5):
    N_={v:v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),.5) for v in seam if v.link_edges}
    for v,c in N_.items(): v.co=c
tip=[v for v in bm.verts if v.co.y<-.035 and 1.375<v.co.z<1.475 and abs(v.co.x)<.095 and not v.is_boundary]
for it in range(4):
    N_={v:v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),.4) for v in tip if v.link_edges}
    for v,c in N_.items(): v.co=c
bm.to_mesh(o.data); bm.free()
if o.data.attributes.get('custom_normal'): o.data.attributes.remove(o.data.attributes['custom_normal'])
for m in list(o.modifiers): o.modifiers.remove(m)
m=o.modifiers.new('s','SUBSURF'); m.levels=2; m.boundary_smooth='PRESERVE_CORNERS'; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me; X=vco(me); print('INFO Sh panels',len(X),'faces',len(me.polygons))
W=np.zeros((len(X),len(order))); gn={x.index:x.name for x in o.vertex_groups}
for v in me.vertices:
    for e in v.groups:
        if gn[e.group] in rest: W[v.index,order.index(gn[e.group])]=e.weight
W/=W.sum(1)[:,None]
# below the waistband the shirt belongs to the trousers: weight slides to the hips
k=np.clip((TOP+.085-X[:,2])/.095,0,1); arm=W[:,[i for i,n in enumerate(order) if n[:-2] in('upperarm','forearm','twist','hand')]].sum(1); k=(k*k*(3-2*k))*(arm<.3); W*=(1-k)[:,None]; W[:,order.index('hips')]+=k
def setW(ob,W):
    ob.vertex_groups.clear()
    for j,n in enumerate(order):
        i=np.nonzero(W[:,j]>1e-4)[0]
        if len(i):
            gr=ob.vertex_groups.new(name=n)
            for a in i: gr.add([int(a)],float(W[a,j]),'REPLACE')
setW(o,W)
# pins: collar and yoke seam, waistband, cuff edge, front placket lightly
pin=np.zeros(len(X)); pin=np.maximum(pin,np.clip((TOP+.012-X[:,2])/.012,0,1)*(arm<.3)); pin=np.maximum(pin,np.clip((X[:,2]-1.455)/.02,0,1)*(np.abs(X[:,0])<.115))
for s in 'LR':
    e,d=J['elbow'+s],J['wrist'+s]-J['elbow'+s]; t=((X-e)@d)/(d@d); sd=(X[:,0]>.15) if s=='L' else (X[:,0]<-.15); pin=np.maximum(pin,np.clip((t-.90)/.10,0,1)*sd)
pl=np.clip((.026-np.abs(X[:,0]+.004))/.010,0,1)*(X[:,1]<-.06); pin=np.maximum(pin,pl)
gp=o.vertex_groups.new(name='PIN'); [gp.add([int(i)],float(pin[i]),'REPLACE') for i in np.nonzero(pin>0)[0]]
# body as collider
z=np.load(out+'/collider.npz'); assert z['order'].tolist()==order; cm=bpy.data.meshes.new('Col'); cm.from_pydata(z['co'].tolist(),[],z['FA'].tolist()); cb=bpy.data.objects.new('Col',cm); bpy.context.scene.collection.objects.link(cb); setW(cb,z['W']); cb.modifiers.new('a','ARMATURE').object=rig; c=cb.modifiers.new('c','COLLISION'); cb.collision.thickness_outer=.0030; cb.collision.thickness_inner=.02; cb.collision.cloth_friction=12
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
if rig.animation_data: rig.animation_data_clear()
sc=bpy.context.scene; F1,F2=24,int(os.environ.get('CF','56'))
for b in order: rig.pose.bones[b].matrix_basis=Matrix.Identity(4); rig.pose.bones[b].keyframe_insert('rotation_quaternion',frame=1); rig.pose.bones[b].keyframe_insert('location',frame=1)
def basis(M,b): P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; return Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
for b in order: pb=rig.pose.bones[b]; pb.matrix_basis=basis(M1,b); pb.keyframe_insert('rotation_quaternion',frame=F1); pb.keyframe_insert('location',frame=F1)
o.parent=None; a=o.modifiers.new('a','ARMATURE'); a.object=rig; cl=o.modifiers.new('cloth','CLOTH'); s=cl.settings; s.vertex_group_mass='PIN'; s.quality=6; s.mass=.25; s.tension_stiffness=18; s.compression_stiffness=14; s.shear_stiffness=6; s.bending_stiffness=.22; s.air_damping=1.5; s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.pin_stiffness=1
s.shrink_min=-.030; print('INFO Sh slack',s.shrink_min); cs=cl.collision_settings; cs.use_collision=True; cs.distance_min=.0025; cs.collision_quality=3; cs.use_self_collision=False; cl.point_cache.frame_start=1; cl.point_cache.frame_end=F2; sc.frame_start=1; sc.frame_end=F2
for f in range(1,F2+1):
    sc.frame_set(f)
    if f%14==0: print('INFO Sh frame',f,round(time.time()-t0,1),'s',flush=True)
dg=bpy.context.evaluated_depsgraph_get(); P=vco(o.evaluated_get(dg).to_mesh()); 
A=(W@np.array([M1[b] for b in order]).reshape(len(order),16)).reshape(-1,4,4); X1=np.einsum('nij,nj->ni',np.linalg.inv(A),np.c_[P,np.ones(len(P))])[:,:3]; print('INFO Sh moved mm median/max',(np.median(np.linalg.norm(X1-X,axis=1))*1000).round(1),(np.linalg.norm(X1-X,axis=1).max()*1000).round(1))
o.modifiers.remove(cl); o.vertex_groups.remove(o.vertex_groups['PIN']); bpy.data.objects.remove(cb); rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
np.savez(out+'/cloth.npz',X=X,X1=X1,W=W,arm=arm); bpy.ops.wm.save_as_mainfile(filepath=out+'/s3b.blend',compress=True); print('INFO Sh sim done',round(time.time()-t0,1))

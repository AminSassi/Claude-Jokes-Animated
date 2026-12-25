# Stage 1: ordinary build, 1.76 m, joints measured from the face sets, skeleton + weights
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=sys.argv[-1]
b=bpy.data.objects['GEO-body_male_realistic']; f=bpy.data.objects['GEO-body_female_realistic']
eyes={o.name[-1]:np.array((b.matrix_world.inverted()@o.matrix_world).translation) for o in b.children if '.eye.' in o.name}
sc=bpy.data.scenes.new('char'); bpy.context.window.scene=sc; sc.collection.objects.link(b); b.hide_set(False); b.hide_viewport=False
b.location=(0,0,0); me=b.data; M=vco(me); F=vco(f.data)
ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
P=M+(F-M)*(0.22*(1-ss(M[:,2],1.34,1.46)))[:,None]
K=1.76/(M[:,2].max()-M[:,2].min()); z0=P[:,2].min(); P[:,2]-=z0; P*=K
for k in eyes: e=eyes[k].copy(); e[2]-=z0; eyes[k]=(e*K).tolist()
setco(me,P); b.modifiers['Multires'].levels=0 if 'Multires' in b.modifiers else 0
for m in b.modifiers:
    if m.type=='MULTIRES': MR=m; m.levels=0; m.render_levels=2
fs=np.array([d.value for d in me.attributes['.sculpt_face_set'].data]); V=[set() for _ in range(fs.max()+1)]
for p in me.polygons: V[fs[p.index]].update(p.vertices)
U=lambda ids:set().union(*[V[i] for i in ids])
def ring(a,c): i=list(U(a)&U(c)); assert i,(a,c); return P[i].mean(0)
cen=lambda ids:P[list(U(ids))].mean(0)
J={}
hand={'L':9,'R':10}; fore={'L':12,'R':11}; up={'L':21,'R':20}; th={'L':24,'R':23}; sh={'L':15,'R':16}; ft={'L':14,'R':13}
fst={'L':dict(thumb=80,index=76,middle=72,ring=68,pinky=64),'R':dict(thumb=84,index=88,middle=92,ring=96,pinky=100)}
for s in 'LR':
    sx=1 if s=='L' else -1; J['wrist'+s]=ring([hand[s]],[fore[s]]); J['elbow'+s]=ring([fore[s]],[up[s]]); J['knee'+s]=ring([th[s]],[sh[s]]); J['ankle'+s]=ring([sh[s]],[ft[s]])
    for n,k in fst[s].items():
        base=ring([k],[hand[s]]); a=ring([k],[k+1]); d=ring([k+1],[k+2]); tipv=P[list(V[k+3]|V[k+2])]; ax=(tipv-d)@((cen([k+2])-d)/np.linalg.norm(cen([k+2])-d)); tip=d+(cen([k+2])-d)/np.linalg.norm(cen([k+2])-d)*ax.max()*.96
        J[n+'2'+s]=a; J[n+'3'+s]=d; J[n+'4'+s]=tip
        if n=='thumb':
            # sets: 80 around the MCP, 81 proximal, 82 distal
            J['thumb2'+s]=cen([k]); 
        else:
            v=base-a; v/=np.linalg.norm(v); J[n+'1'+s]=a+v*1.62*np.linalg.norm(a-d)
    w=J['wrist'+s]; m=J['thumb2'+s]; v=w-m; J['thumb1'+s]=m+v*min(.75,.046*K/np.linalg.norm(v))
    J['shoulder'+s]=np.array([sx*.172,.012,1.365+.0])*K*np.array([.965,1,1]); J['clav'+s]=np.array([sx*.022,-.045,1.40])*K
    J['hip'+s]=np.array([sx*.088,-.008,.872])*K
    toes=P[list(U([ft[s]]))]; J['ball'+s]=J['ankle'+s]*[1,1,0]+np.array([sx*.022,-.105,.018])*K; J['toe'+s]=J['ball'+s]+np.array([sx*.012,-.055,-.004])*K
J.update(hips=np.array([0,.0,.92])*K,spine=np.array([0,.005,1.01])*K,chest=np.array([0,.012,1.13])*K,upper=np.array([0,.018,1.26])*K,neck=np.array([0,.012,1.415])*K,head=np.array([0,-.012,1.50])*K,top=np.array([0,-.012,1.69])*K)
BONES=[('hips','hips','spine',None),('spine','spine','chest','hips'),('chest','chest','upper','spine'),('upperchest','upper','neck','chest'),('neck','neck','head','upperchest'),('head','head','top','neck')]
for s in 'LR':
    BONES+=[('clavicle.'+s,'clav'+s,'shoulder'+s,'upperchest'),('upperarm.'+s,'shoulder'+s,'elbow'+s,'clavicle.'+s),('forearm.'+s,'elbow'+s,'wrist'+s,'upperarm.'+s),('hand.'+s,'wrist'+s,'middle1'+s,'forearm.'+s),('thigh.'+s,'hip'+s,'knee'+s,'hips'),('shin.'+s,'knee'+s,'ankle'+s,'thigh.'+s),('foot.'+s,'ankle'+s,'ball'+s,'shin.'+s),('toe.'+s,'ball'+s,'toe'+s,'foot.'+s)]
    for n in FING:
        for i in (1,2,3): BONES.append((f'{n}{i}.{s}',f'{n}{i}{s}',f'{n}{i+1}{s}',f'{n}{i-1}.{s}' if i>1 else 'hand.'+s))
arm=bpy.data.armatures.new('Rig'); rig=bpy.data.objects.new('Rig',arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for n,a,c,p in BONES:
    e=arm.edit_bones.new(n); e.head=J[a]; e.tail=J[c]; e.parent=arm.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
W=np.zeros((len(P),len(b.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
print('INFO unweighted',int((W.sum(1)<.01).sum()),'of',len(P))
G={g.name:g.index for g in b.vertex_groups}
# forearm twist: weight slides from forearm to twist bone towards the wrist
bpy.ops.object.mode_set(mode='EDIT')
for s in 'LR':
    e=arm.edit_bones.new('twist.'+s); m=(Vector(J['elbow'+s])+Vector(J['wrist'+s]))/2; e.head=m; e.tail=J['wrist'+s]; e.parent=arm.edit_bones['forearm.'+s]
bpy.ops.object.mode_set(mode='OBJECT')
for s in 'LR':
    g=b.vertex_groups.new(name='twist.'+s); i=G['forearm.'+s]; d=J['wrist'+s]-J['elbow'+s]; t=np.clip(((P-J['elbow'+s])@d)/(d@d),0,1); t=ss(t,.1,.95)
    for v in np.nonzero(W[:,i]>0)[0]: g.add([int(v)],W[v,i]*t[v],'REPLACE'); b.vertex_groups[i].add([int(v)],W[v,i]*(1-t[v]),'REPLACE')
for m in b.modifiers:
    if m.type=='MULTIRES': m.levels=2
    if m.type=='ARMATURE': m.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); hi=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
fsa=hi.attributes.get('.sculpt_face_set'); print('INFO hi',len(hi.vertices),'faceset',bool(fsa),'groups on v0',len(hi.vertices[0].groups))
B=bpy.data.objects.new('Body',hi); sc.collection.objects.link(B)
for g in b.vertex_groups:
    if g.name not in B.vertex_groups: B.vertex_groups.new(name=g.name)
if not fsa:
    a=hi.attributes.new('fset','INT','FACE'); n=len(hi.polygons)//sum(len(p.vertices) for p in me.polygons)
    a.data.foreach_set('value',np.repeat(fs,[len(p.vertices)*n for p in me.polygons]))
else:
    a=hi.attributes.new('fset','INT','FACE'); q=np.empty(len(hi.polygons),int); fsa.data.foreach_get('value',q); a.data.foreach_set('value',q)
hi.materials.clear(); hi.polygons.foreach_set('use_smooth',[True]*len(hi.polygons)); B.parent=rig; mod=B.modifiers.new('Armature','ARMATURE'); mod.object=rig; mod.use_deform_preserve_volume=False
json.dump({'J':{k:list(map(float,v)) for k,v in J.items()},'eyes':eyes,'K':K},open(out+'/joints.json','w'),indent=1)
for s_ in list(bpy.data.scenes):
    if s_!=sc: bpy.data.scenes.remove(s_)
sc.collection.objects.unlink(b); bpy.data.objects.remove(b)
for o in list(bpy.data.objects):
    if o not in (B,rig): bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out+'/s1.blend',compress=True)
# look check: rest + fist
c=studio(); shoot(c,(1.3,-4.6,1.3),(0,0,.88),out+'/p1_full.png',62)
wL=Vector(J['wristL']); shoot(c,wL+Vector((.42,-.32,.05)),wL+Vector((.02,-.05,-.08)),out+'/p1_hand.png',50)
for n in FING[1:]:
    pn=np.cross(J['index1L']-J['wristL'],J['pinky1L']-J['wristL']); pn/=np.linalg.norm(pn)
    d=J[n+'2L']-J[n+'1L']; ax=np.cross(d,pn); ax/=np.linalg.norm(ax); R=Matrix.Identity(4)
    for i,deg in ((1,70),(2,85),(3,55)):
        h=Vector(J[f'{n}{i}L']); R=R@(Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,Vector(ax))@Matrix.Translation(-h)); pb=rig.pose.bones[f'{n}{i}.L']; pb.matrix=R@pb.bone.matrix_local; bpy.context.view_layer.update()
shoot(c,wL+Vector((.42,-.32,.05)),wL+Vector((.02,-.05,-.08)),out+'/p1_fist.png',50)

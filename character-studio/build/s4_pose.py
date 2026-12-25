# Stage 4: solve the grips, pose the arms, save each pose as a clip, export the GLB, measure contact on the final mesh
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from grip import *
import bmesh
out=sys.argv[-1]; D0=json.load(open(out+'/joints.json')); J={k:np.array(v) for k,v in D0['J'].items()}; K=D0['K']
B=bpy.data.objects['Body']; rig=bpy.data.objects['Rig']; me=B.data; co=vco(me); G={g.name:g.index for g in B.vertex_groups}; W=np.zeros((len(co),len(G)))
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
fs=np.empty(len(me.polygons),int); me.attributes['fset'].data.foreach_get('value',fs); NS=dict(pinkyL=67,ringL=71,middleL=75,indexL=79,thumbL=83,thumbR=87,indexR=91,middleR=95,ringR=99,pinkyR=103); nail={}
for k,f in NS.items(): i=np.nonzero(fs==f)[0]; nail[k]=unit(np.mean([me.polygons[q].normal[:] for q in i],0))
Hd={s:Hand(s,J,co,W,G,nail) for s in 'LR'}
fr=lambda *c:np.array(c,float).T
def F4(o,x,y,z): m=np.eye(4); m[:3,:3]=fr(x,y,z); m[:3,3]=o; return m
GR={}  # name -> {side: finger rotations}, prop frame in hand rest space
def relaxed(s,k=1.):
    h=Hd[s]; h.R={}
    for n,q in zip(FING[1:],(.75,.95,1.1,1.25)):
        for i,a in ((1,16),(2,20),(3,10)): h.flex(n,i,a*q*k)
    h.flex('thumb',2,8); h.flex('thumb',3,12); return dict(h.R)
REL={s:relaxed(s) for s in 'LR'}
def solve(name,s,make,prims,want=None,only=None,seed=1,**k):
    h=Hd[s]; h.R={}; ob=h.seat(lambda d:Obj(make(h,d),prims)); ang=h.close(ob,only=only,**k); allr=np.arange(len(h.co)); R0=dict(h.R); best=None
    for sd in range(seed,seed+5):   # several thumb positions; keep the one that sinks in least and costs least
        h.R=dict(R0); c,x=h.thumb(ob,seed=sd,want=want); d=ob.d(h.skin(allr)); sc=c+max(0,-1000*float(d.min())-.6)*3
        if best is None or sc<best[0]: best=(sc,c,dict(h.R),d)
        if d.min()>-.0006: break
    _,c,h.R,d=best
    fing={n:round(1000*float(ob.d(h.skin(h.ids(n,1))).min()),1) for n in FING}; print('INFO grip',name,s,'gap mm per finger',fing,'deepest',round(1000*float(d.min()),2),'cost',round(c,2),{f'{n}{i}':round(float(v)) for (n,i),v in ang.items()})
    GR[name,s]=(dict(h.R),ob.F.copy())
# CUP: upright in the fist, axis across the palm
CUP=[('cyl',.0305,.0405,-.055,.055)]
solve('cup','R',lambda h,d:F4(h.mc+h.f*.012-h.a*.006+h.p*d,np.cross(h.f,h.a),h.f,h.a) if np.linalg.det(fr(np.cross(h.f,h.a),h.f,h.a))>0 else F4(h.mc+h.f*.012-h.a*.006+h.p*d,-np.cross(h.f,h.a),h.f,h.a),CUP)
# DRILL: oval handle in the fist; local +y = where the barrel points (finger direction), +z = up (thumb side)
def dr(h,d):
    z=unit(h.a+h.f*.10); y=unit(h.f-z*(h.f@z)); x=np.cross(y,z); return F4(h.mc+h.f*.004+h.a*.010+h.p*d,x,y,z)
DRL=[('ell',.0165,.0205,-.074,.054),('box',(0,.028,.079),(.027,.082,.027),.012),('box',(0,.012,-.092),(.030,.050,.022),.007)]
solve('drill','R',dr,DRL,seed=2)
# PAPER: flat between finger pads and thumb, edge reaching the middle finger joints
PH=.0006
PHI=math.radians(50)   # fingers point in and up across the sheet, so the wrists stay straight
def pap(h,d):
    z=unit(h.p+h.f*-.10); f=unit(h.f-z*(h.f@z)); a=unit(h.a-z*(h.a@z)-f*(h.a@f)); x=f*math.cos(PHI)-a*math.sin(PHI); up=a*math.cos(PHI)+f*math.sin(PHI); y=np.cross(z,x); e=np.mean([h.J[n+'2'+h.s] for n in ('index','middle')],0); e=e-h.p*((e-h.mc)@h.p)+h.p*d
    return F4(e+x*(.105-.006)+up*.080,x,y,z)
PAP=[('box',(0,0,0),(.105,.1485,PH),.0002)]
def solvepaper(s):
    h=Hd[s]; h.R={}; ob=Obj(pap(h,.021),PAP); ang=h.close(ob,lim=(60,50,30),start=(-8,2,2)); c,x=h.thumb(ob,seed=4); d=ob.d(h.skin(np.arange(len(h.co)))); print('INFO grip paper',s,{n:round(1000*float(ob.d(h.skin(h.ids(n,1))).min()),1) for n in FING},'deepest',round(1000*float(d.min()),2),'cost',round(c,2),{f'{n}{i}':round(float(v)) for (n,i),v in ang.items()}); GR['paper',s]=(dict(h.R),ob.F.copy())
solvepaper('L'); solvepaper('R')
# PHONE: flat in the hand, screen away from the palm, top edge towards the thumb side
PHN=[('box',(0,0,0),(.0365,.0745,.0042),.004)]
def phn(h,d): u=unit(h.f*1.0+h.a*.95); return F4(h.mc+h.f*.030+h.a*.012+h.p*d,np.cross(u,h.p),u,h.p)
solve('phone','R',phn,PHN,seed=5)
# STEERING WHEEL: rim across the palm, fingers wrap round the far side
WR,Wr=.185,.0150; WHL=[('tor',WR,Wr)]
for s_ in 'LR':
    def wh(h,d): x=-h.p; z=h.f; return F4(h.mc-h.f*.004+h.p*(d+WR),x,np.cross(z,x),z)
    h=Hd[s_]; solve('wheel',s_,wh,WHL,seed=3)
# BOX: palms flat on two sides
BX=(.19,.15,.13); BOX=[('box',(0,0,0),BX,.004)]
for s_ in 'LR':
    q_=1 if s_=='L' else -1
    def bx(h,d): x=-h.p*q_; y=-h.f; return F4(h.mc+h.p*(d+BX[0])-h.a*.0+h.f*.0,x,y,np.cross(x,y))
    solve('box',s_,bx,BOX,seed=6)
OPEN={}; LOOSE={}
for s_ in 'LR': LOOSE[s_]=relaxed(s_,2.3); OPEN[s_]=relaxed(s_,.35)
import pickle; pickle.dump(dict(PHN=PHN,WHL=WHL,BOX=BOX,OPEN=OPEN,LOOSE=LOOSE,WR=WR,Wr=Wr,BX=BX,GR=GR,REL=REL,CUP=CUP,DRL=DRL,PAP=PAP,H={s:{k:getattr(Hd[s],k) for k in ('f','a','p','mc','W0')} for s in 'LR'}),open(out+'/grips.pkl','wb'))
# ---- body poses -------------------------------------------------
par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]
def frame(d,h): d=unit(d); h=unit(h-d*(h@d)); return fr(d,h,np.cross(d,h))
def toM(R3,h_from,h_to): m=np.eye(4); m[:3,:3]=R3; m[:3,3]=np.asarray(h_to)-R3@np.asarray(h_from); return m
class Pose:
    def __init__(s): s.L={}; s.A={}   # L: local rotation about joint, A: absolute world transform
    def rot(s,b,j,ax,deg): s.L[b]=s.L.get(b,np.eye(4))@about(J[j],ax,deg)
    def fk(s):
        M={}
        for b in order:
            p=M[par[b]] if par[b] else np.eye(4); M[b]=s.A[b] if b in s.A else p@s.L.get(b,np.eye(4))
        return M
    def arm(s,side,Rh,wrist,pole):
        M=s.fk(); S0=J['shoulder'+side]; E0=J['elbow'+side]; W0=J['wrist'+side]; S=ap(M['clavicle.'+side],S0[None])[0]; a=np.linalg.norm(E0-S0); b=np.linalg.norm(W0-E0); w=np.array(wrist,float); v=w-S; L=min(np.linalg.norm(v),(a+b)*.995); v=unit(v); w=S+v*L
        c=(a*a+L*L-b*b)/(2*a*L); pl=np.array(pole,float); pl=unit(pl-v*(pl@v)); E=S+v*a*c+pl*a*math.sqrt(max(0,1-c*c)); q=1 if side=='L' else -1
        # rest hinge: the elbow folds the forearm forward (-y)
        h0=np.cross(E0-S0,np.array([0,-1,0.])); h1=np.cross(E-S,w-E); 
        Ru=frame(E-S,h1)@frame(E0-S0,h0).T; Rf=frame(w-E,h1)@frame(W0-E0,np.cross(W0-E0,np.array([0,-1,0.]))).T
        fd=unit(w-E); rel=Rh@Rf.T; hx=unit(np.cross(fd,[.3,.2,.9])); t=rel@hx; t-=fd*(t@fd); ph=math.degrees(math.atan2(np.cross(hx,t)@fd,hx@t)); 
        s.A['upperarm.'+side]=toM(Ru,S0,S); s.A['forearm.'+side]=toM(np.array(Rv(fd,ph*.42))[:3,:3]@Rf,E0,E); s.A['twist.'+side]=toM(np.array(Rv(fd,ph*.92))[:3,:3]@Rf,E0,E); s.A['hand.'+side]=toM(Rh,W0,w); s.info=getattr(s,'info',{}); s.info[side]=round(ph)
    def hand(s,side,R): s.L.update(R)
    def stand(s):
        for q,sd in ((1,'L'),(-1,'R')):
            s.rot('thigh.'+sd,'hip'+sd,[0,1,0],5.2*q); s.rot('foot.'+sd,'ankle'+sd,[0,1,0],-5.2*q); s.rot('foot.'+sd,'ankle'+sd,[0,0,1],-9*q)
    def down(s,side):
        q=1 if side=='L' else -1; s.rot('clavicle.'+side,'clav'+side,[0,1,0],3*q); s.rot('upperarm.'+side,'shoulder'+side,[0,1,0],15*q); s.rot('upperarm.'+side,'shoulder'+side,[1,0,0],-3); s.rot('forearm.'+side,'elbow'+side,[1,0,0],-13); s.rot('forearm.'+side,'elbow'+side,[0,1,0],4*q); s.rot('hand.'+side,'wrist'+side,[0,1,0],2*q); s.hand(side,REL[side])
def handR(side,fdir,pdir):   # world rotation taking the rest hand to: fingers along fdir, palm facing pdir
    h=Hd[side]; f1=unit(fdir); p1=unit(np.array(pdir,float)-f1*(np.array(pdir,float)@f1)); return fr(f1,p1,np.cross(f1,p1))@fr(h.f,h.p,np.cross(h.f,h.p)).T
P={}
p=Pose(); p.stand(); p.down('L'); p.down('R'); P['Relaxed']=p
def holdR(name,fdir,pdir,centre,pole):   # put the prop's centre at a world point
    p=Pose(); p.stand(); p.down('L'); Rh=handR('R',fdir,pdir); F=GR[name,'R'][1]; w=np.array(centre)-Rh@(F[:3,3]-J['wristR']); p.hand('R',GR[name,'R'][0]); p.arm('R',Rh,w,(-.45,.55,-1)); return p
P['Cup']=holdR('cup',(.38,-.92,.0),(.92,.38,0),(-.13,-.335,1.205),0)
P['Drill']=holdR('drill',(.06,-1,-.02),(1,.06,0),(-.19,-.40,1.17),0)
# paper: sheet centre in front of the chest, tilted to the eyes, both hands solved from the same sheet
p=Pose(); p.stand(); n=unit([0,.64,.77]); up=unit(np.array([0,0,1.])-n*n[2]); C=np.array([0,-.40,1.27])
for s,q in (('L',1),('R',-1)):
    R_,F=GR['paper',s]; x=np.array([-q,0,0.]); y=np.cross(n,x); Fw=F4(C-up*.028*0,x,y,n); Rh=Fw[:3,:3]@F[:3,:3].T; tilt=np.array(Rv(n,0))[:3,:3]; w=C+Rh@(J['wrist'+s]-F[:3,3]); p.hand(s,R_); p.arm(s,Rh,w,(q*.70,.35,-1))
p.rot('neck','neck',[1,0,0],6); p.rot('head','head',[1,0,0],10); P['Paper']=p; paperF=F4(C,np.array([1,0,0.]),np.cross(n,[1,0,0]),n)
for k,p_ in P.items(): print('INFO x wrist roll',k,getattr(p_,'info',{}))
# ---- props ------------------------------------------------------
def mt(n,c,ro,metal=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; l=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4; b.inputs['Base Color'].default_value=(*map(l,c),1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=metal; return m
def lathe(bm,prof,n=64,mi=0):
    rings=[[bm.verts.new((r_*math.cos(2*math.pi*i/n),r_*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r_,z in prof]
    for a,b in zip(rings,rings[1:]):
        for i in range(n): f=bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])); f.material_index=mi; f.smooth=True
    return rings
def box(bm,c,h,rd,mi,rx=1,ry=1):
    b2=bmesh.new(); bmesh.ops.create_cube(b2,size=2,matrix=Matrix.Translation(c)@Matrix.Diagonal((*h,1))); bmesh.ops.bevel(b2,geom=b2.edges[:]+b2.verts[:],offset=rd,segments=4,affect='EDGES',profile=.5); t=bpy.data.meshes.new('t'); b2.to_mesh(t); b2.free(); n0=len(bm.faces); bm.from_mesh(t); bm.faces.ensure_lookup_table(); 
    for f in bm.faces[n0:]: f.material_index=mi; f.smooth=True
def finish(name,bm,mats): m=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(m); bm.free(); [m.materials.append(x) for x in mats]; o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
bm=bmesh.new(); r_=lambda z:.0305+.010*(z+.055)/.110
lathe(bm,[(.0001,-.052),(.028,-.052),(.0295,-.055),(r_(-.055),-.055),(r_(.0),.0),(r_(.055)-.0002,.0545),(r_(.055)-.0009,.0553),(r_(.055)-.0018,.0545),(r_(.0)-.0018,0),(r_(-.05)-.0018,-.05),(.0001,-.05)]); lathe(bm,[(.0001,.040),(r_(.040)-.0017,.040)],mi=1); cup=finish('Prop_Cup',bm,[mt('CupPaper',(.80,.33,.22),.6),mt('Coffee',(.17,.09,.05),.15)])
bm=bmesh.new(); th=.0002; g_=[[bm.verts.new((-.101+.202*i/2,-.1485+.297*j/2,0)) for j in range(3)] for i in range(3)]
for i in range(2):
    for j in range(2): bm.faces.new((g_[i][j],g_[i+1][j],g_[i+1][j+1],g_[i][j+1])).smooth=True
def line(x0,x1,y): f=bm.faces.new([bm.verts.new((x,y_,.00035)) for x,y_ in ((x0,y-.0011),(x1,y-.0011),(x1,y+.0011),(x0,y+.0011))]); f.material_index=1
f=bm.faces.new([bm.verts.new((x,y_,.00035)) for x,y_ in ((-.075,.108),(.02,.108),(.02,.116),(-.075,.116))]); f.material_index=1
rn=np.random.default_rng(2)
for i in range(20): line(-.075,.075 if i%5!=4 else -.01+.05*rn.random(),.090-.0098*i)
paper=finish('Prop_Paper',bm,[mt('PaperWhite',(.95,.94,.91),.8),mt('Ink',(.28,.29,.33),.8)]); paper.data.materials[0].use_backface_culling=False
bm=bmesh.new()
# drill: oval handle, body, chuck, battery, trigger in front of the index finger
n=48; rg=[]
for z,kx,ky in ((-.074,1,1),(-.03,1,1),(.02,1,1),(.056,1,1)): rg.append([bm.verts.new((.0165*kx*math.cos(2*math.pi*i/n),.0205*ky*math.sin(2*math.pi*i/n),z)) for i in range(n)])
for a,b in zip(rg,rg[1:]):
    for i in range(n): f=bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])); f.material_index=1; f.smooth=True
box(bm,(0,.028,.079),(.027,.082,.027),.011,0); box(bm,(0,.012,-.096),(.030,.050,.018),.007,1); box(bm,(0,.012,-.0745),(.027,.046,.0045),.002,0); box(bm,(0,-.048,.079),(.0275,.004,.020),.002,1)
b3=bmesh.new(); lathe(b3,[(.0001,.106),(.021,.106),(.022,.110),(.022,.118),(.019,.122),(.018,.142),(.011,.150),(.0001,.150)],mi=1); lathe(b3,[(.0032,.149),(.0032,.205),(.0001,.212)],n=16,mi=2); bmesh.ops.rotate(b3,verts=b3.verts[:],matrix=Matrix.Rotation(-math.pi/2,3,'X')); bmesh.ops.translate(b3,verts=b3.verts[:],vec=(0,0,.079)); t=bpy.data.meshes.new('t'); b3.to_mesh(t); b3.free(); bm.from_mesh(t)
drill=finish('Prop_Drill',bm,[mt('DrillBody',(.12,.42,.45),.45),mt('DrillGrip',(.10,.10,.11),.75),mt('Steel',(.72,.73,.75),.3,1)])
# ---- bake clips -------------------------------------------------
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
def apply(p):
    M=p.fk()
    for b in order:
        P0=M[par[b]] if par[b] else np.eye(4); rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@rest[b])@M[b]@rest[b])
    bpy.context.view_layer.update(); return M
PR=dict(Cup=(cup,'cup'),Drill=(drill,'drill')); FK={}
for nme,p in P.items():
    FK[nme]=apply(p); act=bpy.data.actions.new(nme); rig.animation_data_create(); rig.animation_data.action=act
    for pb in rig.pose.bones:
        for f_ in (1,2): pb.keyframe_insert('rotation_quaternion',frame=f_); pb.keyframe_insert('location',frame=f_)
    tr=rig.animation_data.nla_tracks.new(); tr.name=nme; tr.strips.new(nme,1,act); tr.mute=True; rig.animation_data.action=None
# props hang on the hand bones
def hang(o,bone,X):
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; b=rig.data.bones[bone]; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()@Matrix(X)
hang(cup,'hand.R',GR['cup','R'][1]); hang(drill,'hand.R',GR['drill','R'][1]); hang(paper,'hand.L',np.linalg.inv(FK['Paper']['hand.L'])@paperF)
# ---- measured check on the real, posed mesh (independent of the solver's own numbers) ----
def cuffcheck(dg):   # body points well inside the cuff that a ray from the forearm axis meets after the cloth
    from mathutils.bvhtree import BVHTree
    so=bpy.data.objects['Shirt']; sm=so.evaluated_get(dg).to_mesh(); bv=BVHTree.FromPolygons([v.co[:] for v in sm.vertices],[p.vertices[:] for p in sm.polygons]); e=vco(B.evaluated_get(dg).to_mesh()); res={}
    for s in 'LR':
        E_=np.array(J['elbow'+s]); d=np.array(J['wrist'+s])-E_; q=1 if s=='L' else -1; t=((co-E_)@d)/(d@d); r_=co-E_-np.outer(t,d); a_=d/np.linalg.norm(d); u=np.cross(a_,[0,1,0]); u/=np.linalg.norm(u); w_=np.cross(a_,u); k_=np.round((np.arctan2(r_@w_,r_@u)%(2*np.pi))/(2*np.pi)*48).astype(int)%48; idx=np.nonzero((co[:,0]*q>.2)&(t<CUFF[s][k_]-.015)&(t>.5))[0]
        pb=rig.pose.bones['twist.'+s]; A_=np.array(pb.head); Z_=np.array(pb.tail); ax=(Z_-A_)/np.linalg.norm(Z_-A_); bad=0
        for i in idx:
            p=e[i]; c0=A_+ax*((p-A_)@ax); r=p-c0; n_=np.linalg.norm(r); h=bv.ray_cast(Vector(c0),Vector(r/n_),n_); bad+=h[0] is not None
        res[s]=f'{bad}/{len(idx)}'
    return res
CUFF={k:np.array(v) for k,v in json.load(open(out+'/cuff.json')).items()}
WP={'Cup':(CUP,lambda M:M['hand.R']@GR['cup','R'][1]),'Drill':(DRL,lambda M:M['hand.R']@GR['drill','R'][1]),'Paper':(PAP,lambda M:paperF)}
for nme,(pr,fw) in WP.items():
    M=apply(P[nme]); dg=bpy.context.evaluated_depsgraph_get(); e=vco(B.evaluated_get(dg).to_mesh()); ob=Obj(fw(M),pr); d=ob.d(e); touch={}
    for s in ('LR' if nme=='Paper' else 'R'):
        for n_ in FING: i=np.nonzero(W[:,[G[f'{n_}{k}.{s}'] for k in (1,2,3)]].sum(1)>.5)[0]; touch[n_+s]=round(1000*float(d[i].min()),1)
    print('INFO hold',nme,'deepest skin inside object mm',round(-1000*float(d.min()),2),'| finger gap mm',touch)
    if nme=='Paper':
        from mathutils.kdtree import KDTree
        ix={s:np.nonzero(W[:,[k for g_,k in G.items() if g_.endswith('.'+s) and (g_.startswith('hand') or g_[:-3] in FING)]].sum(1)>.5)[0] for s in 'LR'}; kd=KDTree(len(ix['L'])); [kd.insert(Vector(e[i]),int(i)) for i in ix['L']]; kd.balance(); print('INFO hold Paper distance between the two hands mm',round(1000*min(kd.find(Vector(e[i]))[2] for i in ix['R'][::3])),'(crossed)' if e[ix['L'],0].min()<e[ix['R'],0].max() else '(apart)')
    print('INFO hold',nme,'skin outside sleeve verts',cuffcheck(dg))
    print('INFO hold',nme,'clothes to object mm',{q:round(1000*float(ob.d(vco(bpy.data.objects[q].evaluated_get(dg).to_mesh())).min())) for q in ('Shirt','Trousers','Belt') if q in bpy.data.objects})
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=out+'/s4.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
    if o.type in('MESH','ARMATURE'): o.select_set(True)
if os.environ.get('OLDGLB'): bpy.ops.export_scene.gltf(filepath=out+'/../models/man.glb',export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='WEBP',export_vertex_color='MATERIAL',export_skins=True,export_force_sampling=False,export_optimize_animation_size=False)
c=studio((600,720),12); shown={'Relaxed':None,'Cup':cup,'Drill':drill,'Paper':paper}
for nme in (P if os.environ.get('SHOTS') else []):
    apply(P[nme]); 
    for o in (cup,drill,paper): o.hide_render=o is not shown[nme]
    shoot(c,(-1.5,-4.4,1.45) if nme!='Relaxed' else (1.4,-4.6,1.3),(0,0,.90),f'{out}/p4_{nme}_a.png',92)
    if nme!='Relaxed':
        t_=(FK[nme]['hand.R']@np.r_[Hd['R'].mc,1])[:3]; shoot(c,Vector(t_)+Vector((.10,-.62,.16)),Vector(t_)+Vector((.02,0,0)),f'{out}/p4_{nme}_b.png',62); shoot(c,Vector(t_)+Vector((-.55,-.22,.10)),Vector(t_)+Vector((.02,0,0)),f'{out}/p4_{nme}_c.png',62)

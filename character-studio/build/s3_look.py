# Stage 3: skin colour, eyes, brows, lashes, clothing colours
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import noise
out=sys.argv[-1]; D=json.load(open(out+'/joints.json')); J={k:np.array(v) for k,v in D['J'].items()}; K=D['K']; EY={k:np.array(v) for k,v in D['eyes'].items()}
B=bpy.data.objects['Body']; rig=bpy.data.objects['Rig']; me=B.data; co=vco(me); fs=np.empty(len(me.polygons),int); me.attributes['fset'].data.foreach_get('value',fs); nr=np.empty(len(co)*3); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
for q_,k_ in ((1,'L'),(-1,'R')):
    e_=EY[k_]; dx=(co[:,0]-e_[0])/.017; up_=np.clip((co[:,2]-e_[2]+.001)/.004,0,1)*np.exp(-np.clip(co[:,2]-e_[2]-.006,0,1)**2/.0045**2); co[:,2]-=.0021*up_*np.exp(-dx**2)*(co[:,1]<-.095)
setco(me,co); me.vertices.foreach_get('normal',nr_:=np.empty(len(co)*3)); nr=nr_.reshape(-1,3)
rng=np.random.default_rng(7); lin=lambda c:np.where(np.array(c)<=.04045,np.array(c)/12.92,((np.array(c)+.055)/1.055)**2.4)
ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
def vs(ids): 
    o=np.zeros(len(co),bool); 
    for i in np.nonzero(np.isin(fs,ids))[0]: o[list(me.polygons[i].vertices)]=True
    return o
SKIN=lin([.835,.655,.545]); col=np.tile(SKIN,(len(co),1)); x,y,z=co.T; ez=EY['L'][2]; mix=lambda c,w:col.__iadd__((np.asarray(c)-col)*np.clip(w,0,1)[:,None])
n1=np.array([noise.noise(Vector(p)*38) for p in co]); n2=np.array([noise.noise(Vector(p)*170) for p in co]); col*=(1+.05*n1+.035*n2)[:,None]
g=lambda c,s:np.exp(-(((co-np.array(c))/np.array(s))**2).sum(1)); red=lin([.80,.50,.42]); head=z>1.44
nose=(0,-.17,ez-.045); mix(red,.42*g(nose,(.016,.03,.018)))
for q in (-1,1): mix(red,.34*g((q*.043,-.125,ez-.045),(.024,.04,.022))); mix(lin([.62,.44,.39]),.30*g((q*.032,-.13,ez-.014),(.017,.03,.007)))
mix(red,.40*vs([4,5]))
face=head&(y<.03); stub=ss(z,1.500,1.525)*(1-ss(z,ez-.062,ez-.045))*face*(np.abs(x)<.085); cheek=np.clip(1-ss(z,1.585,1.60)*(np.abs(x)>.034)*ss(np.abs(x),.034,.05),0,1); mix(lin([.52,.42,.37]),.27*stub*cheek*(.8+.4*n2))
# lips: between measured borders, narrowing to the corners
MZ=1.567; hw=.0275; t=np.clip(np.abs(x)/hw,0,1); upb=MZ+.0150*(1-t**2.2)*(1-.10*np.exp(-(x/.004)**2)); lob=MZ-.0145*(1-t**2.4); lip=(ss(z,lob-.0015,lob+.0015)*(1-ss(z,upb-.0015,upb+.0015))*(np.abs(x)<hw)*(y<-.10)*head); mix(lin([.72,.475,.415]),.62*lip); inner=vs([7,8]); mix(lin([.45,.22,.20]),.8*(inner&(np.abs(z-MZ)<.012)))
for s in 'LR':
    for n in FING:
        for k,w in ((2,.30),(3,.24)): mix(red,w*np.exp(-(((co-J[f'{n}{k}{s}'])**2).sum(1))/.0085**2))
        tip=J[n+'4'+s]; mix(red,.30*np.exp(-(((co-tip)**2).sum(1))/.010**2))
nail=vs([67,71,75,79,83,87,91,95,99,103]); mix(lin([.90,.70,.64]),.75*nail)
hair=bpy.data.objects['Hair']; kd=KDTree(len(hair.data.vertices)); [kd.insert(v.co,i) for i,v in enumerate(hair.data.vertices)]; kd.balance()
near=np.array([kd.find(Vector(p))[2] if p[2]>ez+.01 else 1 for p in co]); under=(1-ss(near,.004,.010))*(z>ez+.02)*ss(y,-.045,-.012); HAIR=lin([.235,.165,.125]); mix(HAIR,.80*under)
a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(col,0,1),np.ones(len(col))].ravel()); me.color_attributes.active_color=a
def mat(name,rgb=None,rough=.6,img=None,vc=False,alpha=False,spec=.5,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec
    if rgb is not None: p.inputs['Base Color'].default_value=(*rgb,1)
    if vc: n=nt.nodes.new('ShaderNodeVertexColor'); n.layer_name='Col'; nt.links.new(n.outputs[0],p.inputs['Base Color'])
    if img: n=nt.nodes.new('ShaderNodeTexImage'); n.image=img; nt.links.new(n.outputs[0],p.inputs['Base Color']); 
    if img and alpha: nt.links.new(n.outputs[1],p.inputs['Alpha'])
    return m
me.materials.clear(); me.materials.append(mat('Skin',rough=.52,vc=True,spec=.4)); me.polygons.foreach_set('material_index',[0]*len(me.polygons))
def add(name,mesh,mt,group=None):
    o=bpy.data.objects.new(name,mesh); bpy.context.scene.collection.objects.link(o); mesh.materials.append(mt); mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons)); o.vertex_groups.new(name=group or 'head').add(list(range(len(mesh.vertices))),1,'REPLACE'); o.parent=rig; m=o.modifiers.new('Armature','ARMATURE'); m.object=rig; return o
# eyes: front-projected iris, painted in code
N=1024; u=np.linspace(-1,1,N); X,Y=np.meshgrid(u,u); rr=np.hypot(X,Y); th=np.arctan2(Y,X); iri=.545; pup=.205
scl=lin([.90,.875,.85])*np.ones((N,N,3)); vein=np.clip(rr-.55,0,1)[...,None]; scl=scl*(1-vein*.55)+lin([.80,.52,.46])*vein*.55
st=sum(np.sin(th*k+p)*a_ for k,p,a_ in ((23,1.,.5),(41,2.2,.45),(67,.4,.35),(97,3.,.3))); f=np.clip((rr-pup)/(iri-pup),0,1); ic=lin([.36,.235,.14])[None,None]*(1+.22*st*(1-abs(2*f-1)))[...,None]*(1.25-.35*f)[...,None]+lin([.50,.34,.17])*np.exp(-((f-.18)/.16)**2)[...,None]*.45
s_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); ic*= (1-.72*s_(f,.72,1.0))[...,None]; im=scl+(ic-scl)*(1-s_(rr,iri-.02,iri+.03))[...,None]; im*=s_(rr,pup-.015,pup+.02)[...,None]*.985+.015
def image(n,a):
    h_,w_=a.shape[:2]; i=bpy.data.images.new(n,w_,h_,alpha=a.shape[2]==4); q=np.ones((h_,w_,4)); q[...,:3]=np.where(a[...,:3]<=.0031308,a[...,:3]*12.92,1.055*np.clip(a[...,:3],1e-9,1)**(1/2.4)-.055); 
    if a.shape[2]==4: q[...,3]=a[...,3]
    i.pixels.foreach_set(q.astype(np.float32).ravel()); i.pack(); return i
eyeM=mat('Eye',rough=.12,img=image('eye',np.clip(im,0,1)),spec=.6); import bmesh
for s in 'LR':
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1); uv=bm.loops.layers.uv.new('UVMap')
    for f_ in bm.faces:
        for l in f_.loops: l[uv].uv=(l.vert.co.x*.5+.5,l.vert.co.z*.5+.5)
    for v in bm.verts:   # slight cornea bulge
        r_=math.hypot(v.co.x,v.co.z)
        if v.co.y<0 and r_<.5: v.co.y-=.055*(1-(r_/.5)**2)
    m_=bpy.data.meshes.new('Eye'+s); bmesh.ops.scale(bm,verts=bm.verts[:],vec=[.0121*K]*3); bmesh.ops.translate(bm,verts=bm.verts[:],vec=Vector(EY[s])); bm.to_mesh(m_); bm.free(); add('Eye_'+s,m_,eyeM)
# strands
bvh=BVHTree.FromPolygons([Vector(p) for p in co],[p.vertices[:] for p in me.polygons])
def strands(name,L,wid,mt):
    V=[];F=[]
    for pts,w in L:
        b=len(V); n=len(pts)
        for i,p in enumerate(pts):
            d=pts[min(i+1,n-1)]-pts[max(i-1,0)]; sd=np.cross(d,[0,-1,.15]); sd/=np.linalg.norm(sd)+1e-9; hw_=w*wid*(1-(i/(n-1))**1.6)*.5+wid*.06; V+= [p-sd*hw_,p+sd*hw_]
        F+=[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for i in range(n-1)]
    m_=bpy.data.meshes.new(name); m_.from_pydata(V,[],F); m_.update(); return add(name,m_,mt)
br=[]
for q in (-1,1):
    for _ in range(520):
        t=rng.random(); bx=.0125+.0435*t; bz=ez+.0163+.0060*math.sin(min(t/.68,1)*math.pi/2)-.0085*max(0,(t-.68)/.32)**1.4; th_=(.0036*(1-.72*t**1.6))*min(1,.55+t*3); pz=bz+(rng.random()-.5)*2*th_
        h_=bvh.ray_cast(Vector((q*bx,-.3,pz)),Vector((0,1,0)))
        if h_[0] is None: continue
        p,n=np.array(h_[0]),np.array(h_[1]); an=math.radians(62-58*min(1,t*1.9)+rng.normal(0,9)+(-14 if pz>bz else 8)); d=np.array([q*math.cos(an),0,math.sin(an)]); d-=n*(d@n); d/=np.linalg.norm(d); ln=(.0058+.0028*rng.random())*(1-.25*t)
        br.append(([p+d*ln*k+n*(.0002+.0011*math.sin(k*2.4)) for k in (0,.35,.7,1)],.8+.4*rng.random()))
hm=mat('Brow',rgb=lin([.30,.21,.155]),rough=.65); hm.use_backface_culling=False; strands('Brows',br,.00040,hm)
la=[]
# lash line = where the eyelid meets the eyeball, found by looking straight at the eye
for s_i in 'LR':
    q=1 if s_i=='L' else -1; c=EY[s_i]; R_=.0121*K
    def skin(px,pz):
        h_=bvh.ray_cast(Vector((px,-.3,pz)),Vector((0,1,0))); d2=R_**2-(px-c[0])**2-(pz-c[2])**2; ey=c[1]-math.sqrt(d2) if d2>0 else 9; return h_[0] is not None and h_[0].y<ey, h_[0]
    U=[];Lw=[]
    for px in np.linspace(c[0]-.0165,c[0]+.0165,140):
        if skin(px,c[2]-.0005)[0]: continue
        for up,lst in ((1,U),(-1,Lw)):
            pz=c[2]-.0005
            while abs(pz-c[2])<.012 and not skin(px,pz)[0]: pz+=up*.00025
            ok,h_=skin(px,pz)
            if ok: lst.append(np.array(h_)-[0,.0004,0])
    print('INFO bo lash',s_i,len(U),len(Lw),'open mm',round(1000*float(max(p[2] for p in U)-min(p[2] for p in Lw)),1))
    for lst,up,num in ((U,1,95),(Lw,-1,26)):
        x0=min(p[0]*q for p in lst); x1=max(p[0]*q for p in lst)
        for i in rng.integers(0,len(lst),num):
            p=lst[i]+rng.normal(0,.00025,3); t=(p[0]*q-x0)/(x1-x0); d=np.array([q*(t-.42)*1.1,-.85,.22*up]); d/=np.linalg.norm(d); ln=(.0043 if up>0 else .0012)*(.65+.5*t)*(.8+.4*rng.random()); la.append(([p+d*ln*a_+np.array([0,0,up*.0030*a_**2]) for a_ in (0,.35,.7,1)],1))
lm=mat('Lash',rgb=lin([.07,.05,.045]),rough=.6); strands('Lashes',la,.00026,lm)
# recolour the clothing images
def recol(iname,target,contrast=1.,keepA=False,size=1024):
    i=bpy.data.images[iname]; a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(i.size[1],i.size[0],4); L=a[...,:3].mean(-1); w=a[...,3]>.3; md=np.median(L[w]) if w.any() else L.mean(); d=(L-md)/max(md,.08)*contrast; tg=np.array(target); a[...,:3]=np.clip(tg*(1+np.clip(d,-.75,.9)[...,None]),0,1); i.pixels.foreach_set(a.ravel()); i.update(); i.pack(); return i
def swap(ob,mn,img,rough,**k):
    for sl in bpy.data.objects[ob].material_slots:
        if sl.material and sl.material.name==mn: sl.material=mat(ob+'_'+mn,img=img,rough=rough,**k)
swap('Shirt','lambert3SG',recol('lambert3SG_Diffuse',[.60,.70,.80]),.85,spec=.25)
swap('Trousers','lambert4',recol('PantsFabric_Diffuse',[.235,.235,.265],.55),.88,spec=.2); swap('Trousers','lambert5',recol('Waistband_Diffuse',[.235,.235,.265],.5),.88,spec=.2)
for n,c,ro in (('BackShoe',[.235,.145,.10],.45),('FrontShoe',[.235,.145,.10],.42),('Laces',[.17,.11,.08],.8),('Sole',[.13,.095,.075],.7)): swap('Shoes',n,recol(n+'_Diffuse',c),ro)
hi_=recol('Classic_Taper_Diffuse-Classic_Taper_Opacity',[.235,.165,.125],1.0); hs=recol('Classic_Taper_Scalp_Diffuse-Classic_Taper_Scalp_Opacity',[.20,.14,.105],.6)
swap('Hair','Classic_Taper',hi_,.5,alpha=True,spec=.35); swap('Hair','Classic_Taper_Scalp',hs,.75,alpha=True,spec=.2)
bpy.data.objects['Belt'].data.materials.append(mat('Leather',rgb=lin([.27,.155,.095]),rough=.45)); bpy.data.objects['Buckle'].data.materials.append(mat('Metal',rgb=lin([.74,.70,.62]),rough=.3,metal=1))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out+'/s3.blend',compress=True)
c=studio((640,760),16); shoot(c,(1.4,-4.6,1.3),(0,0,.89),out+'/p3_a.png',92); shoot(c,(.0,-.95,1.62),(0,-.02,1.60),out+'/p3_b.png',85); shoot(c,(.5,-.85,1.62),(0,-.02,1.56),out+'/p3_c.png',70); w=Vector(J['wristL']); shoot(c,w+Vector((.42,-.32,.05)),w+Vector((.02,-.05,-.08)),out+'/p3_d.png',55)

# Puts the detail on him: baked skin, hair-by-hair brows, finer lashes, shaded eyes, woven clothes, stitched belt with loops, grained shoes.
from skin import *
def tiled(m,img,rep,strength,uv=None,sheen=0,rough=None):   # repeating normal map on an existing material
    t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=img; img.colorspace_settings.name='Non-Color'; mp=t.nodes.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Scale'].default_value=(rep,rep,1); u=t.nodes.new('ShaderNodeUVMap'); u.uv_map=uv; k=t.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=strength
    t.links.new(u.outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],i.inputs[0]); t.links.new(i.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],p.inputs['Normal'])
    if sheen: p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Sheen Roughness'].default_value=.45; p.inputs['Sheen Tint'].default_value=(.75,.82,.95,1)
    if rough is not None:
        for l in list(p.inputs['Roughness'].links): t.links.remove(l)
        p.inputs['Roughness'].default_value=rough
def colour(m,img):
    t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    for l in list(p.inputs['Base Color'].links): t.links.remove(l)
    i=t.nodes.new('ShaderNodeTexImage'); i.image=img; t.links.new(i.outputs[0],p.inputs['Base Color'])
def mpu(o):   # median metres per uv unit
    me=o.data; u=me.uv_layers[0].data; co=vco(me); r=[]
    for p in list(me.polygons)[::9]:
        l=p.loop_indices; a=np.linalg.norm(co[me.loops[l[0]].vertex_index]-co[me.loops[l[1]].vertex_index]); b=(u[l[0]].uv-u[l[1]].uv).length
        if b>1e-6: r.append(a/b)
    return float(np.median(r))
def belt(out,leather):
    o=bpy.data.objects['Belt']; me=o.data; co=vco(me); c=co.mean(0); an=np.arctan2(co[:,0]-c[0],-(co[:,1]-c[1])); rad=np.hypot(co[:,0]-c[0],co[:,1]-c[1]); bn=np.round(an/(2*np.pi)*72).astype(int)%72; lo=np.array([co[bn==b,2].min() if (bn==b).any() else 0 for b in range(72)]); hi=np.array([co[bn==b,2].max() if (bn==b).any() else 1 for b in range(72)]); v=np.clip((co[:,2]-lo[bn])/(hi[bn]-lo[bn]),0,1); U=me.uv_layers.new(name='UVMap'); per=2*np.pi*np.median(rad); print('INFO x belt round m',round(per,2),'height mm',round(float(np.median(hi-lo))*1000,1))
    for p in me.polygons:
        a=an[list(p.vertices)]; a=np.where(a-a.max()<-np.pi,a+2*np.pi,a)
        for l,q,w in zip(p.loop_indices,a,p.vertices): U.data[l].uv=(q/(2*np.pi)*per/.1,v[w])
    m=me.materials[0]; colour(m,bpy.data.images.load(out+'/tex/belt_Color.png')); tiled(m,leather,1.6,.45,'UVMap',rough=.5)
    # loops: thin cloth straps standing over the belt, held by the trousers
    tr=bpy.data.objects['Trousers']; tc=vco(tr.data); kd=KDTree(len(tc)); [kd.insert(Vector(q),i) for i,q in enumerate(tc)]; kd.balance(); bv=BVHTree.FromPolygons(co.tolist(),[p.vertices[:] for p in me.polygons]); V=[];F=[];uv=[]; w=.0052
    for A in (-62,-27,27,62,118,180,-118):
        a=math.radians(A); d=np.array([math.sin(a),-math.cos(a),0]); tan=np.array([math.cos(a),math.sin(a),0]); b=int(round(A/360*72))%72; z0,z1=lo[b]-.007,hi[b]+.0045; pts=[]
        for zz in np.linspace(z0,z1,9):
            h=bv.ray_cast(Vector(c*np.array([1,1,0])+d*.4+np.array([0,0,np.clip(zz,lo[b]+.003,hi[b]-.003)])),Vector(-d)); r=np.array(h[0])[:2] if h[0] else (c+d*rad.max())[:2]; pts.append(np.array([*r,zz])+d*(.0014 if lo[b]<zz<hi[b] else -.0008))
        b0=len(V)
        for i,p in enumerate(pts):
            for sx,dp in ((-w,-.001),(-w*.94,.0008),(w*.94,.0008),(w,-.001)): V.append(p+tan*sx+d*dp); uv.append(((sx+w)*.8+.3,.3+i*.006))
        for i in range(len(pts)-1):
            for k in range(3): F.append((b0+4*i+k,b0+4*i+k+1,b0+4*i+k+5,b0+4*i+k+4))
        F+=[(b0,b0+3,b0+2,b0+1),(b0+4*(len(pts)-1),b0+4*(len(pts)-1)+1,b0+4*(len(pts)-1)+2,b0+4*(len(pts)-1)+3)]
    q=bpy.data.meshes.new('BeltLoops'); q.from_pydata([v.tolist() for v in V],[],F); q.polygons.foreach_set('use_smooth',[True]*len(F)); L=q.uv_layers.new(name='UVMap'); [setattr(L.data[l.index],'uv',uv[l.vertex_index]) for l in q.loops]; m=bpy.data.materials.new('Trousers_Loops'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin([.205,.198,.198] if fem(out) else [.262,.262,.300]),1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85; q.materials.append(m); ob=bpy.data.objects.new('BeltLoops',q); bpy.context.scene.collection.objects.link(ob); bm=__import__('bmesh').new(); bm.from_mesh(q); __import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q); bm.free(); G={g.index:g.name for g in o.vertex_groups}
    bk=KDTree(len(co)); [bk.insert(Vector(x),i) for i,x in enumerate(co)]; bk.balance()   # same weights as the belt right under it
    for i,x in enumerate(V):
        for g in me.vertices[bk.find(Vector(x))[1]].groups: (ob.vertex_groups.get(G[g.group]) or ob.vertex_groups.new(name=G[g.group])).add([i],g.weight,'REPLACE')
    rig=bpy.data.objects['Rig']; ob.parent=o.parent; ob.matrix_parent_inverse=o.matrix_parent_inverse.copy(); md=ob.modifiers.new('Armature','ARMATURE'); md.object=rig; return m
def eyeshade(out):   # the white of the eye, softly shaded by the real lids, warmer in the corners
    cycles(48); hid=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in ('Body','Eye_L','Eye_R')]; was={o:o.hide_render for o in hid}
    for o in hid: o.hide_render=True
    for q in 'LR':
        o=bpy.data.objects['Eye_'+q]; me=o.data; src=me.materials[0]; b3=__import__('bmesh').new(); b3.from_mesh(me); cy=np.mean([v.co.y for v in b3.verts]); __import__('bmesh').ops.delete(b3,geom=[v for v in b3.verts if v.co.y>cy+.001],context='VERTS'); b3.to_mesh(me); b3.free(); ce=vco(me); lo_=ce.min(0); hi_=ce.max(0); old_=me.uv_layers[0].name; nu=me.uv_layers.new(name='Front'); me.uv_layers.active=nu; nu.active_render=True
        for l in me.loops: v=ce[l.vertex_index]; nu.data[l.index].uv=(.02+.96*(v[0]-lo_[0])/(hi_[0]-lo_[0]),.02+.96*(v[2]-lo_[2])/(hi_[2]-lo_[2]))
        tex=next(n.image for n in src.node_tree.nodes if n.type=='TEX_IMAGE' and n.image); m=bpy.data.materials.new('e'); nt=NT(m); t=nt.t.nodes.new('ShaderNodeTexImage'); t.image=tex; uo=nt.t.nodes.new('ShaderNodeUVMap'); uo.uv_map=old_; nt.t.links.new(uo.outputs[0],t.inputs[0]); ao=nt.n('AmbientOcclusion',{0:(1,1,1,1),'Distance':.011},out=1,samples=16); sh=nt.mix(nt.st(ao,.05,.88),(*lin([.50,.40,.37]),1.),(*lin([.925,.905,.885]),1.)); v=nt.noise(nt.n('TexCoord',out=3),420.,4.); sh=nt.mix(nt.mul(nt.st(v,.55,.75),.12),sh,(*lin([.80,.58,.53]),1.)); c=nt.n('Mix',{0:1.,6:t.outputs[0],7:sh},out=2,data_type='RGBA',blend_type='MULTIPLY'); em=nt.t.nodes.new('ShaderNodeEmission'); om=nt.t.nodes.new('ShaderNodeOutputMaterial'); nt.t.links.new(c,em.inputs[0]); nt.t.links.new(em.outputs[0],om.inputs[0]); me.materials[0]=m; im=bpy.data.images.new('EyeTex_'+q,1024,1024); bake(o,im,'EMIT',nt,m); n=src.copy(); n.name='Eye_'+q; next(k for k in n.node_tree.nodes if k.type=='TEX_IMAGE' and k.image).image=im; me.materials[0]=n; me.uv_layers.remove(me.uv_layers[old_])
    for o,h in was.items(): o.hide_render=h
def apply(out):
    img=lambda n:bpy.data.images.load(f'{out}/tex/{n}.png'); skin(out,load=True); brows(out); lashes(1.18 if fem(out) else 1.); W,T,LE=img('weave_Normal'),img('twill_Normal'),img('leather_Normal'); KN=os.path.exists(out+'/tex/knit_Normal.png'); W1=img('knit_Normal') if KN else W; sh,tr,so=[bpy.data.objects[n] for n in ('Shirt','Trousers','Shoes')]
    for o,im,nmap,tile,st,she,ro in ((sh,img('Shirt_Color'),W1,.0190 if KN else .0165,.75 if KN else .55,0 if KN else .09,.88 if KN else .84),(tr,img('Trousers_Color'),T,.0165,.60,0,.95)):
        k=mpu(o); print('INFO x',o.name,'metres per uv',round(k,2))
        for m in o.data.materials: colour(m,im); tiled(m,nmap,k/tile,st,o.data.uv_layers[0].name,she,ro)
    k=mpu(so); print('INFO x shoes metres per uv',round(k,2))
    for m in so.data.materials:
        if 'Sole' not in m.name: tiled(m,W if 'Lace' in m.name else LE,k/(.012 if 'Lace' in m.name else .045),1.1,so.data.uv_layers[0].name)
    if 'Belt' in bpy.data.objects: m=belt(out,LE); tiled(m,T,40,.5,'UVMap',0,.95)
    eyeshade(out)

# Skin detail: pores, fine lines, stubble, colour variation -> 4K maps for the face, 2K for the hands. Brows hair by hair.
from common import *
import json,bmesh,os
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
lin=lambda c:np.where(np.array(c)<=.04045,np.array(c)/12.92,((np.array(c)+.055)/1.055)**2.4)
ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
def cycles(sp):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_denoising=False; p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type!='CPU') for d in p.devices]; sc.cycles.device='GPU'
    except Exception as e: print('INFO x cpu bake',e)
    sc.render.bake.margin=12; sc.render.bake.use_selected_to_active=False; sc.render.bake.use_clear=True
class NT:   # tiny helper to write shader maths readably
    def __init__(s,m): m.use_nodes=True; s.t=m.node_tree; s.t.nodes.clear()
    def n(s,typ,inp=(),out=0,**kw):
        a=s.t.nodes.new('ShaderNode'+typ)
        for k,v in kw.items(): setattr(a,k,v)
        for k,v in (inp.items() if isinstance(inp,dict) else enumerate(inp)):
            if v is None: continue
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,a.inputs[k])
            else: a.inputs[k].default_value=v
        return a.outputs[out]
    def m(s,op,a,b=None,c=None): return s.n('Math',[a,b,c],operation=op)
    def add(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m('ADD',r,b)
        return r
    def mul(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m('MULTIPLY',r,b)
        return r
    def st(s,x,a,b): return s.n('MapRange',{0:x,1:a,2:b,3:0.,4:1.},interpolation_type='SMOOTHSTEP')
    def mix(s,f,a,b): return s.n('Mix',{0:f,6:a,7:b},out=2,data_type='RGBA')
    def attr(s,n): return s.n('Attribute',out=2,attribute_name=n)
    def noise(s,v,sc,det=3.): return s.n('TexNoise',{'Vector':v,'Scale':sc,'Detail':det})
def bake(o,img,typ,nt,m):
    im=nt.t.nodes.new('ShaderNodeTexImage'); im.image=img; nt.t.nodes.active=im; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type=typ,normal_space='TANGENT') if typ=='NORMAL' else bpy.ops.object.bake(type=typ); img.pack()
def attrib(me,n,v): a=me.attributes.get(n) or me.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32))
def principled(name,col,nrm=None,rough=None,rv=.5,spec=.4,ns=1.,uvn=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rv; p.inputs['Specular IOR Level'].default_value=spec
    def tex(im,nc=False):
        n=t.nodes.new('ShaderNodeTexImage'); n.image=im
        if nc: im.colorspace_settings.name='Non-Color'
        return n
    if col is not None: t.links.new(tex(col).outputs[0],p.inputs['Base Color'])
    if rough is not None: t.links.new(tex(rough,True).outputs[0],p.inputs['Roughness'])
    if nrm is not None:
        k=t.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=ns; i=tex(nrm,True); t.links.new(i.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],p.inputs['Normal'])
        if uvn: u=t.nodes.new('ShaderNodeUVMap'); u.uv_map=uvn; t.links.new(u.outputs[0],i.inputs[0])
    return m
def fem(out): return os.path.exists(out+'/tune.json')   # the woman's folder has this file
def skin(out,RES=4096,only=None,load=False):
    FM=fem(out); dz=.0043 if FM else 0.
    D=json.load(open(out+'/joints.json')); J={k:np.array(v) for k,v in D['J'].items()}; EY={k:np.array(v) for k,v in D['eyes'].items()}; B=bpy.data.objects['Body']; me=B.data; co=vco(me); nr=np.empty(len(co)*3); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3); x,y,z=co.T; ax=np.abs(x); ez=EY['L'][2]; g=lambda c,s:np.exp(-(((co-np.array(c))/np.array(s))**2).sum(1)); g2=lambda c,s:g(c,s)+g((-c[0],c[1],c[2]),s); head=z>1.44; face=head&(y<.02)
    # pores: nose and cheeks strongest
    pore=.30*face+.75*g((0,-.165,ez-.040),(.020,.03,.030))+.70*g2((.036,-.13,ez-.038),(.024,.04,.024))+.35*g((0,-.13,ez+.045),(.05,.05,.025))+.35*g((0,-.15,ez-.105),(.022,.04,.014)); hand=ax>.33; pore=np.clip(pore,0,1)
    MZ=1.567+dz; hw=.0283 if FM else .0275; lf=1.07 if FM else 1.; t=np.clip(ax/hw,0,1); upb=MZ+.0150*lf*(1-t**2.2)*(1-.10*np.exp(-(x/.004)**2)); lob=MZ-.0145*lf*(1-t**2.4); lip=ss(z,lob-.0015,lob+.0015)*(1-ss(z,upb-.0015,upb+.0015))*(ax<hw)*(y<-.10)*head
    pore*=1-lip
    # stubble: moustache, chin, jaw, a little on the neck
    st=ss(z,1.488,1.520)*(1-ss(z,ez-.066,ez-.048))*face*(ax<.088); chk=np.clip(1-ss(z,1.578,1.600)*ss(ax,.030,.048)*(1-ss(ax,.066,.078)*(1-ss(z,1.60,1.64))),0,1); st=st*chk*(1-lip)*(1-.6*np.exp(-(x/.004)**2)*(z>1.578)*(z<1.6)); side=ss(ax,.062,.072)*(1-ss(z,ez-.012,ez+.012))*ss(z,1.52,1.54)*(y<-.005)*(y>-.075)*face; st=np.clip(st+.6*side*(z>1.55),0,1)*(0. if FM else 1.)
    # lines in millimetres, negative = groove
    wr=np.zeros(len(co)); 
    def groove(px,pz,w,d,ymax=-.05,both=True):   # polyline seen from the front
        global_=np.zeros(len(co)); s=np.linspace(0,1,60); X=np.interp(s,np.linspace(0,1,len(px)),px); Z=np.interp(s,np.linspace(0,1,len(pz)),pz); f=np.nonzero(face&(y<ymax))[0]
        q=ax[f] if both else x[f]; dd=np.hypot(q[:,None]-X[None],z[f][:,None]-Z[None]); k=dd.argmin(1); e=np.sin(np.pi*np.clip(s[k],.03,.97))**.6; wr[f]+=-d*np.exp(-(dd.min(1)/w)**2)*e
    groove([.0,.02,.04,.052],[ez+.047,ez+.0485,ez+.047,ez+.043],.0016,.16); groove([.0,.02,.042],[ez+.058,ez+.0595,ez+.057],.0016,.13); groove([.0,.02,.036],[ez+.069,ez+.0705,ez+.0685],.0015,.09)
    groove([.0055,.0065,.006],[ez+.010,ez+.018,ez+.026],.0013,.13)                     # between the brows
    groove([.0185,.027,.0325,.036],[ez-.036,ez-.046,ez-.058,ez-.072],.0024,.42)      # nose to mouth
    groove([.016,.024,.034,.044],[ez-.011,ez-.0165,ez-.018,ez-.012],.0016,.26); groove([.017,.026,.036],[ez-.016,ez-.0225,ez-.0235],.0014,.13)   # under the eyes
    for a_,b_ in ((.004,.008),(.000,.001),(-.004,-.007)): groove([.0535,.058,.063],[ez+a_,ez+(a_+b_)/2,ez+b_],.0010,.13,ymax=-.03)      # corner of the eye
    groove([.0,.010,.019],[1.5455+dz,1.5460+dz,1.5490+dz],.0022,.30); groove([.0295,.031,.0325],[1.566+dz,1.561+dz,1.555+dz],.0014,.18)                    # chin fold, mouth corners
    for zz,d in ((1.500,.22),(1.478,.20)):
        f=(z<1.52)&(z>1.45)&(y<.0)&(ax<.07); wr[f]-=d*np.exp(-((z[f]-zz-.004*np.sin(x[f]*40)+.10*ax[f])/.0015)**2)*ss(-y[f],.0,.05)
    if FM: wr*=.42; pore*=.55
    # knuckles: creases across the back of every finger joint
    for s_ in 'LR':
        for n in FING:
            for k_ in ((2,3) if n!='thumb' else (3,)):
                j=J[f'{n}{k_}{s_}']; d=J[f'{n}{k_+1}{s_}']-J[f'{n}{k_-1}{s_}']; d/=np.linalg.norm(d); r=co-j; a=r@d; rad=np.linalg.norm(r-a[:,None]*d,axis=1); up=np.clip(nr[:,2]*1.2+.1,0,1); m=(rad<.016)&(np.abs(a)<.012); wob=.0006*np.sin((r@np.cross(d,[0,0,1]))*900)
                for o_,dp in ((-.0042,.10),(-.0018,.17),(.0006,.20),(.0030,.15),(.0052,.08)): wr[m]-=dp*(np.exp(-((a[m]+wob[m]-o_)/.00075)**2)*up[m])
                m2=m&(nr[:,2]<-.2); wr[m2]-=.22*np.exp(-((a[m2])/.0009)**2)
    # brow bed: soft colour under the hairs
    bt=(ax-.0125)/.0435; tt=np.clip(bt,0,1); bz=ez+.0152+.0042*np.sin(np.minimum(tt/.68,1)*np.pi/2)-.0068*np.maximum(0,(tt-.68)/.32)**1.4; bed=np.exp(-((z-bz)/(.0046*(1-.58*tt**1.6)))**2)*ss(bt,-.05,.16)*(1-ss(bt,.86,1.03))*face*(y<-.06)
    if FM: bz=BR(ez)[0](tt); bed=.8*np.exp(-((z-bz)/(.0033*(1-.55*tt**1.6)))**2)*ss(bt,-.02,.18)*(1-ss(bt,.86,1.03))*face*(y<-.06)
    scalp=np.zeros(len(co))
    if FM:   # the roots show as a soft shadow just inside and just outside the hairline
        hl=np.load(out+'/hairline.npz'); r=co-hl['C']; r/=np.linalg.norm(r,axis=1)[:,None]; HP=hl['HP']; kd=KDTree(len(HP)); [kd.insert(Vector(q),i) for i,q in enumerate(HP)]; kd.balance(); hi=np.nonzero(z>1.50)[0]
        for i in hi:
            q,k,d=kd.find(Vector(r[i])); ins=(r[i]@np.array([0,.95,.31]))-(HP[k]@np.array([0,.95,.31])); s_=(d if ins>0 else -d)*.092; scalp[i]=s_
        scalp=np.where(z>1.50,ss(scalp,-.0075,.0045),0.); u_=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u_); u_=u_.reshape(-1,2)%1; v_=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',v_); ear_=np.zeros(len(co),bool); ear_[v_[(u_[:,0]>.735)&(u_[:,1]>.74)]]=True; scalp[ear_]=0.   # ears stay clean
    if FM:   # a fine soft line along the upper lashes
        for q_ in 'LR': eo=bpy.data.objects['Eye_'+q_]; ec=vco(eo.data); rr_=np.ptp(ec[:,0])/2; dd_=np.linalg.norm(co-EY[q_],axis=1)-rr_; bed=np.maximum(bed,.95*np.exp(-(np.maximum(np.abs(dd_)-.0008,0)/.0012)**2)*ss(z,EY[q_][2]-.001,EY[q_][2]+.003)*(y<EY[q_][1]-.003))
    for n,v in (('scalp',scalp),('red',np.clip(.8*g2((.046,-.115,ez-.050),(.021,.05,.020))+.9*g((0,-.165,ez-.042),(.015,.03,.013))+.75*(ax>.070)*head*ss(y,-.02,.01)*(z>1.55)*(z<1.68)+.35*g((0,-.14,ez-.108),(.016,.04,.010)),0,1)),('ueye',(.35 if FM else 1.)*g2((.029,-.12,ez-.0165),(.014,.04,.0052))+.6*g2((.017,-.12,ez-.004),(.005,.04,.008))),('pore',pore),('stub',st),('lip',lip),('wr',wr*.001),('bed',bed),('face',face*1.),('hand',hand*1.),('oil',np.clip(g((0,-.165,ez-.03),(.016,.04,.035))+.7*g((0,-.13,ez+.045),(.045,.05,.022))+.4*g((0,-.15,1.54),(.018,.04,.012)),0,1))): attrib(me,n,v)
    # tiles -> materials
    uv=np.empty(len(me.uv_layers[0].data)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); ls=np.empty(len(me.polygons),int); lt=ls.copy(); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt); li=np.repeat(np.arange(len(ls)),lt); cen=np.stack([np.bincount(li,uv[:,k])/lt for k in (0,1)],1); tile=np.floor(cen).astype(int); TI={(0,0):('FaceR',RES),(0,2):('FaceL',RES),(2,0):('HandR',RES//2),(2,2):('HandL',RES//2)}; rest_=[]
    mi=np.full(len(tile),4); keys=list(TI)
    for i,k in enumerate(keys): mi[(tile==k).all(1)]=i
    uv-=tile[li]; me.uv_layers[0].data.foreach_set('uv',uv.ravel()); old=me.materials[0]; me.materials.clear(); maps=[]; cycles(24)
    for i,k in enumerate(keys):
        nme,res=TI[k]
        if load: maps.append((nme,*[bpy.data.images.load(f'{out}/tex/{nme}_{q}.png') for q in ('Color','Normal','Rough')])); continue
        if only and nme!=only and not(only=='Arms' and i==0): continue
        m=bpy.data.materials.new('bake_'+nme); nt=NT(m); P=nt.n('TexCoord',out=3); w=nt.noise(P,900.,2.); 
        # height in metres
        vor=nt.n('TexVoronoi',{'Vector':P,'Scale':820.,'Randomness':1.},feature='SMOOTH_F1'); pit=nt.m('SUBTRACT',1.,nt.st(vor,.08,.42)); rnd=nt.noise(P,260.,2.); pits=nt.mul(pit,nt.attr('pore'),nt.st(rnd,.30,.62))
        cell=nt.n('TexVoronoi',{'Vector':P,'Scale':1500.,'Randomness':1.},feature='DISTANCE_TO_EDGE'); cells=nt.st(cell,0.,.20)
        cell2=nt.n('TexVoronoi',{'Vector':P,'Scale':620.,'Randomness':1.},feature='DISTANCE_TO_EDGE'); cells2=nt.mul(nt.st(cell2,0.,.10),nt.attr('hand'))
        sp=nt.n('Mapping',{0:P,3:(1.,.12,.16)}); lv=nt.noise(sp,850.,3.); lipl=nt.mul(nt.st(lv,.34,.62),nt.attr('lip'))
        lum=nt.noise(P,190.,3.); H=nt.add(nt.mul(pits,-.000085),nt.mul(cells,.000016),nt.mul(cells2,.000030),nt.mul(lipl,.00012),nt.mul(lum,.00010),nt.attr('wr'))
        # stubble: tiny dark dots, slightly drawn downwards
        sm=nt.n('Mapping',{0:P,3:(1.,1.,.55)}); sv=nt.n('TexVoronoi',{'Vector':sm,'Scale':1450.,'Randomness':1.},feature='F1'); dot=nt.mul(nt.m('SUBTRACT',1.,nt.st(sv,.14,.34)),nt.st(nt.noise(P,330.,2.),.36,.60)); H=nt.add(H,nt.mul(dot,nt.attr('stub'),.00004))
        col=nt.n('Attribute',attribute_name='Col'); a1=nt.noise(P,45.,4.); a2=nt.noise(P,210.,4.); a3=nt.noise(P,700.,2.)
        col=nt.mix(nt.mul(nt.st(a1,.48,.72),.32),col,(*lin([.80,.53,.44]),1.)); col=nt.mix(nt.mul(nt.st(a1,.52,.28),.20),col,(*lin([.86,.72,.58]),1.)); col=nt.mix(nt.mul(nt.st(a2,.52,.74),.30),col,(*lin([.70,.46,.38]),1.)); col=nt.mix(nt.mul(nt.st(a3,.54,.74),.18),col,(*lin([.62,.42,.34]),1.))
        col=nt.mix(nt.mul(pits,.24),col,(*lin([.58,.37,.30]),1.)); fr=nt.n('TexVoronoi',{'Vector':P,'Scale':150.,'Randomness':1.},feature='F1'); frc=nt.n('TexVoronoi',{'Vector':P,'Scale':150.,'Randomness':1.},out=1,feature='F1'); sel=nt.st(nt.n('SeparateColor',[frc]),.86,.90); col=nt.mix(nt.mul(nt.m('SUBTRACT',1.,nt.st(fr,.05,.15)),sel,.22),col,(*lin([.50,.33,.25]),1.))
        col=nt.mix(nt.mul(dot,nt.attr('stub'),.78),col,(*lin([.26,.19,.16]),1.)); col=nt.mix(nt.mul(nt.attr('stub'),.27),nt.mix(nt.mul(nt.attr('ueye'),.34),nt.mix(nt.mul(nt.attr('red'),nt.add(.55,nt.mul(nt.st(a2,.35,.65),.45)),.42),col,(*lin([.78,.42,.34]),1.)),(*lin([.52,.36,.34]),1.)),(*lin([.45,.40,.38]),1.)); col=nt.mix(nt.mul(nt.attr('bed'),.62),col,(*lin([.34,.235,.18]),1.)); col=nt.mix(nt.mul(nt.m('SUBTRACT',1.,nt.st(lv,.30,.50)),nt.attr('lip'),.38),col,(*lin([.55,.29,.26]),1.))
        if FM:
            col=nt.mix(nt.mul(nt.attr('lip'),.60),col,(*lin([.73,.335,.34]),1.)); col=nt.mix(nt.mul(nt.attr('scalp'),nt.add(.38,nt.mul(nt.st(nt.noise(P,1100.,2.),.38,.62),.55))),col,(*lin([.30,.185,.120]),1.))
        gr=nt.st(nt.attr('wr'),-.00004,-.00034); col=nt.mix(nt.mul(gr,.36),col,(*lin([.52,.31,.25]),1.))
        ao=nt.n('AmbientOcclusion',{0:(1,1,1,1),'Distance':.018},out=1,samples=8,only_local=True); shade=nt.mix(nt.st(ao,.15,.95),(*lin([.60,.36,.30]),1.),(1,1,1,1)); col=nt.n('Mix',{0:.85,6:col,7:shade},out=2,data_type='RGBA',blend_type='MULTIPLY')
        ro=nt.add(.56,nt.mul(nt.attr('oil'),-.15),nt.mul(nt.attr('lip'),-.17),nt.mul(pits,.14),nt.mul(nt.m('SUBTRACT',a2,.5),.16),nt.mul(nt.attr('stub'),.05))
        em=nt.t.nodes.new('ShaderNodeEmission'); om=nt.t.nodes.new('ShaderNodeOutputMaterial'); nt.t.links.new(em.outputs[0],om.inputs[0])
        me.materials.clear(); hold=bpy.data.materials.new('none'); nh=NT(hold); 
        for q in range(5): me.materials.append(m if q==i else hold)
        if only=='Arms':   # the same skin as a colour per point, for bare arms and feet
            nt.t.links.new(col,em.inputs[0]); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index',np.zeros(len(me.polygons),int)); ca=me.color_attributes.new('ArmCol','FLOAT_COLOR','POINT'); me.color_attributes.active_color=ca; me.color_attributes.render_color_index=me.color_attributes.active_color_index; me.update()
            for q in bpy.data.objects: q.select_set(False); q.hide_render=q.type=='MESH' and q is not B
            B.select_set(True); bpy.context.view_layer.objects.active=B; bpy.ops.object.bake(type='EMIT',target='VERTEX_COLORS'); v=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['ArmCol'].data.foreach_get('color',v); np.savez(out+'/armcol.npz',co=co,c=v.reshape(-1,4)[:,:3]); print('INFO x arm colour',v.reshape(-1,4)[:,:3].mean(0).round(3)); return
        me.polygons.foreach_set('material_index',mi); junk=bpy.data.images.new('junk',8,8); ji=nh.t.nodes.new('ShaderNodeTexImage'); ji.image=junk; nh.t.nodes.active=ji
        ci=bpy.data.images.new(nme+'_Color',res,res); ri=bpy.data.images.new(nme+'_Rough',res//2,res//2); ni=bpy.data.images.new(nme+'_Normal',res,res); ri.colorspace_settings.name='Non-Color'; ni.colorspace_settings.name='Non-Color'
        nt.t.links.new(col,em.inputs[0]); bake(B,ci,'EMIT',nt,m); nt.t.links.new(ro,em.inputs[0]); bake(B,ri,'EMIT',nt,m)
        bp=nt.t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=1.; nt.t.links.new(H,bp.inputs['Height']); df=nt.t.nodes.new('ShaderNodeBsdfDiffuse'); nt.t.links.new(bp.outputs[0],df.inputs['Normal']); nt.t.links.new(df.outputs[0],om.inputs[0]); bpy.context.scene.cycles.samples=4; bake(B,ni,'NORMAL',nt,m); bpy.context.scene.cycles.samples=24
        [(setattr(a,'filepath_raw',f'{out}/tex/{nme}_{q}.png'),setattr(a,'file_format','PNG'),a.save()) for a,q in ((ci,'Color'),(ni,'Normal'),(ri,'Rough'))]; print('INFO x baked',nme,res)
    if not load: return
    me.materials.clear()
    for nme,ci,ni,ri in maps: me.materials.append(principled('Skin_'+nme,ci,ni,ri))
    me.materials.append(old); me.polygons.foreach_set('material_index',mi); me.update()
    for n in ('red','ueye','pore','stub','lip','wr','bed','face','hand','oil','scalp'): me.attributes.remove(me.attributes[n])
def BR(ez):   # her brow: thinner, clear arch, light tail
    return (lambda t:ez+.0168+.0062*np.sin(np.minimum(np.maximum(t,0)/.66,1)*np.pi/2)-.0072*np.maximum(0,(t-.66)/.34)**1.35),(lambda t:.0034*min(1,.55+t*2.0)*(1-.80*max(0,(t-.25)/.75)**1.2))
def brows(out):
    FM=fem(out)
    D=json.load(open(out+'/joints.json')); EY={k:np.array(v) for k,v in D['eyes'].items()}; ez=EY['L'][2]; B=bpy.data.objects['Body']; me=B.data; kb={k.name:None for k in me.shape_keys.key_blocks}
    for n in kb: a=np.empty(len(me.vertices)*3); me.shape_keys.key_blocks[n].data.foreach_get('co',a); kb[n]=a.reshape(-1,3)
    co=kb['Basis']; bvh=BVHTree.FromPolygons(co.tolist(),[p.vertices[:] for p in me.polygons]); rng=np.random.default_rng(11); V=[];F=[];MI=[]
    cz=lambda t:ez+.0152+.0042*math.sin(min(max(t,0)/.68,1)*math.pi/2)-.0070*max(0,(t-.68)/.32)**1.35; hw=lambda t:.0053*min(1,.62+t*2.2)*(1-.80*max(0,(t-.25)/.75)**1.25)
    if FM: cz,hw=BR(ez)
    for q in (-1,1):
        for i in range(1150 if FM else 1450):
            t=rng.random()**.92; u=np.clip(rng.normal(0,.52),-1.15,1.15); fine=abs(u)>.85 or rng.random()<.18
            if t<.10 and rng.random()<.45: continue
            px=.0118+.0455*t+rng.normal(0,.0004); pz=cz(t)+u*hw(t); h=bvh.ray_cast(Vector((q*px,-.3,pz)),Vector((0,1,0)))
            if h[0] is None: continue
            p,n=np.array(h[0]),np.array(h[1]); base=np.interp(t,[0,.10,.30,.60,1],[84,66,38,14,-24]); an=math.radians(base-u*np.interp(t,[0,.3,1],[6,26,14])+rng.normal(0,7)); ln=(.80 if FM else 1.)*(.0066+.0030*rng.random())*np.interp(t,[0,.2,.7,1],[.80,1,.95,.66])*(.6 if fine else 1); bend=math.radians(-np.interp(t,[0,.3,1],[26,22,10])+rng.normal(0,6)); pts=[p+n*.0001]; k=6; w=(.00018 if not fine else .00012)*(.85+.4*rng.random())
            for s in range(1,k):
                a=an+bend*(s/k); d=np.array([q*math.cos(a),0,math.sin(a)]); d-=n*(d@n); d/=np.linalg.norm(d); c=pts[-1]+d*ln/(k-1); r=bvh.find_nearest(Vector(c)); pts.append(np.array(r[0])+np.array(r[1])*(.00012+.00065*math.sin(s/(k-1)*2.5)))
            b=len(V)
            for s,c in enumerate(pts):
                d=pts[min(s+1,k-1)]-pts[max(s-1,0)]; sd=np.cross(d,n); sd/=np.linalg.norm(sd)+1e-12; W=w*(1-.92*(s/(k-1))**1.8)*(.7 if s==0 else 1); V+=[c-sd*W/2,c+sd*W/2]
            F+=[(b+2*s,b+2*s+1,b+2*s+3,b+2*s+2) for s in range(k-1)]; MI+=[int(rng.random()<.35)]*(k-1)
    V=np.array(V); o=bpy.data.objects['Brows']; m=bpy.data.meshes.new('Brows2'); m.from_pydata(V.tolist(),[],F); 
    for nm,c in (('BrowDark',[.300,.205,.145] if fem(out) else [.235,.165,.125]),('BrowLight',[.47,.33,.23] if fem(out) else [.37,.27,.20])): a=principled(nm,None,rv=.6,spec=.25); a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(c),1); a.use_backface_culling=False; m.materials.append(a)
    m.polygons.foreach_set('material_index',MI); m.polygons.foreach_set('use_smooth',[True]*len(F)); names=[k.name for k in o.data.shape_keys.key_blocks]; o.shape_key_clear(); o.data=m; o.vertex_groups.clear(); o.vertex_groups.new(name='head').add(list(range(len(V))),1,'REPLACE')
    fr=np.nonzero(co[:,1]<-.05)[0]; kd=KDTree(len(fr)); [kd.insert(Vector(co[i]),int(i)) for i in fr]; kd.balance(); nb=np.array([[a[1] for a in kd.find_n(Vector(p),6)] for p in V]); o.shape_key_add(name='Basis')
    for n in list(kb)[1:]:
        d=(kb[n]-co)[nb].mean(1)
        if np.abs(d).max()>2e-5: s=o.shape_key_add(name=n); s.data.foreach_set('co',(V+d).ravel()); s.value=0
    print('INFO x brow hairs',len(MI)//5,'keys',len(o.data.shape_keys.key_blocks)-1)

def lashes(LN=1.):   # thinner, denser, uneven: every old lash becomes three fine ones that keep following the lid
    o=bpy.data.objects['Lashes']; me=o.data; rng=np.random.default_rng(5); names=[k.name for k in me.shape_keys.key_blocks]; K={}
    for n in names: a=np.empty(len(me.vertices)*3); me.shape_keys.key_blocks[n].data.foreach_get('co',a); K[n]=a.reshape(-1,3)
    B=K['Basis']; F=np.array([p.vertices[:] for p in me.polygons]); par=np.arange(len(B))
    def f(i):
        while par[i]!=i: i=par[i]
        return i
    for q in F:
        for v in q[1:]: par[f(v)]=f(q[0])
    G={}; [G.setdefault(f(i),[]).append(i) for i in range(len(B))]; nk=len(next(iter(G.values()))); mats=list(me.materials); V={n:[] for n in names}; FF=[]; loc={}
    for g in G.values():
        g=np.array(g); lm={v:i for i,v in enumerate(g)}; fs_=[[lm[v] for v in q] for q in F if q[0] in lm] if False else None; m=len(g)//2
        for c in range(3):
            b=len(V['Basis']); ln=(LN if K['Basis'][g][-1,2]>K['Basis'][g][0,2]-.0005 or LN==1. else .62)*rng.uniform(.62,1.06); off=(c-1)*.00028+rng.normal(0,.00007); wd=rng.uniform(.34,.5); sw=rng.normal(0,.10)
            for n in names:
                p=K[n][g]; ce=(p[0::2]+p[1::2])/2; hd=(p[1::2]-p[0::2])/2; ax=hd[0]/(np.linalg.norm(hd[0])+1e-9); q=ce[0]+(ce-ce[0])*ln+ax*off+ax*(np.linalg.norm(ce-ce[0],axis=1)[:,None]*sw); o2=np.empty_like(p); o2[0::2]=q-hd*wd; o2[1::2]=q+hd*wd; V[n]+=o2.tolist()
            FF+=[(b+2*s,b+2*s+1,b+2*s+3,b+2*s+2) for s in range(m-1)]
    nm=bpy.data.meshes.new('Lashes2'); nm.from_pydata(V['Basis'],[],FF); [nm.materials.append(x) for x in mats]; nm.polygons.foreach_set('use_smooth',[True]*len(FF)); grp=[g.name for g in o.vertex_groups]; o.shape_key_clear(); o.data=nm; o.vertex_groups.clear(); o.vertex_groups.new(name='head').add(list(range(len(nm.vertices))),1,'REPLACE'); o.shape_key_add(name='Basis')
    for n in names[1:]: s=o.shape_key_add(name=n); s.data.foreach_set('co',np.array(V[n]).ravel()); s.value=0
    print('INFO x lashes',len(G),'->',len(G)*3,'groups were',grp,'verts per lash',nk)
def eyes(out,bakeit):   # whites get a warm tone, faint veins and the soft shadow of the upper lid
    L=[o for o in bpy.data.objects if o.type=='MESH' and any(m and 'eye' in m.name.lower() for m in o.data.materials)]; print('INFO x eyes',[(o.name,[m.name for m in o.data.materials],[round(float(v),2) for v in np.ptp(np.array([l.uv[:] for l in o.data.uv_layers[0].data]),0)]) for o in L]); return L

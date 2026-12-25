# Loose shoulder-length hair grown on her own head: parted on her left, a soft curtain round the face, waves down the back, on five moving sections.
import sys,os,json; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_,'..','build'))
from common import *
from mathutils.bvhtree import BVHTree
import skin as SK
rng=np.random.default_rng(3); ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(c-a),0,1)); un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def ahead(B):
    co=vco(B.data); f=[tuple(p.vertices) for p in B.data.polygons if co[p.vertices[0],2]>1.50]; return co,BVHTree.FromPolygons(co.tolist(),f)
C=np.array([0,-.045,1.668])
def build(out,rig):
    B=bpy.data.objects['Body']; co,bv=ahead(B); NP,NT=180,110; ph=np.linspace(0,2*np.pi,NP,endpoint=False); th=np.linspace(0,np.pi*.92,NT); R=np.zeros((NP,NT)); ear=np.zeros((NP,NT),bool)
    dirv=lambda p,t:np.stack([np.sin(t)*np.sin(p),-np.sin(t)*np.cos(p),np.cos(t)],-1)   # p=0 front, +pi/2 her left
    for i in range(NP):
        for j in range(NT):
            d=dirv(ph[i],th[j]); h=bv.ray_cast(Vector(C+d*.145),Vector(-d),.145); R[i,j]=.145-h[3] if h[0] else np.nan; p=C+d*R[i,j]; a_=abs(math.degrees((ph[i]+np.pi)%(2*np.pi)-np.pi)); ear[i,j]=(72<a_<119 and p[2]<1.674) or (a_<=72 and p[2]<1.62)
    bad=np.isnan(R)|ear; X=np.where(bad,np.nanmedian(R),R); g=~bad
    for _ in range(500):   # smooth skull under the ears
        Y=(np.roll(X,1,0)+np.roll(X,-1,0)+np.c_[X[:,:1],X[:,:-1]]+np.c_[X[:,1:],X[:,-1:]])/4; X=np.where(bad,Y,X)
    def rad(d):
        p=np.arctan2(d[...,0],-d[...,1])%(2*np.pi)/(2*np.pi)*NP; t=np.arccos(np.clip(d[...,2],-1,1))/(np.pi*.92)*(NT-1); t=np.clip(t,0,NT-1.001); i,j=np.floor(p).astype(int),t.astype(int); u,v=p-i,t-j; i%=NP; k=(i+1)%NP; return X[i,j]*(1-u)*(1-v)+X[k,j]*u*(1-v)+X[i,j+1]*(1-u)*v+X[k,j+1]*u*v
    HL=np.array([(0,1.7200),(18,1.7225),(32,1.7170),(45,1.7010),(56,1.6800),(66,1.6550),(74,1.6380),(80,1.6350),(87,1.6450),(97,1.6500),(107,1.6400),(117,1.6220),(130,1.6050),(145,1.5920),(162,1.5840),(180,1.5810)])   # height of the hairline round the head
    def hair0(p):   # direction of the hairline at angle p
        a=np.abs(np.degrees((p+np.pi)%(2*np.pi)-np.pi)); z=np.interp(a,HL[:,0],HL[:,1]); t=np.linspace(.1,np.pi*.91,240); d=dirv(np.full(240,p),t); P=C+d*rad(d)[:,None]; k=int(np.argmax(P[:,2]<=z)) if (P[:,2]<=z).any() else 239; return d[k]
    HP=np.array([hair0(p) for p in np.linspace(0,2*np.pi,361)])
    for _ in range(30): Q_=HP[:360]; HP=un(np.r_[(np.roll(Q_,1,0)+2*Q_+np.roll(Q_,-1,0))/4,Q_[:1]]); HP[360]=HP[0]
    HP0=HP.copy(); _w=np.zeros(361); _r=np.random.default_rng(4); _n=np.convolve(np.r_[_r.normal(0,1,360)]*1.,np.ones(3)/3,'same'); HP[:360]=un(HP[:360]+dirv(np.linspace(0,2*np.pi,360,endpoint=False),np.full(360,np.pi/2))*(_n*.014)[:,None]); HP[360]=HP[0]
    np.savez(out+'/hairline.npz',HP=HP0,C=C)
    sh=bpy.data.objects['Shirt']; a_=vco(sh.data); f1=[tuple(p.vertices) for p in B.data.polygons if co[p.vertices[0],2]>1.30 and abs(co[p.vertices[0],0])<.24]; f2=[tuple(v+len(co) for v in p.vertices) for p in sh.data.polygons if a_[p.vertices[0],2]>1.25]; allbv=BVHTree.FromPolygons(np.r_[co,a_].tolist(),f1+f2); LEN=1.335
    def push(P,m):   # nothing closer than m to skin or knit
        for x in range(len(P)):
            for _ in range(2):
                q,n,_,d=allbv.find_nearest(Vector(P[x]),.08)
                if q is None: break
                e=(Vector(P[x])-q).dot(n)
                if e<m[x]: P[x]+=np.array(n)*(m[x]-e)
        return P
    PF,PC=un(np.array([.024,-.108,.046])),un(np.array([.013,.030,.098]))   # the parting: from the hairline to the crown
    def strand(a,q,n=34,lift=0.,s0=0.,end=1.,ph=None,wave=1.,front=False,jr=0.):   # a = degrees from the front, q = side
        f=np.clip((a-50)/62,0,1)**.8; dr=un(PF*(1-f)+PC*f+jr*(PC-PF)); dr=un(dr+np.array([q*.007,0,0])); p=math.radians(a)*q; de=dirv(p%(2*np.pi),np.radians(91-7*ss(a,50,75)+6*ss(a,120,170))); om=np.arccos(np.clip(dr@de,-1,1)); t=np.linspace(0,1,15); d=un((np.sin((1-t)*om)[:,None]*dr+np.sin(t*om)[:,None]*de)/np.sin(om)); vol=.0185*np.sin(np.pi*np.clip(t*.72+.14,0,1))*ss(t,-.02,.20)+.0015; vol*=1+.30*ss(a,110,170); P=C+d*(rad(d)+vol+lift)[:,None]; E_=P[-1]
        if front:
            g=np.clip((a-50)/52,0,1); H=np.array([[q*(.085+.010*g),-.084+.080*g,1.622],[q*(.080+.012*g),-.083+.085*g,1.575],[q*(.073+.018*g),-.076+.078*g,1.520],[q*(.082+.018*g),-.088+.056*g,1.462],[q*(.086+.018*g),-.108+.036*g,1.415],[q*(.072+.026*g),-.112+.022*g,1.380]])
        else:
            g=np.clip((180-a)/104,0,1); sx=np.sin(g*np.pi/2); H=np.array([[q*.096*sx,.074-.076*g**2,1.612],[q*.092*sx,.083-.063*g**2,1.555],[q*.094*sx,.092-.040*g**2,1.500],[q*.104*sx,.100-.022*g**2,1.445],[q*.110*sx,.106-.010*g**2,1.390],[q*.100*sx,.102-.006*g**2,LEN]])
        X_=np.r_[P,H]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X_,axis=0),axis=1))]; u=np.linspace(0,l[-1],90); Y=np.stack([np.interp(u,l,X_[:,z_]) for z_ in range(3)],1)
        for _ in range(26): Y[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4
        z0=np.interp(np.linspace(s0,end,n)*l[-1],u,np.arange(90.)); Y=np.stack([np.interp(z0,np.arange(90.),Y[:,z_]) for z_ in range(3)],1); tt=np.linspace(s0,end,n)*l[-1]; hang=ss(Y[:,2],1.64,1.50); ph=rng.random()*6.28 if ph is None else ph; gr=.45+.75*ss(Y[:,2],1.58,1.42); o_=un(Y-np.array([0,.0,1.0])*Y-np.array([0,-.01,0])+1e-6); o_[:,2]=0; sd=un(np.cross([0,0,1.],o_)); hg=1-ss(Y[:,2],1.50,1.64); Y=Y+(sd*(.0110*gr*np.sin(tt*54+ph))[:,None]+o_*(.0085*gr*(1+np.sin(tt*54+ph+1.4))+lift*.6)[:,None])*(hg*wave)[:,None]
        m=.0030+lift*.8+.0045*hg*(1 if wave else .3); m=m*ss(np.linspace(s0,end,n),-.02,.10)+.0006; Y=push(Y,m)
        for _ in range(3): Y[1:-1]=(Y[:-2]+2*Y[1:-1]+Y[2:])/4
        Y=push(Y,m*.9); return Y
    V=[];UV=[];F=[];INF=[]   # INF: side/angle and group of every point, for the moving sections
    def frame_(P):
        tg=un(np.gradient(P,axis=0)); q_=np.array([0,-.01,0])+np.array([0,0,1.])*np.minimum(P[:,2:3],1.66); d=un(P-q_); return tg,d,un(np.cross(tg,d))
    def strip(P,w,u0,u1,v0,v1,wf,bow,a,q,fr,roll=0.):
        b=len(V); n=len(P); tg,d,side=frame_(P)
        for i in range(n):
            t=i/(n-1); r_=roll*t; sv=side[i]*math.cos(r_)+d[i]*math.sin(r_); s_=sv*w*wf(t)/2
            for e,u in ((-1,u0),(0,(u0+u1)/2),(1,u1)): V.append(P[i]+s_*e+d[i]*(bow*(1-e*e))); UV.append((u,1-(v0+(v1-v0)*t))); INF.append((q*a,fr))
        for i in range(n-1):
            for k in (0,1): F.append((b+3*i+k,b+3*i+k+1,b+3*i+k+4,b+3*i+k+3))
    def sheet(As,fr,lift,end,uo):   # dense layer
        n=40; b=len(V); G_=np.array([strand(abs(a),1 if a>0 else -1,n,lift,0,end,abs(a)/16*1.9*(0 if fr else 1)+(a/12*2.1*(1 if a>0 else -1)+(1 if a>0 else -1) if fr else 0),.9,fr) for a in As])
        for _ in range(3): G_[1:-1]=(G_[:-2]+2*G_[1:-1]+G_[2:])/4
        for i,a in enumerate(As):
            for j in range(n): V.append(G_[i,j]); UV.append((uo+i/len(As)*(3.5 if not fr else .5)*.5,1-(.07+j/(n-1)*.90))); INF.append((a,fr))
        for i in range(len(As)-1):
            for j in range(n-1): F.append((b+i*n+j,b+(i+1)*n+j,b+(i+1)*n+j+1,b+i*n+j+1))
    bk=np.r_[np.linspace(76,179.5,46),-np.linspace(179.5,76,46)]; sheet(bk,0,.0008,.80,.0); sheet(bk,0,.0050,.86,.21)
    for q in (1,-1): sheet(q*np.linspace(50,102,20),1,.0008,.80,.1); sheet(q*np.linspace(51,102,20),1,.0045,.84,.3)
    U=lambda k:(.5+k*.125+.004,.5+(k+1)*.125-.004); wl=lambda t:min(1,.55+t*4)*(1-.55*max(0,t-.60)/.40)
    for i in range(380):   # locks down the back and sides
        a=rng.uniform(76,180); q=1 if rng.random()<.5 else -1; k=int(rng.integers(0,3)); L_=rng.uniform(0,1); e=1-.17*rng.random()**1.3; s0=rng.choice([0,0,rng.uniform(.02,.45)]); strip(strand(a,q,30,.0045+.0070*L_,s0,e,round(a/16)*1.9+rng.normal(0,.35),rng.uniform(.8,1.3),False,rng.normal(0,.05)),rng.uniform(.013,.026),*U(k),.03,1,wl,.0018,a,q,0,rng.normal(0,.25))
    for q in (1,-1):
        for i in range(104):   # the curtain round the face
            a=50+52*rng.random()**1.1; k=int(rng.integers(0,3)); e=rng.uniform(.90,1.0) if rng.random()<.70 else rng.uniform(.62,.80); strip(strand(a,q,32,.0035+.0065*rng.random(),0,e,round(a/12)*2.1+q+rng.normal(0,.3),rng.uniform(.8,1.3),True,rng.uniform(-.03,.05)),rng.uniform(.009,.020),*U(k),.03,1,wl,.0016,a,q,1,rng.normal(0,.3))
        for i in range(16):   # fine strands at its edge
            a=rng.uniform(47,56); strip(strand(a,q,32,.004+.010*rng.random(),0,rng.uniform(.55,.97),None,1.6,True),rng.uniform(.004,.008),*U(3),0,1,wl,.0008,a,q,1,rng.normal(0,.5))
    for i in range(200):   # baby hairs along the forehead, combed away from the parting
        p=rng.uniform(-.98,.98); q=1 if p>.22 else -1; kk=int((p%(2*np.pi))/(2*np.pi)*360)%360; d0=un(HP[kk]+dirv(p%(2*np.pi),np.pi/2)*rng.uniform(-.015,.030)); d1=un(d0+np.array([q*.34,.25,.02])); t=np.linspace(0,1,9)*rng.uniform(.35,.8); D_=un(d0*(1-t)[:,None]+d1*t[:,None]); P=C+D_*(rad(D_)+.0006+.0045*t)[:,None]; strip(P,rng.uniform(.005,.010),*U(3),0,.95,lambda t:1-.5*t,.0004,90,q,2)
    V_=np.array(V); me=bpy.data.meshes.new('Hair'); me.from_pydata(V_.tolist(),[],F); L_=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); L_.data.foreach_set('uv',np.array(UV)[vi].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('Hair',me); bpy.context.scene.collection.objects.link(o)
    ci=bpy.data.images.load(out+'/tex/Hair_Color.png'); m=SK.principled('Hair_Pony',None,None,None,rv=.56,spec=.32); t=m.node_tree; p=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=ci; t.links.new(i.outputs[0],p.inputs['Base Color']); r=t.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.5; t.links.new(i.outputs[1],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Alpha']); k=t.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=.8; j=t.nodes.new('ShaderNodeTexImage'); j.image=bpy.data.images.load(out+'/tex/Hair_Normal.png'); j.image.colorspace_settings.name='Non-Color'; t.links.new(j.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],p.inputs['Normal']); m.use_backface_culling=False; me.materials.append(m)
    # five moving sections of four bones each
    CH=(('FL',66,1,1),('BL',112,1,0),('BC',180,1,0),('BR',112,-1,0),('FR',66,-1,1)); ZL=[1.612,1.560,1.505,1.448,1.385]; REST=[]; names=[]
    for n_,a,q,fr in CH:
        P=strand(a,q,120,.005,0,1.,0.,0.,bool(fr)); m_=np.arange(120)>45; REST.append(np.array([[np.interp(-z_,-P[m_,2],P[m_,c_]) for c_ in range(3)] for z_ in ZL]))
    REST=np.array(REST)
    bpy.context.view_layer.objects.active=rig; [x.select_set(x==rig) for x in bpy.context.view_layer.objects]; bpy.ops.object.mode_set(mode='EDIT')
    for (n_,*_),R_ in zip(CH,REST):
        for n in range(4): e=rig.data.edit_bones.new(f'hair{n_}{n+1}'); names.append(e.name); e.head=R_[n]; e.tail=R_[n+1]; e.parent=rig.data.edit_bones['head' if n==0 else f'hair{n_}{n}']
    bpy.ops.object.mode_set(mode='OBJECT'); INF=np.array(INF,float); NV_=len(V_); W=np.zeros((NV_,21)); al=np.arange(NV_); cw=np.zeros((NV_,5)); a_=INF[:,0]%360
    cw[(INF[:,1]==1)&(INF[:,0]>0),0]=1; cw[(INF[:,1]==1)&(INF[:,0]<0),4]=1; b_=INF[:,1]==0
    for k,xp in ((1,[(112,1),(180,0)]),(2,[(112,0),(180,1),(248,0)]),(3,[(180,0),(248,1)])): cw[b_,k]=np.interp(a_[b_],[x[0] for x in xp],[x[1] for x in xp])
    zz=V_[:,2]; g=np.interp(-zz,[-1.635,-1.590,-1.535,-1.478,-1.415],[0,1,2,3,4]); g0=np.floor(g).astype(int); fr_=g-g0; fr_=fr_*fr_*(3-2*fr_)
    for k in range(5):
        for lv in range(4): W[:,1+4*k+lv]+=cw[:,k]*(np.where(g0==lv+1,1-fr_,0)+np.where(g0+1==lv+1,fr_,0))
    W[:,0]=np.maximum(0,1-W[:,1:].sum(1)); W[W<.01]=0; W/=W.sum(1)[:,None]
    for b,n in enumerate(['head']+names):
        g_=o.vertex_groups.new(name=n); [g_.add([int(a)],W[a,b],'REPLACE') for a in np.nonzero(W[:,b]>0)[0]]
    o.parent=rig; md=o.modifiers.new('Armature','ARMATURE'); md.object=rig; np.savez(out+'/pony_rest.npz',P=REST,C=C,names=names)
    # small gold ear studs
    for q in (1,-1):
        e_=co[(np.abs(co[:,2]-1.5985)<.004)&(co[:,0]*q>.070)&(co[:,1]>-.075)&(co[:,1]<.0)]
        if len(e_):
            c0=e_[np.argmax(e_[:,0]*q)]; bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.0032,location=c0+np.array([q*.0016,0,0])); s_=bpy.context.object; bpy.ops.object.transform_apply(location=True); s_.name='Stud_'+('L' if q>0 else 'R'); s_.data.polygons.foreach_set('use_smooth',[True]*len(s_.data.polygons)); mm=SK.principled('Gold',None,rv=.22,spec=.5); bs=mm.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.83,.56,.24,1); bs.inputs['Metallic'].default_value=1.; s_.data.materials.append(mm); s_.vertex_groups.new(name='head').add(list(range(len(s_.data.vertices))),1,'REPLACE'); s_.parent=rig; s_.modifiers.new('Armature','ARMATURE').object=rig
    print('INFO x hair faces',len(F),'verts',NV_,'z',V_[:,2].min().round(3),V_[:,2].max().round(3)); return o
if __name__=='__main__':
    out=sys.argv[-1]; rig=bpy.data.objects['Rig']; build(out,rig); bpy.ops.wm.save_as_mainfile(filepath=out+'/w2t.blend',compress=True); c=studio((700,760),24)
    for o in bpy.data.objects:
        if o.name.startswith('Prop_') or o.name=='Buckle': o.hide_render=True
    for i,(p,t,l) in enumerate([((.0,-1.6,1.62),(0,.0,1.55),88),((1.1,-1.15,1.62),(0,.0,1.55),88),((1.6,.0,1.62),(0,.0,1.55),88),((-.5,1.5,1.7),(0,.0,1.55),88),((.1,-1.1,2.2),(0,.0,1.62),80)]): shoot(c,p,t,f'{out}/ha_{i}.png',l)

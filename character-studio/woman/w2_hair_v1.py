# Ponytail grown on her own head: a combed layer from the hairline to the tie, loose locks over it, the tail on four bones, two face strands.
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
    dT=un(np.array([0,.95,.31])); T0=C+dT*(rad(dT)+.004)
    def path(d0,n,lift,s0=0.,k=1.):   # combed over the skull from d0 to the tie
        om=np.arccos(np.clip(d0@dT,-1,1)); t=s0+(1-s0)*np.linspace(0,1,n); d=(np.sin((1-t)*om)[:,None]*d0+np.sin(t*om)[:,None]*dT)/np.sin(om); d=un(d); r=rad(d); up=np.clip(d[:,2],0,1); vol=.0105*np.sin(np.pi*np.clip(t,0,1))**.8*(.35+.65*up)*k; e=ss(t,0,.22); r=r+(.0004 if k>1.01 else 0); rp=ss((t-s0)/(1-s0),.02,.22); lf_=lift*rp+.0008*(1-rp) if s0>0 else lift; P=C+d*(r+.0010+e*(lf_+vol))[:,None]; q=ss(t,.86,1.); P=P*(1-q)[:,None]+(T0+(P-T0)*np.array([.55,.7,.55]))*q[:,None]; return P,d,t
    np.savez(out+'/hairline.npz',HP=HP0,C=C)
    V=[];UV=[];F=[];NRM=[]
    def strip(P,side,w,u0,u1,v0=0,v1=1,wf=lambda t:1.,bow=0.,nr=None):
        b=len(V); n=len(P)
        for i in range(n):
            t=i/(n-1); s=side[i]*w*wf(t)/2; m=nr[i] if nr is not None else np.zeros(3)
            for q,u in ((-1,u0),(0,(u0+u1)/2),(1,u1)): V.append(P[i]+s*q+m*(bow*(1-q*q))); UV.append((u,1-(v0+(v1-v0)*t)))
        for i in range(n-1):
            for k in (0,1): F.append((b+3*i+k,b+3*i+k+1,b+3*i+k+4,b+3*i+k+3))
    # 1: dense combed layer, closed all round, two deep
    A=300; S=26
    for lay,(lf,s0) in enumerate(((.0012,0.),(.0040,.0))):
        b=len(V)
        for i in range(A+1):
            p=2*np.pi*i/A; x=p/(2*np.pi)*360; k=int(x)%360; d0=un(HP[k]*(1-(x%1))+HP[k+1]*(x%1)); 
            if lay: d0=un(d0*(1-.035)+dT*.035)
            P,d,t=path(d0,S,lf); 
            for j in range(S): V.append(P[j]-(d[j]*.0016*(1-ss(t[j],.0,.16)) if lay else 0)); UV.append((.5*((i*7/A+.13*lay)%1.0001 if i<A or 1 else 0),1-t[j]))
        # u repeats 7 times round the head: give every column its own continuous u
        for i in range(A+1):
            for j in range(S): UV[b+i*S+j]=((i*7/A+.37*lay)*.5,UV[b+i*S+j][1])
        for i in range(A):
            for j in range(S-1): F.append((b+i*S+j,b+(i+1)*S+j,b+(i+1)*S+j+1,b+i*S+j+1))
    nd=len(F)
    # 2: loose locks over it
    for i in range(330):
        p=rng.random()*2*np.pi; x=p/(2*np.pi)*360; k=int(x)%360; s0=max(0,rng.uniform(-.10,.45)); P,d,t=path(HP[k],16,.0035+.0045*rng.random(),s0,1.05); tg=un(np.gradient(P,axis=0)); side=un(np.cross(tg,d)); g=rng.normal(0,.0016); P=P+side*(g*np.sin(np.linspace(0,np.pi,16))*2)[:,None]; q=rng.integers(0,3); strip(P,side,rng.uniform(.010,.020),.5+q*.125+.004,.5+(q+1)*.125-.004,0.0,.70,lambda t:min(1,.35+t*4)*(1-.35*t),.0012,d)
    # 3: baby hairs at the hairline
    for i in range(260):
        p=rng.uniform(-1.42,1.42)%(2*np.pi); k=int(p/(2*np.pi)*360)%360; d0=un(HP[k]+dirv(p,np.pi/2)*rng.uniform(-.02,.030)); P,d,t=path(d0,9,.0006); P=P[0]+(P-P[0])*rng.uniform(.16,.30); d=un(P-C); P=C+d*(rad(d)+.0006+.0022*np.linspace(0,1,9))[:,None]; tg=un(np.gradient(P,axis=0)); strip(P,un(np.cross(tg,d)),rng.uniform(.005,.010),.5+3*.125+.004,1-.004,0,.95)
    # 4: the tail
    ctl=np.array([T0,T0+[0,.026,.010],T0+[0,.050,.004],T0+[0,.066,-.026],T0+[0,.070,-.080],T0+[0,.064,-.140],T0+[0,.058,-.195],T0+[0,.058,-.240]]); tt=np.linspace(0,1,len(ctl)); u=np.linspace(0,1,60); CL=np.stack([np.interp(u,tt,ctl[:,k]) for k in range(3)],1)
    for _ in range(30): CL[1:-1]=(CL[:-2]+2*CL[1:-1]+CL[2:])/4
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CL,axis=0),axis=1))]; L=s[-1]; at=lambda q:np.stack([np.interp(q*L,s,CL[:,k]) for k in range(3)],-1); rr=lambda q:.0105+.0190*ss(q,.02,.34)-.0215*ss(q,.45,1.0)**1.2; ntail=len(V)
    for i in range(210):
        a=rng.random()*2*np.pi; r=rng.random()**.5 if i>120 else rng.uniform(.82,1.0); e=rng.uniform(.80,1.06); n=22; q=np.linspace(0,1,n)*e; P0=at(np.clip(q,0,1)); tg=un(np.gradient(P0,axis=0)); bx=np.array([1.,0,0]); nx=np.cross(tg,bx); nx=un(nx); w0=.0032*np.sin(q*7+rng.random()*6)*ss(q,.2,.9); aa=a+.5*np.sin(q*2.5+a)*.4; off=(np.cos(aa)[:,None]*bx+np.sin(aa)[:,None]*nx); P=P0+off*(rr(q)*r)[:,None]+bx*w0[:,None]; side=un(np.cross(tg,off)); k=rng.integers(0,3); strip(P,side,rng.uniform(.012,.022),.5+k*.125+.004,.5+(k+1)*.125-.004,0,1,lambda t:.75+.45*math.sin(math.pi*min(1,t*1.2)),.0015,off)
    ntend=len(V)
    # 5: thin loose strands from the temple down the cheek, in front of the ear
    for q in (-1,1):
        for i in range(13):
            u_=rng.random(); p=math.radians(q*(59+9*u_))%(2*np.pi); k=int(p/(2*np.pi)*360)%360; d0=un(HP[k]+dT*.16); a0=C+d0*(rad(d0)+.0035); n=24; t=np.linspace(0,1,n); ln=(.118 if q>0 else .104)*rng.uniform(.72,1.12); zz=a0[2]-ln*t**1.25; ye=-.084+.012*u_+rng.normal(0,.002); yy=a0[1]+(ye-a0[1])*np.sin(np.pi/2*np.minimum(1,t*1.35))-.010*np.maximum(0,t-.62)**1.3*2; xs=np.empty(n)
            for j_ in range(n): h=bv.ray_cast(Vector((q*.2,min(yy[j_],-.068),zz[j_])),Vector((-q,0,0))); xs[j_]=abs(h[0].x) if h[0] else np.nan
            xs=np.interp(t,t[np.isfinite(xs)],xs[np.isfinite(xs)]); keep_=xs.copy(); xs[0]=abs(a0[0])
            for _ in range(60): xs[1:-1]=(xs[:-2]+2*xs[1:-1]+xs[2:])/4
            xs=xs+max(0,float((keep_-xs)[2:].max()))*np.minimum(1,t*4)
            sw=.0045*np.sin(np.pi*np.minimum(1,t*1.25))+.0020*np.sin(t*7+u_*6)*t+.0012+.0025*u_; P=np.stack([q*(xs+sw),yy+.0016*np.sin(t*6+u_*9)*t,zz],1); tg=un(np.gradient(P,axis=0)); d=np.tile(un(np.array([q*1.,-.65,0])),(n,1)); strip(P,un(np.cross(tg,d)),rng.uniform(.0035,.0075),.5+(1+i%2)*.125+.004,.5+(2+i%2)*.125-.004,0,1,lambda t:(.35+.9*math.sin(math.pi*min(1,.12+t*.95)))*1.,.0010,d)
    V_=np.array(V); me=bpy.data.meshes.new('Hair'); me.from_pydata(V_.tolist(),[],F); L_=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); L_.data.foreach_set('uv',np.array(UV)[vi].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('Hair',me); bpy.context.scene.collection.objects.link(o)
    ci=bpy.data.images.load(out+'/tex/Hair_Color.png'); m=SK.principled('Hair_Pony',None,None,None,rv=.56,spec=.32); t=m.node_tree; p=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=ci; t.links.new(i.outputs[0],p.inputs['Base Color']); r=t.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.5; t.links.new(i.outputs[1],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Alpha']); k=t.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=.8; j=t.nodes.new('ShaderNodeTexImage'); j.image=bpy.data.images.load(out+'/tex/Hair_Normal.png'); j.image.colorspace_settings.name='Non-Color'; t.links.new(j.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],p.inputs['Normal']); m.use_backface_culling=False; me.materials.append(m)
    # tie
    bm=__import__('bmesh').new(); ax=un(at(.05)-at(.0)); bx=np.array([1.,0,0]); nx=un(np.cross(ax,bx)); c0=at(.045); ring=[]
    for a in np.linspace(0,2*np.pi,40,endpoint=False):
        d=np.cos(a)*bx+np.sin(a)*nx; ring.append([bm.verts.new(c0+d*(.0132+.0042*math.cos(b_))+ax*.0062*math.sin(b_)) for b_ in np.linspace(0,2*np.pi,12,endpoint=False)])
    for x,y in zip(ring,ring[1:]+ring[:1]):
        for z in range(12): bm.faces.new((x[z],y[z],y[(z+1)%12],x[(z+1)%12])).smooth=True
    mt=bpy.data.meshes.new('HairTie'); bm.to_mesh(mt); bm.free(); ot=bpy.data.objects.new('HairTie',mt); bpy.context.scene.collection.objects.link(ot); mt.materials.append(SK.principled('TieCloth',None,rv=.8,spec=.3)); mt.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.012,.010,.012,1)
    # four bones down the tail
    bpy.context.view_layer.objects.active=rig; [x.select_set(x==rig) for x in bpy.context.view_layer.objects]; bpy.ops.object.mode_set(mode='EDIT'); K=[.05,.28,.52,.76,1.]; np.savez(out+'/pony_rest.npz',P=np.array([at(k_) for k_ in K]),C=C)
    for n in range(4): e=rig.data.edit_bones.new(f'pony{n+1}'); e.head=at(K[n]); e.tail=at(K[n+1]); e.parent=rig.data.edit_bones['head' if n==0 else f'pony{n}']
    bpy.ops.object.mode_set(mode='OBJECT'); W=np.zeros((len(V_),5)); W[:,0]=1; q=np.array([np.linalg.norm(CL-v,axis=1).argmin() for v in V_[ntail:ntend]]); q=s[q]/L; cen=np.array([-.02,.165,.40,.64,.90])
    for a,x in zip(range(ntail,ntend),q): j=np.clip(np.searchsorted(cen,x)-1,0,3); f=np.clip((x-cen[j])/(cen[j+1]-cen[j]),0,1); f=f*f*(3-2*f); W[a]=0; W[a,j]=1-f; W[a,j+1]=f
    for ob,Wt in ((o,W),(ot,None)):
        for b,n in enumerate(('head','pony1','pony2','pony3','pony4')):
            if Wt is None and b: continue
            g=ob.vertex_groups.new(name=n)
            if Wt is None: g.add(list(range(len(ob.data.vertices))),1,'REPLACE')
            else: [g.add([int(a)],Wt[a,b],'REPLACE') for a in np.nonzero(Wt[:,b]>0)[0]]
        ob.parent=rig; md=ob.modifiers.new('Armature','ARMATURE'); md.object=rig
    print('INFO x hair faces',len(F),'verts',len(V_),'tail cm',round(L*100,1)); return o
if __name__=='__main__':
    out=sys.argv[-1]; rig=bpy.data.objects['Rig']; build(out,rig); bpy.ops.wm.save_as_mainfile(filepath=out+'/w2t.blend',compress=True); c=studio((700,760),24)
    for o in bpy.data.objects:
        if o.name.startswith('Prop_') or o.name=='Buckle': o.hide_render=True
    for i,(p,t,l) in enumerate([((.25,-1.5,1.66),(0,.0,1.62),105),((1.5,-.15,1.66),(0,.06,1.60),90),((-.8,1.3,1.75),(0,.06,1.60),90),((.0,-1.0,2.1),(0,.0,1.70),100)]): shoot(c,p,t,f'{out}/ha_{i}.png',l)

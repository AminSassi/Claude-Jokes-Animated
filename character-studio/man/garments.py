# Her own clothes, cut from her own body: a fitted V-neck knit, high-waisted straight trousers, slim pointed ankle boots.
# Every garment = the body surface, offset, smoothed like cloth, spanned where cloth would span, then cut along clean pattern lines.
import bpy,numpy as np,math,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy_free import hull_low,blur
ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(c-a),0,1))
un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
import os
WAIST=float(os.environ.get('WAIST','1.090'))   # her high waist; his sits lower
def neck_phi(P):   # >0 = cloth. Opening half-width as a function of height: soft V in front, shallow curve behind
    x,y,z=P.T; f=ss(-y,-.030,.030); wf=np.interp(z,[1.30,1.388,1.400,1.430,1.462,1.60],[-.09,0,.017,.047,.074,.080]); wb=np.interp(z,[1.40,1.462,1.468,1.478,1.490,1.60],[-.09,0,.034,.062,.076,.080]); return np.minimum(np.abs(x)-(wf*f+wb*(1-f)),1.500-z)
class Cutter:
    def __init__(s,F,MF,W,order,J,uv,lv):
        s.F=F; s.Q=np.array(MF); s.W=W; s.o=order; s.J=J; s.uv=uv; s.lv=lv.reshape(-1,4); s.B=BVHTree.FromPolygons(F.tolist(),[tuple(q) for q in MF]); g=lambda *n:W[:,[order.index(k) for k in n]].sum(1); s.arm={q:g(*[f'{k}.{q}' for k in ('upperarm','forearm','twist','hand')]+[f'{f}{i}.{q}' for f in ('thumb','index','middle','ring','pinky') for i in (1,2,3)]) for q in 'LR'}; s.leg={q:g(*[f'{k}.{q}' for k in ('thigh','shin','foot','toe')]) for q in 'LR'}; s.N=s.normals(F,s.Q)
    def normals(s,V,Q):
        n=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); r=np.zeros_like(V); [np.add.at(r,Q[:,k],n) for k in range(4)]; return un(r)
    def out(s,P,need,it=2,idx=None):   # keep at least `need` metres outside the body
        for _ in range(it):
            for i in (range(len(P)) if idx is None else idx):
                q,n,_,d=s.B.find_nearest(Vector(P[i])); e=(Vector(P[i])-q).dot(n)
                if e<need[i]: P[i]+=np.array(n)*(need[i]-e)
        return P
    def sheet(s,phi,ease,it,margin=.03):
        keep=(phi[s.Q]>-margin).all(1); Q=s.Q[keep]; ids=np.unique(Q); re=-np.ones(len(s.F),int); re[ids]=np.arange(len(ids)); q=re[Q]; P=s.F[ids]+s.N[ids]*ease[ids][:,None]; E=np.unique(np.sort(np.concatenate([q[:,[k,(k+1)%4]] for k in range(4)]),axis=1),axis=0); c=np.bincount(E.ravel(),minlength=len(P))[:,None]
        def lap(X,l,w=1.):
            r=np.zeros_like(X); np.add.at(r,E[:,0],X[E[:,1]]); np.add.at(r,E[:,1],X[E[:,0]]); return X+l*w*(r/c-X)
        for _ in range(it): P=lap(lap(P,.55),-.565)
        s.lap=lap; return ids,keep,q,P
    def span(s,P,back,x0,z0,z1,kx=.9,kz=.5,sel=None,fade=.05):   # cloth goes straight from high point to high point
        g=-1 if back else 1; h=.004; xs=np.arange(-x0,x0+h/2,h); zs=np.arange(z0,z1,h); Y=np.full((len(zs),len(xs)),np.nan); yy=P[:,1]*g; ok=(yy<.03)&(np.abs(P[:,0])<x0)&(P[:,2]>z0)&(P[:,2]<z1); ok&=True if sel is None else sel; i=((P[:,2]-z0)/h).round().astype(int).clip(0,len(zs)-1); j=((P[:,0]+x0)/h).round().astype(int).clip(0,len(xs)-1)
        for a,b,v in zip(i[ok],j[ok],yy[ok]): Y[a,b]=v if np.isnan(Y[a,b]) else min(Y[a,b],v)
        for r in Y:
            m=np.isfinite(r)
            if m.any(): r[~m]=np.interp(xs[~m],xs[m],r[m])
        Y=blur(Y,1.2); H=np.array([hull_low(xs,r) for r in Y]); Hz=np.array([hull_low(zs,c) for c in H.T]).T; ed=ss(x0-np.abs(xs),0,.05)[None]; zw=(ss(zs,z0,z0+fade)*(1-ss(zs,z1-fade,z1)))[:,None]; d=blur(np.minimum(((H-Y)*kx+(Hz-H)*kz)*ed*zw,0),2.5)
        fx=np.clip((P[:,0]+x0)/h,0,len(xs)-1.001); fz=np.clip((P[:,2]-z0)/h,0,len(zs)-1.001); a,b=fz.astype(int),fx.astype(int); p,q=fz-a,fx-b; dv=d[a,b]*(1-p)*(1-q)+d[a+1,b]*p*(1-q)+d[a,b+1]*(1-p)*q+d[a+1,b+1]*p*q; P=P.copy(); P[:,1]+=g*dv*ok*ss(-yy,-.02,.03); return P
    def cut(s,name,phi,ids,keep,q,P,hem=.0024,turn=.010):   # clip every face on phi=0, turn the edge inwards so it has thickness
        ph=phi[ids]; luv=s.uv.reshape(-1,4,2)[keep]; tile=np.floor(luv.mean(1)).astype(int); V=[];W=[];key={};FF=[];UV=[];W0=s.W[ids]
        def vid(a,b=None):
            k=(a,a) if b is None else (min(a,b),max(a,b))
            if k not in key:
                key[k]=len(V)
                if b is None: V.append(P[a]); W.append(W0[a])
                else: a_,b_=k; t=ph[a_]/(ph[a_]-ph[b_]); V.append(P[a_]*(1-t)+P[b_]*t); W.append(W0[a_]*(1-t)+W0[b_]*t)
            return key[k]
        for f,u,tl in zip(q,luv,tile):
            pp=ph[f]
            if (pp<=0).all(): continue
            r=[];ru=[]
            for k in range(4):
                a,b=f[k],f[(k+1)%4]
                if pp[k]>0: r.append(vid(a)); ru.append((*tl,*(u[k]-tl)))
                if (pp[k]>0)!=(pp[(k+1)%4]>0): t=pp[k]/(pp[k]-pp[(k+1)%4]); r.append(vid(a,b)); ru.append((*tl,*((u[k]*(1-t)+u[(k+1)%4]*t)-tl)))
            if len(r)>2: FF.append(r); UV.append(ru)
        V=np.array(V); W=np.array(W); cnt={}
        for fi,f in enumerate(FF):
            for k in range(len(f)): e=(f[k],f[(k+1)%len(f)]); kk=(min(e),max(e)); cnt.setdefault(kk,[]).append((e,fi,k))
        bd=[v[0] for v in cnt.values() if len(v)==1]; vs=sorted({a for e,_,_ in bd for a in e}); n=np.zeros_like(V)
        for f in FF: p=V[f]; n[f]+=np.cross(p[1]-p[0],p[2]-p[0])
        n=un(n); inn={a:[] for a in vs}; vset=set(vs)
        for f in FF:
            c=V[f].mean(0)
            for a in f:
                if a in vset: inn[a].append(c)
        # straighten the cut line a little, then add the turned edge
        nb={a:[] for a in vs}
        for (a,b),_,_ in bd: nb[a].append(b); nb[b].append(a)
        for _ in range(12):
            U={a:(V[a]*2+sum(V[b] for b in nb[a]))/(2+len(nb[a])) for a in vs}
            for a in vs: V[a]=U[a]
        np.savez('rim_'+name+'.npz',P=np.array([V[a] for a in vs]))
        g={a:un(np.mean(inn[a],0)-V[a]) for a in vs}; r1={};r2={};r3={}; X=list(V); WW=list(W)
        for a in vs:
            t=g[a]-n[a]*(g[a]@n[a]); t=un(t)
            for R,(dn,dt) in ((r1,(-hem*.45,-hem*.35)),(r2,(-hem,.0006)),(r3,(-hem*1.15,turn))): R[a]=len(X); X.append(V[a]+n[a]*dn+t*dt); WW.append(W[a])
        for (a,b),fi,k in bd:
            ua,ub=UV[fi][k],UV[fi][(k+1)%len(FF[fi])]
            for A_,B_ in (((a,b),(r1[a],r1[b])),((r1[a],r1[b]),(r2[a],r2[b])),((r2[a],r2[b]),(r3[a],r3[b]))): FF.append([A_[1],A_[0],B_[0],B_[1]]); UV.append([ub,ua,ua,ub])
        return s.mesh(name,np.array(X),np.array(WW),FF,UV)
    def mesh(s,name,V,W,FF,UV):
        fl=np.array([u for f in UV for u in f]); tl=[tuple(t) for t in np.unique(fl[:,:2].astype(int),axis=0)]; g=math.ceil(math.sqrt(len(tl))); o=np.empty((len(fl),2)); m=.012
        off=np.cumsum([0]+[len(f) for f in FF]); fv=np.array([v for f in FF for v in f]); info=[]   # same cloth scale on every piece
        for t in tl:
            k=(fl[:,:2]==t).all(1); kk=np.nonzero(k[:-1]&k[1:])[0][::7]; a=np.linalg.norm(V[fv[kk]]-V[fv[kk+1]],axis=1); b=np.linalg.norm(fl[kk,2:]-fl[kk+1,2:],axis=1); m_=(b>1e-6)&(b<.05)&(a<.02); info.append((k,float(np.median(a[m_]/b[m_]))))
        size=[float((fl[k,2:].max(0)-fl[k,2:].min(0)).max())*d for k,d in info]; sc=(1/g-2*m)/max(size)
        for i,(k,d) in enumerate(info): a=fl[k,2:]; o[k]=np.array([i%g,i//g])/g+m+(a-a.min(0))*d*sc
        np.savez('cloth_'+name+'.npz',V=V,W=W,F=np.array([t for f in FF for t in ([f[0],f[k],f[k+1]] for k in range(1,len(f)-1))]),order=np.array(s.o))
        old=bpy.data.objects.get(name); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in FF]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',o.ravel()); me.polygons.foreach_set('use_smooth',[True]*len(FF)); mt=bpy.data.materials.new(name+'_Cloth'); mt.use_nodes=True; me.materials.append(mt)
        if old: bpy.data.objects.remove(old)
        ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); rig=bpy.data.objects['Rig']; ob.parent=rig; W=np.where(W<.004,0,W); W/=W.sum(1)[:,None]
        for b,n in enumerate(s.o):
            i=np.nonzero(W[:,b]>0)[0]
            if len(i):
                gp=ob.vertex_groups.new(name=n)
                for a in i: gp.add([int(a)],float(W[a,b]),'REPLACE')
        ob.modifiers.new('Armature','ARMATURE').object=rig; print('INFO x garment',name,len(V),'points',len(FF),'faces, picture tiles',len(tl)); return ob
def colour(ob,c,r):
    p=ob.data.materials[0].node_tree.nodes['Principled BSDF']; l=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4; p.inputs['Base Color'].default_value=(*map(l,c),1); p.inputs['Roughness'].default_value=r
def tuckin(c,P,ids,to):   # what is tucked in really lies inside the waistband
    for i in np.nonzero((P[:,2]<WAIST+.004)&to)[0]:
        q,n,_,d=c.B.find_nearest(Vector(P[i])); e=(Vector(P[i])-q).dot(n); w=float(1-ss(P[i,2],WAIST-.002,WAIST+.004)); g_=.0012 if e>.0012 else e; P[i]+=np.array(n)*(g_-e)*w
    return P
def center(c,P,sel,it):   # no groove down the middle: cloth bridges it
    w=(1-ss(np.abs(P[:,0]),.022,.070))*sel
    for _ in range(it): P=c.lap(P,.6,w[:,None])
    return P
def top(c):
    F=c.F; J=c.J; phi=np.minimum(neck_phi(F),F[:,2]-1.045); a=c.arm['L']+c.arm['R']
    for q in 'LR':
        ax=un(J['wrist'+q]-J['elbow'+q]); t=(J['wrist'+q]-F)@ax-.004; m=c.arm[q]>.5; phi=np.where(m,np.minimum(neck_phi(F),t),phi)
    tuck=(1-ss(F[:,2],WAIST-.004,WAIST+.022))*(a<.5); ease=np.where(a>.5,.0050,.0062)*(1-tuck)+.0012*tuck; ids,keep,q,P=c.sheet(phi,ease,14); tor=a[ids]<.6
    P=c.span(P,False,.158,WAIST-.004,1.40,.96,.62,tor,.030); P=c.span(P,True,.150,WAIST+.002,1.44,.95,.55,tor,.03); P=center(c,P,(P[:,2]>WAIST-.02)&tor,90)
    x,y,z=P.T; bl=.6*np.exp(-((z-WAIST-.030)/.024)**2)*tor*ss(z,WAIST+.001,WAIST+.016); P=P+c.N[ids]*[1,1,0]*(.0045*bl)[:,None]
    for _ in range(8): P=c.lap(P,.4)
    P=c.out(P,ease[ids]*.72); P=c.lap(P,.35)
    lw=(ss(P[:,2],WAIST-.03,WAIST-.005)*(1-ss(P[:,2],1.17,1.235))*tor)[:,None]; P1=P.copy()
    for _ in range(160): P=c.lap(P,.6,lw)   # knit falls smoothly from the ribs into the waistband
    n2=un(c.N[ids]*[1,1,0]); P=P+n2*(np.maximum(0,((P1-P)*n2).sum(1)*.35)[:,None]*lw); P=c.out(P,np.where(lw[:,0]>.02,ease[ids]*.55,0),2,np.nonzero(lw[:,0]>.02)[0])
    for _ in range(12): P=c.lap(P,.5,lw)
    # soft pulls: at the inner elbow and from the bust to the side seam
    rng=np.random.default_rng(2)
    for q_,g in (('L',1),('R',-1)):
        E=J['elbow'+q_]; d=un(J['wrist'+q_]-J['shoulder'+q_]); r=P-E; t=r@d; w=np.exp(-(t/.045)**2)*(c.arm[q_][ids]>.8); P+=c.N[ids]*(.0008*np.sin(t*150+r[:,1]*90+r[:,0]*60)*w)[:,None]
    P=tuckin(c,P,ids,tor); ob=c.cut('Shirt',phi,ids,keep,q,P,.0010,.006); colour(ob,(.70,.40,.38),.85); return ob
def trousers(c):
    F=c.F; J=c.J; x,y,z=F.T; a=c.arm['L']+c.arm['R']; phi=np.minimum(WAIST-z,z-.088); phi=np.where(a>.4,-1.,phi); ease=.0062+.002*(1-ss(z,.5,.8)); ids,keep,q,P=c.sheet(phi,ease,40); P=c.span(P,True,.165,.80,1.05,.95,.35,None,.04); P=c.span(P,False,.165,.80,1.05,.95,.30,None,.04)
    for _ in range(12): P=c.lap(P,.45)
    P=center(c,P,P[:,2]>.97,80)
    z=F[ids][:,2]
    for q_,g in (('L',1),('R',-1)):   # straight leg: a line from the thigh to a hem that covers the ankle
        m=(c.leg[q_][ids]>.5)&(z<.74)&(P[:,0]*g>0); K,A,H=J['knee'+q_],J['ankle'+q_],J['hip'+q_]; Pm=P[m]; zz=Pm[:,2]; cx=np.interp(zz,[A[2],K[2],H[2]],[A[0],K[0],H[0]]); cy=np.interp(zz,[A[2],K[2],H[2]],[A[1]-.008,K[1],H[1]]); dx,dy=Pm[:,0]-cx,Pm[:,1]-cy; th=np.arctan2(dx,-dy); r=np.hypot(dx,dy); nb=72; bi=((th+np.pi)/(2*np.pi)*nb).astype(int)%nb
        zg=np.arange(.088,.7401,.012); T_=np.full((nb,len(zg)),np.nan); zi=((zz-zg[0])/.012).round().astype(int).clip(0,len(zg)-1)
        for a_,b_,v_ in zip(bi,zi,r): T_[a_,b_]=v_ if np.isnan(T_[a_,b_]) else max(T_[a_,b_],v_)
        for a_ in range(nb): g_=np.isfinite(T_[a_]); T_[a_]=np.interp(zg,zg[g_],T_[a_][g_])
        tb=(np.arange(nb)+.5)/nb*2*np.pi-np.pi; T_[:,0]=np.maximum(T_[:,0],1/np.sqrt((np.sin(tb)/.070)**2+(np.cos(tb)/.088)**2)); T_=np.array([-hull_low(zg,-q__) for q__ in T_]); T_=blur(np.r_[T_[-9:],T_,T_[:9]],2.0)[9:-9]
        fi=(th+np.pi)/(2*np.pi)*nb-.5; f0=np.floor(fi).astype(int); fr=fi-f0; zf=np.clip((zz-zg[0])/.012,0,len(zg)-1.001); z0=zf.astype(int); zr=zf-z0; L=lambda k:T_[f0%nb,k]*(1-fr)+T_[(f0+1)%nb,k]*fr; want=L(z0)*(1-zr)+L(z0+1)*zr
        rn=r+(np.maximum(want,r)-r)*(1-ss(zz,.62,.735)); crease=.0032*np.exp(-(th/.055)**2)+.0024*np.exp(-((np.abs(th)-np.pi)/.055)**2); rn+=crease*ss(.74-zz,0,.10); k=rn/np.maximum(r,1e-6); Pm[:,0]=cx+dx*k; Pm[:,1]=cy+dy*k
        low=np.clip((.20-zz)/(.20-.088),0,1); hemz=.030+.020*np.clip(np.cos(np.arctan2(Pm[:,0]-cx,-(Pm[:,1]-cy))),0,1); Pm[:,2]=zz-low**1.3*(.088-hemz); 
        brk=np.exp(-((zz-.145)/.022)**2); Pm[:,1]-=.0035*brk*np.cos(th); P[m]=Pm
    for _ in range(3): P=c.lap(P,.35)
    top_=np.nonzero(z>.50)[0]; P=c.out(P,np.full(len(P),.0052),2,top_); P=c.lap(P,.3)
    wb=ss(F[ids][:,2],WAIST-.0385,WAIST-.0365); P+=c.N[ids]*(.0019*wb)[:,None]   # waistband stands proud
    P=center(c,P,P[:,2]>.97,30); ob=c.cut('Trousers',phi,ids,keep,q,P,.0026,.012); colour(ob,(.16,.17,.22),.9); return ob
def boots(c):
    F=c.F; J=c.J; parts=[]; W=c.W
    sc=bpy.context.scene; bm=bmesh.new()
    for q_,g in (('L',1),('R',-1)):
        A,B_,T=J['ankle'+q_],J['ball'+q_],J['toe'+q_]; d=T-A; d[2]=0; d=un(d); s_=np.array([-d[1],d[0],0]); m=(F[c.Q][:,:,2]<.150).all(1)&(F[c.Q][:,:,0]*g>0).all(1)&(c.leg[q_][c.Q]>.5).all(1); Q=c.Q[m]; ids=np.unique(Q); re=-np.ones(len(F),int); re[ids]=np.arange(len(ids)); P=F[ids]+c.N[ids]*.0100; l=(P-A)@d; w=(P-A)@s_; tip=l.max(); lb=(B_-A)@d
        k=ss(l,lb-.005,tip); w0=np.median(w[l>tip-.03]); w=w0*k+(w-w0*k)*(1-.42*k**1.5) if False else w-(w-w0)*.52*k**1.5; l=l+.024*k**2; zt=P[:,2].copy(); up=c.N[ids][:,2]>.05; li=((l-l.min())/.004).round().astype(int); wi=((w-w.min())/.004).round().astype(int); G_=np.full((li.max()+1,wi.max()+1),np.nan)
        for a_,b_,v_ in zip(li[up],wi[up],zt[up]): G_[a_,b_]=v_ if np.isnan(G_[a_,b_]) else max(G_[a_,b_],v_)
        gx=np.arange(G_.shape[1])*.004
        for q__ in G_:
            g_=np.isfinite(q__)
            if g_.sum()>2: q__[g_]=-hull_low(gx[g_],-q__[g_])
            q__[~g_]=np.interp(gx[~g_],gx[g_],q__[g_]) if g_.any() else 0
        G_=np.maximum(G_,blur(G_,1.5)); fk=ss(l,lb-.045,lb-.01)*up; zt=zt+(np.maximum(G_[li,wi],zt)-zt)*fk; zt=np.where(zt>.02,.02+(zt-.02)*(1-.18*k),zt); P=A*[1,1,0]+d*l[:,None]+s_*w[:,None]+np.array([0,0,1.])*zt[:,None]; P[:,2]=np.maximum(P[:,2],0); vs=[bm.verts.new(p) for p in P]
        for f in re[Q]:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('bt',me); sc.collection.objects.link(o)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.0024; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=55; dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); V=np.empty(len(m2.vertices)*3); m2.vertices.foreach_get('co',V); V=V.reshape(-1,3); FQ=[tuple(p.vertices) for p in m2.polygons]
    V[:,2]=V[:,2]-V[:,2].min(); V[:,2]=np.where(V[:,2]<.006,0,V[:,2]); n=np.zeros_like(V)
    for f in FQ: n[list(f)]+=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    n=un(n*[1,1,0]); sole=(1-ss(V[:,2],.009,.0105)); V+=n*(.0022*sole)[:,None]
    from mathutils.kdtree import KDTree
    low=np.nonzero(F[:,2]<.17)[0]; kd=KDTree(len(low)); [kd.insert(Vector(F[i]),int(i)) for i in low]; kd.balance(); WW=np.array([np.mean([W[j] for _,j,_ in kd.find_n(Vector(v),5)],0) for v in V]); C_=np.array([0,0,0.]); UV=[]; 
    for f in FQ:   # inner side, outer side and sole each get their own piece of the picture
        m_=V[list(f)].mean(0); q_='L' if m_[0]>0 else 'R'; A,T=J['ankle'+q_],J['toe'+q_]; d=T-A; d[2]=0; d=un(d); s_=np.array([-d[1],d[0],0]); nz=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])[2]; k_=2 if m_[2]<.0045 else int((m_-A)@s_>0); r=[]
        for i in f: l_,w_=(V[i]-A)@d,(V[i]-A)@s_; r.append((0 if q_=='L' else 1,k_,l_*3+.5,(w_ if k_==2 else abs(w_)-V[i,2])*3+.5))
        UV.append(r)
    V,WW,FF,UV=clipmesh(V,WW,[list(f) for f in FQ],UV,RIM(V)); ob=c.mesh('Shoes',V,WW,FF,UV); colour(ob,(.10,.075,.07),.42); m=bpy.data.materials.new('Shoes_Sole'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.012,.010,.010,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7; ob.data.materials.append(m)
    for p in ob.data.polygons:
        if p.center.z<.0098: p.material_index=1
    return ob
def clipmesh(V,W,FF,UV,ph):   # clean cut along ph=0
    V=list(V); W=list(W); ph=list(ph); key={}; A=[];B=[]
    for f,u in zip(FF,UV):
        if max(ph[i] for i in f)<=0: continue
        r=[];ru=[]
        for k in range(len(f)):
            a,b=f[k],f[(k+1)%len(f)]; ua,ub=u[k],u[(k+1)%len(f)]
            if ph[a]>0: r.append(a); ru.append(ua)
            if (ph[a]>0)!=(ph[b]>0):
                q=(min(a,b),max(a,b)); t=ph[a]/(ph[a]-ph[b])
                if q not in key: key[q]=len(V); V.append(V[a]*(1-t)+V[b]*t); W.append(W[a]*(1-t)+W[b]*t); ph.append(0.)
                r.append(key[q]); ru.append((*ua[:2],ua[2]*(1-t)+ub[2]*t,ua[3]*(1-t)+ub[3]*t))
        if len(r)>2: A.append(r); B.append(ru)
    us=np.unique([i for f in A for i in f]); re={int(o):n for n,o in enumerate(us)}; return np.array([V[i] for i in us]),np.array([W[i] for i in us]),[[re[i] for i in f] for f in A],B
RIM=lambda V:.128-V[:,2]
def make(c): return top(c),trousers(c),boots(c)

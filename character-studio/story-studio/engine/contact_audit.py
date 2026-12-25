"""Whole-character contact check on a finished .glb: every move, every frame, exactly what is shown on screen.
  python contact_audit.py model.glb [--moves A,B] [--json out.json] [--every 1]
Tests (1) all skin, hair and clothes against every object shown in the move, (2) the character against itself, (3) the floor.
Objects = nodes named Prop_*; which ones a move shows comes from the clip's extras.props. Exit code 1 if anything goes through anything."""
import os
for _k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[_k]='1'   # the work is split by move, not inside numpy
try: import fullspeed   # Windows: not on the slow background cores
except ImportError: pass
import json,struct,sys,argparse,numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
LIM=dict(hand=2.0,cloth=3.0,self=3.0,legs=6.0,sleeves=8.0,floor=3.0,hair=8.0,kink=60,tuck=1.0)   # millimetres that may overlap (soft contact), anything more is a fault
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=b[28+n:]; s.N=s.j['nodes']; s.par={c:i for i,q in enumerate(s.N) for c in q.get('children',[])}
        s.order=[]; st=[i for i in range(len(s.N)) if i not in s.par]
        while st: i=st.pop(); s.order.append(i); st+=s.N[i].get('children',[])
    def acc(s,i):
        a=s.j['accessors'][i]; c=NC[a['type']]; d=np.dtype(CT[a['componentType']])
        if 'bufferView' not in a: return np.zeros((a['count'],c))
        v=s.j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c; r=np.ndarray((a['count'],c),d,s.b,o,(st,d.itemsize)).copy()
        return r/np.iinfo(d).max if a.get('normalized') else r
def trs(t,q,k):
    x,y,z,w=q; M=np.eye(4); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(k); M[:3,3]=t; return M
FNG=('thumb','index','middle','ring','pinky')
def part(n):   # which part of the body a joint belongs to
    n=n.replace('.',''); s=n[-1] if n[-1] in 'LR' else ''; r=n.rstrip('LR'); r0=r.rstrip('0123456789')
    if r0.startswith(('hair','pony')): return 'hair'
    if r0 in FNG or r0=='hand': return 'hand'+s
    if r0 in('forearm','twist'): return 'forearm'+s
    if r0=='upperarm': return 'upperarm'+s
    if r0 in('thigh','shin'): return 'leg'+s
    if r0 in('foot','toe'): return 'foot'+s
    if r0 in('head',): return 'head'
    return 'neck' if r0=='neck' else 'torso'
class Solid:   # an object in its own space: exact for convex pieces, a fine grid for the rest, a crossing test for thin sheets
    def __init__(s,V,F):
        k=np.unique(np.round(V,5),axis=0,return_inverse=True); V=k[0]; F=k[1].ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; pr=np.arange(len(V))
        def r(i):
            while pr[i]!=i: pr[i]=pr[pr[i]]; i=pr[i]
            return i
        for f in F: a,b,c=map(r,f); pr[b]=a; pr[r(c)]=r(a)
        g=np.array([r(i) for i in range(len(V))]); s.conv=[];s.sheet=[];s.grid=[]; s.lo,s.hi=V.min(0),V.max(0)
        for c in np.unique(g):
            f=F[g[F[:,0]]==c]; v=V[g==c]; n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); l=np.linalg.norm(n,axis=1); ok=l>1e-12; n=n[ok]/l[ok][:,None]; o=V[f[ok][:,0]]; vol=((o*n).sum(1)*l[ok]).sum()
            if vol<0: n=-n
            u,_,vt=np.linalg.svd(v-v.mean(0),full_matrices=False); ext=np.ptp((v-v.mean(0))@vt.T,axis=0)
            if ext.min()<.004: q=(v-v.mean(0))@vt.T; from scipy.spatial import ConvexHull; s.sheet.append((v.mean(0),vt,q.min(0),q.max(0),ConvexHull(q[:,:2]).equations)); continue
            d=(o*n).sum(1); 
            if (v@n.T-d).max()<.0012: q=np.unique(np.round(np.c_[n,d],4),axis=0); s.conv.append((q[:,:3],q[:,3],v.min(0),v.max(0)))
            else: s.grid.append(s.mkgrid(V,f[ok],n))
    def mkgrid(s,V,f,n):
        T=V[f]; lo,hi=T.min((0,1))-.004,T.max((0,1))+.004; h=max(.003,((hi-lo).prod()/9e4)**(1/3)); m=np.ceil((hi-lo)/h).astype(int)+1; g=np.stack(np.meshgrid(*[np.arange(k) for k in m],indexing='ij'),-1).reshape(-1,3)*h+lo; w=np.zeros(len(g))
        for t in T:   # solid angle: inside or outside, whatever the shape
            a,b,c=[q-g for q in t]; A,B,C=[np.linalg.norm(q,axis=1) for q in (a,b,c)]; w+=2*np.arctan2((a*np.cross(b,c)).sum(1),A*B*C+(a*b).sum(1)*C+(b*c).sum(1)*A+(c*a).sum(1)*B)
        rng=np.random.default_rng(1); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); i=rng.choice(len(T),60000,p=ar/ar.sum()); u,v=rng.random((2,60000)); fl=u+v>1; u[fl],v[fl]=1-u[fl],1-v[fl]; P=T[i,0]+u[:,None]*(T[i,1]-T[i,0])+v[:,None]*(T[i,2]-T[i,0]); d=cKDTree(P).query(g)[0]; return lo,h,m,np.where(np.abs(w)>2*np.pi,-d,d).reshape(m)
    def depth(s,p):   # metres inside, 0 outside
        r=np.zeros(len(p))
        for n,d,lo,hi in s.conv:
            i=np.nonzero(((p>lo)&(p<hi)).all(1))[0]
            if len(i): r[i]=np.maximum(r[i],-(p[i]@n.T-d).max(1))
        for lo,h,m,D in s.grid:
            q=(p-lo)/h; i=np.nonzero(((q>=0)&(q<m-1.001)).all(1))[0]
            if len(i):
                k=q[i].astype(int); f=q[i]-k; v=0
                for a in (0,1):
                    for b in (0,1):
                        for c in (0,1): v=v+D[k[:,0]+a,k[:,1]+b,k[:,2]+c]*abs(1-a-f[:,0])*abs(1-b-f[:,1])*abs(1-c-f[:,2])
                r[i]=np.maximum(r[i],-v)
        return r
    def pierce(s,p,E,lab):   # edges of the body that cross a thin sheet; depth = how far the part sticks out on its smaller side
        out=[]
        for c,vt,lo,hi,eq in s.sheet:
            q=(p-c)@vt.T; a,b=q[E[:,0]],q[E[:,1]]; z=(lo[2]+hi[2])/2; m=(a[:,2]-z)*(b[:,2]-z)<0
            if m.any():
                t=((z-a[m,2])/(b[m,2]-a[m,2]))[:,None]; x=a[m]*(1-t)+b[m]*t; ins=(x[:,:2]@eq[:,:2].T+eq[:,2]<-.002).all(1); hit=np.nonzero(m)[0][ins]
                for l in np.unique(lab[E[hit,0]]): k=(lab==l)&(q[:,:2]@eq[:,:2].T+eq[:,2]<0).all(1); w=q[k,2]-z; out.append((min(w.max(initial=0),-w.min(initial=0)),l))
        return out
def solid(a):   # shapes are prepared once and kept in the temp folder
    import hashlib,pickle,tempfile; V,F=a; d=os.path.join(tempfile.gettempdir(),'contact_audit'); os.makedirs(d,exist_ok=True); p=os.path.join(d,hashlib.md5(np.round(V,5).tobytes()+F.tobytes()+b'3').hexdigest()+'.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    S=Solid(V,F); pickle.dump(S,open(p+str(os.getpid()),'wb')); os.replace(p+str(os.getpid()),p); return S
def wear(path,names):   # garments from a closet file, put on the same bones
    H=Glb(path); at={n.get('name'):i for i,n in enumerate(G.N)}; r=[]
    for n in H.N:
        if 'mesh' in n and 'skin' in n and any(n.get('name','').startswith(q) for q in names): r.append((H,n,{k:at[H.N[k]['name']] for k in H.j['skins'][n['skin']]['joints']}))
    miss=[q for q in names if not any(n.get('name','').startswith(q) for _,n,_ in r)]; assert not miss,f'not in the closet: {miss}'; return r
def load(path,closet=None,names=()):
    global G,SK,MESH,PROP,NAMES,REST,LONG; G=Glb(path); j=G.j; MESH=[];PROP={};todo=[]; me_=G; extra=wear(closet,names) if closet else []; swap=[('Shirt','Trousers','Shoes','Belt','Buckle')] if closet else []
    for i,n,G_,at in [(i,n,G,None) for i,n in enumerate(G.N)]+[(-1,n,H,m) for H,n,m in extra]:
        if 'mesh' not in n or (swap and at is None and n.get('name','').startswith(swap[0])): continue
        j=G_.j; P=[(G_.acc(p['attributes']['POSITION']).astype(float),G_.acc(p['indices']).reshape(-1,3).astype(int),p) for p in j['meshes'][n['mesh']]['primitives']]
        if 'skin' in n:
            sk=j['skins'][n['skin']]; jn=[G_.N[k]['name'] for k in sk['joints']]; ib=G_.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            V=[];F=[];Jt=[];W=[];Nr=[];o=0
            for v,f,p in P: V.append(v);F.append(f+o);o+=len(v);Jt.append(G_.acc(p['attributes']['JOINTS_0']).astype(int));W.append(G_.acc(p['attributes']['WEIGHTS_0']).astype(float));Nr.append(G_.acc(p['attributes']['NORMAL']).astype(float))
            V,F,Jt,W,Nr=[np.concatenate(q) for q in (V,F,Jt,W,Nr)]; nm=n.get('name','mesh'); pj=[part(q) for q in jn]; dom=Jt[np.arange(len(V)),W.argmax(1)]; lab=np.array([pj[k] for k in dom]); k_,iv=np.unique(np.round(V/(.003 if nm=='Body' else .006)).astype(int),axis=0,return_index=True,return_inverse=True)[1:]; rep=k_[iv.ravel()]
            if nm.startswith(('Eye','Teeth','Tongue','Lash','Brow','Stud')): continue
            if nm!='Hair':   # cloth and skin shared by both thighs is the crotch, not one leg inside the other
                ws=[sum(W[:,c]*np.isin(Jt[:,c],[k for k,q in enumerate(pj) if q==l_]) for c in range(4)) for l_ in ('legL','legR')]; lab=np.where((ws[0]>.12)&(ws[1]>.12),'torso',lab)
            if nm=='Hair': lab=np.where(lab=='head','cap',lab)
            e=None; hv=np.array([q[:4]=='hand' for q in lab]) if nm=='Body' else np.zeros(len(V),bool); hx=np.nonzero(hv)[0]
            if len(hx): f_=F[hv[F].all(1)]; e=np.unique(np.sort(np.concatenate([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]),axis=1),axis=0)
            k_=np.unique(np.r_[k_,hx]); rep[hx]=hx; rm=-np.ones(len(V),int); rm[k_]=np.arange(len(k_)); tri=rm[rep[F]]; tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
            if e is not None: ri=-np.ones(len(V),int); ri[k_]=np.arange(len(k_)); e=ri[e]
            lg=float(np.linalg.norm(V[F[:,0]]-V[F[:,1]],axis=1).max()) if nm=='Hair' else 0.
            V,Jt,W,Nr,lab,dom=V[k_],Jt[k_],W[k_],Nr[k_],lab[k_],dom[k_]; thin=np.ones(len(k_),bool); k_=np.arange(len(k_))
            MESH.append(dict(tri=tri,long=lg,name=nm,V=np.c_[V,np.ones(len(V))],J=Jt,W=W/W.sum(1)[:,None],N=Nr,lab=lab,joints=[at[k] for k in sk['joints']] if at else sk['joints'],ib=ib,keep=k_,E=e,jn=np.array([jn[k] for k in dom]),sp=[[(jj,np.nonzero((Jt[:,c]==jj)&(W[:,c]>0))[0]) for jj in np.unique(Jt[W[:,c]>0,c])] for c in range(4)]))
        elif n.get('name','').startswith('Prop_'):
            o=0;V=[];F=[]
            for v,f,p in P: V.append(v);F.append(f+o);o+=len(v)
            todo.append((n['name'][5:],i,np.concatenate(V),np.concatenate(F)))
    with Pool(workers(min(4,max(1,len(todo))))) as P:
        for (n,i,_,_),S in zip(todo,P.map(solid,[(v,f) for *_,v,f in todo],chunksize=1)): PROP[n]=(i,S)
    LONG={m['name']:m['long'] for m in MESH if m['long']>.10}
    REST=pose(world({}))
def world(ov):
    W={}
    for i in G.order:
        n=G.N[i]; o=ov.get(i,{})
        L=np.array(n['matrix']).reshape(4,4).T if 'matrix' in n else trs(o.get('translation',n.get('translation',[0,0,0])),o.get('rotation',n.get('rotation',[0,0,0,1])),o.get('scale',n.get('scale',[1,1,1]))); W[i]=W[G.par[i]]@L if i in G.par else L
    return W
def pose(W):
    r=[]
    for m in MESH:
        M=np.array([W[k] for k in m['joints']])@m['ib']; p=np.zeros((len(m['V']),3)); q=np.zeros_like(p)
        for c in range(4):
            for jj,ix in m['sp'][c]: w=m['W'][ix,c][:,None]; p[ix]+=w*(m['V'][ix]@M[jj,:3].T); q[ix]+=w*(m['N'][ix]@M[jj,:3,:3].T)
        r.append((p,q))
    return r
PAIRS=[(a+s,b) for s in 'LR' for a in ('hand','forearm') for b in ('torso','head','neck','legL','legR',f'upperarm{"R" if s=="L" else "L"}',f'forearm{"R" if s=="L" else "L"}',f'hand{"R" if s=="L" else "L"}')]+[('legL','legR'),('legR','legL'),('footL','legR'),('footR','legL'),('footL','footR'),('hair','torso')]+[(a+s,'cap') for s in 'LR' for a in ('hand','forearm')]
def self_masks():   # parts that already touch at rest (armpit, crotch, wrist) are neighbours, not faults
    global SM,TRI,LAB,NEARLEG; SM=[]; o_=np.cumsum([0]+[len(m['V']) for m in MESH]); TRI=np.concatenate([m['tri']+k for m,k in zip(MESH,o_)]); LAB=np.concatenate([m['lab'] for m in MESH]); P0_=np.concatenate([p for p,_ in REST]); NEARLEG=np.zeros(len(LAB),bool)
    for a,b in (('legL','legR'),('legR','legL')): i=np.nonzero(LAB==a)[0]; NEARLEG[i]=cKDTree(P0_[LAB==b]).query(P0_[i])[0]<.03   # the crotch seam
    P=np.concatenate([p[m['keep']] for (p,_),m in zip(REST,MESH)]); L=np.concatenate([m['lab'][m['keep']] for m in MESH]); T={}
    for a,b in PAIRS:
        ia,ib=np.nonzero(L==a)[0],np.nonzero(L==b)[0]
        if not len(ia) or not len(ib): SM.append(None); continue
        if b not in T: T[b]=cKDTree(P[ib])
        nb=float(os.environ.get('LEGNB','.045')) if a[:3]=='leg' and b[:3]=='leg' else .035; ia=ia[T[b].query(P[ia],distance_upper_bound=nb,workers=1)[0]>nb-1e-4] if a!='hair' else ia; SM.append((ia[::2],ib))
def tucked():   # a top that is tucked in must stay inside the waistband
    global TUCK; TUCK=[]; mid=lambda q:q[:,[0,2]].mean(0)
    top=[k for k,m in enumerate(MESH) if m['name'].startswith(('Top_','Shirt'))]; bot=[k for k,m in enumerate(MESH) if m['name'].startswith(('Bottom_','Trousers'))]
    for a in top:
        for b in bot:
            A,B=REST[a][0],REST[b]; N=B[1]/np.maximum(np.linalg.norm(B[1],axis=1),1e-9)[:,None]; y1=B[0][:,1].max(); c=mid(B[0][B[0][:,1]>y1-.05]); ib=np.nonzero((B[0][:,1]>y1-.13)&((N[:,[0,2]]*(B[0][:,[0,2]]-c)).sum(1)>0))[0]
            an=lambda q:(np.degrees(np.arctan2(q[:,2]-c[1],q[:,0]-c[0]))%360//10).astype(int); h=np.array([B[0][ib][an(B[0][ib])==k,1].max(initial=0) for k in range(36)]); L=MESH[a]['lab']; ia=np.nonzero((L!='')&~np.char.startswith(L.astype(str),('arm'))&(A[:,1]<h[an(A)]-.006)&(A[:,1]>y1-.12)&np.isin(L,['torso','legL','legR'])&np.isin(np.arange(len(L)),MESH[a]['tri']))[0]   # only cloth that is drawn
            if len(ia)<200: continue
            d,i=cKDTree(B[0][ib]).query(A[ia],k=4); e=((A[ia][:,None]-B[0][ib][i])*N[ib][i]).sum(2).mean(1)
            if (e<0).mean()>.7: TUCK.append((a,b,ia,ib))   # most of it is inside at rest: tucked, not hanging over
def cross(P,a,b):   # do the triangles a and b really cut through each other? edges of each against the other's faces
    for s_,t_ in ((a,b),(b,a)):
        e=np.unique(np.sort(np.concatenate([s_[:,[0,1]],s_[:,[1,2]],s_[:,[2,0]]]),axis=1),axis=0); A=P[t_[:,0]]; u,v=P[t_[:,1]]-A,P[t_[:,2]]-A; o=P[e[:,0]]; d=P[e[:,1]]-o; m=o+d/2; c=A+(u+v)/3; rt=np.sqrt(np.maximum(np.maximum((c-A)**2,(c-A-u)**2),(c-A-v)**2).sum(1)).max(); K=cKDTree(c); hl=np.linalg.norm(d,axis=1)/2
        near=K.query(m,k=1)[0]<hl+rt; o,d,m,hl=o[near],d[near],m[near],hl[near]
        for k in range(0,len(o),500):
            L=K.query_ball_point(m[k:k+500],hl[k:k+500]+rt); n=np.array([len(q) for q in L]); 
            if not n.sum(): continue
            i=np.repeat(np.arange(len(n)),n)+k; j=np.concatenate([q for q in L if q]).astype(int)
            h=np.cross(d[i],v[j]); q=(u[j]*h).sum(1); q=np.where(np.abs(q)<1e-14,1e-14,q); w=o[i]-A[j]; x=(w*h).sum(1)/q; c_=np.cross(w,u[j]); y=(d[i]*c_).sum(1)/q; t=(v[j]*c_).sum(1)/q
            if ((x>=0)&(y>=0)&(x+y<=1)&(t>=0)&(t<=1)).any(): return True
    return False
def really(P,a,b,pts,deep):   # a point behind a thin edge (collar, cuff) looks "inside"; it counts only if the surfaces cross nearby
    m=max(.10,3*deep); r_=[]
    for q in (a,b):
        t=TRI[LAB[TRI[:,0]]==q]; t=t[(LAB[t]==q).all(1)&~NEARLEG[t].any(1)] if a[:3]==b[:3]=='leg' else t[(LAB[t]==q).all(1)]; r_.append(t[cKDTree(pts).query(P[t[:,0]],distance_upper_bound=m)[0]<m])
    return len(r_[0])>0 and len(r_[1])>0 and cross(P,*r_)
def chains():   # long hair: bones hairXX1, hairXX2 ... from root to tip
    c={}; [c.setdefault(n['name'].replace('.','').rstrip('0123456789'),[]).append(i) for i,n in enumerate(G.N) if n.get('name','').startswith(('hair','pony')) and 'mesh' not in n]; return [sorted(v,key=lambda i:G.N[i]['name']) for v in c.values() if len(v)>1]
def loose_face():   # skin around the teeth must move with the skull, or gums and teeth come through it when the head tips
    t=[n for n in G.N if 'mesh' in n and 'skin' in n and n.get('name','').startswith('Teeth')]; b=next((m for m in MESH if m['name']=='Body'),None)
    if not t or b is None: return 1.
    P=np.concatenate([G.acc(p['attributes']['POSITION']) for n in t for p in G.j['meshes'][n['mesh']]['primitives']]); h=[G.N[k].get('name') for k in b['joints']].index('head'); i=cKDTree(P).query(b['V'][:,:3])[0]<.015; return float((b['W']*(b['J']==h)).sum(1)[i].min()) if i.any() else 1.
def init(g): globals().update(g)
def clip(a):
    an=G.j['animations'][a[0]]; ch=[(c['target']['node'],c['target']['path'],G.acc(an['samplers'][c['sampler']]['input'])[:,0],G.acc(an['samplers'][c['sampler']]['output']).astype(float)) for c in an['channels'] if c['target']['path']!='weights']; T=max(t[-1] for *_,t,_ in ch); nf=int(round(T*30))+1; pr=an.get('extras',{}).get('props',[]); worst={}
    def note(kind,what,mm,f,lim):
        k=(kind,what); q=worst.setdefault(k,[0,0,0,lim]); q[2]+=int(mm>lim)
        if mm>q[0]: q[0],q[1]=float(mm),int(f)
    for f in range(0,nf,a[1]):
        t=f/30; ov={}
        for n,p,ti,v in ch:
            i=min(np.searchsorted(ti,t-1e-4),len(ti)-1); ov.setdefault(n,{})[p]=v[i]
        W=world(ov); R=pose(W); fl={}
        for c in chains():   # hair may swing and curve, not fold
            d=np.array([W[k][:3,1]/np.linalg.norm(W[k][:3,1]) for k in c]); note('hair','kink in '+G.N[c[0]]['name'][:-1],float(np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))).max()),f,LIM['kink'])
        for (P,_),m in zip(R,MESH):
            k=m['keep']; p=P[k]; lab=m['lab'][k]; y=-p[:,1].min()*1000
            if y>.5: note('floor',m['name'],float(y),f,LIM['floor'])
            for n in pr:
                i,S=PROP[n]; I=np.linalg.inv(W[i]); sc=np.linalg.norm(W[i][:3,0]); q=p@I[:3,:3].T+I[:3,3]; near=((q>S.lo-.01)&(q<S.hi+.01)).all(1)
                if not near.any(): continue
                d=S.depth(q[near])*1000*sc; l=lab[near]
                for u in np.unique(l[d>.3]): note(n,u+(' (skin)' if m['name']=='Body' else ''),float(d[l==u].max()),f,LIM['hand'] if m['name']=='Body' else LIM['hair'] if m['name']=='Hair' else LIM['cloth'])
                if S.sheet and m['E'] is not None:
                    for d_,u in S.pierce(P@I[:3,:3].T+I[:3,3],m['E'],m['jn']): note(n,'pierced by '+str(u),float(d_)*1000*sc,f,LIM['hand'])
        for a_,b_,ia,ib in TUCK:
            A,B,N=R[a_][0][ia],R[b_][0][ib],R[b_][1][ib]; N=N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; d,i=cKDTree(B).query(A,k=4,distance_upper_bound=.03); ok=np.isfinite(d).all(1)
            if ok.any(): e=((A[ok][:,None]-B[i[ok]])*N[i[ok]]).sum(2).min(1); note('cloth',f'{MESH[a_]["name"]} through {MESH[b_]["name"]}',float(np.maximum(e,0).max()*1000),f,LIM['tuck'])
        P=np.concatenate([p[m['keep']] for (p,_),m in zip(R,MESH)]); N=np.concatenate([n[m['keep']] for (_,n),m in zip(R,MESH)]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; T_={}
        for (a_,b_),s in zip(PAIRS,SM):
            if s is None: continue
            ia,ib=s; A=P[ia]; lo,hi=P[ib].min(0)-.01,P[ib].max(0)+.01; nr=((A>lo)&(A<hi)).all(1)
            if not nr.any(): continue
            A=A[nr]; T_.setdefault(b_,cKDTree(P[ib])); d,i=T_[b_].query(A,k=3,distance_upper_bound=.05); ok=np.isfinite(d).all(1)
            if not ok.any(): continue
            e=((A[ok][:,None]-P[ib][i[ok]])*N[ib][i[ok]]).sum(2); dd=d[ok]; e=np.where((e<0).all(1)&(np.abs(e[:,0])>.6*dd[:,0]),-e.max(1),0)*1000; lm=LIM['hair'] if a_=='hair' or b_=='cap' else LIM['legs'] if a_[:3] in('leg','foo') else LIM['sleeves'] if a_[:7]==b_[:7]=='forearm' else LIM['self']; mm=float(e.max())
            if mm>lm and a_!='hair' and worst.get(('self',f'{a_} in {b_}'),[0])[0]<=lm and not really(P,a_,b_,A[ok][e>lm],mm/1000): note('apart',f'{a_} by {b_}',mm,f,1e9); continue
            note('self',f'{a_} in {b_}',mm,f,lm)
    return an['name'],nf,{'|'.join(k):[round(v[0],1),v[1],v[2],v[3]] for k,v in worst.items() if v[0]>.5}
def workers(n):   # as many as the free memory allows: swapping to disk is far slower than fewer workers
    k=max(1,os.cpu_count()-3)
    try:
        import ctypes; q=(ctypes.c_ulonglong*8)(); q[0]=64; ctypes.windll.kernel32.GlobalMemoryStatusEx(q); k=min(k,max(2,int((q[1]/2**30-1.5)/.5)))
    except Exception: pass
    return max(1,min(12,n,k))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--moves'); ap.add_argument('--json'); ap.add_argument('--every',type=int,default=1); ap.add_argument('--all',action='store_true'); ap.add_argument('--closet'); ap.add_argument('--wear',default='',help='garments from the closet file, e.g. Top_Tee,Bottom_Jeans,Shoes_Flats'); o=ap.parse_args(); A=Glb(o.glb).j['animations']; job=[(i,o.every) for i,a in enumerate(A) if not o.moves or a['name'] in o.moves.split(',')]; job.sort(key=lambda q:-len(A[q[0]].get('extras',{}).get('props',[]))); res={}; bad=0
    load(o.glb,o.closet,[q for q in o.wear.split(',') if q]); self_masks(); tucked(); g={k:globals()[k] for k in ('TUCK','G','MESH','PROP','REST','SM','TRI','LAB','NEARLEG')}
    with Pool(workers(len(job)),initializer=init,initargs=(g,)) as P:
        for n,nf,w in P.imap_unordered(clip,job): res[n]=dict(frames=nf,worst=w)
    for n in sorted(res):
        f={k:v for k,v in res[n]['worst'].items() if v[0]>v[3]}; bad+=bool(f); print(('FAIL ' if f else 'pass ')+n+(''.join(f'\n       {k.replace("|",": ")}  {v[0]} {"degrees" if k.startswith("hair|") else "mm deep"} at frame {v[1]}, wrong in {v[2]} of {res[n]["frames"]} frames' for k,v in sorted((res[n]['worst'] if o.all else f).items(),key=lambda q:-q[1][0]))))
    lf=loose_face()
    if lf<.97: bad+=1; print(f'FAIL model: skin around the mouth is only {lf*100:.0f} % tied to the head, so teeth and gums will come through it')
    for k,v in LONG.items(): bad+=1; print(f'FAIL model: a strand of {k} is {v*100:.0f} cm long in one piece')
    print(f'\n{len(res)-bad} of {len(res)} moves clean'); o.json and json.dump(res,open(o.json,'w'),indent=1); sys.exit(1 if bad else 0)

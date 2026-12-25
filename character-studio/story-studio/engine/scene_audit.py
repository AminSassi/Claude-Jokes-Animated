"""The strict check on a finished scene: every person against themselves, their clothes, each other, what they hold, the furniture, walls and floor, on every frame.
node engine/drive.mjs dump ID [every]  then  python engine/scene_audit.py ID [--json f]      (engine/audit.sh ID does both)"""
import sys,os,json,argparse,hashlib,pickle,tempfile,time,numpy as np
from multiprocessing import Pool; from scipy.spatial import cKDTree,ConvexHull; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import contact_audit as ca
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/renders/tmp/'; LIM=dict(ca.LIM); LIM.update(wall=5.0,other=3.0,othercloth=6.0,gap_feet=12.0,gap_seat=15.0,gap_hold=4.0,soft=30.0)
SOFT=('sofa','arm_chair','armchair','bed','pillow','cushion','couch'); STILL={'Stand','Talk','Point','Wave','ArmsFolded','ThumbsUp','No','Paper','Cup','Drink','Phone','CarryBox','Sit','SitTalk'}; SIT={'Sit','SitTalk'}
class Hard:   # one solid thing, in metres; signed distance: minus is inside
    def __init__(s,V,F):
        V=np.asarray(V,float); k=np.unique(np.round(V,5),axis=0,return_inverse=True); V=k[0]; F=k[1].ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; s.lo,s.hi=V.min(0),V.max(0); s.conv=[];s.grid=[];s.sheet=[]
        g=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),)*2),directed=False)[1]
        for c in np.unique(g[F[:,0]]):
            f=F[g[F[:,0]]==c]; v=V[np.unique(f)]; n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); l=np.linalg.norm(n,axis=1); ok=l>1e-12
            if ok.sum()<2: continue
            f=f[ok]; n=n[ok]/l[ok][:,None]; o=V[f[:,0]]; n=n if ((o*n).sum(1)*l[ok]).sum()>=0 else -n; _,_,vt=np.linalg.svd(v-v.mean(0),full_matrices=False); q=(v-v.mean(0))@vt.T; ext=np.ptp(q,axis=0)
            if ext.max()<.006: continue
            if ext.min()<.004:
                try: s.sheet.append((v.mean(0),vt,q.min(0),q.max(0),ConvexHull(q[:,:2]).equations))
                except Exception: pass
                continue
            if len(f)<6000 and len(v)<6000 and (v@n.T-(o*n).sum(1)).max()<.0012: h=np.unique(np.round(np.c_[n,(o*n).sum(1)],4),axis=0); s.conv.append((h[:,:3],h[:,3],v.min(0),v.max(0))); continue
            s.grid.append(s.mk(V[f]))
    def mk(s,T):
        lo,hi=T.min((0,1))-.02,T.max((0,1))+.02; h=max(.004,float(((hi-lo).prod()/1.6e6)**(1/3))); lo=lo+np.array([.00137,.00091,.00173])*h/.004; m=np.ceil((hi-lo)/h).astype(int)+1; vote=np.zeros(m,np.int8)
        for k in range(3):   # is a point inside: count the walls in a straight line, three directions, majority decides
            a,b=[q for q in range(3) if q!=k]; A=(T[:,:,[a,b]]-lo[[a,b]])/h; i0=np.maximum(0,np.ceil(A.min(1))).astype(int); i1=np.minimum(m[[a,b]]-1,np.floor(A.max(1))).astype(int); nn=np.maximum(0,i1-i0+1); c=nn.prod(1); C=np.zeros((m[a],m[b],m[k]+1),np.int32); cs=np.r_[0,np.cumsum(c)]; at=0
            while at<len(T):
                e=max(at+1,int(np.searchsorted(cs,cs[at]+4e6,'right'))-1); idx=np.repeat(np.arange(at,e),c[at:e])
                if len(idx):
                    r=np.arange(len(idx))-(cs[idx]-cs[at]); u=i0[idx,0]+r//nn[idx,1]; w=i0[idx,1]+r%nn[idx,1]; P=A[idx]; d=(P[:,1,0]-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,2,0]-P[:,0,0])*(P[:,1,1]-P[:,0,1]); g=np.abs(d)>1e-12; idx,u,w,P,d=idx[g],u[g],w[g],P[g],d[g]
                    x=((u-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,2,0]-P[:,0,0])*(w-P[:,0,1]))/d; y=((P[:,1,0]-P[:,0,0])*(w-P[:,0,1])-(u-P[:,0,0])*(P[:,1,1]-P[:,0,1]))/d; g=(x>=0)&(y>=0)&(x+y<=1); z=(T[idx[g],0,k]*(1-x[g]-y[g])+T[idx[g],1,k]*x[g]+T[idx[g],2,k]*y[g]-lo[k])/h; np.add.at(C,(u[g],w[g],np.clip(np.ceil(z),0,m[k]).astype(int)),1)
                at=e
            vote+=np.moveaxis((np.cumsum(C,2)[:,:,:m[k]]%2).astype(np.int8),2,k)
        rng=np.random.default_rng(1); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; n=int(min(1.5e6,max(4e4,ar.sum()/.0025**2*2))); i=rng.choice(len(T),n,p=ar/ar.sum()); u,w=rng.random((2,n)); fl=u+w>1; u[fl],w[fl]=1-u[fl],1-w[fl]; P=T[i,0]+u[:,None]*(T[i,1]-T[i,0])+w[:,None]*(T[i,2]-T[i,0]); K=cKDTree(np.r_[P,T.reshape(-1,3)],balanced_tree=False,compact_nodes=False)
        ins=vote>=2; G=np.stack(np.meshgrid(*[np.arange(q) for q in m],indexing='ij'),-1).reshape(-1,3)*h+lo; d=np.minimum(K.query(G,distance_upper_bound=.04,workers=4)[0],.15); j=ins.ravel()&(d>=.04); d[j]=K.query(G[j],workers=4)[0]; d=d.reshape(m); return lo,h,m,np.where(ins,-d,d).astype(np.float32)
    def sd(s,p):
        r=np.full(len(p),.15)
        for n,d,lo,hi in s.conv:
            i=np.nonzero(((p>lo-.03)&(p<hi+.03)).all(1))[0]
            for k in range(0,len(i),4000): j=i[k:k+4000]; r[j]=np.minimum(r[j],(p[j]@n.T-d).max(1))
        for lo,h,m,D in s.grid:
            q=(p-lo)/h; i=np.nonzero(((q>=0)&(q<m-1.001)).all(1))[0]
            if len(i):
                k=q[i].astype(int); f=q[i]-k; v=0
                for a in (0,1):
                    for b in (0,1):
                        for c in (0,1): v=v+D[k[:,0]+a,k[:,1]+b,k[:,2]+c]*abs(1-a-f[:,0])*abs(1-b-f[:,1])*abs(1-c-f[:,2])
                r[i]=np.minimum(r[i],v)
        return r
    def flat(s,p):   # how far from a thin sheet
        r=np.full(len(p),.15)
        for c,vt,lo,hi,eq in s.sheet: q=(p-c)@vt.T; r=np.minimum(r,np.sqrt((np.maximum(0,np.maximum(lo-q,q-hi))**2).sum(1)))
        return r
    pierce=ca.Solid.pierce
def hard(a):
    V,F=a; d=os.path.join(tempfile.gettempdir(),'contact_audit'); os.makedirs(d,exist_ok=True); p=os.path.join(d,'h3_'+hashlib.md5(np.round(V,4).tobytes()+F.tobytes()).hexdigest()+'.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    S=Hard(V,F); pickle.dump(S,open(p+str(os.getpid()),'wb')); os.replace(p+str(os.getpid()),p); return S
TY=dict(Float32Array=np.float32,Uint32Array=np.uint32,Uint16Array=np.uint16)
def arr(B,r): return np.frombuffer(B,TY[r[2]],r[1],r[0])
def person(B,a):   # the same preparation as the studio check
    by={}
    for m in a['meshes']:
        if m['name'].startswith(('Eye','Teeth','Tongue','Lash','Brow','Stud','Skin_Neck','Skin_Wrists','Skin_Ankles')): continue
        by.setdefault('Hair' if m['name'].startswith('Hair') else m['name'],[]).append(m)
    MESH=[]; names=a['bones']
    for nm,ms in by.items():
        V=[];F=[];Jt=[];W=[];Nr=[];o=0; ref=ms[0]['joints']; ib=arr(B,ms[0]['ib']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        for m in ms:
            v=arr(B,m['pos']).reshape(-1,3).astype(float); bm=np.array(m['bm']).reshape(4,4).T; v=v@bm[:3,:3].T+bm[:3,3]; re=np.array([ref.index(j) if j in ref else 0 for j in m['joints']]); V.append(v); F.append(arr(B,m['ix']).reshape(-1,3).astype(int)+o); o+=len(v); Jt.append(re[arr(B,m['si']).reshape(-1,4)]); W.append(arr(B,m['sw']).reshape(-1,4).astype(float)); Nr.append(arr(B,m['nor']).reshape(-1,3).astype(float))
        V,F,Jt,W,Nr=[np.concatenate(q) for q in (V,F,Jt,W,Nr)]; jn=[names[j] for j in ref]; pj=[ca.part(q) for q in jn]; dom=Jt[np.arange(len(V)),W.argmax(1)]; lab=np.array([pj[k] for k in dom]).astype('U12')
        k_,iv=np.unique(np.round(V/(.003 if nm=='Body' else .006)).astype(int),axis=0,return_index=True,return_inverse=True)[1:]; rep=k_[iv.ravel()]
        if nm!='Hair': ws=[sum(W[:,c]*np.isin(Jt[:,c],[k for k,q in enumerate(pj) if q==l_]) for c in range(4)) for l_ in ('legL','legR')]; lab=np.where((ws[0]>.12)&(ws[1]>.12),'torso',lab)
        else: lab=np.where(lab=='head','cap',lab)
        e=None; hx=np.nonzero(np.char.startswith(lab,'hand'))[0] if nm=='Body' else np.zeros(0,int)
        if len(hx): hv=np.zeros(len(V),bool); hv[hx]=True; f_=F[hv[F].all(1)]; e=np.unique(np.sort(np.concatenate([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]),axis=1),axis=0)
        k_=np.unique(np.r_[k_,hx]); rep[hx]=hx; rm=-np.ones(len(V),int); rm[k_]=np.arange(len(k_)); tri=rm[rep[F]]; tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]; e=rm[e] if e is not None else None
        V,Jt,W,Nr,lab,dom=V[k_],Jt[k_],W[k_],Nr[k_],lab[k_],dom[k_]; MESH.append(dict(tri=tri,name=nm,V=np.c_[V,np.ones(len(V))],J=Jt,W=W/W.sum(1)[:,None],N=Nr,lab=lab,joints=ref,ib=ib,keep=np.arange(len(V)),E=e,jn=np.array([jn[k] for k in dom]),sp=[[(jj,np.nonzero((Jt[:,c]==jj)&(W[:,c]>0))[0]) for jj in np.unique(Jt[W[:,c]>0,c])] for c in range(4)]))
    b=next(m for m in MESH if m['name']=='Body'); rest={j:np.eye(4) for j in range(len(names))}; rest.update({j:np.linalg.inv(b['ib'][i]) for i,j in enumerate(b['joints'])}); ca.MESH=MESH; ca.REST=ca.pose(rest); ca.self_masks(); ca.tucked()
    return dict(MESH=MESH,REST=ca.REST,SM=ca.SM,TRI=ca.TRI,LAB=ca.LAB,NEARLEG=ca.NEARLEG,TUCK=ca.TUCK,bones=names,hair=[sorted([i for i,n in enumerate(names) if n[:-1]==c],key=lambda i:names[i]) for c in sorted({n[:-1] for n in names if n.startswith('hair')})] if any(ca.part(q)=='hair' for m in MESH if m['name']=='Hair' for q in np.unique(m['jn'])) else [],name=[q for m in MESH for q in [m['name']]*len(m['V'])])
def init(id_,A_,H_,sol_):
    global J,B,A,H,SOL; J=json.load(open(R+id_+'.json')); B=np.memmap(R+id_+'.bin',np.uint8,'r'); A=A_; H={}; SOL=sol_; H['files']=H_
def solid_of(i):
    if i not in H: H[i]=hard(tuple(SOL[i][:2]))
    return H[i]
def frame(k):
    fr=J['frames'][k]; out=[]; sm=np.array(arr(B,fr['sm']),float).reshape(-1,4,4).transpose(0,2,1); T={}
    def note(kind,what,mm,lim): 
        if mm>.5: out.append((kind,what,float(mm),lim))
    for n,q in fr['act'].items():
        P_=A[n]; W=np.array(arr(B,q['m']),float).reshape(-1,4,4).transpose(0,2,1); ca.MESH=P_['MESH']; Z=ca.pose(W); P=np.concatenate([p for p,_ in Z]); N=np.concatenate([m for _,m in Z]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; T[n]=(P,N,P_['LAB'],Z)
        L=P_['LAB']; y=P[:,1]; note(n,'under the floor',-y.min()*1000,LIM['floor'])
        for c in P_['hair']:
            d=np.array([W[i][:3,1]/np.linalg.norm(W[i][:3,1]) for i in c])
            if len(d)>1: a=float(np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))).max()); a>LIM['kink'] and out.append((n,'hair folded (degrees)',a,LIM['kink']))
        for w in J['walls'][fr['set']]:   # nobody through a wall, doorways and windows are open
            d=(P-w['p'])@np.array(w['n']); i=np.nonzero((d<-.001)&(d>-.4))[0]
            if len(i):
                u=(P[i]-w['p'])@np.array([np.cos(w['r']),0,-np.sin(w['r'])]); v=P[i,1]; ok=(np.abs(u)<w['L']/2)&(v<w['h'])
                for x,y0,ww,hh in w['holes']: ok&=~((np.abs(u-x)<ww/2)&(v>y0)&(v<y0+hh))
                if ok.any(): note(n,'through the wall',-d[i][ok].min()*1000,LIM['wall'])
        names=np.array(P_['name']); body=names=='Body'; hr=names=='Hair'; seat=9.; hold={}; under=y.min()
        lo,hi=P.min(0)-.02,P.max(0)+.02
        for si,M in zip(fr['sol'],sm):
            s=J['solids'][si]; V,F,M0i,slo,shi=SOL[si]; D=M@M0i; I=np.linalg.inv(D); c=np.array(np.meshgrid(*zip(slo,shi))).reshape(3,-1).T@D[:3,:3].T+D[:3,3]
            if (c.min(0)>hi).any() or (c.max(0)<lo).any(): continue
            own=s['by']==n; worn=s['by'] and not s['prop']; S=solid_of(si); q_=P@I[:3,:3].T+I[:3,3]; near=((q_>S.lo-.02)&(q_<S.hi+.02)).all(1)
            if worn and own: near&=np.char.startswith(L,'hand')|np.char.startswith(L,'forearm')
            if not near.any(): continue
            d=S.sd(q_[near])*1000; l=L[near]; b_=body[near]; h_=hr[near]; soft=s['soft']*1. if s['soft'] else LIM['soft'] if any(w in s['name'].lower() for w in SOFT) else 0; nm=('own ' if own else '')+(s['prop'] or s['name'])
            if s['prop'] and own: d0=d; d=np.minimum(d,S.flat(q_[near])*1000) if S.sheet else d; hold[s['prop']]=min(hold.get(s['prop'],9e9),d[np.char.startswith(l,'hand')].min(initial=9e9),d[np.isin(l,['torso','legL','legR'])].min(initial=9e9) if s['prop'] in('Chair','Box','Crate') else 9e9); d=d0
            if q['clip'] in SIT: seat=min(seat,d[np.isin(l,['torso','legL','legR'])].min(initial=9e9)/1000)
            for u in np.unique(l[d<-.3]):
                for is_b in (True,False):
                    g=(l==u)&(b_==is_b)
                    if not g.any() or (dm:=-d[g].min())<=.3: continue
                    lim=LIM['hair'] if (h_&g).any() and not is_b else LIM['hand'] if is_b else LIM['cloth']; lim=max(lim,soft) if u[:4]!='hand' else max(lim,min(soft,8)); note(n,f'{u}{" (skin)" if is_b else ""} in {nm}',dm,lim)
            if S.sheet:
                for m,(p,_) in zip(P_['MESH'],Z):
                    if m['E'] is not None:
                        for d_,u in S.pierce(p@I[:3,:3].T+I[:3,3],m['E'],m['jn']): note(n,f'{nm} pierced by {u}',d_*1000,LIM['hand'])
        for p_,g in hold.items(): g>LIM['gap_hold'] and g<1e4 and out.append((n,f'{p_} floats next to the hand',g,LIM['gap_hold']))
        if q['clip'] in SIT and not q['air'] and seat*1000>LIM['gap_seat']: out.append((n,'sits in the air',min(seat*1000,999.),LIM['gap_seat']))
        if q['clip'] in STILL and not q['lie'] and not q['air'] and not q['y']: note(n,'feet above the floor',under*1000,LIM['gap_feet'])
        for a_,b_,ia,ib in P_['TUCK']:
            X,Y,M=Z[a_][0][ia],Z[b_][0][ib],Z[b_][1][ib]; M=M/np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None]; d,i=cKDTree(Y).query(X,k=4,distance_upper_bound=.03); ok=np.isfinite(d).all(1)
            if ok.any(): e=((X[ok][:,None]-Y[i[ok]])*M[i[ok]]).sum(2).min(1); note(n,f'{P_["MESH"][a_]["name"]} through {P_["MESH"][b_]["name"]}',np.maximum(e,0).max()*1000,LIM['tuck'])
        K={}; ca.TRI,ca.LAB,ca.NEARLEG=P_['TRI'],L,P_['NEARLEG']
        for (a_,b_),s in zip(ca.PAIRS,P_['SM']):
            if s is None: continue
            ia,ib=s; X=P[ia]; l_,h2=P[ib].min(0)-.01,P[ib].max(0)+.01; X=X[((X>l_)&(X<h2)).all(1)]
            if not len(X): continue
            K.setdefault(b_,cKDTree(P[ib])); d,i=K[b_].query(X,k=3,distance_upper_bound=.05); ok=np.isfinite(d).all(1)
            if not ok.any(): continue
            e=((X[ok][:,None]-P[ib][i[ok]])*N[ib][i[ok]]).sum(2); dd=d[ok]; e=np.where((e<0).all(1)&(np.abs(e[:,0])>.6*dd[:,0]),-e.max(1),0)*1000; lm=LIM['hair'] if a_=='hair' or b_=='cap' else LIM['legs'] if a_[:3] in('leg','foo') else LIM['sleeves'] if a_[:7]==b_[:7]=='forearm' else LIM['self']; mm=float(e.max())
            if mm>lm and a_!='hair' and not ca.really(P,a_,b_,X[ok][e>lm],mm/1000): continue
            note(n,f'{a_} in own {b_}',mm,lm)
    ns=list(T)
    for x in ns:   # one person in another
        for z in ns:
            if x==z: continue
            (P,N,L,_),(Q,M,K_,_)=T[x],T[z]; lo,hi=Q.min(0)-.01,Q.max(0)+.01; i=np.nonzero(((P>lo)&(P<hi)).all(1))[0]
            if not len(i): continue
            d,j=cKDTree(Q).query(P[i],k=3,distance_upper_bound=.06); ok=np.isfinite(d).all(1)
            if not ok.any(): continue
            i,d,j=i[ok],d[ok],j[ok]; e=((P[i][:,None]-Q[j])*M[j]).sum(2); e=np.where((e<0).all(1)&(np.abs(e[:,0])>.6*d[:,0]),-e.max(1),0)*1000
            for u in np.unique(L[i][e>.5]):
                if fr['kiss'] and u in('head','cap','neck','hair'): continue
                g=L[i]==u; mm=e[g].max(); lim=LIM['hair'] if u in('cap','hair') else LIM['other'] if u[:4]=='hand' else LIM['othercloth']; b_=K_[j[g][e[g].argmax(),0]]
                if mm>lim:   # do the surfaces really cross?
                    pt=P[i[g]][e[g]>lim]; m=max(.10,3*mm/1000); o=len(P); PP=np.r_[P,Q]; t1=A[x]['TRI']; t1=t1[(L[t1]==u).all(1)]; t2=A[z]['TRI']; kd=cKDTree(pt); t1=t1[kd.query(P[t1[:,0]],distance_upper_bound=m)[0]<m]; t2=t2[kd.query(Q[t2[:,0]],distance_upper_bound=m)[0]<m]
                    if not len(t1) or not len(t2) or not ca.cross(PP,t1,t2+o): continue
                note(x,f'{u} in {z}\'s {b_}',mm,lim)
    return fr['f'],fr['shot'],out
def prep_(a): hard(a)
def run(id_,out=None):
    t0=time.time(); J=json.load(open(R+id_+'.json')); B=np.memmap(R+id_+'.bin',np.uint8,'r'); A={n:person(B,a) for n,a in J['actors'].items()}; SOL={}
    for fr in J['frames']:
        sm=None
        for k,i in enumerate(fr['sol']):
            if i in SOL: continue
            sm=arr(B,fr['sm']).reshape(-1,4,4).transpose(0,2,1).astype(float) if sm is None else sm; g=J['geos'][J['solids'][i]['geo']]; M=sm[k]; V=arr(B,g['pos']).reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3]; SOL[i]=(V,arr(B,g['ix']).reshape(-1,3).astype(int),np.linalg.inv(M),V.min(0),V.max(0))
    # prepare what somebody comes near, big things one at a time
    box={}
    for fr in J['frames']:
        for n,q in fr['act'].items(): c=arr(B,q['m']).reshape(-1,4,4)[:,3,:3]; lo,hi=c.min(0)-.25,c.max(0)+.25; b=box.setdefault((n,fr['shot']),[lo,hi]); b[0]=np.minimum(b[0],lo); b[1]=np.maximum(b[1],hi)
    near=[i for i,s in SOL.items() if J['solids'][i]['by'] or any((s[3]<b[1]).all() and (s[4]>b[0]).all() for b in box.values())]; 
    with Pool(4) as P: P.map(prep_,[(SOL[i][0],SOL[i][1]) for i in sorted(near,key=lambda i:-len(SOL[i][1]))],chunksize=1)
    t1=time.time()
    n=len(J['frames']); res={}; shots=set()
    with Pool(min(ca.workers(n),n),initializer=init,initargs=(id_,A,None,SOL)) as P:
        for f,sh,o in P.imap_unordered(frame,range(n),chunksize=max(1,min(8,n//40))):
            shots.add(sh)
            for who,what,mm,lim in o:
                r=res.setdefault((sh,who,what),[0,0,0,lim]); r[2]+=mm>lim
                if mm>r[0]: r[0],r[1]=mm,f
    bad=[(k,v) for k,v in sorted(res.items()) if v[0]>v[3]]
    for (sh,who,what),v in bad: print(f'FAIL shot {sh}: {who}: {what}  {v[0]:.1f} (limit {v[3]:g}) worst at {v[1]/30:.2f} s, wrong in {v[2]} frames')
    b={k[0] for k,_ in bad}; print(f'{len(shots)-len(b)} of {len(shots)} shots clean, {n} frames, {len(near)} solid things near people  [prepare {t1-t0:.0f} s, check {time.time()-t1:.0f} s]')
    json.dump([dict(shot=k[0],who=k[1],what=k[2],mm=round(float(v[0]),1),t=round(v[1]/30,2),frames=int(v[2]),limit=float(v[3])) for k,v in sorted(res.items())],open(out or R+id_+'_audit.json','w'),indent=0); return bad
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('--json'); o=a.parse_args(); sys.exit(1 if run(o.id,o.json) else 0)

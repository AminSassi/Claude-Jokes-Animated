# Face shapes: real facial motion transferred onto his face by a landmark warp; eyelids close round the real eyeball; teeth and tongue inside.
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
out=sys.argv[-1]; S='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad'; Z=np.load(S+'/jface.npz'); E=json.load(open(out+'/joints.json'))['eyes']; E={k:np.array(v) for k,v in E.items()}
B=bpy.data.objects['Body']; me=B.data; co=vco(me); fs=np.empty(len(me.polygons),int); me.attributes['fset'].data.foreach_get('value',fs); lab=np.zeros(len(co),int); eyeset=np.zeros(len(co),bool)
for p in me.polygons:
    if fs[p.index] in (7,8): lab[list(p.vertices)]=1 if fs[p.index]==7 else -1
    if fs[p.index] in (2,3): eyeset[list(p.vertices)]=True
jb=Z['base']; hv=np.unique(Z['head']); jaw=Z['jaw']; JE=Z['CC_Base_Eye']; je={s:JE[(JE[:,0]>0) if s=='L' else (JE[:,0]<0)].mean(0) for s in 'LR'}; print('INFO x jake eyes',je['L'].round(4))
# landmarks (theirs -> ours): eyes, nose, lips, chin, cheeks, ears
tb=BVHTree.FromPolygons(jb.tolist(),Z['head'].tolist()); ob=BVHTree.FromPolygons(co.tolist(),[tuple(p.vertices) for p in me.polygons]); front=lambda b,x,z:(lambda h:h[0].y if h[0] else None)(b.ray_cast(Vector((x,-.6,z)),Vector((0,1,0))))
LJ=[];LO=[]
def lm(xj,zj,xo,zo):
    for q in ((1,-1) if xj else (1,)): LJ.append([q*xj,front(tb,q*xj,zj),zj]); LO.append([q*xo,front(ob,q*xo,zo),zo])
for s in 'LR': LJ.append(je[s]); LO.append(E[s])
for a,b in ((1.498,1.608),(1.488,1.592),(1.476,1.574),(1.470,1.568),(1.467,1.561),(1.458,1.547),(1.444,1.531),(1.520,1.620),(1.545,1.645),(1.575,1.677),(1.605,1.709)): lm(0,a,0,b)
lm(.0255,1.4715,.0290,1.5682); lm(.012,1.471,.0135,1.5682); lm(.030,1.500,.0325,1.600); lm(.045,1.500,.048,1.600); lm(.040,1.460,.043,1.553); lm(.022,1.440,.024,1.530); lm(.031,1.570,.0343,1.671); lm(.052,1.556,.056,1.657); lm(.016,1.488,.0185,1.592); lm(.055,1.530,.059,1.630)
LJ,LO=np.array(LJ),np.array(LO); U=lambda r:r
def tps(P,Q):
    n=len(P); K=np.linalg.norm(P[:,None]-P[None],axis=2)+np.eye(n)*2e-4; A=np.zeros((n+4,n+4)); A[:n,:n]=K; A[:n,n]=1; A[:n,n+1:]=P; A[n,:n]=1; A[n+1:,:n]=P.T; C=np.linalg.solve(A,np.r_[Q,np.zeros((4,3))]); return lambda X:np.linalg.norm(X[:,None]-P[None],axis=2)@C[:n]+C[n]+X@C[n+1:]
f=tps(LJ,LO); jw=f(jb[hv]); print('INFO x landmark error mm',(np.linalg.norm(f(LJ)-LO,axis=1).max()*1000).round(2)); L=1.06
# which points of Jake belong to the lower lip side
jl=np.where((np.abs(jb[hv,0])<.0262)&(jb[hv,2]>1.445)&(jb[hv,2]<1.492)&(jb[hv,1]<.03),np.where(Z['k_Mouth_Open'][hv,2]-0*jaw[hv]<-.0052,-1,1),0)
mu=(np.abs(jb[hv,0])<.0255); print('INFO x jaw weight on lower/upper lips',jaw[hv][(jl==-1)].mean().round(2),jaw[hv][(jl==1)].mean().round(2))
head=np.nonzero(co[:,2]>1.47)[0]; X=co[head]; xl=np.abs(X[:,0])<.0290; near=xl&(X[:,2]>1.535)&(X[:,2]<1.60)&(X[:,1]<-.10); side=np.where(near,np.where(lab[head]!=0,lab[head],np.where(X[:,2]>1.568,1,-1)),0)
kd={}
for q in (1,-1,0):
    i=np.nonzero(jl==q)[0] if q else np.arange(len(hv)); k=KDTree(len(i)); [k.insert(Vector(jw[a]),int(a)) for a in i]; k.balance(); kd[q]=k
IDX=np.zeros((len(X),8),int); WW=np.zeros((len(X),8))
for a,p in enumerate(X):
    r=kd[side[a]].find_n(Vector(p),8); d=np.array([x[2] for x in r]); IDX[a]=[x[1] for x in r]; w=1/(d+.0008)**2; WW[a]=w/w.sum()
def field(D): return np.einsum('ij,ijk->ik',WW,D[hv][IDX])
# smooth the transferred fields a little over the surface (keeps lips separate because they are separate surfaces)
hi=-np.ones(len(co),int); hi[head]=np.arange(len(head)); ed=np.array([e.vertices[:] for e in me.edges]); ed=hi[ed]; ed=ed[(ed>=0).all(1)]; deg=np.bincount(ed.ravel(),minlength=len(head)).astype(float)
def smooth(D,n=10):
    for _ in range(n):
        A=np.zeros_like(D); np.add.at(A,ed[:,0],D[ed[:,1]]); np.add.at(A,ed[:,1],D[ed[:,0]]); D=D*.4+.6*A/np.maximum(deg,1)[:,None]
    return D
fade=np.clip((X[:,2]-1.475)/.02,0,1)[:,None]*np.clip((.03-X[:,1])/.05,0,1)[:,None]; notear=(~((np.abs(X[:,0])>.066)&(X[:,1]>-.075)))[:,None]
get=lambda *ks:smooth(field(sum(Z['k_'+k]*w for k,w in ks))*L*fade*notear)
jwt=smooth(np.einsum('ij,ij->i',WW,jaw[hv][IDX])[:,None],12)*fade; piv=np.array([0,-.079,1.580]); 
def jawrot(P,deg): a=math.radians(deg); R=np.array(Matrix.Rotation(a,3,'X')); return (P-piv)@R.T+piv-P
def chk(d): return d
test=jawrot(np.array([[0,-.16,1.55]]),10)[0]; sg=1 if test[2]<0 else -1; JD=lambda P,deg:jawrot(P,sg*deg)
# jaw weight on the lips themselves: full in the middle of the lower lip, meeting the upper lip smoothly at the corners
CX=.0305; q_=np.clip(np.abs(X[:,0])/CX,0,1); wl_=.40+.60*np.sqrt(np.clip(1-q_**2.2,0,1)); wu_=.40*q_**5; lb=lab[head]; hard=lb!=0; tgt=np.where(lb<0,wl_,wu_)[:,None]; jwt=np.where(hard[:,None],tgt,jwt); bandm=(~hard)&(np.abs(X[:,0])<.045)&(X[:,2]>1.535)&(X[:,2]<1.60)&(X[:,1]<-.09)
for _ in range(60): J2=smooth(jwt,1); jwt=np.where(bandm[:,None],J2,jwt)
KEYS={}
KEYS['jawOpen']=JD(X,13)*jwt
# close the resting mouth: how far must the jaw lift until the lips meet
F_=[tuple(p.vertices) for p in me.polygons]
def gap(a):
    c2=co.copy(); c2[head]=X-a*KEYS['jawOpen']; b=BVHTree.FromPolygons(c2.tolist(),F_); m=0
    for x in np.linspace(-.022,.022,9): m=max(m,sum((lambda h:h[0] is None or h[0].y>-.140)(b.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))) for z in np.arange(1.555,1.585,.0002))*.2)
    return m
gs=[(a,gap(a)) for a in np.arange(0,.21,.02)]; ga=next((a for a,g_ in gs if g_<=.2),min(gs,key=lambda t:t[1])[0]); print('INFO x mouth gap mm by lift',[(round(a,2),round(g_,1)) for a,g_ in gs],'use',round(ga,2)); X=X-ga*KEYS['jawOpen']; co[head]=X; setco(me,co); ob=BVHTree.FromPolygons(co.tolist(),F_)

KEYS['smile']=get(('Mouth_Smile',1.),('Cheek_Raise_L',.45),('Cheek_Raise_R',.45)); KEYS['frown']=get(('Mouth_Frown',1.),); KEYS['mouthO']=get(('Tight_O',.85)); KEYS['mouthWide']=get(('Wide',1.)); KEYS['mouthPress']=get(('Explosive',1.)); KEYS['mouthF']=get(('Dental_Lip',1.)); KEYS['lipsOpen']=get(('Lip_Open',1.)); KEYS['browUp']=get(('Brow_Raise_L',1.),('Brow_Raise_R',1.)); KEYS['browDown']=get(('Brow_Drop_L',1.),('Brow_Drop_R',1.)); KEYS['browSad']=get(('Brow_Raise_Inner_L',1.),('Brow_Raise_Inner_R',1.)); 
# eyelids: find the opening by looking at which rays from the front reach the eyeball first
def lids(s):
    e=bpy.data.objects['Eye_'+s]; eb=BVHTree.FromPolygons([tuple(e.matrix_world@v.co) for v in e.data.vertices],[p.vertices[:] for p in e.data.polygons]); xs=np.linspace(-.019,.019,77); up=[];lo=[];ok=[];zu=[];zl=[]
    for x in xs:
        z=[]
        for q in np.arange(-.010,.010,.0002):
            o=Vector((E[s][0]+x,-.4,E[s][2]+q)); a=eb.ray_cast(o,Vector((0,1,0))); b=ob.ray_cast(o,Vector((0,1,0)))
            if a[0] and (not b[0] or a[0].y<b[0].y): z.append((q,a[0].y-E[s][1]))
        if len(z)>2: ok.append(x); up.append(math.atan2(z[-1][0],-z[-1][1])); lo.append(math.atan2(z[0][0],-z[0][1])); zu.append(z[-1][0]); zl.append(z[0][0])
    print('INFO x lid',s,'opening width mm',round((ok[-1]-ok[0])*1000,1),'angle deg up/low mid',round(math.degrees(up[len(up)//2]),1),round(math.degrees(lo[len(lo)//2]),1)); k=np.ones(5)/5; pad=lambda v:np.convolve(np.pad(v,2,'edge'),k,'valid'); return np.array(ok),pad(np.array(up)),pad(np.array(lo)),pad(np.array(zu)),pad(np.array(zl)),eb
LID={s:lids(s) for s in 'LR'}
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def eyeR(s,d):   # eyeball radius along directions
    eb=LID[s][5]; o=Vector(E[s]); R=np.full(len(d),.0118)
    for i,v in enumerate(d):
        h=eb.ray_cast(o+Vector(v)*.03,Vector(-v)); 
        if h[0]: R[i]=(h[0]-o).length
    return R
def blink(P,s,amt=1.,thick=None):
    xs,up,lo,zu,zl,_=LID[s]; r=P-E[s]; x=np.clip(r[:,0],xs[0],xs[-1]); u=np.interp(x,xs,up); l=np.interp(x,xs,lo); ZU=np.interp(x,xs,zu); ZL=np.interp(x,xs,zl); ph=np.arctan2(r[:,2],-r[:,1]); rad=np.hypot(r[:,1],r[:,2]); R3=np.linalg.norm(r,axis=1)
    edge=ss(1-np.abs(r[:,0]-x)/.008); upv=ph>(u+l)/2; reg=(R3<.034)&(r[:,1]<.002); wu=ss(1-(r[:,2]-ZU)/.0135)*ss(1-(ph-u)/math.radians(62)); wl=ss(1-(ZL-r[:,2])/.0075); close=l+(u-l)*.16
    w=np.where(upv,wu,wl)*edge*reg; dph=np.where(upv,-(u-close),(close-l)*.95)*w*amt; n=ph+dph; q=np.c_[r[:,0],-np.cos(n)*rad,np.sin(n)*rad]
    act=np.nonzero((w>.02)&(R3<.026))[0]
    if len(act):   # never inside the eyeball; the lid keeps its own thickness over it
        d0=r[act]/R3[act][:,None]; L1=np.linalg.norm(q[act],axis=1); d1=q[act]/L1[:,None]; clear=np.maximum(R3[act]-eyeR(s,d0),.0006); need=eyeR(s,d1)+np.minimum(clear,.0040); L2=np.where(L1<need,need,L1); q[act]=d1*(L1+(L2-L1)*ss(w[act]*2.5))[:,None]
    return q-r
for s in 'LR': KEYS['blink'+s]=blink(X,s); KEYS['lidArc'+s]=blink(X,s,.5)-.5*KEYS['blink'+s]   # weight 4t(1-t) while blinking
KEYS['eyeWide']=sum(blink(X,s,-.22) for s in 'LR'); KEYS['squint']=sum(blink(X,s,.38) for s in 'LR')+get(('Cheek_Raise_L',.6),('Cheek_Raise_R',.6))
for k,d in KEYS.items(): m=np.linalg.norm(d,axis=1); i=m.argmax(); print('INFO x key',k,'max mm',round(m.max()*1000,1),'at',X[i].round(3))
def addkeys(o,D):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    b=vco(o.data)
    for k,d in D.items():
        kb=o.shape_key_add(name=k); kb.data.foreach_set('co',(b+d).ravel()); kb.value=0
def full(d): a=np.zeros_like(co); a[head]=d; return a
addkeys(B,{k:full(d) for k,d in KEYS.items()})
# brows and lashes ride on the skin; lashes also turn with the lids
hk=KDTree(len(X)); [hk.insert(Vector(p),i) for i,p in enumerate(X) if X[i,1]<-.08]; hk.balance()
for n in ('Brows','Lashes'):
    o=bpy.data.objects[n]; P=vco(o.data); idx=np.array([[r[1] for r in hk.find_n(Vector(p),6)] for p in P]); D={}
    for k,d in KEYS.items():
        q=d[idx].mean(1)
        if n=='Lashes' and (k.startswith('blink') or k.startswith('lidArc') or k in ('eyeWide','squint')):
            q=np.zeros_like(P); 
            for s in 'LR':
                if k[-1] in 'LR' and k[-1]!=s: continue
                amt={'eyeWide':-.22,'squint':.38}.get(k,1.); sel=(P[:,0]>0) if s=='L' else (P[:,0]<0); xs,up,lo=LID[s][:3]; r=P[sel]-E[s]; x=np.clip(r[:,0],xs[0],xs[-1]); u=np.interp(x,xs,up); l=np.interp(x,xs,lo); ph=np.arctan2(r[:,2],-r[:,1]); rad=np.hypot(r[:,1],r[:,2]); c=l+(u-l)*.16; isu=ph>(u+l)/2; ed_=ss(1-np.abs(r[:,0]-x)/.008)
                def turn(a): m=ph+np.where(isu,-(u-c),(c-l)*.95)*a*ed_; e_=.0009*np.clip(a,0,1); return np.c_[0*m,-np.cos(m)*(rad+e_)-r[:,1],np.sin(m)*(rad+e_)-r[:,2]]
                q[sel]=turn(.5)-.5*turn(1.) if k.startswith('lidArc') else turn(amt)
        if np.abs(q).max()>2e-5: D[k]=q
    addkeys(o,D)
# teeth and tongue
have=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='C:/Users/ma267/Downloads/Randoms/3D Assets/characters/Jake.glb'); new=[o for o in bpy.data.objects if o not in have]; rig=bpy.data.objects['Rig']
for n,nm in (('CC_Base_Teeth','Teeth'),('CC_Base_Tongue','Tongue')):
    o=[q for q in new if q.name.split('.')[0]==n][0]; new.remove(o); 
    if o.data.shape_keys: o.shape_key_clear()
    P=Z[n]; T_=np.array([0,-.1614,1.568])+(P-np.array([0,-.0427,1.470]))*np.array([.86,1.0,.96]); T_[:,1]+=.0050; o.parent=rig; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_world=Matrix.Identity(4); o.modifiers.clear(); setco(o.data,T_); o.vertex_groups.clear(); gr=o.vertex_groups.new(name='head'); gr.add(list(range(len(T_))),1,'REPLACE'); o.modifiers.new('Armature','ARMATURE').object=rig; o.name=nm; 
    mi=np.zeros(len(T_),bool)
    for p in o.data.polygons:
        if n=='CC_Base_Tongue' or 'Lower' in o.data.materials[p.material_index].name: mi[list(p.vertices)]=True
    addkeys(o,{'jawOpen':JD(T_,11.2)*mi[:,None]*(1 if nm=='Teeth' else .95)})
    for m in o.data.materials:
        for x in m.node_tree.nodes:
            if x.type=='TEX_IMAGE' and x.image and max(x.image.size)>512: x.image.scale(512,512)
        for l in list(m.node_tree.links):
            if l.to_socket.name in ('Normal','Emission Color','Alpha'): m.node_tree.links.remove(l)
for o in new: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out+'/s3d.blend',compress=True)
def setk(**v):
    for n in ('Body','Brows','Lashes','Teeth','Tongue'):
        for kb in bpy.data.objects[n].data.shape_keys.key_blocks[1:]: kb.value=v.get(kb.name,0)
c=studio((330,400),12); LOOK=[dict(),dict(blinkL=1,blinkR=1),dict(blinkL=.5,blinkR=.5,lidArcL=1,lidArcR=1),dict(smile=1),dict(jawOpen=1),dict(jawOpen=.55,smile=.7,squint=.4),dict(mouthO=1,jawOpen=.35),dict(mouthWide=1,jawOpen=.25),dict(mouthPress=1),dict(mouthF=1,jawOpen=.15),dict(frown=1,browDown=.9),dict(browUp=1,eyeWide=1,jawOpen=.4),dict(browSad=1,frown=.6),dict(squint=1,browDown=.6)]
for i,v in enumerate(LOOK): setk(**v); shoot(c,(.20,-1.0,1.615),(0,-.06,1.605),f'{out}/fa_{i:02d}.png',105)

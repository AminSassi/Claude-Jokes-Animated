"""Teeth, gums and tongue must stay behind the skin in every expression. python mouth.py in.glb [out.glb]  (with out: moves them back where needed)"""
import sys,struct,json,numpy as np,contact_audit as A
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
M1=['jawOpen','smile','frown','mouthO','mouthWide','mouthPress','mouthF','lipsOpen']
FACES=dict(rest={},happy=dict(smile=1,squint=.3),calm=dict(smile=.3,squint=.08),sad=dict(browSad=1,frown=.65),angry=dict(mouthPress=.6,frown=.25,squint=.3),surprised=dict(jawOpen=.6),dance=dict(smile=.9),no=dict(frown=.3),push=dict(mouthPress=.6),fall=dict(jawOpen=.5),run=dict(lipsOpen=.8,jawOpen=.12),jog=dict(lipsOpen=.5))
VIS=[dict(jawOpen=.5),dict(jawOpen=.32,mouthWide=.5),dict(jawOpen=.28,mouthO=.7),dict(mouthPress=.9),dict(jawOpen=.12,mouthF=.8),dict(jawOpen=.2,lipsOpen=.6),dict(jawOpen=.4,mouthO=.35),dict(jawOpen=.18,mouthWide=.7)]
E={**FACES,**{'only '+k:{k:1.} for k in M1}}
for i,v in enumerate(VIS):
    for b,w in (('',{}),('+smile',dict(smile=.8)),('+sad',dict(frown=.65)),('+calm',dict(smile=.3))): E[f'talk{i}{b}']={k:v.get(k,0)+w.get(k,0) for k in {*v,*w}}
def parts(G,name):
    n=next(q for q in G.N if q.get('name')==name and 'mesh' in q); m=G.j['meshes'][n['mesh']]; tn=m['extras']['targetNames']
    return [dict(a=p['attributes'],mat=G.j['materials'][p['material']]['name'],V=G.acc(p['attributes']['POSITION']).astype(float),F=G.acc(p['indices']).reshape(-1,3).astype(int),D={t:G.acc(q['POSITION']).astype(float) for t,q in zip(tn,p['targets'])}) for p in m['primitives']]
def morph(p,w): return p['V']+sum((p['D'][k]*v for k,v in w.items() if k in p['D'] and v),np.zeros_like(p['V']))
def vn(V,F): a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); r=np.zeros_like(V); [np.add.at(r,F[:,c],a) for c in range(3)]; return r/np.maximum(np.linalg.norm(r,axis=1),1e-12)[:,None]
def skin(G):
    P=[p for p in parts(G,'Body') if 'Hand' not in p['mat']]; o=np.cumsum([0]+[len(p['V']) for p in P]); V=np.concatenate([p['V'] for p in P]); F=np.concatenate([p['F']+k for p,k in zip(P,o)]); D={k:np.concatenate([p['D'][k] for p in P]) for k in P[0]['D']}
    near=(V[:,1]>1.50)&(V[:,1]<1.64)&(V[:,2]>.05)&(np.abs(V[:,0])<.05); k=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True); key=k[2].ravel(); F=F[near[F].all(1)]; S=dict(V=V[k[1]],F=key[F],D={q:d[k[1]] for q,d in D.items()})
    S['F']=S['F'][(S['F'][:,0]!=S['F'][:,1])&(S['F'][:,1]!=S['F'][:,2])&(S['F'][:,0]!=S['F'][:,2])]; n=vn(S['V'],S['F']); u=np.unique(S['F'])
    F=S['F']; pts=bary(S['V'],F); hid=np.zeros(len(F),bool); vis=np.zeros(len(F),bool)
    for v in VIEWS: q=pts@v; Z,g=dmap(q,(q[:,:2].min(0),)); ok=(q[:,2]>Z[g[:,0],g[:,1]]-.0008).reshape(len(BC),-1); vis|=ok.mean(0)>.6
    S['out']=vis; return S
BC=np.array([(1/3,1/3,1/3),(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(.5,0,.5),(0,.5,.5),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)])
VIEWS=[]
for a in (-35,0,35): c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a)); VIEWS.append(np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]))
CELL=.0006
def bary(V,F): return np.concatenate([V[F[:,0]]*a+V[F[:,1]]*b+V[F[:,2]]*c for a,b,c in BC])
def dmap(q,org,shape=None,dil=1):   # nearest surface per small cell, seen from that side; small holes between samples are closed
    from scipy.ndimage import grey_closing
    g=np.floor((q[:,:2]-org[0])/CELL).astype(int)+3; shape=shape or tuple(g.max(0)+6); g=np.clip(g,0,np.array(shape)-1); Z=np.full(shape,-9.); np.maximum.at(Z,(g[:,0],g[:,1]),q[:,2]); return (grey_closing(Z,(3,3)) if dil else Z),g
def test(S,T,w):   # metres each point lies in front of the outer skin, and the way back
    V=morph(S,w); F=S['F']; X=bary(V,F); o=np.tile(S['out'],len(BC)); r=[(np.full(len(p['V']),-9.),np.zeros((len(p['V']),3))) for p in T]
    for v in VIEWS:
        q=X@v; org=(q[:,:2].min(0),); Za,_=dmap(q,org); Zo,_=dmap(q[o],org,Za.shape); front=(Zo>-1)&(Zo>Za-.0003)
        for p,(e,m) in zip(T,r):
            t=morph(p,w)@v; g=np.floor((t[:,:2]-org[0])/CELL).astype(int)+3; ins=((g>=1)&(g<np.array(Za.shape)-1)).all(1); g=np.clip(g,1,np.array(Za.shape)-2)
            f=front[g[:,0],g[:,1]]&front[g[:,0]+1,g[:,1]]&front[g[:,0]-1,g[:,1]]&front[g[:,0],g[:,1]+1]&front[g[:,0],g[:,1]-1]&ins; d=np.where(f,t[:,2]-Zo[g[:,0],g[:,1]],-9.); d[d>.02]=-9.; b=d>e; e[b]=d[b]; m[b]=v[:,2]
    return r
def scan(S,T,label,lim=-.5):
    bad=0
    for k,w in E.items():
        r=test(S,T,w); mx=[float(e.max()*1000) for e,_ in r]
        if max(mx)>lim: bad+=1; print('  FAIL',k,{p['mat'][4:]:round(v,1) for p,v in zip(T,mx) if v>lim},'mm (needs -0.5: behind the skin)')
    print(label,f'{len(E)-bad} of {len(E)} expressions clean'); return bad
if __name__=='__main__':
    G=A.Glb(sys.argv[1]); S=skin(G); T=parts(G,'Teeth')+parts(G,'Tongue'); bad=scan(S,T,sys.argv[1])
    if len(sys.argv)>2:
        O0=[p['V'].copy() for p in T]
        for _ in range(12):
            worst=0
            for p in T: p['need']=np.zeros(len(p['V'])); p['dir']=np.zeros((len(p['V']),3))
            for w in E.values():
                for p,(e,m) in zip(T,test(S,T,w)): q=np.clip(e+.0011,0,None); g=q>p['need']; p['need'][g]=q[g]; p['dir'][g]=m[g]; worst=max(worst,float(e.max()))
            if max(p['need'].max() for p in T)<1e-5: break
            for p in T:   # neighbours follow gently, so nothing gets a dent
                K=cKDTree(p['V']); d,i=K.query(p['V'],k=min(150,len(p['V']))); f=np.exp(-(d/.0035)**2); s=(p['need'][i]*f).max(1); dr=(p['dir'][i]*(p['need'][i]*f)[:,:,None]).sum(1); dr/=np.maximum(np.linalg.norm(dr,axis=1),1e-9)[:,None]; dr=np.where(s[:,None]>1e-7,dr,0); st=dr*s[:,None]; _,h=K.query(p['V'],k=min(24,len(p['V']))); st=st[h].mean(1); p['V']=p['V']-st*1.0
        for p,o in zip(T,O0): print('  ',p['mat'],'moved back up to',round(float(np.linalg.norm(p['V']-o,axis=1).max()*1000),1),'mm')
        scan(S,T,'after')
        J=G.j; b=bytearray(open(sys.argv[1],'rb').read()); jl=int.from_bytes(b[12:16],'little'); B0=28+jl
        for p in T: a=J['accessors'][p['a']['POSITION']]; v=J['bufferViews'][a['bufferView']]; st=v.get('byteStride',0) or 12; np.ndarray((len(p['V']),3),'<f4',b,B0+v.get('byteOffset',0)+a.get('byteOffset',0),(st,4))[:]=p['V']; a['min']=p['V'].min(0).tolist(); a['max']=p['V'].max(0).tolist()
        s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); bn=bytes(b[B0:]); open(sys.argv[2],'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(bn))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(bn),0x004E4942)+bn)

import sys,numpy as np; sys.path.insert(0,'../build')
import contact_audit as A
def meshes(G,base,skip=()):
    at={n.get('name'):i for i,n in enumerate(base.N)}; r=[]
    for n in G.N:
        if 'mesh' not in n or 'skin' not in n: continue
        sk=G.j['skins'][n['skin']]; J_=[at[G.N[k]['name']] for k in sk['joints']]; ib=G.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        for q,p in enumerate(G.j['meshes'][n['mesh']]['primitives']): a=p['attributes']; r.append((n['name']+f'.{q}:'+G.j['materials'][p['material']]['name'],G.acc(a['POSITION']).astype(float),G.acc(a['JOINTS_0']).astype(int),G.acc(a['WEIGHTS_0']).astype(float),G.acc(p['indices']).reshape(-1,3).astype(int),J_,ib))
    return r
def posed(G,ms,mv,t):
    an=next(a for a in G.j['animations'] if a['name']==mv); ov={}
    for c in an['channels']:
        if c['target']['path']=='weights': continue
        sa=an['samplers'][c['sampler']]; ti=G.acc(sa['input'])[:,0]; v=G.acc(sa['output']); i=min(np.searchsorted(ti,t-1e-4),len(ti)-1); ov.setdefault(c['target']['node'],{})[c['target']['path']]=v[i].astype(float)
    A.G=G; W=A.world(ov); r=[]
    for n,V,J,w,F,jj,ib in ms:
        M=np.array([W[k] for k in jj])@ib; h=np.c_[V,np.ones(len(V))]; r.append((n,sum(w[:,c,None]*np.einsum('nij,nj->ni',M[J[:,c]][:,:3],h) for c in range(4)),F))
    return r
def ray(P,o,d):
    out=[]
    for n,V,F in P:
        a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; u,v=b-a,c-a; h=np.cross(d,v); q=(u*h).sum(1); ok=np.abs(q)>1e-14; q=np.where(ok,q,1); s=o-a; x=(s*h).sum(1)/q; k=np.cross(s,u); y=(k*d).sum(1)/q; t=(v*k).sum(1)/q
        for i in np.nonzero(ok&(x>=0)&(y>=0)&(x+y<=1)&(t>.01))[0]: out.append((round(float(t[i]),4),n,'front' if np.cross(u[i],v[i])@d<0 else 'BACK',V[F[i]].mean(0).round(3).tolist()))
    return sorted(out)[:5]
def cam(p,t,fov,asp,x,y):
    p,t=np.array(p),np.array(t); f=(t-p)/np.linalg.norm(t-p); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); h=np.tan(np.radians(fov/2)); d=f+r*x*h*asp+u*y*h; return p,d/np.linalg.norm(d)
if __name__=='__main__':
    G=A.Glb('woman_test.glb')
    for cf in ('tc_untucked.glb','test_closet_woman.glb'):
        C=A.Glb(cf); ms=[m for m in meshes(G,G) if not m[0].startswith(('Shirt','Trousers','Shoes'))]+[m for m in meshes(C,G) if m[0].startswith(('Top_Tee','Bottom_Jeans'))]
        print('=====',cf,[m[0] for m in ms] if cf[0]=='t' and cf[1]=='c' else '')
        P=posed(G,ms,'Jog',.3)
        for px,py in ((160,119),(150,110),(168,125),(115,112)): o,d=cam([.1,1.45,.8],[0,1.15,.1],20,700/560,px/341*2-1,1-py/273*2); print('Jog chest',(px,py),ray(P,o,d))
        P=posed(G,ms,'Run',.27)
        for px,py in ((38,61),(157,240)): o,d=cam([.1,1.45,.8],[0,1.15,.1],20,700/560,px/341*2-1,1-py/273*2); print('Run',(px,py),ray(P,o,d))

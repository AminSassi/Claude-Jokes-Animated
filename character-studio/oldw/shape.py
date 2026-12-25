"""His final model and closet with the new shape. python shape.py in.glb out.glb   (moves are left out, they are made again)"""
import sys; from glbio import *; from age import *
def go(a,b,keep=False):
    G=Glb(a); top=G.j['scenes'][0]; pn=next((i for i,n in enumerate(G.N) if n.get('name')=='Person'),None)
    if pn is not None: top['nodes']=G.N[pn].pop('children'); G.N[pn].pop('scale',None)   # the height is put on again at the end
    G.j['animations']=[] if not keep else G.j.get('animations',[]); done={}; big=0
    for n,m,p in G.prims():
        if n.startswith('Shoes') : continue
        at=p['attributes']; i=(at['POSITION'],at['NORMAL'])
        if i not in done:
            P=G.acc(i[0]).astype(float); N=G.acc(i[1]).astype(float); T=lambda q:np.c_[q[:,0],-q[:,2],q[:,1]]; U=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]
            if n in ('Teeth','Tongue'): Q=P-[0,0,.0022]+U(ident(np.array([[0,-.146,MZ]])))*[0,1,1]; M=N
            elif n.startswith('Eye_'): Q=P+U(ident(T(P))); M=N
            else: q,k=bend(T(P),T(N)); Q,M=U(q),U(k)
            big=max(big,np.linalg.norm(Q-P,axis=1).max()); done[i]=(G.add(Q,'VEC3',mm=True),G.add(M,'VEC3'))
        at['POSITION'],at['NORMAL']=done[i]
    print(b,'MB',round(G.save(b),1),'largest push mm',round(big*1000,1))
if __name__=='__main__': go(sys.argv[1],sys.argv[2])

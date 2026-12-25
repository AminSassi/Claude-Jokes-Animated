import sys,numpy as np; sys.path.insert(0,'../build'); import contact_audit as A
from scipy.spatial import cKDTree
def g(p,n):
    G=A.Glb(p); q=next(q for q in G.N if q.get('name')==n and 'mesh' in q); P=G.j['meshes'][q['mesh']]['primitives']; return [np.concatenate([G.acc(p['attributes'][k]).astype(float) for p in P]) for k in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]+[len(P)]
K=g('test_closet_woman.glb','Top_Knit')
for f in ('closet.glb','test_closet_woman.glb'):
    V=g(f,'Top_Jumper'); i=np.argsort(np.linalg.norm(V[0]-[-.138,1.384,-.006],axis=1))[:4]; d,j=cKDTree(K[0]).query(V[0][i]); print(f,'prims',V[4])
    for a,b,q in zip(i,j,d): print('  j',V[0][a].round(4),'out mm',(((V[0][a]-K[0][b])@K[1][b])*1000).round(1),'dist',(q*1000).round(1),'n',K[1][b].round(2),'w',dict(zip(V[2][a].astype(int).tolist(),V[3][a].round(2).tolist())),'knit w',dict(zip(K[2][b].astype(int).tolist(),K[3][b].round(2).tolist())))

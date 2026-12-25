import sys,numpy as np,contact_audit as A
from scipy.spatial import cKDTree
def get(p,n):
    G=A.Glb(p); q=next(q for q in G.N if q.get('name')==n and 'mesh' in q); return np.concatenate([G.acc(p['attributes']['POSITION']) for p in G.j['meshes'][q['mesh']]['primitives']]),np.concatenate([G.acc(p['attributes']['NORMAL']) for p in G.j['meshes'][q['mesh']]['primitives']])
T,Tn=get('man_test.glb','Trousers')
for n in ('Bottom_Suit','Bottom_Jeans'):
    V,_=get('../woman/test_closet_man.glb',n); d,i=cKDTree(T).query(V); s=((V-T[i])*Tn[i]).sum(1); print(n,'hem',V[:,1].min().round(3),'default hem',T[:,1].min().round(3)); k=np.argsort(-s)[:400]
    for lo,hi in ((0,.12),(.12,.3),(.3,.5),(.5,.75),(.75,1.1)): m=(V[:,1]>=lo)&(V[:,1]<hi); q=np.argmax(np.where(m,s,-1)); print('  height',lo,hi,'out mm',(s[m].max()*1000).round(1) if m.any() else '','at',V[q].round(3),'front' if V[q][2]>T[(abs(T[:,1]-V[q][1])<.02)&(T[:,0]*V[q][0]>0)][:,2].mean() else 'back')

import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
o=bpy.data.objects['Shirt']; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
be=[e for e in bm.edges if e.is_boundary]; seen=set(); L=[]
adj={}
for e in be:
    for a,b in ((e.verts[0],e.verts[1]),(e.verts[1],e.verts[0])): adj.setdefault(a.index,[]).append(b.index)
for v in adj:
    if v in seen: continue
    q=[v]; seen.add(v); c=[]
    while q:
        x=q.pop(); c.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    L.append(c)
for c in sorted(L,key=len): P=np.array([bm.verts[i].co for i in c]); print('INFO x loop',len(c),P.min(0).round(3),P.max(0).round(3))

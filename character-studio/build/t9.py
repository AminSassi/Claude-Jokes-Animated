import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
o=bpy.data.objects['Shirt']; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); c=[]
    while st:
        x=st.pop(); c.append(x.index)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(c)
co=vco(o.data); isl.sort(key=len,reverse=True); print('INFO x islands',len(isl))
for c in isl[:14]: q=co[c]; print('INFO x',len(c),q.min(0).round(3),q.max(0).round(3))
be=[e for e in bm.edges if len(e.link_faces)==1]; nm=[e for e in bm.edges if len(e.link_faces)>2]; L=[e.calc_length() for e in bm.edges]; print('INFO x boundary',len(be),'nonmanifold',len(nm),'edge mm median',round(np.median(L)*1000,1),'dup',len(co)-len(np.unique(co.round(5),axis=0)))

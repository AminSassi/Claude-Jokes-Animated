import sys,os; sys.path.insert(0,'../build')
from common import *; import bmesh
for nm in ('Trousers',):
    o=bpy.data.objects[nm]; bm=bmesh.new(); bm.from_mesh(o.data); co=vco(o.data); bd=[e for e in bm.edges if e.is_boundary]; near=[e for e in bd if abs(e.verts[0].co.x)<.06 and .68<e.verts[0].co.z<.86]; print('INFO x',nm,'boundary',len(bd),'near seam',len(near))
    seen=set(); 
    for e in near:
        v=e.verts[0]
        if v in seen: continue
        st=[v]; comp=[]
        while st:
            q=st.pop()
            if q in seen: continue
            seen.add(q); comp.append(q); st+=[x for f in q.link_edges if f.is_boundary for x in f.verts if x not in seen]
        c=np.array([x.co[:] for x in comp]); print('INFO x loop',len(comp),'min',c.min(0).round(3),'max',c.max(0).round(3))
    m=(np.abs(co[:,0])<.02)&(co[:,2]<.80); print('INFO x lowest centre',co[m].min(0).round(3),co[m].max(0).round(3)); 
    # islands
    par={}; 
    idx=[-1]*len(bm.verts); k=0; bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if idx[v.index]>=0: continue
        st=[v]; idx[v.index]=k; n=0
        while st:
            q=st.pop(); n+=1
            for e in q.link_edges:
                w=e.other_vert(q)
                if idx[w.index]<0: idx[w.index]=k; st.append(w)
        if n>30: p=co[np.array(idx)==k]; print('INFO x island',k,n,p.min(0).round(3),p.max(0).round(3))
        k+=1
    print('INFO x islands',k)
c=studio((760,700),16)
for n in ('Shirt','Belt','Buckle'): bpy.data.objects[n].hide_render=True
for i,(p,t,l) in enumerate([((.35,-1.3,.95),(0,0,.82),70),((1.3,.5,.85),(0,0,.82),70),((0,.75,.72),(0,0,.76),70)]): shoot(c,p,t,f'{os.getcwd()}/cr_{i}.png',l)

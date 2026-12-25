import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
out=sys.argv[-1]; c=studio((800,1000),8)
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=o.name not in('Shirt','Trousers','Studio','Floor','Backdrop')
for nm in ('Shirt','Trousers','Shoes'):
    o=bpy.data.objects[nm]; me=o.data; bm=bmesh.new(); bm.from_mesh(me); u=bm.loops.layers.uv[0]; E=[]
    for e in bm.edges:
        if len(e.link_faces)==2:
            a,b=e.link_loops[0],e.link_loops[1]; q=(a[u].uv-b.link_loop_next[u].uv).length+(a.link_loop_next[u].uv-b[u].uv).length
            if q>1e-4 or e.link_faces[0].material_index!=e.link_faces[1].material_index: E.append((e.verts[0].index,e.verts[1].index,1))
        else: E.append((e.verts[0].index,e.verts[1].index,len(e.link_faces)))
    co=vco(me); par={}
    def f(x):
        while par.setdefault(x,x)!=x: x=par[x]
        return x
    for a,b,k in E: par[f(a)]=f(b)
    G={}
    for a,b,k in E: G.setdefault(f(a),[]).append((a,b,k))
    print('INFO x',nm,'verts',len(co),'mats',[m.name for m in me.materials],'seam edges',sum(1 for e in E if e[2]==1 or 1),'open',sum(e[2]==1 and 0 or 0 for e in E),'loops',len(G))
    for g in sorted(G.values(),key=lambda g:-sum(np.linalg.norm(co[a]-co[b]) for a,b,_ in g))[:26]:
        v=co[[x for a,b,_ in g for x in (a,b)]]; print('INFO x   len %.2f'%sum(np.linalg.norm(co[a]-co[b]) for a,b,_ in g),'n',len(g),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max(),v[:,2].min(),v[:,2].max()))
    if nm!='Shoes':
        cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0012
        for a,b,k in E: sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(*co[a],1); sp.points[1].co=(*co[b],1)
        m=bpy.data.materials.new('r'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,.02,.02,1); cu.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('seam'+nm,cu))
    bm.free()
for i,(p,t,l) in enumerate([((0,-3,1.3),(0,0,1.25),110),((0,3,1.3),(0,0,1.25),110),((-.6,-3,.6),(0,0,.55),95),((.6,3,.6),(0,0,.55),95)]): shoot(c,p,t,f'{out}/se_{i}.png',l)

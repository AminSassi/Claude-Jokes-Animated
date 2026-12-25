# The two CC0 bodies, point for point, at the level of detail the man uses.
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
from common import *
out=sys.argv[-1]; D={}
for k,n in (('m','GEO-body_male_realistic'),('f','GEO-body_female_realistic')):
    o=bpy.data.objects[n]; D[k+'_eye']=np.array([(o.matrix_world.inverted()@c.matrix_world).translation[:] for c in sorted(o.children,key=lambda c:c.name) if '.eye.' in c.name]); print('INFO x',n,'verts',len(o.data.vertices),'polys',len(o.data.polygons),'mods',[(m.type,getattr(m,'total_levels',None)) for m in o.modifiers],'eyes',D[k+'_eye'].round(3).tolist(),[c.name for c in o.children])
    sc=bpy.data.scenes.get('t') or bpy.data.scenes.new('t'); bpy.context.window.scene=sc; sc.collection.objects.link(o); o.hide_set(False); o.hide_viewport=False; D[k+'_lo']=vco(o.data)
    if k=='m': D['quads']=np.array([p.vertices[:] if len(p.vertices)==4 else (*p.vertices,p.vertices[0]) for p in o.data.polygons]); 
    a=np.empty(len(o.data.polygons),int); o.data.attributes['.sculpt_face_set'].data.foreach_get('value',a); D[k+'_fs']=a
    for m in o.modifiers:
        if m.type=='MULTIRES': m.levels=2; m.render_levels=2
        else: m.show_viewport=False
    bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); D[k+'_hi']=vco(e); print('INFO x  hi',len(e.vertices),'polys',len(e.polygons),D[k+'_hi'].min(0).round(3),D[k+'_hi'].max(0).round(3))
    l=np.empty(len(e.loops),int); e.loops.foreach_get('vertex_index',l); D[k+'_loops']=l[:40000]
print('INFO x same sets',(D['m_fs']==D['f_fs']).mean() if len(D['m_fs'])==len(D['f_fs']) else 'NO','same loops',(D['m_loops']==D['f_loops']).mean() if len(D['m_hi'])==len(D['f_hi']) else 'NO')
np.savez(out+'/bodies.npz',**D)

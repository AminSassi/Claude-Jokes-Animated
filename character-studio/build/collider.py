import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=sys.argv[-1]; o=bpy.data.objects['Body']; m=o.modifiers.new('d','DECIMATE'); m.ratio=.07; o.modifiers.remove(o.modifiers['Armature']); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
order=[b.name for b in bpy.data.objects['Rig'].data.bones]; gn={g.index:g.name for g in o.vertex_groups}; W=np.zeros((len(me.vertices),len(order)))
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in order: W[v.index,order.index(gn[g.group])]=g.weight
W/=W.sum(1)[:,None]; me.calc_loop_triangles(); F=np.array([t.vertices[:] for t in me.loop_triangles]); arm=[i for i,n in enumerate(order) if n[:-2] in('upperarm','forearm','twist','hand') or n[:-3] in FING]; keep=(W[:,arm].sum(1)[F].max(1)<.25); np.savez(out+'/collider.npz',FA=F,co=vco(me),W=W,F=F[keep],order=np.array(order)); print('INFO x collider',len(me.vertices),keep.sum())

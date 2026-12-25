import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('Prop_'): continue
    me=o.data; print('INFO x',o.name,'verts',len(me.vertices),'uv',[u.name for u in me.uv_layers],'col',[c.name for c in me.color_attributes],'mats',[m.name for m in me.materials])
    if me.uv_layers:
        u=np.empty(len(me.uv_layers[0].data)*2); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2); print('INFO x    uv range',u.min(0).round(2),u.max(0).round(2))
    for m in me.materials:
        b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        print('INFO x   ',m.name,'rough',round(b[0].inputs['Roughness'].default_value,2) if b else '',[(n.image.name,tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image],[(l.from_node.name,l.to_socket.name) for l in m.node_tree.links])
